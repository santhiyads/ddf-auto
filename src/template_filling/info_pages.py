"""Collect the best information pages of a product (at least INFO_PAGES_MIN 3, at most INFO_PAGES 5) and save ONE clean
record per product - the input of template filling.

  1 candidate_urls  the product's search links (record['LINKS']) without junk / 'not this product' /
                    refused sites, in this order: the image winner page, pages that showed the product,
                    then links not opened yet by search score
  2 fetch           up to INFO_MAX_FETCH pages: from the page cache when saved, else a plain HTTP request
                    (image_search.page_images.fetch_page: sites that refuse are rested, never forced). No browser,
                    no new search.
  3 validate        page_facts.why_page_is_not_this_product - the same identity gate as the images: our
                    barcode, model code or name on the page; no other barcode, vintage, size, variant or
                    sibling model; not a listing
  4 score           how much the page tells about THIS product's template: compulsory columns its facts
                    can fill, + product data (JSON-LD), + our barcode on the page, + the brand's official site
  5 keep            the best INFO_PAGES with score >= INFO_MIN_SCORE, different sites first
  6 save            cache.put_info(_KEY, record): facts, cleaned description, title per page - a few KB
                    (the key is the barcode, or ITEM_<id> when the input has none)"""
import logging
import re
import time
from urllib.parse import urljoin, urlparse

import config
import temporary_rules as rules
from template_filling.page_facts import read_page_facts, why_page_is_not_this_product
from template_filling.template_file import normalize_text, read_template, required_columns
from template_filling.text_checks import cut_text, marketing_text
from template_filling.value_matching import SKIPPED_COLUMN_KINDS, fact_for_column

log = logging.getLogger(__name__)

SKIPPED_LINK_OUTCOMES = ("dropped", "rejected", "not this product", "skipped: site keeps")
COLUMNS_NOT_SCORED = ("gtin", "description", "brand name", "status", "barcode type", "target markets", "category")


def _low_score(link) -> bool:
    """A ranked search link below OPEN_MIN_RELEVANCE (not a trusted / brand site). Links saved without a
    score (the product page linked from a winning listing) are kept."""
    try:
        score = float(link.get("SCORE"))
    except (TypeError, ValueError):
        return False
    return score < config.OPEN_MIN_RELEVANCE and not link.get("TRUSTED")


def candidate_urls(saved_record) -> list:
    """Search links worth opening for information, best first."""
    links = [link for link in (saved_record or {}).get("LINKS") or [] if link.get("URL")]

    def bucket(link):
        outcome = str(link.get("OUTCOME", ""))
        if outcome.startswith("WINNER"):
            return 0
        if outcome.startswith("opened: best image") or outcome.startswith("opened") and "not this product" not in outcome:
            return 1
        if outcome.startswith(("not opened", "page could not be fetched")):
            return 2
        return 3

    urls, seen = [], set()
    if saved_record and saved_record.get("SOURCE_PAGE"):
        urls.append(saved_record["SOURCE_PAGE"])
        seen.add(saved_record["SOURCE_PAGE"])
    for link in sorted(links, key=lambda k: (bucket(k), -float(k.get("SCORE") or 0), k.get("RANK", 0))):
        outcome = str(link.get("OUTCOME", "")).lower()
        if any(s in outcome for s in SKIPPED_LINK_OUTCOMES) or link["URL"] in seen:
            continue
        if _low_score(link):
            continue                          # 2026-12-09: a hand-wash page (score 0.07) was opened for a watch
        seen.add(link["URL"])
        urls.append(link["URL"])
    return urls


def information_score(product, template, page, evidence, url) -> int:
    """How much a page (already checked to be this product) tells for the product's template."""
    from search_queries import brand_websites
    score = 0
    for column in required_columns(template):
        if column["kind"] in SKIPPED_COLUMN_KINDS:
            continue
        name = normalize_text(column["attribute"])
        if name in COLUMNS_NOT_SCORED:
            continue
        if name == "product marketing":
            score += bool(marketing_text(page["description"]))
        elif name == "country of origin":
            score += bool(rules.origin_from_page(page)[0])
        elif fact_for_column(column, page["facts"]):
            score += 1
        elif name == "gender" and rules.gender_from_text(page["title"]):
            score += 1
    score += bool(evidence.get("product_cards"))
    score += bool(evidence.get("barcode_match"))
    if brand_websites.is_brand_host(url, product.get("ITEM_DESC", "")):
        score += config.INFO_BRAND_SITE_BONUS      # the brand's own page: the first trusted source
    return score


