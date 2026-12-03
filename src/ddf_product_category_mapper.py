
r"""Dubai Duty Free product category mapper.

What it does
------------
1. Reads an input .xlsx workbook.
2. Maps each product to one of the DDF search categories (data/search_quries.py).
3. Checks the input template label first (then temporary_rules.TEMPLATE_ALIASES). If that does
   not match, applies conservative keyword rules to the product description.
4. With --use-llm, asks Ollama for the rest (cached in cache/cache.sqlite); products that
   still cannot be classified go to "Other Product Categories".
5. Creates a new workbook containing:
      - All Products: every input row plus mapping columns
      - Category Summary: product counts for every category + Other
      - Other Product Categories: only products that need review
      - One separate worksheet for each category

Install once:
    py -m pip install openpyxl XlsxWriter

Run:
    python src\ddf_product_category_mapper.py

Optional:
    python src\ddf_product_category_mapper.py --input "D:\\DDF\\ddf_input.xlsx" \
        --output "D:\\DDF\\ddf_input_categorized.xlsx"

The script keeps the original cell values and columns. It creates a new workbook,
so the original workbook's visual formatting is not copied.
"""

from __future__ import annotations

import argparse
import re
import sys
import unicodedata
from collections import Counter
from datetime import date, datetime, time
from pathlib import Path
from typing import Any, Iterable

try:
    from openpyxl import load_workbook
except ImportError as exc:
    raise SystemExit(
        "Missing dependency: openpyxl\n"
        "Install with: python -m pip install openpyxl"
    ) from exc

try:
    import xlsxwriter
except ImportError as exc:
    raise SystemExit(
        "Missing dependency: XlsxWriter\n"
        "Install with: python -m pip install XlsxWriter"
    ) from exc


# -----------------------------------------------------------------------------
# 1. THE DDF SEARCH CATEGORIES (one source of truth: src/search_queries/ddf_classify.py,
#    data/search_quries.py and temporary_rules.TEMPLATE_ALIASES)
# -----------------------------------------------------------------------------

ROOT = Path(__file__).resolve().parent.parent          # project root (this file is in src/)
sys.path[:0] = [str(ROOT), str(ROOT / "src")]
from search_queries import ddf_classify  # noqa: E402

DDF_SEARCH_CATEGORIES = ddf_classify.categories()
OTHER_CATEGORY = ddf_classify.OTHER
_LLM = None      # set by --use-llm
_CACHE = None

SOURCE_LABELS = {"template": "Template label", "alias": "Template alias",
                 "rule": "Product description rule", "llm": "Ollama", "other": "No category match"}



# -----------------------------------------------------------------------------
# 2. HEADER DETECTION
# -----------------------------------------------------------------------------

TEMPLATE_HEADER_CANDIDATES = (
    "Resolved DDF Template",
    "Template",
    "DDF Template",
    "Product Template",
    "Template Category",
)

DESCRIPTION_HEADER_CANDIDATES = (
    "ITEM_DESC",
    "Item Description",
    "Product Description",
    "Description",
    "Product Name",
    "Item Name",
)


# -----------------------------------------------------------------------------
# 3. CLASSIFICATION (see src/search_queries/ddf_classify.py)
# -----------------------------------------------------------------------------

def classify_product(template_value: Any, description: Any) -> tuple[str, str, str]:
    """Return (search_category, mapping_status, mapping_source)."""
    category, source = ddf_classify.classify(template_value, description, _LLM, _CACHE)
    status = "Needs review" if category == OTHER_CATEGORY else "Mapped"
    return category, status, SOURCE_LABELS[source]



# -----------------------------------------------------------------------------
# 5. INPUT EXCEL READING
# -----------------------------------------------------------------------------

def normalise_header(value: Any) -> str:
    return re.sub(r"[^a-z0-9]+", "", str(value or "").casefold())


def find_column(headers: list[Any], candidates: Iterable[str]) -> int | None:
    positions = {normalise_header(header): index for index, header in enumerate(headers)}
    for candidate in candidates:
        index = positions.get(normalise_header(candidate))
        if index is not None:
            return index
    return None


def is_blank_row(row: list[Any]) -> bool:
    return all(value is None or (isinstance(value, str) and not value.strip()) for value in row)


