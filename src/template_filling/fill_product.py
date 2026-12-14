"""Fill the template of one product, or of every product of an input file, and write the files.

    fill_product_template()   one product: rules -> models -> clean title (see template_filling/__init__.py)
    fill_all_templates()      every product of the input with a template -> output/templates/<T>.xlsx
                              + output/template_review.xlsx (also called by main.py at the end of a run)
    write_templates_so_far()  main.py: the product's template file right after each product"""
import logging
import time
from collections import defaultdict
from urllib.parse import urlparse

import config
from template_filling import model_providers
from template_filling.fill_by_model import columns_to_ask, fill_empty_columns_with_models
from template_filling.fill_by_rules import fill_by_rules, fill_colour_from_material
from template_filling.product_title import apply_clean_title
from template_filling.template_file import encode_value, read_template, required_columns
from template_filling.value_matching import make_value
from template_filling.write_files import write_review, write_template

log = logging.getLogger("fill_templates")


def saved_pages_of_product(saved_record, cache) -> list:
    """[(url, html)] of the product's pages that were opened and saved (main page first)."""
    pages, seen = [], set()
    urls = [saved_record.get("SOURCE_PAGE")] + [link.get("URL") for link in saved_record.get("LINKS") or []]
    for url in urls:
        if url and url not in seen:
            seen.add(url)
            html = cache.get_page(url)
            if html:
                pages.append((url, html))
    return pages[:config.TEMPLATE_MAX_PAGES]


BATCH_PROVIDER = "gemini-batch"        # TEMPLATE_LLM name of the group call (template_filling/batch_fill.py)


ONLINE_PROVIDER = "online"              # TEMPLATE_LLM name of the web step (template_filling/online_answer.py)


def per_product_providers(providers) -> list:
    """The models asked product by product ('local,groq,online' -> ['local', 'groq'])."""
    return [x for x in (providers or []) if x not in (BATCH_PROVIDER, ONLINE_PROVIDER)]


def uses_batch(providers) -> bool:
    """True when products wait for a group step (the Gemini batch, the online answers and / or the
    marketing writer)."""
    return (BATCH_PROVIDER in (providers or []) or ONLINE_PROVIDER in (providers or [])
            or writes_marketing(providers))


def writes_marketing(providers) -> bool:
    """True when the marketing writer runs: switched on, and its model is one of this run's models
    (unticking Groq in the page means no Groq call at all)."""
    from template_filling import write_marketing
    return bool(write_marketing.writer_for(providers))


def finish_group(results, cache, providers, ask=None):
    """The group steps for products whose per-product filling is done: the Gemini batch on the
    cached pages (if in TEMPLATE_LLM), the online answers with evidence (if in TEMPLATE_LLM), and
    last the Product Marketing written from the values now filled (config.MARKETING_WRITER)."""
    if BATCH_PROVIDER in (providers or []):
        from template_filling import batch_fill
        log.info("Gemini batch: %s", batch_fill.fill_in_batches(results, cache, ask))
    if ONLINE_PROVIDER in (providers or []):
        from template_filling import online_answer
        log.info("online answers: %s", online_answer.fill_online(results, cache))
    for result in results:                              # online may have filled a material / a gender
        fill_colour_from_material(read_template(result["template"]), result)
        settle_perfume_gender(result["product"], read_template(result["template"]),
                              cache.get_info(result["product"]["_KEY"]), result)
        family_from_pages(result["product"], read_template(result["template"]),
                          cache.get_info(result["product"]["_KEY"]), result)
        shade_colour(result["product"], read_template(result["template"]),
                     cache.get_info(result["product"]["_KEY"]), result)
        if rules_shade(result):                         # the title names the shade + size found online too
            apply_clean_title(result["product"], read_template(result["template"]), result)
    for result in results:                              # nothing of the product found: no template row
        clear_if_nothing_found(result)
    found = [r for r in results if not r.get("not_found")]
    if writes_marketing(providers) and found:
        from template_filling import write_marketing
        log.info("product marketing: %s", write_marketing.write_for(found, cache, providers))


# ---------------------------------------------------------------- nothing of the product found
NOTHING_FOUND_NOTE = ("NOT FOUND: no page of this product (product pages, template search and online search) - "
                      "template not filled; a photo or the description alone is not enough (user 2026-12-13/14)")