def collect_information_pages(product, saved_record, cache, fetch=True, app=None) -> dict:
    """Find, check, score and save the best information pages of one product. Returns the record.
    app: the run's browser (INFO_BRAND_PAGE_IN_BROWSER_TEMPLATES: a refused brand page is opened in Chrome)."""
    from image_search.page_images import fetch_page
    template = read_template(product["DDF_TEMPLATE"]) if product.get("DDF_TEMPLATE") else None
    strict = product.get("DDF_TEMPLATE") in config.INFO_STRICT_TEMPLATES
    tried, attempts, kept, notes = 0, 0, [], []
    for url in candidate_urls(saved_record):
        if tried >= config.INFO_MAX_FETCH_BY_TEMPLATE.get(product.get("DDF_TEMPLATE"), config.INFO_MAX_FETCH):
            break
        if strict and attempts >= config.INFO_MAX_ATTEMPTS:
            break
        html = cache.get_page(url)
        if html is None:
            if not fetch:
                continue
            html = fetch_page(url, cache)
            if not html:
                html = brand_page_in_browser(product, url, cache, app)
        attempts += 1
        if not html:
            tried += 0 if strict else 1           # strict: a refused download uses up no try
            notes.append(f"not fetched: {url[:90]}")
            continue
        tried += 1
        page, why = checked_page(product, template, url, html, cache)
        if why:
            notes.append(f"not this product ({why}): {url[:90]}")
            continue
        if strict and not page["facts"] and len(page["description"]) < config.INFO_MIN_TEXT:
            notes.append(f"no information on the page (no fact, no product text): {url[:90]}")
            continue
        if strict and page["info_score"] <= 0:
            notes.append(f"no template fact on the page (score 0): {url[:90]}")
            continue
        kept.append(page)
        good = [k for k in kept if k["info_score"] >= config.INFO_MIN_SCORE]
        if len({k["site"] for k in good}) >= pages_wanted(product):
            break
    proven = {k["site"] for k in kept if k.get("identity") in ("barcode", "model")}
    if fetch and len(proven) < config.INFO_PAGES_MIN:      # fewer than 3 pages with a valid product card
        found = more_pages_from_finder(product, template, cache, {k["url"] for k in kept}, notes)
        kept += found
        tried += len(found)
    chosen = _best_pages_one_per_site(kept, pages_wanted(product))
    record = {"key": product.get("_KEY", ""), "barcode": product.get("BARCODE", ""), "item": product.get("ITEM", ""),
              "desc": product.get("ITEM_DESC", ""), "template": product.get("DDF_TEMPLATE", ""),
              "collected_at": time.strftime("%Y-%m-%d %H:%M"), "pages_tried": tried,
              "pages": chosen, "notes": notes[:20]}
    if product.get("_KEY"):
        cache.put_info(product["_KEY"], record)
    log.info("  info pages: %d kept of %d tried (%s)", len(chosen), tried,
             ", ".join(f"{k['site']} {k['info_score']}" for k in chosen) or "none")
    return record


def more_pages_from_finder(product, template, cache, have, notes) -> list:
    """Fewer than INFO_PAGES_MIN pages: the search API's addresses (template_filling.page_finder), each
    downloaded and checked like any page; kept only with our barcode or model code on it (a valid product
    card, user 2026-12-14) and with information on it."""
    from image_search.page_images import fetch_page
    from template_filling import page_finder
    kept = []
    for url in page_finder.find_urls(product, cache):
        if url in have:
            continue
        html = cache.get_page(url) or fetch_page(url, cache)
        if not html:
            notes.append(f"finder: not fetched: {url[:90]}")
            continue
        page, why = checked_page(product, template, url, html, cache)
        if why:
            notes.append(f"finder: not this product ({why}): {url[:90]}")
            continue
        if page["identity"] not in ("barcode", "model"):
            notes.append(f"finder: no barcode / model code on the page (name only): {url[:90]}")
            continue
        if not page["facts"] and len(page["description"]) < config.INFO_MIN_TEXT:
            notes.append(f"finder: no information on the page: {url[:90]}")
            continue
        page["found_by"] = "finder"
        kept.append(page)
        have.add(url)
    if kept:
        log.info("    page finder: %d page(s) kept (%s)", len(kept), ", ".join(k["site"] for k in kept))
    return kept


_brand_pages_opened = {}        # product key -> brand pages opened in Chrome by the info collection this run


def brand_page_in_browser(product, url, cache, app) -> str:
    """A brand page (official site) that refused the plain download, opened once per product in the run's
    visible Chrome (INFO_BRAND_PAGE_IN_BROWSER_TEMPLATES, user 2026-12-14). '' without a browser, for any
    other site, a non-English locale, or a robot check (never solved: gap_search.browser_page)."""
    from search_queries import brand_websites
    from template_filling import gap_search
    key = product.get("_KEY", "")
    if (app is None or product.get("DDF_TEMPLATE") not in config.INFO_BRAND_PAGE_IN_BROWSER_TEMPLATES
            or not brand_websites.is_brand_host(url, product.get("ITEM_DESC", ""))
            or not gap_search.english_locale(url)
            or _brand_pages_opened.get(key, 0) >= config.BRAND_PAGES_IN_BROWSER):
        return ""
    _brand_pages_opened[key] = _brand_pages_opened.get(key, 0) + 1
    log.info("    brand page refused the download - opening it in Chrome: %s", url[:100])
    return gap_search.browser_page(app, url, cache) or ""


