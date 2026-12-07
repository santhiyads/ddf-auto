import logging
from pathlib import Path

import pandas as pd
from openpyxl.utils import get_column_letter

import config

log = logging.getLogger(__name__)
RESULT_COLS = ["IMAGE_PATH", "SOURCE_PAGE", "IMAGE_URL", "SOURCE_NAME", "MATCH_SCORE",
               "VERIFICATION_STATUS", "MATCH_REASON", "SEARCH_ENGINE", "PROCESSING_STATUS",
               "WIDTH", "HEIGHT", "LOW_RES", "TRUSTED_SOURCE", "QUERY_USED", "URL_LLM_VERDICT",
               "VISION_CONF", "IMAGE_FOLDER", "IMAGE_COUNT", "LOW_RES_LINKS", "ALSO_USED_BY"]


def save_over(tmp, path):
    """Move the finished temp file over `path`. When `path` is open in Excel (Windows refuses), save
    it next to it as '<name>_<time>.xlsx' instead of losing the run's result; returns the path used."""
    from datetime import datetime
    try:
        tmp.replace(path)
        return path
    except PermissionError:
        other = path.with_name(f"{path.stem}_{datetime.now():%H%M%S}{path.suffix}")
        tmp.replace(other)
        log.warning("%s is open (Excel?) - written as %s instead; close it and run again", path.name, other.name)
        return other


def empty_record(processing_status="PENDING", status="NOT_FOUND", reason=""):
    r = {c: "" for c in RESULT_COLS}
    r.update(VERIFICATION_STATUS=status, PROCESSING_STATUS=processing_status, MATCH_REASON=reason)
    return r


def _shared_images(cache):
    """product key -> other product keys that received the same image (allowed, e.g. sizes)."""
    out = {}
    for users in cache.hash_users().values():
        if len(users) > 1:
            for u in users:
                out[u] = ", ".join(sorted(x for x in users if x != u))
    return out


def write_report(df: pd.DataFrame, cache, path=config.OUTPUT_FILE):
    recs = cache.all_products()
    shared = _shared_images(cache)
    rows = []
    for _, row in df.iterrows():
        key = row["_KEY"]
        rec = {**empty_record(), **(recs.get(key) or {})}
        if row["_DUP"]:
            rec = {**rec, "PROCESSING_STATUS": "DUPLICATE_BARCODE (see first occurrence)"}
        elif not row["_VALID"] and not recs.get(key):
            rec = empty_record("SKIPPED_MISSING_DATA", "NOT_FOUND", "BARCODE and ITEM_DESC missing")
        elif (not recs.get(key) and "DDF_TEMPLATE" in row and not row["DDF_TEMPLATE"]
              and config.ONLY_WITH_TEMPLATE):
            rec = empty_record("NO_TEMPLATE", "NOT_FOUND",
                               f"no DDF template file for Template '{row.get('Template', '')}'"
                               if str(row.get("Template", "") or "").strip() else
                               "no DDF template fits the description (no Template label in the input)")
        rec["ALSO_USED_BY"] = shared.get(key, "")
        if isinstance(rec.get("LOW_RES_LINKS"), list):   # small photos not saved (HD only): their links
            rec["LOW_RES_LINKS"] = " | ".join(rec["LOW_RES_LINKS"])
        tops = [] if row["_DUP"] else top_links(rec.get("LINKS", []))
        for i in range(TOP_N):
            rec[f"TOP_LINK_{i + 1}"] = tops[i] if i < len(tops) else ""
        rows.append(rec)
    original = df.drop(columns=["_DUP", "_VALID", "_KEY"])
    top_cols = [f"TOP_LINK_{i + 1}" for i in range(TOP_N)]
    out = pd.concat([original.reset_index(drop=True),
                     pd.DataFrame(rows, columns=RESULT_COLS[:2] + top_cols + RESULT_COLS[2:])], axis=1)
    out = out.rename(columns=HEADERS)

    # Sheet 2: every link collected per product and what happened to it
    link_rows = []
    for _, row in df[~df["_DUP"]].iterrows():
        for lk in (recs.get(row["_KEY"]) or {}).get("LINKS", []):
            link_rows.append({"BARCODE": row["BARCODE"], "ITEM": row["ITEM"],
                              "ITEM_DESC": row["ITEM_DESC"], **{c: lk.get(c, "") for c in LINK_COLS}})
    links = pd.DataFrame(link_rows, columns=["BARCODE", "ITEM", "ITEM_DESC"] + LINK_COLS)
    details, images = product_details(df, recs, rows)

    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp.xlsx")
    with pd.ExcelWriter(tmp, engine="openpyxl") as xw:
        for name, frame in (("Results", out), ("Product details", details), ("Images", images), ("Links", links)):
            frame.to_excel(xw, index=False, sheet_name=name)
            _format(xw.sheets[name], frame)
    path = save_over(tmp, path)
    log.info("Excel report written: %s (%d rows, %d links)", path, len(out), len(links))


LINK_COLS = ["RANK", "URL", "TITLE", "ENGINE", "SCORE", "TRUSTED", "LLM_VERDICT", "OUTCOME",
             "IMAGES_FOUND", "DETAIL"]
HEADERS = {"SOURCE_PAGE": "SOURCE_LINK"}       # report header for the product page the image came from
TOP_N = 5                                      # TOP_LINK_1..5: best source pages, for later reference
DETAIL_COLS = ["PRODUCT_ID", "BARCODE", "ITEM_DESC", "TEMPLATE", "VERIFICATION_STATUS", "PROCESSING_STATUS",
               "MATCH_REASON", "SEARCH_ENGINE", "QUERY_USED", "SOURCE_LINK", "SOURCE_NAME", "TRUSTED_SOURCE",
               *(f"TOP_LINK_{i + 1}" for i in range(TOP_N)),
               "LINKS_FOUND", "PAGES_OPENED", "IMAGES_FOUND_ON_PAGE", "IMAGES_SAVED", "MAIN_IMAGE_SIZE",
               "LOW_RES", "MATCH_SCORE", "IMAGE_FOLDER", "IMAGE_PATH", "IMAGE_URL", "ALSO_USED_BY"]
