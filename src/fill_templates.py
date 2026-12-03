r"""Fill the DDF templates for the products of the input file - compulsory (coloured) columns first.

Run from the project root (after the image search has run for these products):
  python src\fill_templates.py                      every product with a template
  python src\fill_templates.py --template Watches --limit 20
  python src\fill_templates.py --item <BARCODE>
  python src\fill_templates.py --llm local          models to ask: local, groq, local,groq (default
                                                    config.TEMPLATE_LLM), or "" for rules only
Writes output\templates\<Template>.xlsx and output\template_review.xlsx.
Reads the saved results (cache\cache.sqlite) and pages (cache\product_pages); searches nothing.
Products not searched yet are still filled from the input (auto + description), without pages."""
import argparse
import logging
import sys
import time
from collections import defaultdict
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import config  # noqa: E402
import ddf_categories as D  # noqa: E402
import template_fill as F  # noqa: E402
import template_llm as L  # noqa: E402
import template_reader as T  # noqa: E402
import template_writer as W  # noqa: E402
from cache_manager import Cache  # noqa: E402
from excel_reader import read_products  # noqa: E402

log = logging.getLogger("fill_templates")


def pages_of(rec, cache) -> list:
    """[(url, html)] of the product's pages that were opened and saved (main page first)."""
    out, seen = [], set()
    urls = [rec.get("SOURCE_PAGE")] + [lk.get("URL") for lk in rec.get("LINKS") or []]
    for u in urls:
        if u and u not in seen:
            seen.add(u)
            html = cache.get_page(u)
            if html:
                out.append((u, html))
    return out[:getattr(config, "TEMPLATE_MAX_PAGES", 6)]


def fill_one(p, cache, providers=("local", "groq"), rec=None) -> dict:
    """Fill one product's template row: rules, then the models for what is still empty.
    Returns {'values', 'missing', 'notes', 'product', 'template', 'pages', 'rules_filled', 'seconds'}."""
    rec = rec if rec is not None else (cache.get_product(p["_KEY"]) or {})
    tpl = T.read(p["DDF_TEMPLATE"])
    info = cache.get_info(p["_KEY"])
    # the clean information record (best 3 pages, already checked) when collected, else saved pages
    pages = list(info["pages"]) if info and info.get("pages") else []
    have = {pg["url"] for pg in pages}
    # + every other saved page of the product (checked again by page_ok): maximum data
    pages += [(u, h) for u, h in pages_of(rec, cache) if u not in have]
    t0 = time.time()
    res = F.fill(p, tpl, rec, pages)
    rules_filled = len(T.required_columns(tpl)) - len(res["missing"])
    if providers and any(c["index"] not in res["values"] for c in L._ask_columns(tpl, providers[-1])):
        L.fill_missing(p, tpl, pages, res, cache, list(providers))
    import template_title
    template_title.apply(p, tpl, res)                   # clean product title in the template's order
    req = len(T.required_columns(tpl))
    log.info("%s %-45s %-22s %d page(s) | rules %d/%d -> %d/%d in %.0f s", p["_KEY"], p["ITEM_DESC"][:45],
             p["DDF_TEMPLATE"][:22], len(pages), rules_filled, req, req - len(res["missing"]), req,
             time.time() - t0)
    return {**res, "product": p, "template": p["DDF_TEMPLATE"], "pages": len(pages),
            "rules_filled": rules_filled, "seconds": round(time.time() - t0, 1)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", default=str(config.INPUT_FILE))
    ap.add_argument("--template", help="only this template, e.g. Watches")
    ap.add_argument("--item", help="only this BARCODE / ITEM")
    ap.add_argument("--limit", type=int)
    ap.add_argument("--llm", default=getattr(config, "TEMPLATE_LLM", "local,groq"),
                    help='models for the columns rules leave empty: "local,groq", "local", "groq" or ""')
    ap.add_argument("--searched-only", action="store_true", help="only products the image search has finished")
    ap.add_argument("--local-model", help="Ollama model for this run, e.g. qwen2.5:3b (default TEMPLATE_LLM_LOCAL_MODEL)")
    args = ap.parse_args()
    if args.local_model:
        config.TEMPLATE_LLM_LOCAL_MODEL = args.local_model
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)-7s %(message)s",
                        handlers=[logging.StreamHandler(sys.stdout)])
    run(args.input, template=args.template, item=args.item, limit=args.limit, llm=args.llm,
        searched_only=args.searched_only)


