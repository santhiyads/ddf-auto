"""Before / after numbers of a test list (offline: cache + output files, no search, no model).

    python tools\\watch_report.py --input input\products.xlsx --items-file input\\watch_test_items.txt --out output\\watch_baseline.xlsx
    python tools\\watch_report.py --input input\products.xlsx --items-file input\\watch_test_items.txt --compare output\\watch_baseline.xlsx

Per product: status, photo source site (brand site or not), photos saved / HD / link-only,
compulsory template cells filled (Product ID and front face image are left empty on purpose and
not counted) and the columns still empty."""
import argparse
import sys
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "src")]

import pandas as pd  # noqa: E402
from PIL import Image  # noqa: E402

import config  # noqa: E402
from search_queries.brand_websites import official_domains  # noqa: E402
from search_queries.item_description import brand_forms  # noqa: E402
from storage.cache import Cache  # noqa: E402
from storage.read_input import read_products  # noqa: E402

NOT_COUNTED = ("product id", "front face image")
IMAGE_EXT = (".jpg", ".jpeg", ".png", ".webp", ".gif", ".avif")


def is_brand_site(url, desc) -> bool:
    """The page is on the brand's own site: a domain of the official-sites file, or a host named after
    the brand (the same test rank_links uses)."""
    host = urlparse(url or "").netloc.lower().removeprefix("www.")
    if not host:
        return False
    if any(host == d or host.endswith("." + d) for d in official_domains(desc)):
        return True
    keys = ["".join(ch for ch in b.lower() if ch.isalnum()) for b in brand_forms(desc)]
    return any(len(k) >= 3 and k in host.replace("-", "") for k in keys)


def photo_sizes(folder) -> list:
    """Shorter side of every photo file in the product's folder."""
    out = []
    for f in sorted(Path(folder).glob("*")) if folder and Path(folder).is_dir() else []:
        if f.suffix.lower() in IMAGE_EXT:
            try:
                with Image.open(f) as im:
                    out.append(min(im.size))
            except Exception:
                pass
    return out


def template_cells(review_path) -> dict:
    """{barcode: (filled, total, [empty columns])} of the compulsory cells in template_review.xlsx."""
    if not Path(review_path).exists():
        return {}
    values = pd.read_excel(review_path, "Values", engine="openpyxl", dtype=str).fillna("")
    values = values[values["COLOUR"] != "optional"]
    values = values[~values["COLUMN"].str.lower().str.contains("|".join(NOT_COUNTED))]
    out = {}
    for barcode, rows in values.groupby("BARCODE"):
        empty = rows[rows["WRITTEN"].str.strip() == ""]["COLUMN"].tolist()
        out[str(barcode).split(".")[0]] = (len(rows) - len(empty), len(rows), empty)
    return out


def build(items_file, review_path, input_path=None) -> pd.DataFrame:
    keys = [x.strip() for x in Path(items_file).read_text(encoding="utf-8").splitlines() if x.strip()]
    products = read_products(str(input_path or config.INPUT_FILE))
    products = products[products["_KEY"].isin(keys) | products["BARCODE"].isin(keys)].drop_duplicates("_KEY")
    cache, cells, rows = Cache(), template_cells(review_path), []
    for _, p in products.iterrows():
        rec = cache.get_product(p["_KEY"]) or {}
        sizes = photo_sizes(rec.get("IMAGE_FOLDER"))
        links = rec.get("LINKS") or []
        filled, total, empty = cells.get(p["BARCODE"], (0, 0, []))
        rows.append({
            "BARCODE": p["BARCODE"], "ITEM_DESC": p["ITEM_DESC"],
            "STATUS": rec.get("PROCESSING_STATUS", "PENDING"), "VERIFIED": rec.get("VERIFICATION_STATUS", ""),
            "PHOTO_SOURCE": urlparse(rec.get("SOURCE_PAGE") or "").netloc.removeprefix("www."),
            "SOURCE_IS_BRAND_SITE": "YES" if is_brand_site(rec.get("SOURCE_PAGE"), p["ITEM_DESC"]) else "",
            "BRAND_SITE_LINKS": sum(is_brand_site(k.get("URL"), p["ITEM_DESC"]) for k in links),
            "BRAND_SITE_OPENED": sum(is_brand_site(k.get("URL"), p["ITEM_DESC"]) and str(k.get("OUTCOME", "")).startswith(("opened", "WINNER"))
                                     for k in links),
            "PHOTOS": len(sizes), "HD_PHOTOS": sum(s >= config.HQ_MIN_SIDE for s in sizes),
            "LINK_ONLY": len(rec.get("LOW_RES_LINKS") or []),
            "INFO_PAGES": len((cache.get_info(p["_KEY"]) or {}).get("pages") or []),
            "COMPULSORY_FILLED": filled, "COMPULSORY_TOTAL": total,
            "STILL_EMPTY": "; ".join(c.split("] ")[-1].split(" (")[0] for c in empty)})
    return pd.DataFrame(rows)


