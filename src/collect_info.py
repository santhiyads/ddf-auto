r"""Collect the best information pages (up to 3) of products the image search has already run for,
and save one clean record per product (cache: product_info table + cache\product_info\<KEY>.json).
Plain HTTP only - no browser, no new search. New runs of src\main.py do this by themselves
(config.INFO_COLLECT).

Run from the project root:
  python src\collect_info.py                 every searched product without a record yet
  python src\collect_info.py --template Watches --limit 20
  python src\collect_info.py --item <BARCODE> --refresh   collect again
  python src\collect_info.py --no-fetch      only pages already saved (nothing downloaded)
  python src\collect_info.py --search --template Watches   + fill the template and search again (web-search
                                             API, no browser) for compulsory cells still empty and products
                                             with too few information pages; writes output	emplates +
                                             template_review.xlsx"""
import argparse
import logging
import sys
import time
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import config  # noqa: E402
from search_queries import ddf_classify  # noqa: E402
from template_filling.info_pages import collect_information_pages  # noqa: E402
from storage.cache import Cache  # noqa: E402
from storage.read_input import read_products  # noqa: E402

log = logging.getLogger("collect_info")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", default=str(config.INPUT_FILE))
    ap.add_argument("--template")
    ap.add_argument("--item")
    ap.add_argument("--limit", type=int)
    ap.add_argument("--refresh", action="store_true", help="collect again for products that have a record")
    ap.add_argument("--no-fetch", action="store_true", help="use only pages already saved")
    ap.add_argument("--items-file", help="only the products listed in this file (one barcode / key per line)")
    ap.add_argument("--search", action="store_true",
                    help="fill the template, then search again for compulsory cells still empty (browser)")
    args = ap.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)-7s %(message)s",
                        handlers=[logging.StreamHandler(sys.stdout)])
    df = read_products(args.input)
    ddf_classify.annotate(df)
    df = df[df["_VALID"] & ~df["_DUP"] & (df["DDF_TEMPLATE"] != "")]
    if args.template:
        df = df[df["DDF_TEMPLATE"].str.lower() == args.template.lower()]
    if args.item:
        df = df[(df["BARCODE"] == args.item) | (df["ITEM"] == args.item)]
    if args.items_file:
        keys = {x.strip() for x in Path(args.items_file).read_text(encoding="utf-8").splitlines() if x.strip()}
        df = df[df["_KEY"].isin(keys) | df["BARCODE"].isin(keys)]
    if args.search:
        return search_for_gaps(df, args)
    cache = Cache()
    n, pages, t0 = 0, 0, time.time()
    for _, row in df.iterrows():
        p = row.to_dict()
        rec = cache.get_product(p["_KEY"])
        if not rec or not rec.get("LINKS"):
            continue                                  # not searched yet: no links to collect from
        if cache.get_info(p["_KEY"]) and not args.refresh:
            continue
        n += 1
        if args.limit and n > args.limit:
            break
        log.info("%s %s", p["_KEY"], p["ITEM_DESC"][:60])
        try:
            r = collect_information_pages(p, rec, cache, fetch=not args.no_fetch)
            pages += len(r["pages"])
        except Exception as e:                        # one bad page never stops the run
            log.warning("  info collection failed: %s", e)
    log.info("%d product(s), %d information page(s) kept, in %.0f s", min(n, args.limit or n), pages, time.time() - t0)


def search_for_gaps(df, args):
    """Products searched before: information pages, template, then the template search for compulsory
    cells still empty (template_filling/gap_search.py) - one visible Chrome, the run lock as main.py."""
    from image_search.product_search import App
    from image_search.run import acquire_run_lock
    from template_filling import fill_product, gap_search
    if not acquire_run_lock():
        log.error("another run is active (cache/run.lock) - try again when it has finished")
        return
    app = App(need_browser=config.GAP_SEARCH_ENGINE != "api", need_llm=False)
    providers = [x.strip() for x in config.TEMPLATE_LLM.split(",") if x.strip()]
    filled, n = {}, 0
    try:
        for _, row in df.iterrows():
            p = row.to_dict()
            rec = app.cache.get_product(p["_KEY"])
            if not rec or rec.get("PROCESSING_STATUS") not in config.TEMPLATE_FILL_STATUSES:
                continue
            n += 1
            if args.limit and n > args.limit:
                break
            log.info("%s %s", p["_KEY"], p["ITEM_DESC"][:60])
            try:
                if args.refresh or not app.cache.get_info(p["_KEY"]):
                    collect_information_pages(p, rec, app.cache, fetch=not args.no_fetch)
                result = fill_product.fill_product_template(p, app.cache, providers, rec)
                filled[p["_KEY"]] = gap_search.fill_gaps_by_search(p, app, rec, result, providers)
            except Exception as e:                    # one product never stops the run
                log.warning("  failed: %s", e)
    finally:
        app.close()
    fill_product.fill_all_templates(args.input, args.template, searched_only=True, cache=app.cache, prefilled=filled)


if __name__ == "__main__":
    main()
