"""Write filled templates and the review sheet.

output/templates/<Template>.xlsx   a copy of data/DDF_Templates/<Template>.xlsx (headers, guidance,
                                   code sheets and colours untouched) with one row per product from
                                   row 4, values written the way each column wants (codes, numbers)
output/template_review.xlsx        'Values': every compulsory cell of every product - value, code,
                                   source (URL / description / input), method (auto / desc / page /
                                   llm-local / llm-groq), or EMPTY; 'Coverage': filled share per template
The original template files are never changed."""
import logging
from collections import defaultdict
from pathlib import Path

import pandas as pd

import config
from storage.report import save_over
from template_filling import prompt_files
from template_filling.template_file import read_template, required_columns

log = logging.getLogger(__name__)


def clear_if_nothing_found(result) -> bool:
    """The last check before a row is written (every run path ends here): a product nothing was found for
    gets no row (template_filling/fill_product.clear_if_nothing_found)."""
    from template_filling.fill_product import clear_if_nothing_found as clear
    return clear(result) if "photo" in result or "info_pages" in result else bool(result.get("not_found"))


def write_template(name: str, rows: list, out_dir=None) -> Path:
    """rows: [{'values': {col index: value dict}}] in product order."""
    import openpyxl
    tpl = read_template(name)
    src = Path(config.DDF_TEMPLATES_DIR) / f"{name}.xlsx"
    out_dir = Path(out_dir or config.TEMPLATE_OUTPUT_DIR)
    out_dir.mkdir(parents=True, exist_ok=True)
    from openpyxl.comments import Comment
    from openpyxl.styles import PatternFill
    wb = openpyxl.load_workbook(src)
    ws = wb.worksheets[0]
    colour = config.TEMPLATE_HIGHLIGHT_EMPTY
    mark = PatternFill("solid", start_color=colour, end_color=colour) if colour else None
    # compulsory cells a person must finish; columns the template file marks 'never' (Product ID, front
    # face image - left empty like the DDF samples) are not highlighted
    required = [c["index"] for c in required_columns(tpl) if prompt_files.fill_mode(tpl, c) != "never"]
    r = tpl["first_data_row"]
    for row in rows:
        if clear_if_nothing_found(row):          # nothing of the product found: no row (fill_product.nothing_found)
            continue
        vals = {int(k): v for k, v in row["values"].items()}
        for idx, v in vals.items():
            ws.cell(r, idx, v.get("code") or v.get("value"))
        if mark is not None:
            # compulsory (coloured) cells nothing could fill: highlighted for the person who finishes it
            for idx in required:
                if idx not in vals:
                    cell = ws.cell(r, idx)
                    cell.fill = mark
                    cell.comment = Comment("Not found on a page of this exact product - please fill by hand "
                                           "(see output\\template_review.xlsx)", "Product Image Finder")
        r += 1
    path = out_dir / f"{name}.xlsx"
    tmp = path.with_suffix(".tmp.xlsx")
    wb.save(tmp)
    wb.close()
    return save_over(tmp, path)


def filled_by(v) -> str:
    """Who filled the cell: 'rules' (input / description / page facts), 'local <model>',
    'groq key N', 'gemini key N', '<model> (saved answer)', or '' (empty)."""
    if not v:
        return ""
    if str(v.get("method", "")).startswith("llm-"):
        return v.get("by") or v["method"][4:]
    return "rules"


def where_from(v, p) -> str:
    """The file or page a value came from, in words: the page URL, 'input file: ITEM_DESC', ..."""
    src, method = str(v.get("source", "")), v.get("method", "")
    if src.startswith("http"):
        return src
    return {"input": "input file (BARCODE / ITEM_DESC)", "description": "input file: ITEM_DESC",
            "config": "config.py setting", "template": "DDF template file",
            "image search": "image search: saved photo",
            "sources": "saved product pages (line not traced)"}.get(src, src or method)


def evidence(v, p) -> str:
    """What proves the value: the quoted page line / fact, or our description."""
    note = str(v.get("note", "") or "")
    if note:
        return note
    if v.get("method") == "desc":
        return p.get("ITEM_DESC", "")
    if v.get("method") == "page":
        return str(v.get("value", ""))[:150]
    return ""


def write_review(results: list, path=None) -> Path:
    """results: [{'product': p, 'template': name, 'values': {...}, 'missing': [...], 'notes': [...]}]"""
    path = Path(path or Path(config.OUTPUT_DIR) / "template_review.xlsx")
    rows, cover = [], defaultdict(lambda: [0, 0, 0, 0])
    for res in results:
        clear_if_nothing_found(res)
        p, name = res["product"], res["template"]
        tpl = read_template(name)
        for col in tpl["columns"]:
            v = res["values"].get(col["index"]) or res["values"].get(str(col["index"]))
            if not col["required"] and not v:
                continue                         # optional cells: listed only when filled
            rows.append({"PRODUCT_ID": p.get("ITEM", ""), "BARCODE": p.get("BARCODE", ""), "ITEM_DESC": p.get("ITEM_DESC", ""), "TEMPLATE": name,
                         "COLUMN": col["header"], "COLOUR": col["colour"] or "optional",
                         "VALUE": (v or {}).get("value", ""), "WRITTEN": (v or {}).get("code", ""),
                         "METHOD": (v or {}).get("method", "") or ("NOT FOUND" if res.get("not_found") else "EMPTY"),
                         "FILLED BY": filled_by(v),
                         "SOURCE (file / page)": where_from(v, p) if v else "",
                         "EVIDENCE": evidence(v, p) if v else ""})
            if col["required"]:
                cover[name][0] += 1
                cover[name][1] += bool(v)
            elif col["kind"] != "fixed":
                cover[name][3] += 1
        cover[name][2] += 1
    cov = pd.DataFrame([{"TEMPLATE": n, "PRODUCTS": c[2], "COMPULSORY CELLS": c[0], "FILLED": c[1],
                         "FILLED %": round(100 * c[1] / max(c[0], 1), 1), "OPTIONAL CELLS FILLED": c[3]}
                        for n, c in sorted(cover.items())])
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp.xlsx")
    with pd.ExcelWriter(tmp, engine="openpyxl") as xw:
        cov.to_excel(xw, index=False, sheet_name="Coverage")
        pd.DataFrame(rows).to_excel(xw, index=False, sheet_name="Values")
        for ws in xw.book.worksheets:
            ws.freeze_panes = "A2"
            for col in ws.columns:
                width = max(len(str(c.value or "")) for c in list(col)[:200])
                ws.column_dimensions[col[0].column_letter].width = min(max(10, width + 2), 60)
    return save_over(tmp, path)
