"""Search again while the template still misses information.

A product whose compulsory columns are still empty after rules + models (or that has fewer
information pages than wanted) is searched again in ROUNDS, each round with NEW queries:

    round 1  API      the brand's own site: '<code> site:<brand site>' + '<brand> <code>'
    round 2  API      questions a person would ask, one per empty column (temporary_rules.SEARCH_QUESTIONS):
                      'what is the dial finish of the Tissot T1504103639100 watch'
                      'what is the country of origin of the Tissot T1504103639100 watch'
    round 3  browser  the same questions on Ecosia (Google when Ecosia rests) in the visible Chrome,
                      at most GAP_SEARCH_BROWSER_QUESTIONS

GAP_SEARCH_ENGINE picks the engines: "both" (above), "api" (all rounds API), "browser" (the default since
2026-12-06 - no tokens): Ecosia (Google when Ecosia rests) in the visible Chrome, two rounds:
    round 1  '<code> site:<brand site>' - skipped when the brand's own page is already read
    round 2  at most GAP_SEARCH_BROWSER_QUESTIONS questions, only for the empty columns NO saved page
             names (uncovered_columns) - a column a page names is left to the model, not searched
An API round is ONE request (search_engines/api_search.py, Groq browser_search, no robot checks).

When the rounds stop:
    - every compulsory cell is filled, or
    - only GAP_SEARCH_RARE_COLUMNS are empty (Dial Finish: pages seldom state it - asked in round 1 only), or
    - GAP_SEARCH_ROUNDS rounds are done.

Every round:
    1. search          ranked result links (brand page first)
    2. new pages       up to GAP_SEARCH_PAGES links that show our code / barcode, fetched with plain HTTP,
                       each through the identity gate (info_pages.checked_page)
    3. can they help?  a page must name a missing column (or bring a marketing text) - else no model call
    4. fill again      rules, then the model asked ONLY the cells still empty (quote check as always)
    5. merge           new values are added; a filled cell is never emptied or changed

    fill_gaps_by_search(p, app, rec, result, providers)   during the image run (main.py)
    python src\\collect_info.py --search ...                for products searched earlier"""
import logging
import re

import config
import temporary_rules as rules
from search_queries import brand_websites, item_description, item_shorthand
from template_filling import info_pages
from template_filling.template_file import read_template
from template_filling.text_checks import marketing_text
from template_filling.value_matching import SKIPPED_COLUMN_KINDS, column_synonyms, is_written_column

log = logging.getLogger(__name__)

NOT_SEARCHED = ("gtin", "brand name", "status", "target markets", "barcode type", "category", "description",
                "product id")
COLUMN_WORDS = {"product marketing": "description", "case size value": "case size"}
ROUND_ENGINES = {"api": ("api", "api", "api"), "browser": ("browser", "browser"), "both": ("api", "api", "browser")}


# ---------------------------------------------------------------- what is missing

def column_name(column) -> str:
    """'Case Size Value' -> 'case size' (lower case, without value / unit)."""
    return info_pages.normalize_text(column["attribute"]).replace(" value", "").replace(" unit", "")


def empty_columns(template, result) -> list:
    """Compulsory columns still empty that a page can state (not images, fixed values or units)."""
    return [c for c in result.get("missing", []) if c["kind"] not in SKIPPED_COLUMN_KINDS
            and not is_written_column(c)                                   # written last, not searched
            and info_pages.normalize_text(c["attribute"]) not in NOT_SEARCHED
            and not (info_pages.normalize_text(c["attribute"]) == "country of origin"
                     and rules.country_from_brand(template.get("name")))]   # the brand's seat: online step


def is_rare(column) -> bool:
    """A column pages seldom state (GAP_SEARCH_RARE_COLUMNS): it does not start extra rounds."""
    return column_name(column) in config.GAP_SEARCH_RARE_COLUMNS


def column_words(columns, limit=6) -> list:
    """The words of the empty columns' names, for a keyword query: 'dial finish country of origin ...'."""
    words = []
    for c in columns:
        name = info_pages.normalize_text(c["attribute"])
        for w in re.findall(r"[a-z]+", COLUMN_WORDS.get(name, name)):
            if w not in words:
                words.append(w)
    return words[:limit]


# ---------------------------------------------------------------- what to search

def product_parts(p):
    """(brand, model code, barcode) of the product; brand '' when unknown."""
    desc = p.get("ITEM_DESC", "")
    codes = item_description.model_codes(desc)
    brand = item_shorthand.search_brand(desc) or item_description.brand_of(desc)
    return brand, (codes[0] if codes else ""), str(p.get("BARCODE") or "")


