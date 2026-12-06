"""Search again while the template still misses information.

A product whose compulsory columns are still empty after rules + models (or that has fewer
information pages than wanted) is searched again - in ROUNDS, each round with NEW queries, until
every compulsory cell is filled or GAP_SEARCH_ROUNDS rounds are done:

    round 1  the brand's own site   '<code> site:<brand site>' (or '<brand> <code> official site')
                                    + '<brand> <code>'
    round 2  what is missing        '<brand> <code> <names of the empty columns>' + the barcode
    round 3  spec sheets            '"<code>" specifications' + '<brand> <code> <template>'

GAP_SEARCH_ENGINE = "api" (default): each round is ONE request to the web-search API
(search_engines/api_search.py: Groq browser_search, no browser, no robot checks).
GAP_SEARCH_ENGINE = "browser": one round only, in the run's Ecosia / Google session.

Every round:
    1. search                -> ranked result links (brand page first)
    2. new pages             -> up to GAP_SEARCH_PAGES links that show our code / barcode, fetched with
                                plain HTTP, each through the identity gate (info_pages.checked_page)
    3. fill again            -> same rules, same quote check for model answers (nothing is guessed)
    4. keep only if better   -> the pages are saved only when the fill is not worse

    fill_gaps_by_search(p, app, rec, result, providers)   during the image run (main.py)
    python src\\collect_info.py --search ...                for products searched earlier"""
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


# ---------------------------------------------------------------- what is missing, what to search

def empty_columns(template, result) -> list:
    """Compulsory columns still empty that a page can state (not images, fixed values or units)."""
    return [c for c in result.get("missing", []) if c["kind"] not in SKIPPED_COLUMN_KINDS
            and info_pages.normalize_text(c["attribute"]) not in NOT_SEARCHED]


def column_words(columns, limit=6) -> list:
    """The words of the empty columns' names, for a query: 'dial finish country of origin ...'."""
    words = []
    for c in columns:
        name = info_pages.normalize_text(c["attribute"])
        for w in re.findall(r"[a-z]+", COLUMN_WORDS.get(name, name)):
            if w not in words:
                words.append(w)
    return words[:limit]


def gap_queries(p, columns, round_no=1) -> list:
    """The queries of one search round ([] when there is no such round)."""
    desc = p.get("ITEM_DESC", "")
    barcode = str(p.get("BARCODE") or "")
    codes = item_description.model_codes(desc)
    code = codes[0] if codes else ""
    brand = item_shorthand.search_brand(desc) or item_description.brand_of(desc)
    if not brand or not (code or barcode):
        return []
    missing = column_words(columns)
    if not code:                                   # no model code: the barcode is the product's name
        rounds = [[barcode, f"{brand} {barcode}"],
                  [" ".join([brand, barcode] + missing)]]
    else:
        domains = (brand_websites.official_domains(desc)
                   or [d for d in brand_websites.trusted_domains(desc) if brand_websites.named_after_brand(d, desc)])
        brand_site = f"{code} site:{domains[0]}" if domains else f"{brand} {code} official site"
        if config.GAP_SEARCH_ENGINE == "api":
            template = str(p.get("DDF_TEMPLATE") or "").lower()
            rounds = [[brand_site, f"{brand} {code}"],
                      [" ".join([brand, code] + missing), barcode],
                      [f'"{code}" specifications', f"{brand} {code} {template}".strip()]]
        else:                                      # browser: one round (each query is a visible search)
            rounds = [[brand_site, " ".join([f'"{code}"', brand] + missing)]]
    if round_no > len(rounds):
        return []
    return [q for q in rounds[round_no - 1] if q][:config.GAP_SEARCH_MAX_QUERIES]


# ---------------------------------------------------------------- one round: search, pages, fill

def search(p, app, cache, queries) -> list:
    """Ranked result links of a round's queries: the web-search API (one request), or the run's
    Ecosia / Google session (Google when Ecosia is blocked)."""
    from image_search.rank_links import rank_results
    if config.GAP_SEARCH_ENGINE == "api":
        from search_engines import api_search
        from search_queries import brand_site_learning
        ranked = rank_results(api_search.web_search_many(queries, cache), p.get("BARCODE", ""), p.get("ITEM_DESC", ""))
        brand_site_learning.learn_from_results(p, ranked)
    else:
        ranked = []
        for q in queries:
            ranked += [r for r in _browser_search(p, app, q) if r["url"] not in {x["url"] for x in ranked}]
    ranked.sort(key=lambda r: (r.get("is_brand_page", False), r.get("relevance", 0)), reverse=True)
    return ranked