def read_input_excel(
    input_path: Path,
    sheet_name: str | None = None,
) -> tuple[list[Any], list[list[Any]], str]:
    """Read the input worksheet using openpyxl."""
    if not input_path.exists():
        raise FileNotFoundError(
            f"Input Excel file was not found: {input_path}"
        )

    workbook = load_workbook(
        filename=input_path,
        read_only=True,
        data_only=True,
    )

    try:
        if sheet_name:
            if sheet_name not in workbook.sheetnames:
                raise ValueError(
                    f"Sheet '{sheet_name}' was not found. "
                    f"Available sheets: {workbook.sheetnames}"
                )
            sheet = workbook[sheet_name]
        else:
            if not workbook.sheetnames:
                raise ValueError(
                    "The input workbook does not contain any worksheets."
                )
            sheet_name = workbook.sheetnames[0]
            sheet = workbook[sheet_name]

        raw_rows = [
            list(row)
            for row in sheet.iter_rows(values_only=True)
        ]

    finally:
        workbook.close()

    if not raw_rows:
        raise ValueError("The selected worksheet is empty.")

    # The first row is assumed to contain column headers.
    headers = list(raw_rows[0])

    if not any(str(value or "").strip() for value in headers):
        raise ValueError(
            "The first row does not appear to contain column headers."
        )

    data_rows: list[list[Any]] = []

    for raw_row in raw_rows[1:]:
        row = list(raw_row)

        if len(row) < len(headers):
            row.extend([None] * (len(headers) - len(row)))

        elif len(row) > len(headers):
            # Keep any populated cells extending beyond the header width.
            extra_count = len(row) - len(headers)

            headers.extend(
                [
                    f"Extra Column {i + 1}"
                    for i in range(extra_count)
                ]
            )

            for previous_row in data_rows:
                previous_row.extend([None] * extra_count)

        if not is_blank_row(row):
            data_rows.append(row[:len(headers)])

    return headers, data_rows, str(sheet_name)


# -----------------------------------------------------------------------------
# 6. EXCEL OUTPUT
# -----------------------------------------------------------------------------

def excel_safe_sheet_name(name: str, max_length: int = 31) -> str:
    cleaned = re.sub(r"[\\/*?:\[\]]", " ", name).strip().strip("'")
    return cleaned[:max_length] or "Category"


def write_excel_value(
    worksheet: Any,
    row: int,
    col: int,
    value: Any,
    formats: dict[str, Any],
) -> None:
    """Write typed Excel cell values while treating all strings as literal text."""
    if value is None:
        worksheet.write_blank(row, col, None, formats["body"])
    elif isinstance(value, bool):
        worksheet.write_boolean(row, col, value, formats["body"])
    elif isinstance(value, datetime):
        worksheet.write_datetime(row, col, value, formats["datetime"])
    elif isinstance(value, date):
        worksheet.write_datetime(
            row,
            col,
            datetime(value.year, value.month, value.day),
            formats["date"],
        )
    elif isinstance(value, time):
        # Preserve the time value as text to avoid timezone/format conversion surprises.
        worksheet.write_string(row, col, value.isoformat(), formats["body"])
    elif isinstance(value, (int, float)):
        worksheet.write_number(row, col, value, formats["body"])
    else:
        worksheet.write_string(row, col, str(value), formats["body"])


def set_sheet_layout(
    worksheet: Any,
    headers: list[Any],
    row_count: int,
    formats: dict[str, Any],
) -> None:
    worksheet.freeze_panes(1, 0)

    if headers:
        worksheet.autofilter(0, 0, max(row_count, 1), len(headers) - 1)

    worksheet.set_default_row(18)

    for index, header in enumerate(headers):
        name = str(header or "").casefold()

        if "desc" in name or "description" in name:
            width = 42
        elif "category" in name:
            width = 34
        elif "status" in name or "source" in name:
            width = 24
        elif "date" in name:
            width = 14
        elif "barcode" in name or name == "item":
            width = 19
        elif "template" in name:
            width = 27
        else:
            width = min(max(len(str(header or "")) + 3, 14), 25)

        worksheet.set_column(index, index, width)