def nothing_found(result) -> bool:
    """True when no page of this product was found (user 2026-12-13, stricter 2026-12-14): no information page
    of it (identity-checked) and no value taken from a page - a page fact, a model that read the pages, or an
    online answer proven by its page URL + sentence. A photo alone does not count (it gives no facts), nor do
    values from the description, fixed values or the written marketing: such a product's template is not
    filled (the photo is still delivered)."""
    if result.get("info_pages"):
        return False
    return not any(from_a_page(v) for v in (result.get("values") or {}).values())


def from_a_page(value) -> bool:
    """A value read from a page of the product (method 'page', 'llm-<model>', 'online')."""
    method = str((value or {}).get("method", ""))
    return method in ("page", "online") or method.startswith("llm-")


def clear_if_nothing_found(result) -> bool:
    """A product nothing was found for: its values from the description alone are dropped, so it gets no
    template row (status NOT FILLED, delivery group 6) - it is searched again in the next run."""
    if result.get("not_found") or not nothing_found(result):
        return bool(result.get("not_found"))
    template = read_template(result["template"])
    result.update(values={}, missing=required_columns(template), not_found=True)
    result.setdefault("notes", []).append(NOTHING_FOUND_NOTE)
    log.info("%s %s: NOT FOUND (no page of the product) - template not filled", result["product"].get("_KEY"),
             str(result["product"].get("ITEM_DESC", ""))[:50])
    return True


def product_pages(product, cache, saved_record=None, info=None) -> list:
    """What a product's template is filled from: its information record (best pages, already checked),
    plus every other saved page of the product (checked again)."""
    saved_record = saved_record if saved_record is not None else (cache.get_product(product["_KEY"]) or {})
    info = info if info is not None else cache.get_info(product["_KEY"])
    pages = list(info["pages"]) if info and info.get("pages") else []
    have = {page["url"] for page in pages}
    pages += [(url, html) for url, html in saved_pages_of_product(saved_record, cache) if url not in have]
    return pages


def fill_product_template(product, cache, providers=("local", "groq"), saved_record=None, info=None,
                          only=None) -> dict:
    """Fill one product's template row: rules, then the models for what is still empty.
    info: an information record to use instead of the cached one (template search tries new pages
    before saving them). only: column indexes the models are asked (None = every empty column).
    Returns {'values', 'missing', 'notes', 'product', 'template', 'pages', 'rules_filled', 'seconds'}."""
    saved_record = saved_record if saved_record is not None else (cache.get_product(product["_KEY"]) or {})
    template = read_template(product["DDF_TEMPLATE"])
    info = info if info is not None else cache.get_info(product["_KEY"])
    pages = product_pages(product, cache, saved_record, info or {})
    providers = per_product_providers(providers)          # 'gemini-batch' is asked later, for a group
    started = time.time()
    result = fill_by_rules(product, template, saved_record, pages)
    compulsory = len(required_columns(template))
    rules_filled = compulsory - len(result["missing"])
    if providers and any(c["index"] not in result["values"] for c in columns_to_ask(template, providers[-1])):
        fill_empty_columns_with_models(product, template, pages, result, cache, list(providers), only=only)
        result["models_read"] = True                    # the group call (gemini-batch) skips it unless new pages
    fill_colour_from_material(template, result)         # the models may have filled the material
    drop_unproven_perfume_size(product, template, info, result)
    settle_perfume_gender(product, template, info, result)
    family_from_pages(product, template, info, result)
    shade_colour(product, template, info, result)
    apply_clean_title(product, template, result)        # clean product title in the template's order
    log.info("%s %-45s %-22s %d page(s) | rules %d/%d -> %d/%d in %.0f s", product["_KEY"],
             product["ITEM_DESC"][:45], product["DDF_TEMPLATE"][:22], len(pages), rules_filled, compulsory,
             compulsory - len(result["missing"]), compulsory, time.time() - started)
    result = {**result, "product": product, "template": product["DDF_TEMPLATE"], "pages": len(pages),
              "rules_filled": rules_filled, "seconds": round(time.time() - started, 1),
              "photo": saved_record.get("PROCESSING_STATUS") in PHOTO_STATUSES,
              "info_pages": len((info or {}).get("pages") or [])}
    return result