def product_name_for_questions(p, code) -> str:
    """'Tissot T1504103639100 watch': brand + model code (or barcode) + what the product is."""
    brand, _, barcode = product_parts(p)
    noun = rules.SEARCH_QUESTION_NOUN.get(p.get("DDF_TEMPLATE", ""), "")
    return " ".join(x for x in (brand.title(), code or barcode, noun) if x)


def search_questions(p, columns, code) -> list:
    """One human-style question per empty column, common columns first, rare ones (Dial Finish) last."""
    product = product_name_for_questions(p, code)
    out = []
    for c in sorted(columns, key=is_rare):
        name = column_name(c)
        question = rules.SEARCH_QUESTIONS.get(name, rules.SEARCH_QUESTION_DEFAULT).format(product=product, column=name)
        if question not in out:
            out.append(question)
    return out


def brand_site_query(desc, brand, code) -> str:
    """'<code> site:<brand site>' when the brand's site is known, else '<brand> <code> official site'."""
    domains = (brand_websites.official_domains(desc)
               or [d for d in brand_websites.trusted_domains(desc) if brand_websites.named_after_brand(d, desc)])
    return f"{code} site:{domains[0]}" if domains else f"{brand} {code} official site"


def name_site_query(p, brand) -> str:
    """No model code (perfume): the product's name words on the brand's site - 'Vibes Happy Feels site:adidas.com'
    (else '<brand> <name> official site')."""
    desc = p.get("ITEM_DESC", "")
    name = (rules.search_name(desc, item_description.brand_of(desc)) if rules.is_shade_product(p)
            else " ".join(rules.name_words(desc, brand)).title())
    domains = brand_websites.official_domains(desc)
    return f"{name} site:{domains[0]}" if domains else f"{brand.title()} {name} official site"


def round_queries(p, columns, round_no, engine) -> list:
    """The queries of one round ([] when there is nothing to search)."""
    brand, code, barcode = product_parts(p)
    if not brand or not (code or barcode):
        return []
    name = code or barcode
    first = [brand_site_query(p.get("ITEM_DESC", ""), brand, code) if code else barcode, f"{brand} {name}"]
    if round_no == 1 and engine == "api":
        return first[:config.GAP_SEARCH_MAX_QUERIES]
    common = [c for c in columns if not is_rare(c)]
    if engine == "browser":
        if config.GAP_SEARCH_ENGINE == "browser" and round_no == 1:     # Ecosia / Google only: the brand site
            if p.get("DDF_TEMPLATE") in config.GAP_SEARCH_BY_NAME_TEMPLATES:      # by name (+ shade), not a shop SKU
                return [name_site_query(p, brand)]
            return [first[0]] if code else []
        return search_questions(p, common, code)[:config.GAP_SEARCH_BROWSER_QUESTIONS]
    questions = search_questions(p, columns, code)            # API: rare ones last, they cost little here
    per = config.GAP_SEARCH_QUESTIONS
    if round_no == 2:
        return questions[:per]
    return questions[per:2 * per] or ([f'"{code}" specifications'] if code else [])


def gap_queries(p, columns, round_no=1) -> list:
    """The queries of round `round_no` with the configured engines (see round_engines)."""
    engines = round_engines()
    return round_queries(p, columns, round_no, engines[round_no - 1]) if round_no <= len(engines) else []


def round_engines() -> tuple:
    """The engine of every round: GAP_SEARCH_ENGINE, at most GAP_SEARCH_ROUNDS rounds."""
    return ROUND_ENGINES.get(config.GAP_SEARCH_ENGINE, ROUND_ENGINES["api"])[:config.GAP_SEARCH_ROUNDS]


# ---------------------------------------------------------------- one round: search, pages, fill

def search(p, app, cache, queries, engine) -> list:
    """Ranked result links of a round: the web-search API (one request for all queries), or Ecosia /
    Google in the run's Chrome (one visible search per query)."""
    from image_search.rank_links import rank_results
    if engine == "api":
        from search_engines import api_search
        from search_queries import brand_site_learning
        ranked = rank_results(api_search.web_search_many(queries, cache), p.get("BARCODE", ""), p.get("ITEM_DESC", ""))
        brand_site_learning.learn_from_results(p, ranked)
    else:
        ranked = []
        for q in queries:
            ranked += [r for r in browser_search(p, app, q) if r["url"] not in {x["url"] for x in ranked}]
    ranked.sort(key=lambda r: (r.get("is_brand_page", False), r.get("relevance", 0)), reverse=True)
    return ranked


