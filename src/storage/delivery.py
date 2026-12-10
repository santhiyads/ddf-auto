"""The delivery folder for the person who receives a run (user 2026-12-10): every product sorted by what it has.

delivery/<Template>_<date time>/
    DELIVERY_REPORT.xlsx        Summary (count per group), All products, one sheet per group
    <Template>_ALL.xlsx         the filled DDF template: every product of the delivery
    1_IMAGE_AND_FULL_TEMPLATE/      images/<ITEM or BARCODE>/ photos + <Template>.xlsx (these products' rows)
    2_IMAGE_AND_PARTIAL_TEMPLATE/   the same; empty compulsory cells are highlighted in the template
    3_IMAGE_ONLY/                   images only (no template row)
    4_FULL_TEMPLATE_ONLY/           <Template>.xlsx only (no photo)
    5_PARTIAL_TEMPLATE_ONLY/        <Template>.xlsx only, empty compulsory cells highlighted
    6_NO_IMAGE_NO_TEMPLATE/         products.xlsx: the pages to look at by hand
    <same name>.zip             the folder zipped (config.DELIVERY_ZIP)
Every group folder also has products.xlsx (its products, as in the report).

Image   = a saved photo (VERIFIED / LIKELY_MATCH; an uncertain one from images/review is marked PHOTO_TO_CHECK).
Full    = every compulsory template cell filled; partial = some filled; none = no template row.
Read only: output/, the cache and the input are never changed."""
import logging
import shutil
from copy import copy
from datetime import datetime
from pathlib import Path

import pandas as pd

import config
from storage.status_summary import product_rows

log = logging.getLogger(__name__)

# (folder, has image, template state)
GROUPS = [("1_IMAGE_AND_FULL_TEMPLATE", True, "full"),
          ("2_IMAGE_AND_PARTIAL_TEMPLATE", True, "partial"),
          ("3_IMAGE_ONLY", True, "none"),
          ("4_FULL_TEMPLATE_ONLY", False, "full"),
          ("5_PARTIAL_TEMPLATE_ONLY", False, "partial"),
          ("6_NO_IMAGE_NO_TEMPLATE", False, "none")]

REPORT_COLUMNS = ["PRODUCT_ID", "BARCODE", "ITEM_DESC", "TEMPLATE", "GROUP", "PHOTOS_SAVED", "PHOTO_TO_CHECK",
                  "TEMPLATE_FILLED_PCT", "COMPULSORY_FILLED", "COMPULSORY_TOTAL", "COMPULSORY_EMPTY",
                  "IMAGE_STATUS", "TEMPLATE_STATUS", "IMAGE_LINK", "SOURCE_PAGE", "PAGES_TO_CHECK",
                  "INFO_PAGE_LINKS"]


def template_state(row) -> str:
    """'full' (every compulsory cell), 'partial' (some) or 'none' (no template row / no template)."""
    if row["TEMPLATE_STATUS"] == "FILLED":
        return "full"
    filled = pd.to_numeric(row["COMPULSORY_FILLED"], errors="coerce")
    return "partial" if row["TEMPLATE_STATUS"].startswith("NOT FILLED (") and filled and filled > 0 else "none"


def group_of(row) -> str:
    has_image = str(row["IMAGE_STATUS"]).startswith("FOUND")
    state = template_state(row)
    return next(name for name, image, tstate in GROUPS if image == has_image and tstate == state)


def delivery_rows(df, cache, review_path=None) -> pd.DataFrame:
    """The status rows of every searched product, with its GROUP and template % filled."""
    rows = product_rows(df, cache, review_path)
    if rows.empty:
        return pd.DataFrame(columns=REPORT_COLUMNS)
    rows["GROUP"] = rows.apply(group_of, axis=1)
    rows["PHOTO_TO_CHECK"] = rows["IMAGE_STATUS"].str.startswith("FOUND - CHECK").map({True: "yes", False: ""})
    filled = pd.to_numeric(rows["COMPULSORY_FILLED"], errors="coerce")
    total = pd.to_numeric(rows["COMPULSORY_TOTAL"], errors="coerce")
    rows["TEMPLATE_FILLED_PCT"] = (100 * filled / total).round(0)
    return rows[REPORT_COLUMNS + ["IMAGE_FOLDER"]]


def _barcode(value) -> str:
    text = str(value if value is not None else "").strip()
    return text[:-2] if text.endswith(".0") else text


