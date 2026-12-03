"""Clear the cache of SOME products only, so their next run searches and checks them fresh.

For each barcode given it removes:
  - its saved search results (Ecosia + Google) for every query the product uses or used,
    plus their JSON / raw-HTML copies
  - its result record (the resume state), URL-check verdicts and vision answers
  - with --pages: the cached product pages it opened (from its Links list)
Nothing else is touched: other products, learned examples, rejected images, site memory.
Image files are not deleted (the next run replaces them).

Run:  python tools\\clear_product_cache.py 6291108502266 6291108502273          (shows only)
      python tools\\clear_product_cache.py 6291108502266 --yes [--pages]       (deletes)"""
import argparse
import hashlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "src")]

import config  # noqa: E402
from storage.cache import Cache, _norm  # noqa: E402
from search_engines.ecosia_search import html_path  # noqa: E402
from storage.read_input import read_products  # noqa: E402
from image_search.verify_image import vision_identity  # noqa: E402
from search_queries.barcode_numbers import barcode_variants  # noqa: E402
from search_queries.query_list import build_queries


def product_queries(barcode, desc, record):
    """Every query this product uses now or used in an earlier run (from QUERY_USED)."""
    qs = set(build_queries(barcode, desc)) | set(barcode_variants(barcode)) | {barcode}
    for q in str((record or {}).get("QUERY_USED", "")).split(" | "):
        q = q.strip()
        if q.startswith("brandsite") or not q:
            continue
        qs.add(q.split(":", 1)[1] if q.startswith(("google:", "ecosia:")) else q)
    return {q for q in qs if q}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("barcodes", nargs="+", help="barcode(s) or ITEM number(s)")
    ap.add_argument("--yes", action="store_true", help="really delete (without it: only show)")
    ap.add_argument("--pages", action="store_true", help="also delete the cached product pages it opened")
    args = ap.parse_args()

    df = read_products(config.INPUT_FILE)
    cache = Cache()
    db = cache.db
    total = 0
    for want in args.barcodes:
        rows = df[(df["BARCODE"] == want) | (df["ITEM"] == want)]
        if rows.empty:
            print(f"{want}: not in {config.INPUT_FILE.name} - skipped")
            continue
        row = rows.iloc[0]
        key, bc, desc = row["_KEY"], row["BARCODE"], row["ITEM_DESC"]
        rec = cache.get_product(key)
        print(f"\n{key} | {desc}")

        searches = []
        for q in sorted(product_queries(bc, desc, rec)):
            for engine in ("ecosia", "google"):
                if db.execute("SELECT 1 FROM search_cache WHERE engine=? AND query=?",
                              (engine, _norm(q))).fetchone():
                    searches.append((engine, q))
        files = []
        for engine, q in searches:
            files.append(config.CACHE_DIR / engine / (hashlib.sha1(_norm(q).encode()).hexdigest()[:16] + ".json"))
            if engine == "ecosia":
                files.append(html_path(q))
        pages = []
        if args.pages and rec:
            pages = [config.PAGE_CACHE_DIR / (n + ext) for lk in rec.get("LINKS", []) if lk.get("URL")
                     for n in cache.page_names(lk["URL"]) for ext in (".html", ".html.gz")]
        ident = vision_identity(desc)
        n_url = db.execute("SELECT COUNT(*) FROM url_checks WHERE item=?", (key,)).fetchone()[0]
        n_vis = db.execute("SELECT COUNT(*) FROM vision_checks WHERE ident=?", (ident,)).fetchone()[0]

        print(f"  saved searches : {len(searches)}")
        for engine, q in searches:
            print(f"      {engine:7} {q}")
        print(f"  result record  : {'yes (' + rec.get('PROCESSING_STATUS', '') + ' / ' + rec.get('VERIFICATION_STATUS', '') + ')' if rec else 'none'}")
        print(f"  URL checks     : {n_url}")
        print(f"  vision answers : {n_vis} (shared by all sizes of '{ident}')")
        if args.pages:
            print(f"  cached pages   : {sum(p.exists() for p in pages)}")
        total += len(searches) + bool(rec) + n_url + n_vis

        if args.yes:
            for engine, q in searches:
                db.execute("DELETE FROM search_cache WHERE engine=? AND query=?", (engine, _norm(q)))
            db.execute("DELETE FROM products WHERE item=?", (key,))
            db.execute("DELETE FROM url_checks WHERE item=?", (key,))
            db.execute("DELETE FROM vision_checks WHERE ident=?", (ident,))
            db.commit()
            for f in files + pages:
                try:
                    if f.exists():
                        f.unlink()
                except OSError:
                    pass
            print("  -> deleted")
    if not args.yes:
        print("\nNothing deleted (preview). Add --yes to delete." if total else "\nNothing to delete.")
    else:
        print("\nDone. Run the product again, e.g.:  python src\\main.py --item " + args.barcodes[0])


if __name__ == "__main__":
    main()