def _browser_search(p, app, query) -> list:
    if not (getattr(app, "ecosia", None) or getattr(app, "google", None)):
        return []
    engine = "ecosia" if getattr(app, "ecosia", None) else "google"
    _, found, states = app.get_ranked(p, engine, [query])
    if engine == "ecosia" and any(s in ("blocked", "error") for s in states.values()) and getattr(app, "google", None):
        _, found, states = app.get_ranked(p, "google", [query])
    return found


def pages_already_known(info, rec) -> set:
    """Links the product has already read: its information pages and the opened result links."""
    return ({pg["url"] for pg in info.get("pages") or []}
            | {lk.get("URL") for lk in rec.get("LINKS") or [] if not str(lk.get("OUTCOME", "")).startswith("not opened")})


def new_information_pages(p, template, ranked, known, rec, cache) -> list:
    """Fetch up to GAP_SEARCH_PAGES new links that show our code / barcode and keep the pages of THIS
    product (identity gate). Every link tried is added to the product's LINKS with its outcome."""
    from image_search.page_images import fetch_page
    pages, links = [], []
    for r in ranked:
        if len(links) >= config.GAP_SEARCH_PAGES:
            break
        if r["url"] in known or r.get("relevance", 0) <= 0 or r.get("is_listing") or not r.get("shows_code"):
            continue
        html = fetch_page(r["url"], cache)
        page, why = info_pages.checked_page(p, template, r["url"], html) if html else (None, "page could not be fetched")
        outcome = "template search: information page" if page else f"template search: not used ({why})"
        log.info("    %s: %s", outcome, r["url"][:110])
        links.append({"RANK": len(rec.get("LINKS") or []) + len(links) + 1, "URL": r["url"],
                      "TITLE": r.get("title", "")[:200], "ENGINE": r.get("engine", ""), "SCORE": r.get("relevance", ""),
                      "TRUSTED": "BRAND SITE" if r.get("is_brand_page") else "", "LLM_VERDICT": "",
                      "OUTCOME": outcome, "DETAIL": ""})
        if page:
            pages.append(page)
    if links:
        rec["LINKS"] = list(rec.get("LINKS") or []) + links
        if rec.get("PROCESSING_STATUS"):
            cache.put_product(p["_KEY"], rec)
    return pages


def fill_with_pages(p, cache, providers, rec, info, pages, current, round_no):
    """Fill the template again with the new pages; save them only when the fill is not worse.
    Returns the better fill result."""
    from template_filling.fill_product import fill_product_template
    trial = {**info, "pages": info_pages._best_pages_one_per_site(list(info.get("pages") or []) + pages,
                                                                  info_pages.pages_wanted(p))}
    trial["notes"] = list(info.get("notes") or []) + [
        f"template search round {round_no} ({config.GAP_SEARCH_ENGINE}): {len(pages)} page(s) added"]
    again = fill_product_template(p, cache, providers, rec, info=trial)
    before, after = len(current.get("missing", [])), len(again.get("missing", []))
    if after > before:
        log.info("  template search round %d: fill was worse (compulsory empty %d -> %d) - pages not kept",
                 round_no, before, after)
        return current
    cache.put_info(p["_KEY"], trial)
    log.info("  template search round %d: %d page(s) added -> compulsory empty %d -> %d",
             round_no, len(pages), before, after)
    return again


# ---------------------------------------------------------------- the rounds

def fill_gaps_by_search(p, app, rec, result, providers, cache=None):
    """Search again, round by round with new queries, while compulsory cells stay empty (or the product
    has fewer information pages than wanted). Returns the best fill result."""
    cache = cache or app.cache
    if not (config.GAP_SEARCH and p.get("DDF_TEMPLATE") in config.GAP_SEARCH_TEMPLATES):
        return result
    template = read_template(p["DDF_TEMPLATE"])
    best = result
    for round_no in range(1, config.GAP_SEARCH_ROUNDS + 1):
        columns = empty_columns(template, best)
        info = cache.get_info(p["_KEY"]) or {"key": p["_KEY"], "pages": []}
        few_pages = len(info.get("pages") or []) < info_pages.pages_wanted(p)
        if not columns and not few_pages:
            break                                  # nothing missing any more
        queries = gap_queries(p, columns, round_no)
        if not queries:
            break                                  # no more rounds for this engine / product
        log.info("  template search round %d: %d compulsory column(s) empty (%s), %d information page(s) - "
                 "searching (%s): %s", round_no, len(columns), ", ".join(c["attribute"] for c in columns) or "-",
                 len(info.get("pages") or []), config.GAP_SEARCH_ENGINE, queries)
        ranked = search(p, app, cache, queries)
        pages = new_information_pages(p, template, ranked, pages_already_known(info, rec), rec, cache)
        if not pages:
            log.info("  template search round %d: no new information page", round_no)
            continue
        best = fill_with_pages(p, cache, providers, rec, info, pages, best, round_no)
    return best
