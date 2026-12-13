"""One status file for the person checking the run: output/status_summary.xlsx (config.STATUS_SUMMARY_FILE).
One row per searched product: is the IMAGE found (and its link), is the TEMPLATE filled (compulsory
cells filled / total, the columns still empty), and both together.

Sheets:
    Summary             every product, both statuses
    Image found         photo saved (HD), with the image link and the folder
    Image not found     no photo saved: the low-res photo links (LINK_ONLY) or the best pages to look at
    Template filled     every compulsory cell filled
    Template not filled compulsory cells still empty (which ones), the pages read
    Totals              the counts

Written at the end of src/main.py, src/fill_templates.py and src/collect_info.py --search, or by hand:
    python tools\\status_summary.py [--input input\\watch.xlsx]"""
import logging
from pathlib import Path

import pandas as pd

import config

log = logging.getLogger(__name__)

NOT_COMPULSORY = ("product id", "front face image")


def _template_status(review_path) -> dict:
    """barcode -> {filled, total, empty: [columns]} from the review file (Values sheet)."""
    path = Path(review_path)
    if not path.exists():
        return {}
    try:
        v = pd.read_excel(path, sheet_name="Values", dtype=str).fillna("")
    except (ValueError, OSError) as e:
        log.warning("status summary: cannot read %s (%s)", path.name, e)
        return {}
    v.columns = [c.upper() for c in v.columns]
    v = v[(v["COLOUR"].str.lower() != "optional") & ~v["COLUMN"].str.lower().isin(NOT_COMPULSORY)]
    out = {}
    for (barcode, item), rows in v.groupby(["BARCODE", "PRODUCT_ID"], sort=False):
        filled = rows["WRITTEN"].str.strip() != ""
        rec = {"filled": int(filled.sum()), "total": len(rows),
               "empty": [c.split("] ")[-1].split(" (")[0] for c in rows.loc[~filled, "COLUMN"]]}
        out[barcode] = out[item] = rec
    return out


def _image_row(rec) -> dict:
    status = rec.get("PROCESSING_STATUS", "")
    links = rec.get("LOW_RES_LINKS") or []
    if isinstance(links, str):
        links = [x.strip() for x in links.split("|") if x.strip()]
    tops = [lk.get("URL", "") for lk in sorted(rec.get("LINKS") or [], key=lambda x: -float(x.get("SCORE") or 0))
            if lk.get("URL")][:3]
    if status == "DONE":
        state = "FOUND" if rec.get("VERIFICATION_STATUS") in ("VERIFIED", "LIKELY_MATCH") else "FOUND - CHECK (review)"
    elif status == "LINK_ONLY":
        state = "LINK ONLY (no HD photo)"
    elif status in ("SEARCH_FAILED", "ERROR"):
        state = "NOT FOUND (search blocked - retried next run)"
    elif not status:
        state = "NOT SEARCHED"
    else:
        state = "NOT FOUND"
    return {"IMAGE_STATUS": state, "VERIFICATION": rec.get("VERIFICATION_STATUS", ""),
            "PHOTOS_SAVED": rec.get("IMAGE_COUNT", "") if status == "DONE" else 0,
            "IMAGE_FOLDER": rec.get("IMAGE_FOLDER", "") if status == "DONE" else "",
            "IMAGE_LINK": rec.get("IMAGE_URL", ""),
            "SOURCE_PAGE": rec.get("SOURCE_PAGE", ""),
            "LOW_RES_LINKS": " | ".join(links),
            "PAGES_TO_CHECK": " | ".join(tops) if status != "DONE" else ""}


COLUMNS = ["PRODUCT_ID", "BARCODE", "ITEM_DESC", "TEMPLATE", "OVERALL", "IMAGE_STATUS", "VERIFICATION",
           "PHOTOS_SAVED", "IMAGE_FOLDER", "IMAGE_LINK", "SOURCE_PAGE", "LOW_RES_LINKS", "PAGES_TO_CHECK",
           "TEMPLATE_STATUS", "COMPULSORY_FILLED", "COMPULSORY_TOTAL", "COMPULSORY_EMPTY", "INFO_PAGES",
           "PAGE_SOURCES", "INFO_PAGE_LINKS"]