def drop_unproven_perfume_size(product, template, info, result):
    """A perfume whose description names no size (most body mists): a Size read from a page that matched by
    its NAME only is not proven - the same mist comes in 150 ml and 236 ml (user 2026-12-13, luxplus). Kept
    only when a kept page shows our barcode; the description's own size is never touched."""
    import temporary_rules as rules
    from search_queries.item_description import size_info
    shade = rules.is_shade_product(product, template)        # foundations too (user 2026-12-14): a page of the
    if not (rules.is_perfume_product(product, template) or shade) or size_info(product.get("ITEM_DESC", "")):
        return                                                # whole line may be another size (mini / refill)
    # the size's OWN page must show our barcode: another kept page with it does not prove a size read from a
    # page matched by name (5-perfume test 2026-12-14: Chill Zone 236 ml got '150 ML' from a name page)
    barcode_pages = {page.get("url") for page in (info or {}).get("pages") or [] if page.get("identity") == "barcode"}
    for column in template["columns"]:
        value = result["values"].get(column["index"])
        if str((value or {}).get("source", "")) in barcode_pages:
            continue
        if column["attribute"].lower().startswith("size") and value and value.get("method") not in ("desc", "auto"):
            del result["values"][column["index"]]
            result.setdefault("notes", []).append(
                f"{column['attribute']} '{value.get('value')}' not used: our description names no size and its page "
                "does not show our barcode (a page matched by name may be another size)")
    result["missing"] = [c for c in required_columns(template) if c["index"] not in result["values"]]


def page_gender(page) -> str:
    """The gender a kept information page states: its 'Gender' fact, else its title + address ('for Women');
    '' when it says none. The page description is not used (texts like 'gift for him or her')."""
    import temporary_rules as rules
    for fact in page.get("facts") or []:
        if isinstance(fact, (list, tuple)) and len(fact) == 2 and "gender" in str(fact[0]).lower():
            said = rules.gender_from_text(fact[1])
            if said:
                return said
    return rules.gender_from_text(f"{page.get('title', '')} {urlparse(page.get('url', '')).path}")


def settle_perfume_gender(product, template, info, result):
    """Perfume pages often disagree on gender (shops list unisex mists under Women). User 2026-12-14: the
    brand's own site is trusted; without a brand page that states it, pages that disagree leave Gender EMPTY
    (no guess). One gender on every page that states one: the value stays as it is."""
    import temporary_rules as rules
    from search_queries import brand_websites
    if not rules.is_perfume_product(product, template):
        return
    column = next((c for c in template["columns"] if c["attribute"].lower() == "gender"), None)
    if not column:
        return
    official = brand_websites.official_domains(product.get("ITEM_DESC", ""))
    said = []                                           # (gender, url, brand site?)
    for page in (info or {}).get("pages") or []:
        gender = page_gender(page)
        host = urlparse(page.get("url", "")).netloc.lower().removeprefix("www.")
        if gender:
            said.append((gender, page.get("url", ""), any(host == d or host.endswith("." + d) for d in official)))
    current = result["values"].get(column["index"])
    if current and current.get("value"):
        heard = rules.gender_from_text(current["value"])
        if heard and not any(heard == g for g, _, _ in said):
            said.append((heard, current.get("source", ""), False))
    brand = [s for s in said if s[2]]
    labels = {"men": "Men's", "women": "Women's", "unisex": "Unisex"}
    note = result.setdefault("notes", []).append
    if brand:
        gender, url, _ = brand[0]
        if not current or rules.gender_from_text(current.get("value", "")) != gender:
            label = labels[gender]
            result["values"][column["index"]] = make_value(label, encode_value(column, label), url, "page",
                                                           note="the brand's own site (trusted, user 2026-12-14)")
            note(f"Gender: the brand site says {label} ({url})")
    elif len({g for g, _, _ in said}) > 1 and current:
        del result["values"][column["index"]]
        note("Gender not written: pages disagree (" + "; ".join(f"{labels[g]} on {urlparse(u).netloc or u}"
                                                                for g, u, _ in said) + ") and no brand page says it")
    result["missing"] = [c for c in required_columns(template) if c["index"] not in result["values"]]


def rules_shade(result) -> bool:
    import temporary_rules as rules
    return rules.is_shade_product(result.get("product") or {}, {"name": result.get("template", "")})


