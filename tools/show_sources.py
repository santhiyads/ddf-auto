"""Show what the template filling of one product reads, without opening the database:
its checked information pages (site, title, facts, description) and the numbered source lines
last sent to each model (cache/product_info/<KEY>.sources.txt).

Run:  python tools\show_sources.py 1000000282061
      python tools\show_sources.py 1000000282061 --cache _archive\output_20261206_182606\cache"""
import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "src")]

import config  # noqa: E402


def read_record(cache_dir, key):
    """The product's information record: the JSON file, else the sqlite row."""
    name = re.sub(r"[^A-Za-z0-9_.-]", "_", key)
    path = cache_dir / "product_info" / f"{name}.json"
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8")), str(path)
    db = cache_dir / "cache.sqlite"
    if db.exists():
        import sqlite3
        with sqlite3.connect(db) as conn:
            row = conn.execute("SELECT record FROM product_info WHERE item=?", (key,)).fetchone()
        if row:
            return json.loads(row[0]), f"{db} (table product_info)"
    return None, ""


def pages_of(record) -> list:
    """The page dicts of a record (an older record may be the list itself)."""
    if isinstance(record, list):
        return record
    return record.get("pages") or record.get("info") or []


def show(cache_dir, key):
    record, where = read_record(cache_dir, key)
    if record is None:
        print(f"no information record for {key} in {cache_dir}")
    else:
        print(f"== information record: {where}")
        for number, page in enumerate(pages_of(record), 1):
            if not isinstance(page, dict):
                continue
            print(f"\n[{number}] {page.get('url', '')}\n    title: {page.get('title', '')}")
            for label, value in page.get("facts") or []:
                print(f"    - {label}: {str(value)[:120]}")
            if page.get("description"):
                print(f"    description: {page['description'][:300]}")
    sources = cache_dir / "product_info" / (re.sub(r"[^A-Za-z0-9_.-]", "_", key) + ".sources.txt")
    if sources.exists():
        print(f"\n== lines last sent to the models: {sources}\n")
        print(sources.read_text(encoding="utf-8"))
    else:
        print("\n(no model was asked for this product yet - no .sources.txt)")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("key", help="the barcode (or ITEM_<id> when the input row has no barcode)")
    parser.add_argument("--cache", default=str(config.CACHE_DIR), help="the cache folder")
    args = parser.parse_args()
    show(Path(args.cache), args.key.strip())


if __name__ == "__main__":
    main()