def write_data_sheet(
    workbook: Any,
    sheet_name: str,
    headers: list[Any],
    rows: list[list[Any]],
    formats: dict[str, Any],
) -> None:
    worksheet = workbook.add_worksheet(excel_safe_sheet_name(sheet_name))

    worksheet.write_row(
        0,
        0,
        [str(header or "") for header in headers],
        formats["header"],
    )

    for row_index, row in enumerate(rows, start=1):
        for col_index, value in enumerate(row):
            write_excel_value(
                worksheet,
                row_index,
                col_index,
                value,
                formats,
            )

    set_sheet_layout(worksheet, headers, len(rows), formats)


def write_output_excel(
    output_path: Path,
    headers: list[Any],
    all_rows: list[list[Any]],
    category_rows: dict[str, list[list[Any]]],
) -> dict[str, str]:
    output_path.parent.mkdir(parents=True, exist_ok=True)

    output_headers = list(headers) + [
        "Search Category",
        "Category Mapping Status",
        "Category Mapping Source",
    ]

    with xlsxwriter.Workbook(
        str(output_path),
        {
            "strings_to_formulas": False,
            "strings_to_urls": False,
        },
    ) as output_workbook:
        formats = {
            "header": output_workbook.add_format(
                {
                    "bold": True,
                    "font_color": "#FFFFFF",
                    "bg_color": "#244062",
                    "border": 1,
                    "text_wrap": True,
                    "valign": "vcenter",
                }
            ),
            "body": output_workbook.add_format({"valign": "top"}),
            "datetime": output_workbook.add_format(
                {"num_format": "yyyy-mm-dd hh:mm"}
            ),
            "date": output_workbook.add_format(
                {"num_format": "yyyy-mm-dd"}
            ),
            "title": output_workbook.add_format(
                {
                    "bold": True,
                    "font_size": 14,
                    "font_color": "#FFFFFF",
                    "bg_color": "#244062",
                }
            ),
            "summary_header": output_workbook.add_format(
                {
                    "bold": True,
                    "font_color": "#FFFFFF",
                    "bg_color": "#244062",
                    "border": 1,
                }
            ),
        }

        # Main sheet: every input product, preserving original order and fields.
        write_data_sheet(
            output_workbook,
            "All Products",
            output_headers,
            all_rows,
            formats,
        )

        # Category-specific tabs. Prefixes keep worksheet names unique and ordered.
        category_sheet_names: dict[str, str] = {}

        for category_index, category in enumerate(
            DDF_SEARCH_CATEGORIES,
            start=1,
        ):
            sheet_name = excel_safe_sheet_name(
                f"{category_index:02d}_{category}"
            )

            category_sheet_names[category] = sheet_name

            write_data_sheet(
                output_workbook,
                sheet_name,
                output_headers,
                category_rows.get(category, []),
                formats,
            )

        # Separate fallback sheet, even if there are no unmatched products.
        other_sheet_name = "Other Product Categories"

        write_data_sheet(
            output_workbook,
            other_sheet_name,
            output_headers,
            category_rows.get(OTHER_CATEGORY, []),
            formats,
        )

        # Summary sheet: every dictionary category plus the fallback category.
        summary = output_workbook.add_worksheet("Category Summary")

        summary_headers = [
            "Search Category",
            "Product Count",
            "% of Total",
            "Worksheet",
        ]

        summary.write_row(
            0,
            0,
            summary_headers,
            formats["summary_header"],
        )

        total_products = len(all_rows)
        summary_rows: list[list[Any]] = []

        for category in list(DDF_SEARCH_CATEGORIES) + [OTHER_CATEGORY]:
            count = len(category_rows.get(category, []))
            sheet_name = category_sheet_names.get(
                category,
                other_sheet_name,
            )

            summary_rows.append(
                [
                    category,
                    count,
                    (count / total_products) if total_products else 0,
                    sheet_name,
                ]
            )

        percentage_format = output_workbook.add_format(
            {"num_format": "0.0%"}
        )

        for row_index, row in enumerate(summary_rows, start=1):
            summary.write_string(
                row_index,
                0,
                row[0],
                formats["body"],
            )

            summary.write_number(
                row_index,
                1,
                row[1],
                formats["body"],
            )

            summary.write_number(
                row_index,
                2,
                row[2],
                percentage_format,
            )

            summary.write_string(
                row_index,
                3,
                row[3],
                formats["body"],
            )

        summary.freeze_panes(1, 0)
        summary.autofilter(
            0,
            0,
            len(summary_rows),
            len(summary_headers) - 1,
        )

        summary.set_column("A:A", 39)
        summary.set_column("B:B", 16)
        summary.set_column("C:C", 14)
        summary.set_column("D:D", 32)

    return category_sheet_names


