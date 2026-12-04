"""Search again for what the template still misses: after rules + models, a product whose compulsory
columns are still empty gets at most GAP_SEARCH_MAX_QUERIES more searches (Ecosia, Google when
Ecosia is blocked), written from the template:

    1. the brand's own site (the first trusted source): '<code> site:<brand site>', or
       '<brand> <code> official site specifications' when the site is not known
    2. '"<code>" <brand> <names of the empty columns>'  ('dial finish country of origin watch case')

Up to GAP_SEARCH_PAGES new result pages that show our model code / barcode (brand site first) are
opened with plain HTTP, pass the same identity gate as every page (info_pages.checked_page ->
page_facts.why_page_is_not_this_product) and join the product's information pages. Then the
template is filled again - with the same rules and the same quote check for model answers: nothing
is guessed, a value still needs a page line that states it.

    fill_gaps_by_search(p, app, rec, result, providers)   during the image run (main.py)
    python src\\collect_info.py --search ...                for products searched earlier

GAP_SEARCH_ENGINE = "api" (default): the searches go to a web-search API (search_engines/api_search.py,
no browser, no robot checks); it also runs when a product has fewer information pages than wanted
(an empty product info record). "browser": the run's Ecosia / Google session."""
import logging
import re

import config
from search_queries import brand_websites, item_description, item_shorthand
from template_filling import info_pages
from template_filling.template_file import read_template
from template_filling.value_matching import SKIPPED_COLUMN_KINDS

log = logging.getLogger(__name__)

NOT_SEARCHED = ("gtin", "brand name", "status", "target markets", "barcode type", "category", "description",
                "product id")
COLUMN_WORDS = {"product marketing": "description", "case size value": "case size"}


def empty_columns(template, result) -> list:
    """Compulsory columns still empty that a page can state (not images, fixed values or units)."""
    return [c for c in result.get("missing", []) if c["kind"] not in SKIPPED_COLUMN_KINDS
            and info_pages.normalize_text(c["attribute"]) not in NOT_SEARCHED]


def gap_queries(p, columns) -> list:
    """The searches: the brand's own site first, then brand + code (+ the empty columns' names when the
    browser engine is used - a search API answers best to the plain product name)."""
    desc = p.get("ITEM_DESC", "")
    codes = item_description.model_codes(desc)
    code = codes[0] if codes else ""
    brand = item_shorthand.search_brand(desc) or item_description.brand_of(desc)
    if not brand or not (code or p.get("BARCODE")):
        return []
    if not code:                                   # no model code: the barcode is the product's name
        return [p["BARCODE"], f'{brand} {p["BARCODE"]}'][:config.GAP_SEARCH_MAX_QUERIES]
    domains = (brand_websites.official_domains(desc)
               or [d for d in brand_websites.trusted_domains(desc) if brand_websites.named_after_brand(d, desc)])
    first = f"{code} site:{domains[0]}" if domains else f"{brand} {code} official site"
    if config.GAP_SEARCH_ENGINE == "api":
        return [first, f"{brand} {code}"][:config.GAP_SEARCH_MAX_QUERIES]
    words = []
    for c in columns:
        name = info_pages.normalize_text(c["attribute"])
        name = COLUMN_WORDS.get(name, name)
        for w in re.findall(r"[a-z]+", name):
            if w not in words:
                words.append(w)
    return [first, " ".join([f'"{code}"', brand] + words[:6])][:config.GAP_SEARCH_MAX_QUERIES]


def _search(p, app, cache, q):
    """Ranked results of one query: the search API (GAP_SEARCH_ENGINE = 'api', no browser), or the
    run's Ecosia / Google session ('browser')."""
    if config.GAP_SEARCH_ENGINE == "api":           # q: the list of the product's queries
        from search_engines import api_search
        from image_search.rank_links import rank_results
        from search_queries import brand_site_learning
        ranked = rank_results(api_search.web_search_many(q, cache), p.get("BARCODE", ""), p.get("ITEM_DESC", ""))
        brand_site_learning.learn_from_results(p, ranked)
        return ranked
    if not (getattr(app, "ecosia", None) or getattr(app, "google", None)):
        return []
    engine = "ecosia" if getattr(app, "ecosia", None) else "google"
    _, found, states = app.get_ranked(p, engine, [q])
    if engine == "ecosia" and any(s in ("blocked", "error") for s in states.values()) and getattr(app, "google", None):
        _, found, states = app.get_ranked(p, "google", [q])
    return found