def summary(df) -> dict:
    n = len(df)
    total = df["COMPULSORY_TOTAL"].sum()
    return {"products": n,
            "VERIFIED": int((df["VERIFIED"] == "VERIFIED").sum()),
            "photo from brand site": int((df["SOURCE_IS_BRAND_SITE"] == "YES").sum()),
            "brand-site page opened": int((df["BRAND_SITE_OPENED"] > 0).sum()),
            "photos": int(df["PHOTOS"].sum()),
            "photos per product": round(df["PHOTOS"].sum() / max(n, 1), 2),
            "products with 1 photo": int((df["PHOTOS"] == 1).sum()),
            "HD share of photos %": round(100 * df["HD_PHOTOS"].sum() / max(df["PHOTOS"].sum(), 1), 1),
            "link-only photos": int(df["LINK_ONLY"].sum()),
            "info pages per product": round(df["INFO_PAGES"].sum() / max(n, 1), 2),
            "compulsory filled %": round(100 * df["COMPULSORY_FILLED"].sum() / max(total, 1), 1),
            "compulsory filled": f'{int(df["COMPULSORY_FILLED"].sum())}/{int(total)}'}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--items-file", required=True)
    ap.add_argument("--input", help="the input Excel of the run (default config.INPUT_FILE)")
    ap.add_argument("--review", default=str(Path(config.OUTPUT_DIR) / "template_review.xlsx"))
    ap.add_argument("--out", help="save the table (xlsx) - e.g. the baseline")
    ap.add_argument("--compare", help="an earlier --out file: print before -> after")
    args = ap.parse_args()
    df = build(args.items_file, args.review, args.input)
    pd.set_option("display.width", 250)
    print(df.drop(columns=["ITEM_DESC"]).to_string(index=False, max_colwidth=60))
    now = summary(df)
    before = summary(pd.read_excel(args.compare, engine="openpyxl")) if args.compare else None
    print()
    for k, v in now.items():
        print(f"  {k:28} {str(before[k]) + '  ->  ' if before else ''}{v}")
    if args.compare:
        empty_before = pd.read_excel(args.compare, engine="openpyxl", dtype=str)["STILL_EMPTY"].fillna("")
        print("\n  still empty (column: products before -> after)")
        cols = {}
        for col_list, side in ((empty_before, 0), (df["STILL_EMPTY"], 1)):
            for cell in col_list:
                for c in filter(None, (x.strip() for x in str(cell).split(";"))):
                    cols.setdefault(c, [0, 0])[side] += 1
        for c, (a, b) in sorted(cols.items(), key=lambda x: -x[1][0]):
            print(f"    {c:40} {a} -> {b}")
    if args.out:
        df.to_excel(args.out, index=False)
        print("\nsaved:", args.out)


if __name__ == "__main__":
    main()