def write_partial(results_by_key: dict, template: str = None):
    """Write the templates of the products filled so far in this run, right after each product:
    only `template`'s file (the product just finished) and the review sheet. The end of the run
    writes the complete files again (with products of earlier runs too)."""
    by = defaultdict(list)
    for res in results_by_key.values():
        by[res["template"]].append(res)
    try:
        for name in ([template] if template else list(by)):
            if by.get(name):
                path = W.write_template(name, by[name])
                log.info("  template updated: %s (%d product(s) of this run)", path, len(by[name]))
        W.write_review(list(results_by_key.values()))
    except PermissionError as e:              # the file is open in Excel: the run goes on, written later
        log.warning("  template file is open (close it in Excel) - written after the next product / at the end: %s",
                    getattr(e, "filename2", None) or getattr(e, "filename", "") or e)


def run(input_path=None, template=None, item=None, limit=None, llm=None, searched_only=False, cache=None,
        prefilled=None):
    """Fill and write the templates (output\\templates\\<Template>.xlsx + output\\template_review.xlsx).
    Also called by main.py at the end of an image-search run (searched_only=True), so every run
    leaves its templates next to its images. prefilled = {product key: fill_one result} of products
    main.py already filled in this run: used as they are, not filled a second time.
    Returns the number of products filled."""
    prefilled = prefilled or {}
    df = read_products(input_path or str(config.INPUT_FILE))
    D.annotate(df)
    df = df[df["_VALID"] & ~df["_DUP"] & (df["DDF_TEMPLATE"] != "")]
    if template:
        df = df[df["DDF_TEMPLATE"].str.lower() == template.lower()]
    if item:
        df = df[(df["BARCODE"] == item) | (df["ITEM"] == item)]
    cache = cache or Cache()
    llm = getattr(config, "TEMPLATE_LLM", "local,groq") if llm is None else llm
    providers = [x.strip() for x in str(llm or "").split(",") if x.strip()]
    by_template, results, t_start = defaultdict(list), [], time.time()
    n = 0
    for _, row in df.iterrows():
        p = row.to_dict()
        rec = cache.get_product(p["_KEY"]) or {}
        if searched_only and rec.get("PROCESSING_STATUS") != "DONE":
            continue
        n += 1
        if limit and n > limit:
            break
        res = prefilled.get(p["_KEY"]) or fill_one(p, cache, providers, rec)
        by_template[p["DDF_TEMPLATE"]].append(res)
        results.append(res)
    for name, rows in by_template.items():
        path = W.write_template(name, rows)
        log.info("template written: %s (%d product(s))", path, len(rows))
    if results:
        log.info("review written: %s", W.write_review(results))
    else:
        log.info("no product to fill (none searched with a template yet)")
    log.info("%d product(s) in %.0f s", len(results), time.time() - t_start)
    tk = L._groq_tokens
    if tk["calls"]:
        log.info("Groq this run: %d call(s), %d tokens in + %d out (%.0f per call)", tk["calls"], tk["prompt"],
                 tk["completion"], (tk["prompt"] + tk["completion"]) / tk["calls"])
    gk = L._gem_tokens
    if gk["calls"]:
        log.info("Gemini this run: %d call(s), %d tokens in + %d out", gk["calls"], gk["prompt"], gk["completion"])
    return len(results)


if __name__ == "__main__":
    main()