def product_rows(df, cache, review_path=None) -> pd.DataFrame:
    """One row per searched product of `df`: image status, template status (also used by storage/delivery)."""
    templates = _template_status(review_path or config.TEMPLATE_REVIEW_FILE)
    recs = cache.all_products()
    infos = cache.all_info() if hasattr(cache, "all_info") else {}
    rows = []
    for _, row in df.iterrows():
        if row.get("_DUP"):
            continue
        rec = recs.get(row["_KEY"]) or {}
        if not rec:
            continue                                   # not searched yet: not in this file
        img = _image_row(rec)
        t = templates.get(str(row.get("BARCODE", ""))) or templates.get(str(row.get("ITEM", "")))
        if not row.get("DDF_TEMPLATE"):
            tstate, filled, total, empty = "NO TEMPLATE", "", "", ""
        elif not t:
            tstate, filled, total, empty = "NOT FILLED", "", "", ""
        else:
            filled, total, empty = t["filled"], t["total"], ", ".join(t["empty"])
            tstate = "FILLED" if filled == total else "NOT FILLED (compulsory empty)"
        image_ok = img["IMAGE_STATUS"] == "FOUND"                 # proven photo (VERIFIED / LIKELY_MATCH)
        to_check = img["IMAGE_STATUS"].startswith("FOUND - CHECK")   # photo in images/review: a person checks
        template_ok = tstate == "FILLED"
        overall = ("BOTH DONE" if image_ok and template_ok else "IMAGE TO CHECK" if to_check else
                   "IMAGE ONLY" if image_ok else "TEMPLATE ONLY" if template_ok else "NEITHER")
        info = infos.get(row["_KEY"]) or {}
        rows.append({"PRODUCT_ID": row.get("ITEM", ""), "BARCODE": row.get("BARCODE", ""),
                     "ITEM_DESC": row.get("ITEM_DESC", ""), "TEMPLATE": row.get("DDF_TEMPLATE", ""),
                     "OVERALL": overall, **img,
                     "TEMPLATE_STATUS": tstate, "COMPULSORY_FILLED": filled, "COMPULSORY_TOTAL": total,
                     "COMPULSORY_EMPTY": empty, "INFO_PAGES": len(info.get("pages") or []),
                     "PAGE_SOURCES": page_sources(row.get("ITEM_DESC", ""), info.get("pages") or []),
                     "INFO_PAGE_LINKS": " | ".join(pg.get("url", "") for pg in (info.get("pages") or [])[:6])})
    return pd.DataFrame(rows, columns=COLUMNS)


def page_sources(desc, pages) -> str:
    """How well the kept information pages prove the product (user 2026-12-14: weak sources visible):
    '3 (2 barcode, 1 name; brand site)'; 'none' without a page."""
    if not pages:
        return "none"
    from collections import Counter
    from search_queries import brand_websites
    kinds = Counter(pg.get("identity") or "?" for pg in pages)
    parts = ", ".join(f"{kinds[k]} {k}" for k in ("barcode", "model", "name", "?") if kinds.get(k))
    brand = any(brand_websites.is_brand_host(pg.get("url", ""), desc) for pg in pages)
    return f"{len(pages)} ({parts}{'; brand site' if brand else ''})"


def write_status_summary(df, cache, review_path=None, path=None):
    """Write the status file for the products of `df` (read_products frame) that were searched."""
    path = Path(path or config.STATUS_SUMMARY_FILE)
    all_ = product_rows(df, cache, review_path)
    found = all_["IMAGE_STATUS"].str.startswith("FOUND")
    tfill = all_["TEMPLATE_STATUS"] == "FILLED"
    n = len(all_) or 1
    totals = pd.DataFrame([
        ("products", len(all_), ""),
        ("image found (HD photo saved)", int(found.sum()), f"{100 * found.sum() / n:.0f}%"),
        ("  of which photo to check (images/review)", int((all_["OVERALL"] == "IMAGE TO CHECK").sum()), ""),
        ("no template for the product", int((all_["TEMPLATE_STATUS"] == "NO TEMPLATE").sum()), ""),
        ("image link only (no HD photo)", int((all_["IMAGE_STATUS"] == "LINK ONLY (no HD photo)").sum()), ""),
        ("image not found", int((~found).sum()), f"{100 * (~found).sum() / n:.0f}%"),
        ("template: every compulsory cell filled", int(tfill.sum()), f"{100 * tfill.sum() / n:.0f}%"),
        ("template: compulsory cells still empty", int((~tfill).sum()), ""),
        ("compulsory cells filled (all products)",
         f'{pd.to_numeric(all_["COMPULSORY_FILLED"], errors="coerce").sum():.0f} / '
         f'{pd.to_numeric(all_["COMPULSORY_TOTAL"], errors="coerce").sum():.0f}', ""),
        ("BOTH image and template done", int((all_["OVERALL"] == "BOTH DONE").sum()), ""),
    ], columns=["WHAT", "COUNT", "SHARE"])
    sheets = {"Summary": all_, "Image found": all_[found], "Image not found": all_[~found],
              "Template filled": all_[tfill], "Template not filled": all_[~tfill], "Totals": totals}
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp.xlsx")
    with pd.ExcelWriter(tmp, engine="openpyxl") as xw:
        for name, frame in sheets.items():
            frame.to_excel(xw, index=False, sheet_name=name)
            ws = xw.sheets[name]
            ws.freeze_panes = "A2"
            for col in ws.columns:
                width = max(len(str(c.value or "")) for c in list(col)[:100])
                ws.column_dimensions[col[0].column_letter].width = min(max(10, width + 2), 60)
    from storage.report import save_over
    path = save_over(tmp, path)
    log.info("status summary written: %s (%d product(s): %d image found, %d template filled)",
             path, len(all_), int(found.sum()), int(tfill.sum()))
    return path
