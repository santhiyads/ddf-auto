"""Collect the best information pages of a product (up to INFO_PAGES, default 3) and save ONE clean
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
import time
from urllib.parse import urlparse

import config
import temporary_rules as rules
from template_filling.page_facts import read_page_facts, why_page_is_not_this_product
from template_filling.template_file import normalize_text, read_template, required_columns
from template_filling.text_checks import cut_text, marketing_text
from template_filling.value_matching import SKIPPED_COLUMN_KINDS, fact_for_column

log = logging.getLogger(__name__)

SKIPPED_LINK_OUTCOMES = ("dropped", "rejected", "not this product", "skipped: site keeps")
COLUMNS_NOT_SCORED = ("gtin", "description", "brand name", "status", "barcode type", "target markets", "category")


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


def collect_information_pages(product, saved_record, cache, fetch=True) -> dict:
    """Find, check, score and save the best information pages of one product. Returns the record."""
    from image_search.page_images import fetch_page
    template = read_template(product["DDF_TEMPLATE"]) if product.get("DDF_TEMPLATE") else None
    tried, kept, notes = 0, [], []
    for url in candidate_urls(saved_record):
        if tried >= config.INFO_MAX_FETCH_BY_TEMPLATE.get(product.get("DDF_TEMPLATE"), config.INFO_MAX_FETCH):
            break
        html = cache.get_page(url)
        if html is None:
            if not fetch:
                continue
            html = fetch_page(url, cache)
        tried += 1
        if not html:
            notes.append(f"not fetched: {url[:90]}")
            continue
        page, why = checked_page(product, template, url, html)
        if why:
            notes.append(f"not this product ({why}): {url[:90]}")
            continue
        kept.append(page)
        good = [k for k in kept if k["info_score"] >= config.INFO_MIN_SCORE]
        if len({k["site"] for k in good}) >= pages_wanted(product):
            break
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


def pages_wanted(product) -> int:
    """Information pages kept for this product's template (INFO_PAGES_BY_TEMPLATE, else INFO_PAGES)."""
    return config.INFO_PAGES_BY_TEMPLATE.get(product.get("DDF_TEMPLATE"), config.INFO_PAGES)


def checked_page(product, template, url, html):
    """(page record, '') for a page of THIS product - the same identity gate as the images - or
    (None, why not). The record: site, identity proof, information score, title, facts, description."""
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


def _best_pages_one_per_site(kept, wanted=None) -> list:
    """Best pages, one per site first (a second page of the same shop only fills a free place)."""
    kept.sort(key=lambda k: -k["info_score"])
    chosen, sites = [], set()
    for page in kept:
        if page["site"] not in sites:
            chosen.append(page)
            sites.add(page["site"])
    chosen += [k for k in kept if k not in chosen]
    return chosen[:wanted or config.INFO_PAGES]
