"""Turn a piece of text into a template value the column accepts.

    code column    'Men's'            -> label 'Men' -> code from the template's sheet
    number + unit  '42 mm'            -> 42 in the value column, 'Millimeters' code in its unit column
    text column    'Bordeaux, France' -> 'Bordeaux'

A value that can't be written the way the column wants is NOT written (nothing invalid, nothing guessed).
Every value is a dict made by make_value(): value, code, source, method, note."""
import re

import config
import temporary_rules as rules
from template_filling import prompt_files
from template_filling.template_file import encode_value, normalize_text, required_columns
from template_filling.text_checks import clean_spaces, is_latin_text, is_product_prose, is_shop_text

SKIPPED_COLUMN_KINDS = ("image", "fixed", "unit")    # never filled from text (units go with their number)
CONTACT_GROUPS = ("customer service information", "distributors and importers information")


def make_value(value, code="", source="", method="", note="") -> dict:
    """A filled cell: what it says, what is written (the code), where it came from and how."""
    return {"value": str(value), "code": str(code if code != "" else value), "source": source,
            "method": method, "note": note}


def columns_to_fill(template) -> list:
    """The columns to fill: the compulsory (coloured) ones, then - with TEMPLATE_FILL_OPTIONAL - the
    optional ones that describe the product (not our business data, packaging or contacts:
    TEMPLATE_OPTIONAL_SKIP)."""
    columns = [c for c in required_columns(template) if prompt_files.fill_mode(template, c) != "never"]
    if config.TEMPLATE_FILL_OPTIONAL:
        skip = re.compile(rules.TEMPLATE_OPTIONAL_SKIP)
        columns += [c for c in template["columns"] if not c["required"] and c["kind"] not in ("image", "fixed")
                    and not skip.search(normalize_text(c["attribute"]))
                    and normalize_text(c["group"]) not in CONTACT_GROUPS
                    and prompt_files.fill_mode(template, c) != "never"]
    return columns


def column_synonyms(column) -> list:
    """The column's name and the page labels that mean it (TEMPLATE_FIELD_SYNONYMS), folded."""
    name = normalize_text(column["attribute"]).replace(" value", "").replace(" unit", "")
    extra = rules.TEMPLATE_FIELD_SYNONYMS.get(name, [])
    words = [name, name.replace("color", "colour")] + [normalize_text(x) for x in extra]
    words += library_labels(column)                     # the user's web research: labels pages use for it
    return list(dict.fromkeys(w for w in words if w))


def library_labels(column) -> list:
    """The page labels the user's prompt library found for this column of its template (prompt_folder)."""
    from openpyxl.utils import get_column_letter
    from template_filling import prompt_folder
    template, index = column.get("template"), column.get("index")
    if not template or not isinstance(index, int) or index < 1:
        return []
    labels = prompt_folder.website_labels(template).get(f"@{get_column_letter(index)}", ())
    # a 'label' that is one of the column's own options ('Unisex', 'Full rim', 'for men') is a value, not a label
    options = {re.sub(r"s\b", "", normalize_text(x)) for x in column.get("codes") or {}}
    return [x for x in labels if re.sub(r"s\b", "", x) not in options and not x.startswith("for ")]


def labels_named_in(text, column, many=False) -> list:
    """The code labels of `column` named in `text`, longest first (word match; 'Men's' finds 'men').
    One label, or with `many` every label found ('cabernet franc, merlot' -> both), each part of
    the text used once."""
    t = " " + re.sub(r"s\b", "", normalize_text(text)) + " "
    found = []
    for label in sorted(column.get("codes") or {}, key=lambda x: -len(x)):
        folded = re.sub(r"s\b", "", normalize_text(label))
        if folded and f" {folded} " in t:
            found.append(label)
            if not many:
                break
            t = t.replace(f" {folded} ", " | ")
    return found


def label_for_short_value(value, column, template) -> str:
    """The one label a short page value means when the label only adds the column's own words:
    'Red' -> 'Red Wine' (Wine Type), 'Rose' -> 'Rose Wine'. '' when none or several."""
    value_words = set(re.sub(r"s\b", "", rules.translate_foreign_words(value)).split())
    if not value_words or len(value_words) > 3:
        return ""
    generic = set(normalize_text(column["attribute"]).split()) | set(normalize_text(template.get("name", "")).split())
    hits = []
    for label in column.get("codes") or {}:
        label_words = set(re.sub(r"s\b", "", normalize_text(label)).split())
        if value_words <= label_words and (label_words - value_words) <= {re.sub(r"s\b", "", g) for g in generic}:
            hits.append(label)
    return hits[0] if len(hits) == 1 else ""


def is_body_word(label, text) -> bool:
    """'medium' in 'medium to full-bodied' is the body of a wine, not its style (sweetness)."""
    return bool(re.search(rf"\b{re.escape(normalize_text(label))} (?:to [a-z]+ )?(?:bod(?:y|ied)|weight)\b",
                          normalize_text(text)))


