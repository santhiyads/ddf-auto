"""Read a DDF template (data/DDF_Templates/<name>.xlsx): its columns, which ones are compulsory
(coloured header cell), and how each column must be written (codes, units, fixed values).

A template describes itself. Row 2 holds the headers, row 3 the guidance for each column:
  'List of available choices can be found in "Gender" sheet.'   -> a code from that sheet
  'Please enter comma-separated list of values' IDs ...'          -> several codes, comma-separated
  'Available choices: d for Draft / l for Live'                   -> a short list (label -> letter)
  'Allowed values: 598 - Millimeters'                             -> a unit code
  'Allowed values: yes/no'                                        -> yes / no
  'ID of product category. Must be 5759 for every product.'      -> the category id
  'Name of the attached file.'                                    -> an image file name
Idea and the code-sheet binding come from the senior's tool (DDF_Template_Filling_Tool.zip,
template_codes.py); the 'NNN - Label' unit form is added here.

Reading a big template is slow (Watches.xlsx claims a million rows), so the result is cached as
JSON in cache/templates/ and read again only when the template file changes."""
import json
import re
import unicodedata
from functools import lru_cache
from pathlib import Path

import config

RED, YELLOW, GREEN = "FFFF0000", "FFFFFF00", "FF92D050"
_SHEET_REF = re.compile(r'"([^"]+)"\s*sheet', re.I)
_INLINE = re.compile(r"^\s*([A-Za-z0-9_-]+)\s+for\s+(.+?)\s*$")         # 'd for Draft'
_UNIT = re.compile(r"^\s*(\d+)\s*-\s*(.+?)\s*$")                         # '598 - Millimeters'
_CATEGORY = re.compile(r"Must be\s+(\d+)\s+for every product", re.I)


def norm(text) -> str:
    """Fold a label for comparison: accents, case, apostrophes, punctuation ('WOMENS' = "Women's")."""
    t = unicodedata.normalize("NFKD", str(text or ""))
    t = "".join(c for c in t if not unicodedata.combining(c)).lower().replace("'", "").replace("’", "")
    return " ".join(re.sub(r"[^a-z0-9]+", " ", t).split())


def attribute(header) -> str:
    """'[Details & Materials] Case Size Value (61 2106 v)' -> 'Case Size Value'."""
    h = re.sub(r"^\s*\[[^\]]*\]\s*", "", str(header or ""))
    return re.sub(r"\s*\([^)]*\)\s*$", "", h).strip()


def group(header) -> str:
    m = re.match(r"^\s*\[([^\]]*)\]", str(header or ""))
    return m.group(1).strip() if m else ""


def _read_sheet(ws) -> dict:
    """{label: code} from a lookup sheet [label, code], header row skipped."""
    out = {}
    for row in ws.iter_rows(min_row=2, values_only=True):
        if row and len(row) >= 2 and row[0] is not None and row[1] is not None:
            out[str(row[0]).strip()] = str(row[1]).strip()
    return out


def _parse_column(index, header, guide, fill, wb):
    col = {"index": index, "header": header, "attribute": attribute(header), "group": group(header),
           "colour": {RED: "red", YELLOW: "yellow", GREEN: "green"}.get(fill or "", ""),
           "required": fill in (RED, YELLOW, GREEN), "kind": "text", "codes": {}, "multi": False,
           "fixed": "", "guidance": guide}
    low = guide.lower()
    m = _CATEGORY.search(guide)
    if m:
        col.update(kind="fixed", fixed=m.group(1))
        return col
    if "name of the attached file" in low:
        col["kind"] = "image"
        return col
    col["multi"] = "comma-separated" in low and "ids" in low
    m = _SHEET_REF.search(guide)
    if m and m.group(1) in wb.sheetnames:
        col.update(kind="code", codes=_read_sheet(wb[m.group(1)]))
        return col
    if low.startswith("allowed values: yes/no"):
        col.update(kind="code", codes={"yes": "yes", "no": "no"})
        return col
    inline = {}
    for line in guide.splitlines()[1:]:
        mi, mu = _INLINE.match(line), _UNIT.match(line)
        if mi:
            inline[mi.group(2)] = mi.group(1)            # 'd for Draft' -> {'Draft': 'd'}
        elif mu:
            inline[mu.group(2)] = mu.group(1)            # '598 - Millimeters' -> {'Millimeters': '598'}
    if inline:
        col.update(kind="unit" if header.rstrip(")").endswith(" u") else "code", codes=inline)
        return col
    if header.rstrip(")").endswith(" v"):
        col["kind"] = "number"                          # the value half of a value + unit pair
    return col


def _parse(path: Path) -> dict:
    import openpyxl
    wb = openpyxl.load_workbook(path, data_only=True)     # not read-only: header colours are needed
    try:
        ws = wb.worksheets[0]
        head_row = int(getattr(config, "TEMPLATE_HEADER_ROW", 2))
        headers = [ws.cell(head_row, c).value for c in range(1, ws.max_column + 1)]
        columns, category = [], ""
        for i, h in enumerate(headers, start=1):
            if not h:
                continue
            cell = ws.cell(head_row, i)
            fill = cell.fill.fgColor.rgb if cell.fill and cell.fill.fill_type else ""
            guide = str(ws.cell(head_row + 1, i).value or "")
            col = _parse_column(i, str(h).strip(), guide, fill if isinstance(fill, str) else "", wb)
            if col["kind"] == "fixed" and norm(col["header"]) == "category":
                category = col["fixed"]
            columns.append(col)
        return {"name": path.stem, "version": str(ws.cell(1, 1).value or ""), "header_row": head_row,
                "first_data_row": head_row + 2, "category_id": category, "columns": columns}
    finally:
        wb.close()


@lru_cache(maxsize=None)
def read(name: str) -> dict:
    """The template's description, from the JSON cache when the template file has not changed."""
    path = Path(config.DDF_TEMPLATES_DIR) / f"{name}.xlsx"
    if not path.exists():
        raise FileNotFoundError(path)
    cache_dir = Path(config.CACHE_DIR) / "templates"
    cached = cache_dir / f"{name}.json"
    stamp = f"{path.stat().st_mtime_ns}-{path.stat().st_size}"
    if cached.exists():
        try:
            data = json.loads(cached.read_text(encoding="utf-8"))
            if data.get("_stamp") == stamp:
                return data
        except (ValueError, OSError):
            pass
    data = _parse(path)
    data["_stamp"] = stamp
    cache_dir.mkdir(parents=True, exist_ok=True)
    cached.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    return data


def required_columns(tpl: dict) -> list:
    return [c for c in tpl["columns"] if c["required"]]


def encode(col: dict, value) -> str:
    """The code a column wants for a label ('Women' -> '1415'), or '' when it can't be coded.
    Multi-value columns take 'a, b' -> '1,2'. A value that already is a code passes."""
    if value in (None, ""):
        return ""
    codes = col.get("codes") or {}
    if not codes:
        return str(value).strip()
    parts = [p.strip() for p in str(value).split(",")] if col.get("multi") else [str(value).strip()]
    folded = {norm(k): v for k, v in codes.items()}
    squashed = {norm(k).replace(" ", ""): v for k, v in codes.items()}
    values = set(codes.values())
    out = []
    for part in parts:
        if not part:
            continue
        code = (part if part in values else codes.get(part) or folded.get(norm(part))
                or squashed.get(norm(part).replace(" ", "")))
        if not code:
            return ""
        out.append(code)
    return ",".join(dict.fromkeys(out))


def labels(col: dict) -> list:
    return sorted((col.get("codes") or {}).keys())
