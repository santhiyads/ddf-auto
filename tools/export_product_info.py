"""Write every product's information record from cache.sqlite as a readable JSON file
cache/product_info/<KEY>.json (the files are the main store; records saved before 2026-12-04
exist only in the database). Existing files are kept unless --overwrite.

Run:  python tools\export_product_info.py
      python tools\export_product_info.py --db _archive\output_20261206_182606\cache\cache.sqlite --out D:\some\folder"""
import argparse
import json
import re
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "src")]

import config  # noqa: E402


def export(db_path, out_folder, overwrite=False) -> tuple:
    """(written, kept) number of JSON files."""
    out_folder.mkdir(parents=True, exist_ok=True)
    written = kept = 0
    with sqlite3.connect(db_path) as db:
        rows = db.execute("SELECT item, record FROM product_info").fetchall()
    for item, record in rows:
        path = out_folder / (re.sub(r"[^A-Za-z0-9_.-]", "_", str(item)) + ".json")
        if path.exists() and not overwrite:
            kept += 1
            continue
        try:
            data = json.loads(record)
        except (TypeError, ValueError):
            continue
        path.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
        written += 1
    return written, kept


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--db", default=str(config.CACHE_DIR / "cache.sqlite"), help="the cache database")
    parser.add_argument("--out", default=None, help="folder for the JSON files (default: product_info next to the db)")
    parser.add_argument("--overwrite", action="store_true", help="also rewrite files that exist")
    args = parser.parse_args()
    db = Path(args.db)
    if not db.exists():
        sys.exit(f"no database at {db}")
    out = Path(args.out) if args.out else db.parent / "product_info"
    written, kept = export(db, out, args.overwrite)
    print(f"{written} file(s) written, {kept} kept, in {out}")


if __name__ == "__main__":
    main()