def fill_gaps_by_search(p, app, rec, result, providers, cache=None):
    """Search, check and add pages when compulsory cells are still empty or the product has fewer
    information pages than wanted, then fill the template again. Returns the better fill result."""
    cache = cache or app.cache
    if not (config.GAP_SEARCH and p.get("DDF_TEMPLATE") in config.GAP_SEARCH_TEMPLATES):
        return result
    template = read_template(p["DDF_TEMPLATE"])
    columns = empty_columns(template, result)
    info = cache.get_info(p["_KEY"]) or {"key": p["_KEY"], "pages": []}
    few_pages = len(info.get("pages") or []) < info_pages.pages_wanted(p)
    if not columns and not few_pages:
        return result
    queries = gap_queries(p, columns)
    if not queries:
        return result
    log.info("  template: %d compulsory column(s) still empty (%s), %d information page(s) - searching (%s): %s",
             len(columns), ", ".join(c["attribute"] for c in columns) or "-", len(info.get("pages") or []),
             config.GAP_SEARCH_ENGINE, queries)
    ranked = []
    if config.GAP_SEARCH_ENGINE == "api":           # all searches of the product in ONE API request
        ranked = _search(p, app, cache, queries)
    else:
        for q in queries:
            ranked += [r for r in _search(p, app, cache, q) if r["url"] not in {x["url"] for x in ranked}]
    ranked.sort(key=lambda r: (r.get("is_brand_page", False), r.get("relevance", 0)), reverse=True)
    have = {pg["url"] for pg in info.get("pages") or []} | {lk.get("URL") for lk in rec.get("LINKS") or []
                                                           if not str(lk.get("OUTCOME", "")).startswith("not opened")}
    from image_search.page_images import fetch_page
    added, tried, links = 0, 0, []
    for r in ranked:
        if tried >= config.GAP_SEARCH_PAGES:
            break
        if r["url"] in have or r.get("relevance", 0) <= 0 or r.get("is_listing") or not r.get("shows_code"):
            continue
        tried += 1
        html = fetch_page(r["url"], cache)
        page, why = info_pages.checked_page(p, template, r["url"], html) if html else (None, "page could not be fetched")
        outcome = "template search: information page" if page else f"template search: not used ({why})"
        links.append({"RANK": len(rec.get("LINKS") or []) + len(links) + 1, "URL": r["url"],
                      "TITLE": r.get("title", "")[:200], "ENGINE": r.get("engine", ""), "SCORE": r.get("relevance", ""),
                      "TRUSTED": "BRAND SITE" if r.get("is_brand_page") else "", "LLM_VERDICT": "",
                      "OUTCOME": outcome, "DETAIL": ""})
        if page:
            info["pages"] = list(info.get("pages") or []) + [page]
            added += 1
        log.info("    %s: %s", outcome, r["url"][:110])
    if links:
        rec["LINKS"] = list(rec.get("LINKS") or []) + links
        if rec.get("PROCESSING_STATUS"):
            cache.put_product(p["_KEY"], rec)
    if not added:
        log.info("  template search: no new information page")
        return result
    # best pages first (brand page, most template facts), at most the template's number
    info["pages"] = info_pages._best_pages_one_per_site(info["pages"], max(info_pages.pages_wanted(p), len(info["pages"])))
    info.setdefault("notes", []).append(f"template search ({config.GAP_SEARCH_ENGINE}): {added} page(s) added")
    cache.put_info(p["_KEY"], info)
    from template_filling.fill_product import fill_product_template
    again = fill_product_template(p, cache, providers, rec)
    before, after = len(result.get("missing", [])), len(again.get("missing", []))
    log.info("  template search: %d page(s) added -> compulsory empty %d -> %d", added, before, after)
    return again if after <= before else result
