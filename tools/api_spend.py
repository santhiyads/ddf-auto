"""The paid Google key's spend: what is spent, what is left of the hard limit, and the reset.

    python tools\\api_spend.py --show                 spent / limit / left, the last calls, cost per product
    python tools\\api_spend.py --reset [--limit 150]  start counting from 0 again (after raising or renewing
                                                     the limit in Google); the old total is kept in 'history'
    python tools\\api_spend.py --set-limit 200        change the limit, keep the spend

Google gives no 'balance left' for an API key: cache\\api_spend.json (template_filling/usage_ledger.py)
is the balance. Compare it now and then with the Google console's usage page."""
import argparse
import csv
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "src")]

import config  # noqa: E402
from template_filling import usage_ledger  # noqa: E402


def read_rows(path) -> list:
    try:
        with open(path, newline="", encoding="utf-8-sig") as f:
            return list(csv.DictReader(f))
    except OSError:
        return []


def show(last=10):
    data = usage_ledger.spend()
    left = data["limit_inr"] - data["spent_inr"]
    print(f"Paid Google key: Rs {data['spent_inr']:.2f} of Rs {data['limit_inr']:.0f} spent since {data['since']} "
          f"({data['calls']} paid call(s)), Rs {left:.2f} left")
    print(f"  prices: config.MODEL_PRICES_USD_PER_M, 1 USD = Rs {config.USD_TO_INR}")
    rows = read_rows(usage_ledger.usage_file())
    if rows:
        print(f"\nLast {min(last, len(rows))} call(s) ({usage_ledger.usage_file()}):")
        for r in rows[-last:]:
            print(f"  {r['TIME']} {r['PROVIDER']:<13} {r['MODEL']:<24} {r['KEY']:<14} in {r['TOKENS IN']:>6} "
                  f"cached {r['TOKENS CACHED']:>5} out {r['TOKENS OUT']:>5} think {r['TOKENS THINKING']:>5} "
                  f"Rs {float(r['COST INR'] or 0):.4f}  {r['PRODUCTS'][:40]}")
    per = defaultdict(lambda: [0.0, 0.0])
    for r in read_rows(usage_ledger.product_file()):
        per[r["PRODUCT"]][0] += float(r["COST INR"] or 0)
        per[r["PRODUCT"]][1] += float(r["TOKENS IN"] or 0) + float(r["TOKENS OUT"] or 0)
    if per:
        total = sum(v[0] for v in per.values())
        print(f"\nCost per product (all runs, {usage_ledger.product_file()}): {len(per)} product(s), "
              f"Rs {total:.2f}, Rs {total / len(per):.3f} per product")
        for key, (cost, tokens) in sorted(per.items(), key=lambda x: -x[1][0])[:last]:
            print(f"  {key:<20} Rs {cost:.4f}  {tokens:.0f} tokens")
    for h in data["history"][-3:]:
        print(f"  earlier: {h['since']} -> {h['until']}: Rs {h['spent_inr']:.2f} of {h['limit_inr']:.0f}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--show", action="store_true")
    ap.add_argument("--reset", action="store_true", help="spend back to 0 (the old total goes to history)")
    ap.add_argument("--limit", type=float, help="with --reset: the new limit in Rs")
    ap.add_argument("--set-limit", type=float, help="change the limit, keep the spend")
    args = ap.parse_args()
    if args.reset:
        usage_ledger.reset_spend(args.limit, note="tools/api_spend.py --reset")
        print("Spend reset.")
    elif args.set_limit is not None:
        data = usage_ledger.spend()
        data["limit_set_inr"] = float(args.set_limit)
        usage_ledger.save_spend(data)
        print(f"Limit set to Rs {args.set_limit:.0f}.")
    show()


if __name__ == "__main__":
    main()
