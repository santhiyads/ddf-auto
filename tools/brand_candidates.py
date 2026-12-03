r"""Brands of more than one word that are not known yet, from an input file.

A description's first word is taken as the brand unless temporary_rules.MULTIWORD_BRANDS (or a
TRUSTED_DOMAINS key) names a longer one. This lists first words that are almost always followed
by the same second word ('PRETTY MISS' 16/16, 'MERLIN CRAFT' 30/30) - likely two-word brands.
Some are a brand + product range instead ('OMEGA MA', 'GARMIN FORERUNNER'): check each one, then
add the real brands to temporary_rules.MULTIWORD_BRANDS (and an abbreviated one, like 'E ARDEN', also to
BRAND_SEARCH_NAMES with its full name).

Run from the project root:  python tools\brand_candidates.py [--input other.xlsx] [--min 3] [--share 0.8]
Reads only the input file; changes nothing."""
import argparse
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "src")]

import config  # noqa: E402

import temporary_rules  # noqa: E402
from storage.read_input import read_products  # noqa: E402
from search_queries.item_description import brand_of  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", default=str(config.INPUT_FILE))
    ap.add_argument("--min", type=int, default=3, help="at least this many products of the first word")
    ap.add_argument("--share", type=float, default=0.8, help="share of them with the same second word")
    args = ap.parse_args()
    df = read_products(args.input)
    descs = [d for d in df.loc[df["_VALID"] & ~df["_DUP"], "ITEM_DESC"] if d]
    second = defaultdict(Counter)
    for d in descs:
        if len(brand_of(d).split()) > 1:          # already a known multi-word brand
            continue
        w = d.upper().split()
        if len(w) >= 3:
            second[w[0]][w[1]] += 1
    rows = []
    for first, c in second.items():
        n = sum(c.values())
        w2, k = c.most_common(1)[0]
        if n >= args.min and k / n >= args.share and not re.search(r"\d", w2) and len(w2) > 1:
            rows.append((k, n, f"{first} {w2}"))
    print(f"{'candidate':<28}{'products':>9}   (check each: a brand, or a brand + product range?)")
    for k, n, name in sorted(rows, reverse=True):
        print(f"{name:<28}{k:>4}/{n:<4}")
    print(f"\n{len(rows)} candidates. Known multi-word brands: {len(temporary_rules.MULTIWORD_BRANDS)} in temporary_rules.MULTIWORD_BRANDS")


if __name__ == "__main__":
    main()
