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

Reading a big template is slow (Watches.xlsx claims a million rows), so the result is cached as
JSON in cache/templates/ and read again only when the template file changes.

A column is a dict: index, header, attribute (the column's name), group, colour, required,
kind (text | code | unit | number | fixed | image), codes {label: code}, multi, fixed, guidance."""
import json
import re
import unicodedata
from functools import lru_cache
from pathlib import Path

import config

RED, YELLOW, GREEN = "FFFF0000", "FFFFFF00", "FF92D050"          # compulsory header colours
SHEET_REFERENCE = re.compile(r'"([^"]+)"\s*sheet', re.I)
INLINE_CHOICE = re.compile(r"^\s*([A-Za-z0-9_-]+)\s+for\s+(.+?)\s*$")     # 'd for Draft'
UNIT_CHOICE = re.compile(r"^\s*(\d+)\s*-\s*(.+?)\s*$")                    # '598 - Millimeters'
FIXED_CATEGORY = re.compile(r"Must be\s+(\d+)\s+for every product", re.I)


def normalize_text(text) -> str:
    """Fold a label for comparison: accents, case, apostrophes, punctuation ('WOMENS' = "Women's")."""
    t = unicodedata.normalize("NFKD", str(text or ""))
    t = "".join(c for c in t if not unicodedata.combining(c)).lower().replace("'", "").replace("’", "")
    return " ".join(re.sub(r"[^a-z0-9]+", " ", t).split())


def column_name_from_header(header) -> str:
    """'[Details & Materials] Case Size Value (61 2106 v)' -> 'Case Size Value'."""
    h = re.sub(r"^\s*\[[^\]]*\]\s*", "", str(header or ""))
    return re.sub(r"\s*\([^)]*\)\s*$", "", h).strip()


def column_group_from_header(header) -> str:
    """'[Details & Materials] Case Size Value (...)' -> 'Details & Materials'."""
    m = re.match(r"^\s*\[([^\]]*)\]", str(header or ""))
    return m.group(1).strip() if m else ""


def _read_code_sheet(sheet) -> dict:
    """{label: code} from a lookup sheet [label, code], header row skipped."""
    codes = {}
    for row in sheet.iter_rows(min_row=2, values_only=True):
        if row and len(row) >= 2 and row[0] is not None and row[1] is not None:
            codes[str(row[0]).strip()] = str(row[1]).strip()
    return codes


def _describe_column(index, header, guidance, header_colour, workbook) -> dict:
    """One column: what it is called, whether it is compulsory and how it must be written."""
    column = {"index": index, "header": header, "attribute": column_name_from_header(header),
              "group": column_group_from_header(header),
              "colour": {RED: "red", YELLOW: "yellow", GREEN: "green"}.get(header_colour or "", ""),
              "required": header_colour in (RED, YELLOW, GREEN), "kind": "text", "codes": {}, "multi": False,
              "fixed": "", "guidance": guidance}
    low = guidance.lower()
    m = FIXED_CATEGORY.search(guidance)
    if m:
        column.update(kind="fixed", fixed=m.group(1))
        return column
    if "name of the attached file" in low:
        column["kind"] = "image"
        return column
    column["multi"] = "comma-separated" in low and "ids" in low
    m = SHEET_REFERENCE.search(guidance)
    if m and m.group(1) in workbook.sheetnames:
        column.update(kind="code", codes=_read_code_sheet(workbook[m.group(1)]))
        return column
    if low.startswith("allowed values: yes/no"):
        column.update(kind="code", codes={"yes": "yes", "no": "no"})
        return column
    inline = {}
    for line in guidance.splitlines()[1:]:
        choice, unit = INLINE_CHOICE.match(line), UNIT_CHOICE.match(line)
        if choice:
            inline[choice.group(2)] = choice.group(1)        # 'd for Draft' -> {'Draft': 'd'}
        elif unit:
            inline[unit.group(2)] = unit.group(1)            # '598 - Millimeters' -> {'Millimeters': '598'}
    if inline:
        column.update(kind="unit" if header.rstrip(")").endswith(" u") else "code", codes=inline)
        return column
    if header.rstrip(")").endswith(" v"):
        column["kind"] = "number"                            # the value half of a value + unit pair
    return column


def _read_workbook(path: Path) -> dict:
    import openpyxl
    workbook = openpyxl.load_workbook(path, data_only=True)     # not read-only: header colours are needed
    try:
        sheet = workbook.worksheets[0]
        header_row = int(config.TEMPLATE_HEADER_ROW)
        headers = [sheet.cell(header_row, c).value for c in range(1, sheet.max_column + 1)]
        columns, category = [], ""
        for index, header in enumerate(headers, start=1):
            if not header:
                continue
            cell = sheet.cell(header_row, index)
            colour = cell.fill.fgColor.rgb if cell.fill and cell.fill.fill_type else ""
            guidance = str(sheet.cell(header_row + 1, index).value or "")
            column = _describe_column(index, str(header).strip(), guidance,
                                      colour if isinstance(colour, str) else "", workbook)
            if column["kind"] == "fixed" and normalize_text(column["header"]) == "category":
                category = column["fixed"]
            columns.append(column)
        return {"name": path.stem, "version": str(sheet.cell(1, 1).value or ""), "header_row": header_row,
                "first_data_row": header_row + 2, "category_id": category, "columns": columns}
    finally:
        workbook.close()


@lru_cache(maxsize=None)
def read_template(name: str) -> dict:
    """The template's description, from the JSON cache when the template file has not changed."""
    path = Path(config.DDF_TEMPLATES_DIR) / f"{name}.xlsx"
    if not path.exists():
        raise FileNotFoundError(path)
    cache_folder = Path(config.CACHE_DIR) / "templates"
    cached = cache_folder / f"{name}.json"
    stamp = f"{path.stat().st_mtime_ns}-{path.stat().st_size}"
    if cached.exists():
        try:
            data = json.loads(cached.read_text(encoding="utf-8"))
            if data.get("_stamp") == stamp:
                return _with_template_name(data, name)
        except (ValueError, OSError):
            pass
    data = _read_workbook(path)
    data["_stamp"] = stamp
    cache_folder.mkdir(parents=True, exist_ok=True)
    cached.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    return _with_template_name(data, name)


def _with_template_name(data, name) -> dict:
    """Each column knows its template (value_matching.library_labels reads the template's page labels)."""
    for column in data.get("columns") or []:
        column["template"] = name
    return data


def required_columns(template: dict) -> list:
    """The compulsory (coloured) columns."""
    return [c for c in template["columns"] if c["required"]]


def encode_value(column: dict, value) -> str:
    """The code a column wants for a label ('Women' -> '1415'), or '' when it can't be coded.
    Multi-value columns take 'a, b' -> '1,2'. A value that already is a code passes."""
    if value in (None, ""):
        return ""
    codes = column.get("codes") or {}
    if not codes:
        return str(value).strip()
    parts = [p.strip() for p in str(value).split(",")] if column.get("multi") else [str(value).strip()]
    folded = {normalize_text(k): v for k, v in codes.items()}
    squashed = {normalize_text(k).replace(" ", ""): v for k, v in codes.items()}
    known_codes = set(codes.values())
    out = []
    for part in parts:
        if not part:
            continue
        code = (part if part in known_codes else codes.get(part) or folded.get(normalize_text(part))
                or squashed.get(normalize_text(part).replace(" ", "")))
        if not code:
            return ""
        out.append(code)
    return ",".join(dict.fromkeys(out))


def allowed_labels(column: dict) -> list:
    """The labels a coded column accepts, sorted."""
    return sorted((column.get("codes") or {}).keys())