def copy_template_rows(template_name, barcodes, out_path) -> int:
    """A fresh copy of data/DDF_Templates/<Template>.xlsx with the rows of output/templates/<Template>.xlsx
    whose GTIN is in `barcodes` (values, highlight and notes copied). Returns the rows written."""
    import openpyxl
    from template_filling.template_file import normalize_text, read_template
    filled_path = Path(config.TEMPLATE_OUTPUT_DIR) / f"{template_name}.xlsx"
    blank_path = Path(config.DDF_TEMPLATES_DIR) / f"{template_name}.xlsx"
    if not filled_path.exists() or not blank_path.exists() or not barcodes:
        return 0
    tpl = read_template(template_name)
    gtin = next((c["index"] for c in tpl["columns"]
                 if normalize_text(c.get("header") or c["attribute"]) == "gtin"), None)
    if gtin is None:
        return 0
    src_wb = openpyxl.load_workbook(filled_path)
    src = src_wb.worksheets[0]
    out_wb = openpyxl.load_workbook(blank_path)
    out = out_wb.worksheets[0]
    first, written = tpl["first_data_row"], 0
    for r in range(first, src.max_row + 1):
        if _barcode(src.cell(r, gtin).value) not in barcodes:
            continue
        target = first + written
        for c in range(1, src.max_column + 1):
            cell, new = src.cell(r, c), out.cell(target, c)
            new.value = cell.value
            if cell.has_style:
                new.fill = copy(cell.fill)
            if cell.comment is not None:
                new.comment = copy(cell.comment)
        written += 1
    src_wb.close()
    if written:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_wb.save(out_path)
    out_wb.close()
    return written


def copy_photos(folder, target_dir) -> int:
    """Copy one product's photo folder into target_dir. Returns the files copied."""
    folder = Path(str(folder or ""))
    if not folder.is_dir():
        return 0
    dest = target_dir / folder.name
    shutil.copytree(folder, dest, dirs_exist_ok=True)
    return sum(1 for f in dest.iterdir() if f.is_file())


def _write_sheets(path, sheets: dict):
    with pd.ExcelWriter(path, engine="openpyxl") as xw:
        for name, frame in sheets.items():
            frame.to_excel(xw, index=False, sheet_name=name[:31])
            ws = xw.sheets[name[:31]]
            ws.freeze_panes = "A2"
            for col in ws.columns:
                width = max(len(str(c.value or "")) for c in list(col)[:100])
                ws.column_dimensions[col[0].column_letter].width = min(max(10, width + 2), 60)


def summary_table(rows) -> pd.DataFrame:
    n = len(rows) or 1
    lines = []
    for name, _image, _state in GROUPS:
        part = rows[rows["GROUP"] == name]
        pct = pd.to_numeric(part["TEMPLATE_FILLED_PCT"], errors="coerce").mean()
        lines.append((name, len(part), f"{100 * len(part) / n:.0f}%", "" if pd.isna(pct) else f"{pct:.0f}%",
                      int(pd.to_numeric(part["PHOTOS_SAVED"], errors="coerce").fillna(0).sum())))
    pct_all = pd.to_numeric(rows["TEMPLATE_FILLED_PCT"], errors="coerce").mean()
    lines.append(("ALL PRODUCTS", len(rows), "100%", "" if pd.isna(pct_all) else f"{pct_all:.0f}%",
                  int(pd.to_numeric(rows["PHOTOS_SAVED"], errors="coerce").fillna(0).sum())))
    return pd.DataFrame(lines, columns=["GROUP", "PRODUCTS", "SHARE", "AVERAGE TEMPLATE FILLED", "PHOTOS"])


def make_delivery(df, cache, name="Products", out_dir=None, review_path=None, zip_it=None) -> Path:
    """Build the delivery folder for the products of `df` (read_products frame). Returns the folder."""
    rows = delivery_rows(df, cache, review_path)
    stamp = datetime.now().strftime("%Y-%m-%d_%H%M")
    folder = Path(out_dir or config.DELIVERY_DIR) / f"{name}_{stamp}"
    folder.mkdir(parents=True, exist_ok=True)
    templates = sorted(t for t in rows["TEMPLATE"].unique() if t)
    for group, has_image, state in GROUPS:
        part = rows[rows["GROUP"] == group]
        gdir = folder / group                  # every group folder is made, an empty one too (user 2026-12-10)
        gdir.mkdir(exist_ok=True)
        _write_sheets(gdir / "products.xlsx", {"products": part[REPORT_COLUMNS]})
        if has_image:
            for photo_folder in part["IMAGE_FOLDER"]:
                copy_photos(photo_folder, gdir / "images")
        if state != "none":
            for template in templates:
                codes = {_barcode(b) for b in part.loc[part["TEMPLATE"] == template, "BARCODE"]}
                copy_template_rows(template, codes, gdir / f"{template}.xlsx")
        log.info("delivery: %-30s %d product(s)", group, len(part))
    with_template = {group for group, _image, state in GROUPS if state != "none"}
    for template in templates:
        codes = {_barcode(b) for b in rows.loc[(rows["TEMPLATE"] == template)
                                              & rows["GROUP"].isin(with_template), "BARCODE"]}
        copy_template_rows(template, codes, folder / f"{template}_ALL.xlsx")
    sheets = {"Summary": summary_table(rows), "All products": rows[REPORT_COLUMNS]}
    for group, _image, _state in GROUPS:
        sheets[group] = rows.loc[rows["GROUP"] == group, REPORT_COLUMNS]
    _write_sheets(folder / "DELIVERY_REPORT.xlsx", sheets)
    if config.DELIVERY_ZIP if zip_it is None else zip_it:
        archive = shutil.make_archive(str(folder), "zip", root_dir=folder.parent, base_dir=folder.name)
        log.info("delivery zip: %s", archive)
    log.info("delivery folder: %s (%d product(s))", folder, len(rows))
    return folder
