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


def empty_columns(template, result) -> list:
    """Compulsory columns still empty that a page can state (not images, fixed values or units)."""
    return [c for c in result.get("missing", []) if c["kind"] not in SKIPPED_COLUMN_KINDS
            and info_pages.normalize_text(c["attribute"]) not in NOT_SEARCHED]


def gap_queries(p, columns) -> list:
    """The searches for the empty columns: brand site first, then code + the columns' names."""
    desc = p.get("ITEM_DESC", "")
    codes = item_description.model_codes(desc)
    code = codes[0] if codes else ""
    brand = item_shorthand.search_brand(desc) or item_description.brand_of(desc)
    if not code or not brand:
        return []
    domains = (brand_websites.official_domains(desc)
               or [d for d in brand_websites.trusted_domains(desc) if brand_websites.named_after_brand(d, desc)])
    words = []
    for c in columns:
        name = info_pages.normalize_text(c["attribute"])
        name = COLUMN_WORDS.get(name, name)
        for w in re.findall(r"[a-z]+", name):
            if w not in words:
                words.append(w)
    qs = [f"{code} site:{domains[0]}" if domains else f"{brand} {code} official site specifications",
          " ".join([f'"{code}"', brand] + words[:6])]
    return qs[:config.GAP_SEARCH_MAX_QUERIES]


def fill_gaps_by_search(p, app, rec, result, providers):
    """Search, check and add pages for the empty compulsory columns, then fill the template again.
    Returns the better of the two fill results (more compulsory cells filled)."""
    if not (config.GAP_SEARCH and p.get("DDF_TEMPLATE") in config.GAP_SEARCH_TEMPLATES
            and (getattr(app, "ecosia", None) or getattr(app, "google", None))):
        return result
    template = read_template(p["DDF_TEMPLATE"])
    columns = empty_columns(template, result)
    if not columns:
        return result
    queries = gap_queries(p, columns)
    if not queries:
        return result
    log.info("  template: %d compulsory column(s) still empty (%s) - searching again: %s", len(columns),
             ", ".join(c["attribute"] for c in columns), queries)
    ranked = []
    for q in queries:
        engine = "ecosia" if getattr(app, "ecosia", None) else "google"
        _, found, states = app.get_ranked(p, engine, [q])
        if engine == "ecosia" and any(s in ("blocked", "error") for s in states.values()) and getattr(app, "google", None):
            _, found, states = app.get_ranked(p, "google", [q])
        ranked += [r for r in found if r["url"] not in {x["url"] for x in ranked}]
    ranked.sort(key=lambda r: (r.get("is_brand_page", False), r.get("relevance", 0)), reverse=True)
    info = app.cache.get_info(p["_KEY"]) or {"key": p["_KEY"], "pages": []}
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
        html = fetch_page(r["url"], app.cache)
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
        app.cache.put_product(p["_KEY"], rec)
    if not added:
        log.info("  template search: no new information page")
        return result
    app.cache.put_info(p["_KEY"], info)
    from template_filling.fill_product import fill_product_template
    again = fill_product_template(p, app.cache, providers, rec)
    before, after = len(result.get("missing", [])), len(again.get("missing", []))
    log.info("  template search: %d page(s) added -> compulsory empty %d -> %d", added, before, after)
    return again if after <= before else result
