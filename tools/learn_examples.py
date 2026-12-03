"""Fill the LLM's few-shot memory (SQLite table 'examples') from our own correct results.

Only results proven by hard evidence are used: VERIFIED by a rule (product card / product code in
the image file name or alt text) - never the LLM's or the vision model's own answers, so the
model cannot learn its own mistakes. User decisions (tools/import_labels.py) are added separately
and always win over rule examples.

Run:  python tools\\learn_examples.py          (safe to repeat; nothing is downloaded)"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "src")]

import config  # noqa: E402
from storage.cache import Cache  # noqa: E402
from search_queries.item_shorthand import category_of  # noqa: E402
from storage.read_input import read_products  # noqa: E402
from image_search.page_images import extract_candidates, image_base, page_evidence  # noqa: E402
from image_search.verify_image import example_context  # noqa: E402


def main():
    cache = Cache()
    df = read_products(config.INPUT_FILE)
    desc = dict(zip(df["_KEY"], df["ITEM_DESC"]))
    added = skipped = 0
    for key, rec in cache.all_products().items():
        if rec.get("PROCESSING_STATUS") != "DONE" or rec.get("VERIFICATION_STATUS") != "VERIFIED" \
                or not str(rec.get("MATCH_REASON", "")).startswith("no vision"):
            continue
        d = desc.get(key, "")
        html = cache.get_page(rec.get("SOURCE_PAGE", ""))
        if not d or not html:
            skipped += 1
            continue
        ev = page_evidence(html, key, d, rec["SOURCE_PAGE"])
        wb = image_base(rec["IMAGE_URL"])
        ctx = next((c.get("ctx", "") for c in extract_candidates(html, rec["SOURCE_PAGE"], key, d)
                    if image_base(c["url"]) == wb), "")
        cache.add_example(key, category_of(d), d, example_context(ev, rec["IMAGE_URL"], ctx), "yes", "rule")
        added += 1
    print(f"examples added/updated: {added}, skipped (no cached page): {skipped}")
    for cat, verdict, n in cache.count_examples():
        print(f"  {cat:12} {verdict:3} {n}")


if __name__ == "__main__":
    main()