def has_browser(app) -> bool:
    return bool(getattr(app, "ecosia", None) or getattr(app, "google", None))


def browser_search(p, app, query) -> list:
    """One query on Ecosia; on Google when Ecosia is blocked or resting. [] without a browser."""
    if not has_browser(app):
        return []
    engine = "ecosia" if getattr(app, "ecosia", None) else "google"
    _, found, states = app.get_ranked(p, engine, [query])
    if engine == "ecosia" and any(s in ("blocked", "error", "cooldown") for s in states.values()) \
            and getattr(app, "google", None):
        _, found, states = app.get_ranked(p, "google", [query])
    return found


def pages_already_known(info, rec) -> set:
    """Links the product has already read: its information pages and the opened result links."""
    return ({pg["url"] for pg in info.get("pages") or []}
            | {lk.get("URL") for lk in rec.get("LINKS") or [] if not str(lk.get("OUTCOME", "")).startswith("not opened")})


ROBOT_WORDS = re.compile(r"captcha|unusual traffic|are you a robot|not a robot|verify you are human|access denied",
                         re.I)


_browser_pages = {}             # product key -> brand pages opened in Chrome this run


def english_locale(url) -> bool:
    """False for a link of another language edition ('/de-de/', '/ja-jp/', '/fr/'); True for '/en-us/',
    '/en/' or a link without a language part. Only an English brand page is worth a visit in Chrome."""
    m = re.search(r"/([a-z]{2})(?:[-_][a-z]{2})?/", url.lower().split("?")[0][8:])
    return not m or m.group(1) == "en"


def browser_page(app, url, cache) -> str:
    """A BRAND page that refuses plain downloads (fossil.com: 403), opened once in the run's visible
    Chrome as a person would (BRAND_PAGE_IN_BROWSER). '' on a robot check (never solved) or any error."""
    engine = getattr(app, "ecosia", None) or getattr(app, "google", None)
    driver = getattr(engine, "driver", None)
    if not (config.BRAND_PAGE_IN_BROWSER and driver):
        return ""
    import time
    try:
        # its own load limit (2026-12-09: citizenwatches.com.au timed out at the 30 s PAGE_LOAD_TIMEOUT);
        # still loading after it: what has loaded is read (the identity gate checks it like any page)
        driver.set_page_load_timeout(config.BRAND_PAGE_LOAD_TIMEOUT)
        try:
            driver.get(url)
        except Exception as e:
            if type(e).__name__ != "TimeoutException":
                raise
            log.info("    brand page still loading after %d s - reading what has loaded: %s",
                     config.BRAND_PAGE_LOAD_TIMEOUT, url[:100])
            try:
                driver.execute_script("window.stop();")
            except Exception:
                pass
        time.sleep(config.BRAND_PAGE_WAIT)
        html = driver.page_source or ""
    except Exception as e:                       # a page that won't load never stops the search
        log.info("    brand page in Chrome failed (%s): %s", type(e).__name__, url[:100])
        return ""
    finally:
        try:
            driver.set_page_load_timeout(config.PAGE_LOAD_TIMEOUT)
        except Exception:
            pass
    if ROBOT_WORDS.search(html[:20000]):
        log.info("    brand page in Chrome shows a robot check - not used, not solved: %s", url[:100])
        return ""
    if cache:
        cache.put_page(url, html)
    log.info("    brand page opened in Chrome (plain download refused): %s", url[:100])
    return html


def new_information_pages(p, template, ranked, known, rec, cache, app=None) -> list:
    """Fetch up to GAP_SEARCH_PAGES new links that show our code / barcode and keep the pages of THIS
    product (identity gate). Every link tried is added to the product's LINKS with its outcome."""
    from image_search.page_images import fetch_page
    pages, links = [], []
    for r in ranked:
        if len(links) >= config.GAP_SEARCH_PAGES:
            break
        if r["url"] in known or r.get("relevance", 0) < config.OPEN_MIN_RELEVANCE or r.get("is_listing") \
                or not r.get("shows_code"):
            continue
        html = fetch_page(r["url"], cache)
        if (not html and app is not None and brand_websites.is_brand_host(r["url"], p.get("ITEM_DESC", ""))
                and english_locale(r["url"]) and _browser_pages.get(p["_KEY"], 0) < config.BRAND_PAGES_IN_BROWSER):
            _browser_pages[p["_KEY"]] = _browser_pages.get(p["_KEY"], 0) + 1
            html = browser_page(app, r["url"], cache)     # the brand's own page: worth one visible visit
        page, why = info_pages.checked_page(p, template, r["url"], html, cache) if html else (None, "page could not be fetched")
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


