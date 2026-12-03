r"""Quality of the search queries, per template (or per DDF category), without searching anything.

Builds the queries exactly as a run would (barcode, the category queries, then the older rule
queries not yet planned) for every product of the input and counts known problems:
  size code     - a size / carton token is used as the "model code" (750ML, 14X145GMS)
  excel junk    - TRUE / FALSE text from an Excel formula error in a query (FALSEFALSE1502865)
  vague brand   - the brand in the queries is one vague word (PRETTY, MY, LA, B, E ...)
  shorthand     - shop shorthand left in a query (DEO RO, SFT MED HRD, ST ... GC, ASSTD, SLV, WC ...)
  no code       - no model code at all (normal for books, wine, games: the barcode carries them)
  q/prod        - queries per product (barcode included)

Run from the project root:
  python tools\query_report.py                    products with a template, per template
  python tools\query_report.py --all              every product, per DDF category
  python tools\query_report.py --only Wine --examples 5
Reads only the input file; changes nothing."""
import argparse
import logging
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "src")]

import config  # noqa: E402
from search_queries import item_shorthand  # noqa: E402
from search_queries import category_search, ddf_classify  # noqa: E402
from search_queries import barcode_numbers, item_description, query_list  # noqa: E402
from storage.read_input import read_products  # noqa: E402

SIZE_CODE = re.compile(r"^\d+\s*X\s*\d|^\d+(?:[.,]\d+)?(?:ML|CL|L|G|GM|GMS|GR|KG|OZ|MG)$", re.I)
JUNK = re.compile(r"(?:TRUE|FALSE)+\d", re.I)
VAGUE = {"PRETTY", "MY", "LA", "LE", "B", "E", "T", "P", "N", "H", "NIV", "SOL", "MERLIN", "DR", "COLOUR",
         "GLOW", "ELIE", "EMIRATES", "JUST", "AMAZING", "DAVID", "KARL", "MAKEUP", "TOXIC", "BANANA",
         "JIMMY", "MARC", "PACO", "ROBERTO", "JELLY", "MOUTON", "CLOS", "MAISON", "COOL", "CREME",
         "KINGDOM", "BOBBI", "L", "VS", "D", "C"}
SHORTHAND = {"DEO", "RO", "SPY", "DFND", "CNTRL", "NATRL", "NOUR", "LTN", "CRM", "CRME", "TB", "SFT", "HRD",
             "WHTE", "ST", "GC", "GCC", "VDN", "EP", "ASSTD", "FLVRS", "CHOC", "CHOCO", "PIST", "SLV",
             "PLTD", "GLD", "ENM", "ENML", "ZIR", "WC", "BT", "TWS", "ANC"}
FLAGS = ["size code", "excel junk", "vague brand", "shorthand", "no code"]


def queries(p):
    """(all queries in run order, category queries, older rule queries)."""
    bc = barcode_numbers.search_barcode(p["BARCODE"])
    first = [bc] if bc else []
    cat_qs = category_search.category_queries(p, first)
    older = [category_search.expand_shorthand(p.get("DDF_CATEGORY") or ddf_classify.OTHER, q)
             for q in query_list.build_queries(p["BARCODE"], p["ITEM_DESC"])]
    allq = category_search.drop_redundant(first + cat_qs + older)
    return allq, cat_qs, allq[len(first) + len(cat_qs):]


def check(p, allq):
    desc = p["ITEM_DESC"]
    words = {w.strip('".,()+') .upper() for q in allq[1:] for w in q.split()}
    brand = item_shorthand.search_brand(desc, item_shorthand.category_of(desc)) or ""
    return {
        "size code": any(SIZE_CODE.match(c) for c in item_description.model_codes(desc)),
        "excel junk": any(JUNK.search(q) for q in allq),
        "vague brand": (len(brand.split()) == 1 and brand.upper() in VAGUE and len(desc.split()) > 2
                        and not category_search._profile(p.get("DDF_CATEGORY") or ddf_classify.OTHER)["no_brand"]),
        "shorthand": bool((words & SHORTHAND) - set(brand.upper().split())),   # 'GC' the brand is not shorthand
        "no code": not [c for c in item_description.model_codes(desc) if not SIZE_CODE.match(c)],
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", default=str(config.INPUT_FILE))
    ap.add_argument("--all", action="store_true", help="every product, grouped by DDF category")
    ap.add_argument("--only", help="only this template (or DDF category with --all)")
    ap.add_argument("--examples", type=int, default=0, help="print N example products per group")
    args = ap.parse_args()
    logging.disable(logging.CRITICAL)
    df = read_products(args.input)
    ddf_classify.annotate(df)
    df = df[df["_VALID"] & ~df["_DUP"]]
    if not args.all:
        df = df[df["DDF_TEMPLATE"] != ""]
    key = "DDF_CATEGORY" if args.all else "DDF_TEMPLATE"
    if args.only:
        df = df[df[key].str.lower() == args.only.lower()]
    stats, examples = defaultdict(Counter), defaultdict(list)
    for _, r in df.iterrows():
        p = r.to_dict()
        allq, cat_qs, rest = queries(p)
        s = stats[p[key]]
        s["products"] += 1
        s["queries"] += len(allq)
        flags = check(p, allq)
        for f, v in flags.items():
            s[f] += bool(v)
        if len(examples[p[key]]) < args.examples:
            examples[p[key]].append((p["ITEM_DESC"], allq, [f for f, v in flags.items() if v]))
    print(f"{'template' if not args.all else 'DDF category':<36}{'prod':>6}{'q/prod':>7}"
          + "".join(f"{f:>13}" for f in FLAGS))
    total = Counter()
    for name, s in sorted(stats.items(), key=lambda kv: -kv[1]["products"]):
        n = s["products"]
        total.update(s)
        print(f"{name[:35]:<36}{n:>6}{s['queries'] / n:>7.1f}" + "".join(f"{100 * s[f] / n:>12.0f}%" for f in FLAGS))
    n = total["products"] or 1
    print(f"{'ALL':<36}{total['products']:>6}{total['queries'] / n:>7.1f}"
          + "".join(f"{100 * total[f] / n:>12.0f}%" for f in FLAGS))
    print("counts: " + ", ".join(f"{f} {total[f]}" for f in FLAGS))
    for name, exs in examples.items():
        for desc, allq, flags in exs:
            print(f"\n# {name}: {desc}" + (f"   [{', '.join(flags)}]" if flags else ""))
            for i, q in enumerate(allq, 1):
                print(f"   {i}. {q}")


if __name__ == "__main__":
    main()
