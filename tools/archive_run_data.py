"""Start a fresh result set: move output\\ to _archive\\output_<date_time>\\ and reset the product results.

Why both: the Excel report is rebuilt from the product results in cache\\cache.sqlite, not from
output\\. Moving only output\\ brings every old result back into the next report.

What it does (with --yes; without it, it only shows what would happen):
  1. moves everything in output\\ (images, templates, logs, reports) to _archive\\output_<date_time>\\
  2. copies cache\\cache.sqlite to that archive folder (a complete copy, nothing is lost)
  3. clears ONLY the per-product results in cache.sqlite: products (resume state / report rows),
     product_info (info pages), image_hashes + image_hash_users (which product uses which photo)
  4. moves cache\\product_info\\ (the readable info records <KEY>.json + <KEY>.sources.txt, read
     before the database) to _archive\\output_<date_time>\\product_info\\
Kept, so the next run is fast and does not spend Groq calls again: saved searches, saved product
pages, model answers (llm_checks), learned examples, rejected images, site memory (host_health).

Run:  python tools\\archive_run_data.py          (shows only)
      python tools\\archive_run_data.py --yes    (does it)
Close Excel first: Windows cannot move a workbook that is open."""
import argparse
import shutil
import sqlite3
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "src")]

import config  # noqa: E402

RESET_TABLES = ("products", "product_info", "image_hashes", "image_hash_users")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--yes", action="store_true", help="really do it (without it: only show)")
    ap.add_argument("--full", action="store_true",
                    help="move the WHOLE cache\ folder too (saved searches, pages, model answers, Chrome "
                         "profile): the next run starts from nothing and searches live")
    args = ap.parse_args()

    if config.RUN_LOCK_FILE.exists():
        print(f"A run may be active ({config.RUN_LOCK_FILE} exists). Stop it first "
              "(or delete the lock file if no run is going).")
        return 1
    out_dir = config.OUTPUT_DIR
    dest = ROOT / "_archive" / f"output_{datetime.now():%Y%m%d_%H%M%S}"
    items = sorted(out_dir.iterdir()) if out_dir.is_dir() else []
    # no database yet: nothing to reset (connecting to a missing file would create an empty one)
    db = sqlite3.connect(str(config.DB_PATH) if config.DB_PATH.exists() else ":memory:")
    counts = {}
    for t in RESET_TABLES:
        try:
            counts[t] = db.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
        except sqlite3.OperationalError:
            counts[t] = 0
    print(f"move {len(items)} item(s) from {out_dir} -> {dest}")
    for it in items:
        print("   " + it.name + ("\\" if it.is_dir() else ""))
    print(f"copy {config.DB_PATH} -> {dest / 'cache.sqlite'}")
    print("clear product results: " + ", ".join(f"{t} ({n} rows)" for t, n in counts.items()))
    info_dir = config.CACHE_DIR / "product_info"
    if info_dir.is_dir() and not args.full:
        print(f"move {info_dir} -> {dest / 'product_info'} (readable info records)")
    if args.full:
        print(f"--full: move the whole {config.CACHE_DIR} -> {dest / 'cache'} (a new empty cache is made by the next run)")
    if not args.yes:
        print("\nNothing changed. Add --yes to do it.")
        return 0

    dest.mkdir(parents=True, exist_ok=True)
    # 1. a consistent copy of the database first (sqlite backup also covers the WAL journal)
    bak = sqlite3.connect(str(dest / "cache.sqlite"))
    db.backup(bak)
    bak.close()
    # 2. move output\ item by item; a locked file (open in Excel) is reported, not forced
    failed = []
    for it in items:
        try:
            shutil.move(str(it), str(dest / it.name))
        except (PermissionError, OSError) as e:
            failed.append((it, e))
    if failed:
        print("\nNOT moved (close the program that has them open, then run again):")
        for it, e in failed:
            print(f"   {it}: {e}")
        print("The product results were NOT cleared, so the report still matches the files left.")
        return 1
    # 3. only now clear the per-product results (the copy is safe in the archive)
    for t in RESET_TABLES:
        try:
            db.execute(f"DELETE FROM {t}")
        except sqlite3.OperationalError:
            pass
    db.commit()
    db.close()
    out_dir.mkdir(parents=True, exist_ok=True)
    # 4. the readable info records go with the table: they are read before it (storage/cache.get_info)
    if info_dir.is_dir() and not args.full:
        try:
            shutil.move(str(info_dir), str(dest / "product_info"))
        except (PermissionError, OSError) as e:
            print(f"\n{info_dir} NOT moved ({e}) - move it by hand, else old info records come back")
            return 1
    if args.full:                                # everything: searches, pages, answers, Chrome profile
        try:
            shutil.move(str(config.CACHE_DIR), str(dest / "cache"))
        except (PermissionError, OSError) as e:
            print(f"\ncache NOT moved ({e}) - close Chrome / other runs and run again with --full")
            return 1
        config.CACHE_DIR.mkdir(parents=True, exist_ok=True)
    print(f"\nDone. Old results are in {dest}. The next run starts a fresh report.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