def uncovered_columns(columns, pages) -> list:
    """The empty columns no saved page names (not in a fact label, not in the text): searching helps
    only for these - a column a page already names is left to the model (no search for it)."""
    return [c for c in columns if not pages_can_help(pages, [c])]


def has_brand_page(p, info) -> bool:
    """A page of the brand's own site is already among the product's information pages."""
    desc = p.get("ITEM_DESC", "")
    return any(brand_websites.is_brand_host(pg.get("url", ""), desc) for pg in info.get("pages") or [])


def pages_can_help(pages, columns) -> bool:
    """True when a new page names a missing column (a fact label or the text mentions it), or brings a
    marketing text the template still needs. Otherwise filling again would only cost a model call."""
    for page in pages:
        labels = " ".join(info_pages.normalize_text(k) for k, _ in page.get("facts") or [])
        text = " " + labels + " " + info_pages.normalize_text(page.get("description", "")) + " "
        for c in columns:
            if column_name(c) == "product marketing":
                if marketing_text(page.get("description", "")):
                    return True
            elif any(f" {s} " in text for s in column_synonyms(c)):
                return True
    return False


def merge_new_values(current, again) -> dict:
    """`current` plus the cells `again` filled that were empty: a filled cell is never emptied or changed."""
    values = dict(current.get("values") or {})
    added = [i for i in (again.get("values") or {}) if i not in values]
    for i in added:
        values[i] = again["values"][i]
    missing = [c for c in current.get("missing", []) if c["index"] not in values]
    notes = list(current.get("notes") or []) + [n for n in again.get("notes") or [] if n not in (current.get("notes") or [])]
    if current.get("not_found") and again.get("info_pages"):       # the template search found a page of it after all
        from template_filling.fill_product import NOTHING_FOUND_NOTE
        notes = [n for n in notes if n != NOTHING_FOUND_NOTE]
    return {**current, "values": values, "missing": missing, "notes": notes,
            "pages": max(current.get("pages", 0), again.get("pages", 0)), "_added": added,
            "info_pages": max(current.get("info_pages", 0), again.get("info_pages", 0)),
            "not_found": bool(current.get("not_found")) and not again.get("info_pages")}


def fill_with_pages(p, cache, providers, rec, info, pages, current, columns, round_no, engine):
    """Fill again with the new pages and merge: rules on all pages, then the per-product models
    (Ollama, Groq) on the NEW pages only, asked only the cells still empty (user 2026-12-08: the
    downloaded answers are tried again; the old pages were already read). The pages are saved when
    they filled something (or the product had too few pages)."""
    from template_filling.fill_by_model import fill_empty_columns_with_models
    from template_filling.fill_product import fill_product_template, per_product_providers
    trial = {**info, "pages": info_pages._best_pages_one_per_site(list(info.get("pages") or []) + pages,
                                                                  info_pages.pages_wanted(p))}
    trial["notes"] = list(info.get("notes") or []) + [
        f"template search round {round_no} ({engine}): {len(pages)} page(s) added"]
    empty = {c["index"] for c in current.get("missing", [])}
    again = fill_product_template(p, cache, [], rec, info=trial, only=empty)      # rules, all pages
    merged = merge_new_values(current, again)
    merged.pop("_added")
    models = per_product_providers(providers)
    still = {c["index"] for c in merged["missing"]}
    if models and still and pages and "gemini-batch" in (providers or []):
        # user 2026-12-10 (fewer calls): the group call reads the new pages - one Gemini call for 10 products
        merged["unread_pages"] = True
    elif models and still and pages:                                             # models, new pages only
        fill_empty_columns_with_models(p, read_template(p["DDF_TEMPLATE"]), pages, merged, cache,
                                       list(models), only=still)
    added = [i for i in merged["values"] if i not in (current.get("values") or {})]
    if added or len(info.get("pages") or []) < info_pages.pages_wanted(p):
        cache.put_info(p["_KEY"], trial)
    log.info("  template search round %d (%s): %d page(s), %d cell(s) filled -> compulsory empty %d -> %d",
             round_no, engine, len(pages), len(added), len(current.get("missing", [])), len(merged["missing"]))
    return merged