# -----------------------------------------------------------------------------
# 7. MAIN PROCESS
# -----------------------------------------------------------------------------

def run_mapper(
    input_path: Path,
    output_path: Path,
    sheet_name: str | None = None,
) -> None:

    headers, input_rows, used_sheet = read_input_excel(
        input_path,
        sheet_name,
    )

    template_index = find_column(
        headers,
        TEMPLATE_HEADER_CANDIDATES,
    )

    description_index = find_column(
        headers,
        DESCRIPTION_HEADER_CANDIDATES,
    )

    if template_index is None and description_index is None:
        raise ValueError(
            "Could not find a Template or product-description column. "
            f"Available columns: {headers}"
        )

    all_rows: list[list[Any]] = []

    category_rows: dict[str, list[list[Any]]] = {
        category: [] for category in DDF_SEARCH_CATEGORIES
    }

    category_rows[OTHER_CATEGORY] = []
    source_counts: Counter[str] = Counter()

    for input_row in input_rows:
        template_value = (
            input_row[template_index]
            if template_index is not None
            else None
        )

        description_value = (
            input_row[description_index]
            if description_index is not None
            else None
        )

        category, mapping_status, mapping_source = classify_product(
            template_value,
            description_value,
        )

        output_row = list(input_row) + [
            category,
            mapping_status,
            mapping_source,
        ]

        all_rows.append(output_row)
        category_rows[category].append(output_row)
        source_counts[mapping_source] += 1

    write_output_excel(
        output_path,
        headers,
        all_rows,
        category_rows,
    )

    other_count = len(category_rows[OTHER_CATEGORY])
    mapped_count = len(all_rows) - other_count

    print("\nDDF product categorisation completed")
    print("-----------------------------------")
    print(f"Input file       : {input_path}")
    print(f"Input worksheet  : {used_sheet}")
    print(f"Output file      : {output_path}")
    print(f"Products read    : {len(input_rows):,}")
    print(f"Mapped products  : {mapped_count:,}")
    print(f"Needs review     : {other_count:,}")

    print("\nMapping sources:")
    for source, count in source_counts.items():
        print(f"  {source:<26} {count:>8,}")

    print("\nCategory counts:")
    for category in list(DDF_SEARCH_CATEGORIES) + [OTHER_CATEGORY]:
        print(
            f"  {category:<43} "
            f"{len(category_rows[category]):>7,}"
        )


def main() -> None:
    script_dir = ROOT

    parser = argparse.ArgumentParser(
        description=(
            "Map Dubai Duty Free input products into "
            "the DDF search categories (data/search_quries.py)."
        )
    )

    parser.add_argument(
        "--input",
        default=str(script_dir / "input" / "ddf_input.xlsx"),
        help=(
            "Input Excel file. Default: input/ddf_input.xlsx."
        ),
    )

    parser.add_argument(
        "--output",
        default=str(script_dir / "output" / "ddf_input_categorized.xlsx"),
        help=(
            "Output Excel file. Default: output/ddf_input_categorized.xlsx."
        ),
    )

    parser.add_argument(
        "--sheet",
        default=None,
        help=(
            "Worksheet name. Default: first worksheet "
            "in the input workbook."
        ),
    )

    parser.add_argument(
        "--use-llm",
        action="store_true",
        help="ask Ollama for products the rules cannot place (cached)",
    )

    args = parser.parse_args()

    if args.use_llm:
        global _LLM, _CACHE
        from storage.cache import Cache
        from image_search.ollama import OllamaVision
        _LLM, _CACHE = OllamaVision(), Cache()

    try:
        run_mapper(
            Path(args.input),
            Path(args.output),
            args.sheet,
        )
    except Exception as exc:
        print(f"\nERROR: {exc}", file=sys.stderr)
        raise SystemExit(1) from exc


if __name__ == "__main__":
    main()