def pages_wanted(product) -> int:
    """Information pages kept for this product's template (INFO_PAGES_BY_TEMPLATE, else INFO_PAGES)."""
    return config.INFO_PAGES_BY_TEMPLATE.get(product.get("DDF_TEMPLATE"), config.INFO_PAGES)


def page_language(html) -> str:
    """The page's own language ('<html lang="ja">' -> 'ja'), '' when it doesn't say."""
    m = re.search(r"<html\b[^>]*\blang\s*=\s*[\"']?([A-Za-z]{2,3}(?:[-_][A-Za-z0-9]+)?)", (html or "")[:5000], re.I)
    return m.group(1).lower() if m else ""


def is_english_page(html) -> bool:
    """The page is in English: its <html lang> says so ('en', 'en-GB'; some shops write 'gb'), or - when
    it doesn't say - its title is in English (no non-Latin letters, no foreign words)."""
    language = page_language(html)
    if language:
        return language.startswith("en") or language == "gb"
    from template_filling.translate_sources import needs_translation
    m = re.search(r"<title[^>]*>(.*?)</title>", (html or "")[:20000], re.I | re.S)
    return not (m and needs_translation(m.group(1)))


def english_alternate(html, url) -> str:
    """The link of the page's English version, when the page is not in English and names one:
    <link rel="alternate" hreflang="en" href="https://shop.jp/en/..."> - '' otherwise."""
    if is_english_page(html):
        return ""
    for tag in re.findall(r"<link\b[^>]*>", (html or "")[:200000], re.I):
        rel = re.search(r"\brel\s*=\s*[\"']?alternate", tag, re.I)
        lang = re.search(r"\bhreflang\s*=\s*[\"']?(en(?:[-_][a-z]{2})?)[\"'\s>]", tag, re.I)
        href = re.search(r"\bhref\s*=\s*[\"']([^\"']+)", tag, re.I)
        if rel and lang and href:
            link = urljoin(url, href.group(1).strip())
            if link.startswith("http") and link != url:
                return link
    return ""


def checked_page(product, template, url, html, cache=None):
    """(page record, '') for a page of THIS product - the same identity gate as the images - or
    (None, why not). The record: site, identity proof, information score, title, facts, description.
    A page in another language is read through its English version (hreflang) - that page passes the
    same gate. ENGLISH_PAGES_ONLY (user, 2026-12-06): no English version (or it is not this product)
    -> the page is not used for the template (photos are not affected: they never come here)."""
    if is_english_page(html):
        return _checked_page(product, template, url, html)
    alternate = english_alternate(html, url) if cache is not None else ""
    if alternate:
        from image_search.page_images import fetch_page
        english = cache.get_page(alternate) or fetch_page(alternate, cache)
        if english:
            page, why = _checked_page(product, template, alternate, english)
            if page:
                log.info("    English version used: %s (instead of %s)", alternate[:100], url[:80])
                page["original_url"] = url
                return page, ""
            log.info("    English version not used (%s): %s", why, alternate[:100])
    if config.ENGLISH_PAGES_ONLY and (template or {}).get("name") in config.FOREIGN_PAGES_WITH_BARCODE:
        page, why = _checked_page(product, template, url, html)
        if page and page["identity"] == "barcode":          # proven by our barcode: the language does not matter
            page["language"] = page_language(html) or "not English"
            log.info("    page not in English kept (our barcode on it): %s", url[:100])
            return page, ""
    if config.ENGLISH_PAGES_ONLY:
        return None, f"not in English ({page_language(html) or 'title'}) and no English version of this product"
    return _checked_page(product, template, url, html)


def _checked_page(product, template, url, html):
    from image_search.page_images import page_evidence
    why = why_page_is_not_this_product(product, html, url)
    if why:
        return None, why
    page = read_page_facts(html, url)
    evidence = page_evidence(html, product.get("BARCODE", ""), product.get("ITEM_DESC", ""), url)
    score = information_score(product, template, page, evidence, url) if template else 0
    identity = "barcode" if evidence.get("barcode_match") else "model" if evidence.get("model_match") else "name"
    site = urlparse(url).netloc.lower().removeprefix("www.")
    return {"url": url, "site": site, "identity": identity, "info_score": score,
            "title": page["title"][:200], "facts": page["facts"][:80],
            "description": marketing_text(page["description"]) or cut_text(page["description"], 1500),
            "gtins": evidence.get("page_gtins", [])}, ""


IDENTITY_ORDER = {"barcode": 0, "model": 1, "name": 2}


def _best_pages_one_per_site(kept, wanted=None) -> list:
    """Best pages, one per site first (a second page of the same shop only fills a free place). Strongest
    proof first: a page with our barcode before a page matched by name (user 2026-12-14), then the score."""
    kept.sort(key=lambda k: (IDENTITY_ORDER.get(k.get("identity"), 3), -k["info_score"]))
    chosen, sites = [], set()
    for page in kept:
        if page["site"] not in sites:
            chosen.append(page)
            sites.add(page["site"])
    chosen += [k for k in kept if k not in chosen]
    return chosen[:wanted or config.INFO_PAGES]