# ---------------------------------------------------------------- the rounds

def question_pages(p, app, cache, template, columns, info, rec) -> list:
    """Ecosia / Google questions, one missing field at a time ('what is the country of origin of the
    Citizen BI5006-81P watch'), at most GAP_SEARCH_BROWSER_QUESTIONS. After each question the fields a
    new page already names are dropped - one spec page often answers several, so fewer searches run."""
    _, code, _ = product_parts(p)
    left, pages, asked = [c for c in columns if not is_rare(c)], [], 0
    while left and asked < config.GAP_SEARCH_BROWSER_QUESTIONS:
        # several fields missing: ONE question for all of them (a spec page names most) - fewer searches,
        # fewer robot checks (user 2026-12-09); one field: its own question
        query = (search_questions(p, [left[0]], code)[0] if len(left) == 1
                 else rules.SEARCH_QUESTION_ALL.format(product=product_name_for_questions(p, code)))
        asked += 1
        ranked = search(p, app, cache, [query], "browser")
        new = new_information_pages(p, template, ranked, pages_already_known(info, rec) | {pg["url"] for pg in pages},
                                    rec, cache, app)
        pages += new
        before = len(left) - 1
        left = [c for c in left[1:] if not pages_can_help(pages, [c])]
        log.info("    question %d: %s -> %d new page(s)%s", asked, query, len(new),
                 f", {before - len(left)} more field(s) named on them" if before > len(left) else "")
    return pages


def should_search(round_no, columns, few_pages) -> bool:
    """Round 1: any empty compulsory column, or too few information pages. Later rounds: only while a
    column that pages usually state is empty (not only GAP_SEARCH_RARE_COLUMNS)."""
    if round_no == 1:
        return bool(columns) or few_pages
    return any(not is_rare(c) for c in columns)


def fill_gaps_by_search(p, app, rec, result, providers, cache=None):
    """Search again, round by round with new queries, while compulsory cells stay empty.
    Returns the fill result with the new values added (never fewer than before)."""
    cache = cache or app.cache
    if not (config.GAP_SEARCH and p.get("DDF_TEMPLATE") in config.GAP_SEARCH_TEMPLATES):
        return result
    template = read_template(p["DDF_TEMPLATE"])
    best = result
    for round_no, engine in enumerate(round_engines(), 1):
        columns = empty_columns(template, best)
        info = cache.get_info(p["_KEY"]) or {"key": p["_KEY"], "pages": []}
        few_pages = len(info.get("pages") or []) < config.INFO_PAGES_MIN
        if not should_search(round_no, columns, few_pages):
            break
        if engine == "browser" and not has_browser(app):
            log.info("  template search round %d: no browser in this run - Ecosia / Google round skipped", round_no)
            break
        if config.GAP_SEARCH_ENGINE == "browser":
            if round_no == 1 and has_brand_page(p, info):
                log.info("  template search round 1: the brand's own page is already read - no brand-site search")
                continue
            if round_no > 1:
                # Ecosia / Google questions only for columns no saved page names (the model reads the rest)
                columns = uncovered_columns(columns, info.get("pages") or [])
                if not any(not is_rare(c) for c in columns):
                    log.info("  template search round %d: every empty column is named on a saved page - "
                             "left to the model, no search", round_no)
                    break
        queries = round_queries(p, columns, round_no, engine)
        if not queries:
            break
        log.info("  template search round %d (%s): %d compulsory column(s) empty (%s), %d information page(s): %s",
                 round_no, engine, len(columns), ", ".join(c["attribute"] for c in columns) or "-",
                 len(info.get("pages") or []), queries)
        if config.GAP_SEARCH_ENGINE == "browser" and round_no > 1:
            pages = question_pages(p, app, cache, template, columns, info, rec)
        else:
            ranked = search(p, app, cache, queries, engine)
            pages = new_information_pages(p, template, ranked, pages_already_known(info, rec), rec, cache, app)
        if not pages:
            log.info("  template search round %d: no new information page", round_no)
            continue
        if columns and not pages_can_help(pages, columns) and not few_pages:
            log.info("  template search round %d: %d new page(s), none names an empty column - no model call",
                     round_no, len(pages))
            continue
        best = fill_with_pages(p, cache, providers, rec, info, pages, best, columns, round_no, engine)
    return best