def shade_colour(product, template, info, result):
    """Foundations & Concealers (user 2026-12-14): Color = our shade code + the brand's shade name as a page
    writes it ('NC35 Medium Beige', the client's '10N Light Medium'), read by a rule - a page listing every
    shade must not give another one. Without a name on a page: what our description says ('110 Vanille Rose',
    'NC35', 'Honey'). No shade in our description: only a page with our barcode may give one, so a model value
    from another page is dropped."""
    import temporary_rules as rules
    if not rules.is_shade_product(product, template):
        return
    column = next((c for c in template["columns"] if c["attribute"].lower() == "color"), None)
    if not column:
        return
    colour, url, quote = rules.shade_color(product.get("ITEM_DESC", ""), (info or {}).get("pages") or [])
    current = result["values"].get(column["index"])
    if colour:
        if not current or current.get("value") != colour:
            result["values"][column["index"]] = make_value(colour, encode_value(column, colour),
                                                           url or "description", "page" if url else "desc",
                                                           note=str(quote)[:200])
            result.setdefault("notes", []).append(f"Color: our shade '{colour}'"
                                                  + (f" (was '{current.get('value')}')" if current else ""))
    elif current and current.get("method") not in ("desc", "auto"):
        del result["values"][column["index"]]
        result.setdefault("notes", []).append(f"Color '{current.get('value')}' not used: our description names no "
                                              "shade and no page with our barcode names one")
    result["missing"] = [c for c in required_columns(template) if c["index"] not in result["values"]]


def family_from_pages(product, template, info, result):
    """Fragrance Family read by a rule from the kept pages (user 2026-12-14: the model often does not copy
    'Fragrance Family: Citrus'). Only a stated family made of family words ('Scent: Aquatic' yes, 'Scent:
    Spark Up' no, notes never), translated by the client-values file (Citrus -> Fresh). The brand's site
    first, then pages with our barcode / model code, then pages matched by name: the first of these that
    states a family gives every family it states. Replaces a model value; nothing found changes nothing."""
    import temporary_rules as rules
    from search_queries import brand_websites
    from template_filling.answer_checks import family_labels, is_family_words
    if not rules.is_perfume_product(product, template):
        return
    column = next((c for c in template["columns"] if c["attribute"].lower() in rules.FAMILY_COLUMNS), None)
    if not column:
        return
    name, desc = template.get("name", ""), product.get("ITEM_DESC", "")
    tiers = {}                                          # proof tier -> [(labels, url, quote)]
    for page in (info or {}).get("pages") or []:
        url = page.get("url", "")
        tier = (0 if brand_websites.is_brand_host(url, desc) else
                1 if page.get("identity") in ("barcode", "model") else 2)
        text = f"{page.get('title', '')}\n{page.get('description', '')}"
        for value, quote in rules.family_statements(page.get("facts"), text):
            if not is_family_words(name, column, value):
                continue
            labels = family_labels(name, column, value, [])
            if labels:
                tiers.setdefault(tier, []).append((labels, url, quote))
    if not tiers:
        return
    found = tiers[min(tiers)]
    labels = list(dict.fromkeys(label for labels, _, _ in found for label in labels))
    if not column.get("multi"):
        labels = labels[:1]
    code = encode_value(column, ", ".join(labels))
    if not code:
        return
    _, url, quote = found[0]
    old = (result["values"].get(column["index"]) or {}).get("value")
    result["values"][column["index"]] = make_value(", ".join(labels), code, url, "page", note=quote[:200])
    if old != ", ".join(labels):
        result.setdefault("notes", []).append(f"Fragrance Family from the page line '{quote[:80]}' ({url[:80]})"
                                              + (f", instead of '{old}'" if old else ""))
    result["missing"] = [c for c in required_columns(template) if c["index"] not in result["values"]]


PHOTO_STATUSES = ("DONE", "LINK_ONLY")              # a photo of the product was found (HD or link only)


def start_run():
    """Before each run of a long-lived process (web app, Streamlit): per-run model state starts again
    and every prompt file is read again, so an edited prompt is used without restarting the app."""
    from template_filling import llm_profiles, online_answer, prompt_files, prompt_folder, prompt_log
    model_providers.reset_run()
    prompt_folder.reload()
    for cached in (prompt_files.load_prompt_file, prompt_files.common_settings, llm_profiles._read_prompt_file):
        cached.cache_clear()
    prompt_log._run_folder["path"] = None             # this run's prompts in their own folder
    online_answer._number["n"] = 0
    online_answer._gemini_refused.update(why="", free=False)


# ---------------------------------------------------------------- results shared with the web app
RESULT_KEY = "result|{run}|{key}"


def save_result(cache, result, run_id):
    """Keep a product's filled result in the cache for the web app that started this run
    (config.RESULT_RUN_ID): the server shows it instead of filling the product a second time.
    Only plain data is kept; the product row stays with the server."""
    if not (cache and run_id):
        return
    cache.put_llm(RESULT_KEY.format(run=run_id, key=result["product"]["_KEY"]), {
        "template": result["template"],
        "values": {str(index): cell for index, cell in result["values"].items()},
        "missing": [c["index"] for c in result.get("missing") or []],
        "notes": [str(n) for n in result.get("notes") or []],
        "pages": result.get("pages") or 0, "rules_filled": result.get("rules_filled") or 0,
        "seconds": result.get("seconds") or 0, "photo": bool(result.get("photo")),
        "info_pages": result.get("info_pages") or 0,
        "not_found": bool(result.get("not_found"))})