# a number range with a unit: '38-39mm', '38 to 39 mm' - the first number must stand alone, so the
# digits of a model code ('BI5000-87L') never count as a range
RANGE = re.compile(r"(?<![A-Za-z0-9.,])\d+(?:[.,]\d+)?\s*(?:mm|cm|ml|g|%)?\s*(?:-|–|—|to)\s*"
                   r"\d+(?:[.,]\d+)?\s*(?:%|mm|cm|ml|cl|l|g|kg|oz|in|inch|atm|bar|m)\b", re.I)


# a list of dimensions: 'Case Size (L× W× H): 42.5 × 28.5 × 6.7 mm' - which one is the size is a guess
# ('6 x 75cl' is a pack of bottles, so two numbers are not enough: length x width x height)
DIMENSIONS = re.compile(r"\d(?:[.,]\d+)?\s*(?:mm|cm)?\s*[x×*]\s*\d+(?:[.,]\d+)?\s*(?:mm|cm)?\s*[x×*]\s*\d", re.I)


def is_number_range(text) -> bool:
    """'Case Size: 38-39mm' / '38 to 39 mm' names a range, and '42.5 × 28.5 × 6.7 mm' a list of
    dimensions - not one value: never written (a guess)."""
    return bool(RANGE.search(str(text or "")) or DIMENSIONS.search(str(text or "")))


def number_and_unit(text):
    """('42', 'mm') from '42 mm' / '42MM' / '13,5 %' / '12.5 Percent', else (None, None).
    A range gives (None, None)."""
    if is_number_range(text):
        return None, None
    # the number stands alone: '87L' in the model code 'BI5000-87L' is not 87 litres
    m = re.search(r"(?<![A-Za-z0-9.,-])(\d+(?:[.,]\d+)?)\s*(?:(%|percent\b|per\s+cent\b|pct\b)|(mm|cm|ml|cl|l|g|kg|oz|fl\.?\s*oz|gb|tb|mb|meters?|metres?|mtrs?|mt|m|in|inch|atm|bar|ft|feet|\")\b)",
                  text or "", re.I)
    if not m:
        return None, None
    unit = "%" if m.group(2) else m.group(3).lower().replace(" ", "").replace("fl.oz", "oz").replace("floz", "oz")
    unit = {"\"": "in", "inch": "in", "feet": "ft", "meter": "m", "meters": "m", "metre": "m", "metres": "m",
            "mt": "m", "mtr": "m", "mtrs": "m"}.get(unit, unit)
    return m.group(1).replace(",", "."), unit


def converted_unit(column_name, number, unit):
    """(number, unit) in the unit the client writes for this column (temporary_rules.UNIT_CONVERSIONS):
    water resistance '5', 'atm' -> '50', 'm'. Other columns are returned unchanged."""
    target = rules.UNIT_CONVERSIONS.get(column_name, {}).get(unit)
    if not target:
        return number, unit
    new_unit, factor = target
    value = float(number) * factor
    return (str(int(value)) if value == int(value) else f"{value:g}"), new_unit


def unit_label_and_code(unit_column, unit):
    """(label, code) of a unit in the column's unit sheet, else (None, '')."""
    for label in rules.UNIT_LABELS.get(unit, []):
        code = encode_value(unit_column, label)
        if code:
            return label, code
    return None, ""


def fill_column_from_text(column, text, source, method, template, out, fact=False) -> bool:
    """Try to fill `column` (and its unit partner) from free text. True when filled.
    fact=True: `text` is a page fact's value - foreign words are translated ('rot' -> red), a short
    value may name a label without the column's own words ('Red' -> 'Red Wine'), and a long value
    (prose) never gives a code."""
    kind = column["kind"]
    if kind == "code":
        return _fill_code_column(column, text, source, method, template, out, fact)
    if kind == "number":
        return _fill_number_column(column, text, source, method, template, out)
    if kind == "text" and text:
        return _fill_text_column(column, text, source, method, out)
    return False


def _fill_code_column(column, text, source, method, template, out, fact) -> bool:
    if fact and len(str(text).split()) > 10:
        return False
    many = bool(column.get("multi"))
    labels = labels_named_in(text, column, many)
    if not labels and fact:
        labels = labels_named_in(rules.translate_foreign_words(text), column, many)
        if not labels:
            one = label_for_short_value(text, column, template)
            labels = [one] if one else []
    labels = [label for label in labels if not is_body_word(label, text)]
    if labels:
        code = encode_value(column, ", ".join(labels)) if many else encode_value(column, labels[0])
        if code:
            out[column["index"]] = make_value(", ".join(labels), code, source, method)
            return True
    return False


