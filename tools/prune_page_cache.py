r"""Free disk space in the page cache: delete saved product pages no finished product needs.

Kept: every page of a product that is not finished yet, the page each image came from (SOURCE_PAGE),
and the information pages in each product's record (cache product_info). Everything else in
cache\product_pages (pages that were opened but were not this product, or were not chosen) is listed,
and deleted only with --apply. Facts of the information pages are in the records anyway, so template
filling does not need the deleted pages; a later rerun would simply download a page again.

Run:  python tools\prune_page_cache.py            dry run: what would be deleted, MB freed
      python tools\prune_page_cache.py --apply    delete them (no run may be active)"""
import argparse
import hashlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "src")]
import config  # noqa: E402
from cache_manager import Cache  # noqa: E402


def _names(url):
    """Both file names a page may have (normalised URL, and the raw URL of older runs)."""
    return set(Cache.page_names(url))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    args = ap.parse_args()
    cache = Cache()
    keep = set()
    for key, rec in cache.all_products().items():
        if rec.get("PROCESSING_STATUS") not in ("DONE", "NO_MATCH", "NO_IMAGE_CANDIDATES", "NO_SEARCH_RESULTS"):
            for lk in rec.get("LINKS") or []:                     # unfinished: keep all
                if lk.get("URL"):
                    keep |= _names(lk["URL"])
        if rec.get("SOURCE_PAGE"):
            keep |= _names(rec["SOURCE_PAGE"])
    for info in cache.all_info().values():
        for pg in info.get("pages") or []:
            if pg.get("url"):
                keep |= _names(pg["url"])
    folder = Path(config.PAGE_CACHE_DIR)
    files = list(folder.glob("*.html")) + list(folder.glob("*.html.gz"))
    drop = [f for f in files if f.name.split(".")[0] not in keep]
    size = sum(f.stat().st_size for f in drop)
    total = sum(f.stat().st_size for f in files)
    print(f"{len(files)} saved page(s), {total / 1e6:.1f} MB; not needed: {len(drop)} page(s), {size / 1e6:.1f} MB")
    if args.apply:
        for f in drop:
            f.unlink(missing_ok=True)
        print(f"deleted {len(drop)} page(s), {size / 1e6:.1f} MB freed")
    else:
        print("dry run - nothing deleted (use --apply)")


if __name__ == "__main__":
    main()