def load_result(cache, product, run_id):
    """The result save_result kept for this product in THIS run, else None."""
    saved = cache.get_llm(RESULT_KEY.format(run=run_id, key=product["_KEY"])) if (cache and run_id) else None
    if not saved:
        return None
    columns = {c["index"]: c for c in read_template(saved["template"])["columns"]}
    return {"product": product, "template": saved["template"],
            "values": {int(index): cell for index, cell in saved["values"].items()},
            "missing": [columns[i] for i in saved["missing"] if i in columns],
            "notes": saved["notes"], "pages": saved["pages"], "rules_filled": saved["rules_filled"],
            "seconds": saved["seconds"], "photo": saved.get("photo", False),
            "info_pages": saved.get("info_pages", 0), "not_found": saved.get("not_found", False)}


def write_templates_so_far(results_by_key: dict, template: str = None):
    """Write the templates of the products filled so far in this run, right after each product:
    only `template`'s file (the product just finished) and the review sheet. The end of the run
    writes the complete files again (with products of earlier runs too)."""
    by_template = defaultdict(list)
    for result in results_by_key.values():
        by_template[result["template"]].append(result)
    try:
        for name in ([template] if template else list(by_template)):
            if by_template.get(name):
                path = write_template(name, by_template[name])
                log.info("  template updated: %s (%d product(s) of this run)", path, len(by_template[name]))
        write_review(list(results_by_key.values()))
    except PermissionError as e:              # the file is open in Excel: the run goes on, written later
        log.warning("  template file is open (close it in Excel) - written after the next product / at the end: %s",
                    getattr(e, "filename2", None) or getattr(e, "filename", "") or e)


def fill_all_templates(input_path=None, template=None, item=None, limit=None, llm=None, searched_only=False,
                       cache=None, prefilled=None):
    """Fill and write the templates (output/templates/<Template>.xlsx + output/template_review.xlsx).
    Also called by main.py at the end of an image-search run (searched_only=True), so every run
    leaves its templates next to its images. prefilled = {product key: fill_product_template result}
    of products main.py already filled in this run: used as they are, not filled a second time.
    Returns the number of products filled."""
    from search_queries import ddf_classify
    from storage.cache import Cache
    from storage.read_input import read_products
    prefilled = prefilled or {}
    products = read_products(input_path or str(config.INPUT_FILE))
    ddf_classify.annotate(products)
    every_product = products[products["_VALID"] & ~products["_DUP"]]     # status sheet: all of them
    products = products[products["_VALID"] & ~products["_DUP"] & (products["DDF_TEMPLATE"] != "")]
    if template:
        products = products[products["DDF_TEMPLATE"].str.lower() == template.lower()]
    if item:
        products = products[(products["BARCODE"] == item) | (products["ITEM"] == item)]
    cache = cache or Cache()
    llm = config.TEMPLATE_LLM if llm is None else llm
    providers = [x.strip() for x in str(llm or "").split(",") if x.strip()]
    by_template, results, started = defaultdict(list), [], time.time()
    count = 0
    for _, row in products.iterrows():
        product = row.to_dict()
        saved_record = cache.get_product(product["_KEY"]) or {}
        if searched_only and saved_record.get("PROCESSING_STATUS") not in config.TEMPLATE_FILL_STATUSES:
            continue
        count += 1
        if limit and count > limit:
            break
        result = prefilled.get(product["_KEY"]) or fill_product_template(product, cache, providers, saved_record)
        by_template[product["DDF_TEMPLATE"]].append(result)
        results.append(result)
    if uses_batch(providers) and results:              # what is still empty: the group steps
        finish_group(results, cache, providers)
    for name, rows in by_template.items():
        log.info("template written: %s (%d product(s))", write_template(name, rows), len(rows))
    if results:
        review = write_review(results)
        log.info("review written: %s", review)
        try:                                   # image + template status per product (one file)
            from storage.status_summary import write_status_summary
            write_status_summary(every_product, cache, review)
        except Exception as e:                 # never lose the templates because of the summary
            log.warning("status summary not written: %s", e)
    else:
        log.info("no product to fill (none searched with a template yet)")
    log.info("%d product(s) in %.0f s", len(results), time.time() - started)
    model_providers.log_run_totals()
    return len(results)