def _fill_number_column(column, text, source, method, template, out) -> bool:
    name = normalize_text(column["attribute"]).replace(" value", "")
    unit_column = next((c for c in template["columns"] if c["kind"] == "unit"
                        and normalize_text(c["attribute"]).replace(" unit", "") == name), None)
    number, unit = number_and_unit(text)
    if number is None:
        return False
    number, unit = converted_unit(name, number, unit)
    if unit_column is not None:
        label, code = unit_label_and_code(unit_column, unit)
        if not code:
            return False
        out[unit_column["index"]] = make_value(label, code, source, method)
    out[column["index"]] = make_value(number, source=source, method=method)
    return True


def _fill_text_column(column, text, source, method, out) -> bool:
    name = normalize_text(column["attribute"])
    if is_shop_text(text) or not is_latin_text(text):
        return False
    if ("color" in name or "colour" in name) and len(str(text).split()) > 4:
        return False                  # 'Dense and imposing. Dark... RED' is a tasting note, not a colour
    if colour_problem(name, text):
        return False                  # 'Dial: Crystal Glass' is the glass, not the dial colour
    if finish_problem(name, text):
        return False                  # 'Silver-tone stainless steel' is no case finish
    if name in ("region", "sub region", "subregion"):
        if rules.is_wine_classification_only(text):
            return False                          # 'Appellation: AOP (AOC)' names no region
        parts = [x.strip() for x in str(text).split(",")]
        countries = {normalize_text(k) for k in rules.WINE_REGION_COUNTRY} | {"usa", "us", "united states"}
        if len(parts) > 1 and normalize_text(parts[-1]) in countries:
            text = ", ".join(parts[:-1])          # 'Bordeaux, France' -> 'Bordeaux'
    long_text = is_long_text_column(column)
    if name == "ingredients":
        if len(re.findall(r"[A-Za-z]+", str(text))) < 3:
            return False
    elif long_text and not is_product_prose(text):
        return False
    out[column["index"]] = make_value(clean_spaces(text, 1500 if long_text else 200), source=source, method=method)
    return True


def colour_problem(name, text) -> str:
    """Why `text` can't go in the colour column `name` ('' = it can): it must name a colour and no
    material ('Crystal Glass', 'Silver-tone stainless steel' are not colours)."""
    if name not in rules.COLOUR_CHECKED_COLUMNS:
        return ""
    if not rules.is_colour_value(text):
        return f"'{text}' is not a colour"
    if rules.names_a_material(text):
        return f"'{text}' names a material, not only a colour"
    return ""


def finish_problem(name, text) -> str:
    """Why `text` can't go in the finish column `name` ('' = it can): it must name a surface finish
    ('Brushed, Polished'), not a colour + material ('Silver-tone stainless steel')."""
    if name not in rules.FINISH_CHECKED_COLUMNS or rules.is_finish_value(text):
        return ""
    return f"'{text}' is not a finish (polished, brushed, matte ...)"


def is_written_column(column) -> bool:
    """A column only the marketing writer fills (config.WRITTEN_COLUMNS, while config.MARKETING_WRITER is on):
    never copied from a page or asked from a model in the other steps."""
    return bool(config.MARKETING_WRITER) and normalize_text(column["attribute"]) in config.WRITTEN_COLUMNS


def is_long_text_column(column) -> bool:
    """Marketing / tasting notes / ingredients (TEMPLATE_LLM_GROQ_ONLY): long free text."""
    return normalize_text(column["attribute"]) in [normalize_text(x) for x in rules.TEMPLATE_LLM_GROQ_ONLY]


LABEL_QUALIFIERS = {"color", "colour", "material", "size", "width", "length", "type", "shape", "finish",
                    "diameter", "thickness", "weight", "style"}


def facts_for_column(column, facts) -> list:
    """The page facts whose label names this column, best first: the label IS the column's name or
    a synonym (in synonym order), then labels that start or end with one ('Case diameter' for
    'diameter') - but not long headings that merely end with a word ('A Legendary Vertical
    Tasting: Vintages 1998-2021' is not a tasting note)."""
    synonyms = column_synonyms(column)
    facts = [(k, v) for k, v in facts if not rules.is_shop_market_fact(k, v)]   # 'Country: US' = the shop's market
    exact, loose = [], []
    for synonym in synonyms:
        exact += [(k, v) for k, v in facts if normalize_text(k) == synonym and (k, v) not in exact]
    for label, value in facts:
        folded = normalize_text(label)
        if (label, value) in exact:
            continue
        for synonym in synonyms:
            # the extra words must not name ANOTHER property: 'Strap Color' is not 'Strap' (material)
            extra = set(folded.split()) - set(synonym.split()) - set(normalize_text(column["attribute"]).split())
            if extra & LABEL_QUALIFIERS:
                continue
            if len(folded.split()) <= len(synonym.split()) + 2 and (
                    folded.startswith(synonym + " ") or folded.endswith(" " + synonym)):
                loose.append((label, value))
                break
    return exact + loose


def fact_for_column(column, facts):
    """The best page fact for this column, or None."""
    found = facts_for_column(column, facts)
    return found[0] if found else None