IMAGE_COLS = ["PRODUCT_ID", "BARCODE", "ITEM_DESC", "VERIFICATION_STATUS", "NO", "FILE", "MAIN", "WIDTH",
              "HEIGHT", "SIZE_KB", "FILE_PATH", "IMAGE_URL", "SOURCE_LINK"]


def product_details(df, recs, rows):
    """'Product details': one row per product the image search has worked on (not the whole input):
    ids, status, why, where from, top 5 links, how many links / pages / images, sizes.
    'Images': one row per saved photo (file, main or not, width x height, KB, where it came from)."""
    det, img = [], []
    for (_, row), rec in zip(df.iterrows(), rows):
        if row["_DUP"] or not recs.get(row["_KEY"]):
            continue
        lks = rec.get("LINKS") or []
        opened = [lk for lk in lks if str(lk.get("OUTCOME", "")).startswith(("opened", "WINNER"))]
        files = rec.get("GALLERY_FILES") or []
        w, h = rec.get("WIDTH") or "", rec.get("HEIGHT") or ""
        det.append({**{c: rec.get(c, "") for c in DETAIL_COLS},
                    "PRODUCT_ID": row.get("ITEM", ""), "BARCODE": row.get("BARCODE", ""),
                    "ITEM_DESC": row.get("ITEM_DESC", ""), "TEMPLATE": row.get("DDF_TEMPLATE", "") or row.get("Template", ""),
                    "SOURCE_LINK": rec.get("SOURCE_PAGE", ""), "LINKS_FOUND": len(lks), "PAGES_OPENED": len(opened),
                    "IMAGES_SAVED": rec.get("IMAGE_COUNT", "") or len(files),
                    "MAIN_IMAGE_SIZE": f"{w}x{h}" if w and h else ""})
        folder = rec.get("IMAGE_FOLDER", "")
        for n, f in enumerate(files, 1):
            img.append({"PRODUCT_ID": row.get("ITEM", ""), "BARCODE": row.get("BARCODE", ""),
                        "ITEM_DESC": row.get("ITEM_DESC", ""), "VERIFICATION_STATUS": rec.get("VERIFICATION_STATUS", ""),
                        "NO": n, "FILE": f.get("file", ""), "MAIN": "YES" if f.get("main") else "",
                        "WIDTH": f.get("width", ""), "HEIGHT": f.get("height", ""), "SIZE_KB": f.get("kb", ""), "FORMAT": f.get("format", ""),
                        "FILE_PATH": str(Path(folder) / f["file"]) if folder and f.get("file") else "",
                        "IMAGE_URL": f.get("url", ""), "SOURCE_LINK": rec.get("SOURCE_PAGE", "")})
    return pd.DataFrame(det, columns=DETAIL_COLS), pd.DataFrame(img, columns=IMAGE_COLS)
TOP_BLOCKED_MIN_SCORE = 0.5                    # a page we could not open still counts if it matched this well
CLICKABLE = {"SOURCE_LINK", "IMAGE_URL", "IMAGE_PATH", "IMAGE_FOLDER", "URL", "FILE_PATH",
             *(f"TOP_LINK_{i + 1}" for i in range(TOP_N))}


def top_links(links: list) -> list:
    """Best source pages of one product, for future reference: the winning page first, then
    pages that were opened and showed the product, then the remaining links by score.
    Junk sites and links rejected as 'not this product' are left out."""
    def bucket(lk):
        o = str(lk.get("OUTCOME", ""))
        if o.startswith("WINNER"):
            return 0
        if o.startswith("opened: best image"):
            return 1
        if o.startswith("opened") and "not this product" not in o:
            return 2
        if o.startswith(("page could not be fetched", "skipped: site keeps")) \
                and float(lk.get("SCORE") or 0) >= TOP_BLOCKED_MIN_SCORE:
            return 2        # strong match on a site that blocks us: worth opening by hand
        if o.startswith("not opened"):
            return 3
        return None                              # dropped / rejected / weak unreadable pages
    good = [lk for lk in links if bucket(lk) is not None and lk.get("URL")]
    good.sort(key=lambda lk: (bucket(lk), -float(lk.get("SCORE") or 0), lk.get("RANK", 0)))
    out = []
    for lk in good:
        if lk["URL"] not in out:
            out.append(lk["URL"])
    return out[:TOP_N]


def _format(ws, frame):
    for i, col in enumerate(frame.columns, 1):
        letter = get_column_letter(i)
        lens = frame[col].astype(str).str.len()
        width = min(60, max(12, int(lens.quantile(0.9)) + 2 if len(lens) else 12))
        ws.column_dimensions[letter].width = width
        if col in ("BARCODE", "ITEM", "PRODUCT_ID"):
            for cell in ws[letter][1:]:
                cell.number_format = "@"
        if col in CLICKABLE:                     # click: web page / image online / saved file
            for cell in ws[letter][1:]:
                v = str(cell.value or "")
                if v.startswith(("http://", "https://")) or (len(v) > 2 and v[1] == ":"):
                    cell.hyperlink = v if v.startswith("http") else "file:///" + v.replace("\\", "/")
                    cell.style = "Hyperlink"
    ws.freeze_panes = "A2"
