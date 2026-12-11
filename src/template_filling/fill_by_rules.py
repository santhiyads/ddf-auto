"""Fill a product's template row by rules - no model. Cheapest source first:

  1. fill_known_columns      what we already know: GTIN, category id, status, brand, description,
                             barcode type, the maker's reference (Manufacturer SKU)
  2. fill_from_description   our own shop description: 'MQ' = men, 'BLKDL' = black dial, '41MM' = case
                             size, 'EDP 100ML', a wine's appellation -> region / country
  3. fill_from_pages         facts of the saved pages that are THIS product (page_facts.py checks it):
                             JSON-LD, spec tables, 'Key: Value' lines, the product description
  4. fill_from_page_titles   watch facts in a proven page's title, a jewellery piece's metal colour

fill_by_rules() runs them in that order. A value that can't be written the way the column wants is
not written: the column stays in 'missing' for the model step (fill_by_model.py)."""
import re
from pathlib import Path

from search_queries import item_shorthand
import config
from template_filling import client_values
from search_queries import barcode_numbers, brand_websites, item_description
import temporary_rules as rules
from template_filling.page_facts import product_page_records
from template_filling.template_file import encode_value, normalize_text, required_columns
from template_filling.text_checks import marketing_text
from template_filling.value_matching import (SKIPPED_COLUMN_KINDS, columns_to_fill, facts_for_column, is_written_column,
                                             fill_column_from_text, make_value)

MANUFACTURER_CODE_COLUMNS = ("manufacturer sku", "manufacturer part number", "mpn")
SIZE_COLUMNS = ("case size value", "size value", "display size value", "screen size value")
# never from our description: a scent word in a name ('MJ FRESH', 'PARADOXE FLORAL') is not a family
NOT_FROM_DESCRIPTION = ("target markets", "country of origin", "status", "barcode type", "fragrance family")


def fill_by_rules(product, template, saved_record=None, pages=()) -> dict:
    """{'values': {column index: value}, 'missing': [compulsory columns still empty], 'notes': [...]}"""
    values = fill_known_columns(product, template, saved_record)
    notes = []
    records = product_page_records(product, list(pages), notes)
    brand_column = next((c for c in template["columns"] if normalize_text(c["header"]) == "brand name"), None)
    if brand_column is not None:
        brand, source, note = brand_for_template(product, template, records)
        if brand:
            values[brand_column["index"]] = make_value(brand, source=source, note=note,
                                                       method="page" if source.startswith("http") else "auto")
    fill_from_description(product, template, values)
    fill_brand_rules(product, template, values, "country")            # the client's rule: before pages
    fill_from_pages(product, template, records, values)
    fill_from_page_titles(product, template, records, values)
    fill_brand_rules(product, template, values, "gender")             # only when no page states it
    # the client's wording (client_values.txt); this product's own page TITLES may make a short value exact
    # ('Quartz' + 'Everett Three-Hand Watch' -> Quartz Three-Hand). Not descriptions: a shop's text about the
    # brand's history ('flyback chronograph') made a Longines quartz a 'Quartz Chronograph' (2026-12-10)
    about = " | ".join(str(r.get("title") or "") for r in records if isinstance(r, dict))
    notes = list(notes) + client_values.apply(template, values, about)
    missing = [c for c in required_columns(template) if c["index"] not in values]
    result = {"values": values, "missing": missing, "notes": notes}
    fill_colour_from_material(template, result)
    return result


def use_client_options(template, values):
    """A coded cell holding an option the client never uses gets the one they use
    (temporary_rules.CLIENT_OPTION: Case Material Steel -> Stainless Steel)."""
    for column in template["columns"]:
        wanted = rules.CLIENT_OPTION.get(normalize_text(column["attribute"]), {})
        cell = values.get(column["index"])
        if not wanted or not isinstance(cell, dict):
            continue
        new = wanted.get(normalize_text(cell.get("value", "")))
        code = encode_value(column, new) if new else ""
        if code:
            cell["value"], cell["code"] = new, code
            cell["note"] = (cell.get("note", "") + " | client option (src/watch_rules.py CLIENT_OPTION)").strip(" |")


def fill_colour_from_material(template, result):
    """The client's options (use_client_options), then an empty colour cell from its material cell
    (temporary_rules.COLOUR_FROM_MATERIAL: steel bracelet -> Strap Color Silver). Run after every step that
    may fill the material (rules, models, online)."""
    by_name = {normalize_text(c["attribute"]): c for c in template["columns"]}
    values = result["values"]
    use_client_options(template, values)
    for colour_name, (material_name, colours) in rules.COLOUR_FROM_MATERIAL.items():
        colour, material = by_name.get(colour_name), by_name.get(material_name)
        if not colour or not material or colour["index"] in values or material["index"] not in values:
            continue
        new = colours.get(normalize_text(values[material["index"]].get("value", "")))
        if new:
            values[colour["index"]] = make_value(new, source=f"rule: {material['attribute']} "
                                                 f"{values[material['index']]['value']}",
                                                 method="rule-colour-from-material",
                                                 note="written rule (src/watch_rules.py COLOUR_FROM_MATERIAL)")
    if "missing" in result:
        result["missing"] = [c for c in result["missing"] if c["index"] not in values]


def fill_brand_rules(product, template, values, which):
    """From the client's delivered records:
    'country' = the brand's headquarters country, every template but wine (rules.country_from_brand);
    'gender'  = the model-code prefix (Fossil ES -> Women's), watches only (WATCH_BRAND_RULE_TEMPLATES)."""
    if which == "country" and not rules.country_from_brand(template.get("name")):
        return
    if which == "gender" and template.get("name") not in rules.WATCH_BRAND_RULE_TEMPLATES:
        return
    brand_column = next((c for c in template["columns"] if normalize_text(c["header"]) == "brand name"), None)
    brand = (values.get(brand_column["index"], {}).get("value") if brand_column else "") \
        or item_shorthand.search_brand(product.get("ITEM_DESC", "")) or ""
    for column in template["columns"]:
        name = normalize_text(column["attribute"])
        if column["index"] in values:
            continue
        if which == "country" and name == "country of origin":
            label, code = rules.country_label_and_code(column, rules.brand_country(brand))
            if code:
                values[column["index"]] = make_value(label, code, "brand rule", "rule",
                                                     note=f"{brand}: the brand's headquarters country (client rule)")
        elif which == "gender" and name == "gender":
            label = rules.gender_from_code(brand, item_description.model_codes(product.get("ITEM_DESC", "")))
            code = encode_value(column, label) if label else ""
            if code:
                values[column["index"]] = make_value(label, code, "brand rule", "rule",
                                                     note=f"{brand} model-code prefix (client rule)")


# ---------------------------------------------------------------- 1. what we already know
def fill_known_columns(product, template, saved_record=None) -> dict:
    """{column index: value} for the columns we can fill without reading any page."""
    saved_record = saved_record or {}
    values = {}
    description, barcode = product.get("ITEM_DESC", ""), str(product.get("BARCODE", "")).strip()
    for column in template["columns"]:
        header = normalize_text(column["header"])
        index = column["index"]
        if column["kind"] == "fixed":
            values[index] = make_value(column["fixed"], source="template", method="auto")
        elif header == "product id" and config.TEMPLATE_PRODUCT_ID_FROM_ITEM:
            item = _item_id(product)
            if item and item.lower() not in ("nan", "none") and item != barcode:   # ITEM = the shop's product id
                values[index] = make_value(item, source="input (ITEM)", method="auto")
        elif normalize_text(column["attribute"]) in MANUFACTURER_CODE_COLUMNS and item_description.model_codes(description):
            # the maker's reference is the model code in our description ('129768'), never a shop's
            # own SKU ('5700008129768' on salvadori.it)
            values[index] = make_value(item_description.model_codes(description)[0], source="description",
                                       method="desc", note=description)
        elif header == "gtin" and barcode:
            values[index] = make_value(barcode, source="input", method="auto")
        elif header == "status":
            label = config.TEMPLATE_STATUS
            values[index] = make_value(label, encode_value(column, label), "config", "auto")
        elif header == "brand name":
            brand = item_shorthand.search_brand(description) or item_description.brand_of(description)
            if brand:
                values[index] = make_value(brand.title() if brand.isupper() else brand, source="input", method="auto")
        elif header == "description" and description:
            values[index] = make_value(description, source="input", method="auto")
        elif header == "target markets":
            market = config.TEMPLATE_TARGET_MARKETS
            code = encode_value(column, market) if market else ""
            if code:
                values[index] = make_value(market, code, "config", "auto")
        elif header == "barcode type":
            # Excel drops the leading 0 of a UPC-A: 91661148750 is 091661148750 (check digit verified)
            full = barcode_numbers.search_barcode(barcode) if barcode.isdigit() else ""
            label = rules.BARCODE_TYPE_BY_LENGTH.get(len(full)) if full else None
            code = encode_value(column, label) if label else ""
            if code:
                values[index] = make_value(label, code, "input", "auto")
        elif header == "front face image" and saved_record.get("IMAGE_PATH") and config.TEMPLATE_FRONT_IMAGE_NAME:
            values[index] = make_value(Path(saved_record["IMAGE_PATH"]).name, source="image search", method="auto")
    return values


def _item_id(product) -> str:
    item = str(product.get("ITEM") or "").strip()
    if item.endswith(".0") and item[:-2].isdigit():
        item = item[:-2]
    return item


# ---------------------------------------------------------------- 2. our own description
def description_in_words(product) -> str:
    """Our description in words: shorthand expanded for its category ('MQ BLKDL' -> 'men black dial'),
    glued watch words split ('BLKLTHRSTRP' -> 'black leather strap')."""
    from search_queries import category_search, ddf_classify
    description = product.get("ITEM_DESC", "")
    category = product.get("DDF_CATEGORY") or ddf_classify.OTHER
    raw = rules.watch_words_of_description(description) if rules.is_watch_product(product) else description
    cleaned = item_description.clean_description(description) or description
    return (category_search.expand_shorthand(category, cleaned) + " | "
            + category_search.expand_shorthand(category, raw))


def fill_from_description(product, template, values):
    """Columns our own description answers (no web): gender, sizes, colours, materials, model ..."""
    text = description_in_words(product)
    description = product.get("ITEM_DESC", "")
    wine = rules.is_wine(product, template)
    perfume = rules.is_perfume_product(product, template)
    for column in columns_to_fill(template):
        if column["index"] in values or column["kind"] in SKIPPED_COLUMN_KINDS:
            continue
        name = normalize_text(column["attribute"])
        codes = column.get("codes") or {}
        if perfume and name in rules.PERFUME_DESCRIPTION_COLUMNS:
            _fill_perfume_column(column, name, description, values)
        elif name == "country of origin" and wine:
            # a wine's appellation is a legal place name of one country: 'PAUILLAC' -> France
            country, code = rules.country_label_and_code(column, rules.wine_region_country(text))
            if code:
                values[column["index"]] = make_value(country, code, "description", "desc",
                                                     note="appellation in the description")
        elif name in ("region", "sub region") and wine and column["kind"] == "text":
            found = rules.wine_appellation(text)
            if found:
                value = found[1][0] if name == "region" else found[1][1]
                if value:
                    values[column["index"]] = make_value(value, source="description", method="desc",
                                                         note=f"appellation in the description: {found[0]}")
        elif column["kind"] == "code" and name not in NOT_FROM_DESCRIPTION:
            # yes/no columns are never read from a name ('NO 5' is not 'no'); huge optional lists
            # (1000 grape names) only for the compulsory columns
            if set(codes) <= {"yes", "no"} or (not column["required"] and len(codes) > 80):
                continue
            if name in rules.MATERIAL_FROM_DESCRIPTION_COLUMNS:     # 'Yellow Gold' in a name is a colour
                fill_column_from_text(column, rules.description_for_material(text), "description", "desc",
                                      template, values)
            else:
                fill_column_from_text(column, text, "description", "desc", template, values)
        elif name in SIZE_COLUMNS:
            if name.startswith("size"):
                # a perfume's glued size: 'EDP150ML' -> 'EDP 150ML' (src/perfume_rules.py)
                size = item_description.size_info(rules.perfume_words(description) if perfume else description)
                if size:
                    fill_column_from_text(column, f"{size['size']}{size['unit']}", "description", "desc",
                                          template, values)
            else:
                fill_column_from_text(column, text, "description", "desc", template, values)
        elif name == "model number":
            model_codes = item_description.model_codes(description)
            if model_codes:
                values[column["index"]] = make_value(model_codes[0], source="description", method="desc")
        elif name in rules.WATCH_DESCRIPTION_COLUMNS:
            words = rules.description_for_material(text) if name in rules.MATERIAL_FROM_DESCRIPTION_COLUMNS else text
            value = rules.watch_value_from_description(name, words, description)
            if value:
                values[column["index"]] = make_value(value, source="description", method="desc")
    return values


def _fill_perfume_column(column, name, description, values):
    """Fragrance Type / Gender of a perfume from its description (src/perfume_rules.py, GENDER_WORDS);
    nothing written when the description does not name it (the pages and the model may still)."""
    if name == "fragrance type":
        label = rules.fragrance_type_from_description(description)
    else:
        said = rules.gender_from_text(description)
        label = {"men": "Men's", "women": "Women's", "unisex": "Unisex"}.get(said, "")
    code = encode_value(column, label) if label else ""
    if code:
        values[column["index"]] = make_value(label, code, "description", "desc",
                                             note="written rule (src/perfume_rules.py)")


# ---------------------------------------------------------------- 3. the pages of this product
def fill_from_pages(product, template, records, values):
    """Fill empty columns (compulsory, then optional) from the facts of the pages that are this product."""
    wine = rules.is_wine(product, template)
    for page in records:
        url = page.get("url", "")
        for column in columns_to_fill(template):
            if column["index"] in values or column["kind"] in SKIPPED_COLUMN_KINDS:
                continue
            name = normalize_text(column["attribute"])
            if is_written_column(column):
                continue                              # written last by write_marketing, never copied
            if name == "product marketing":
                text = marketing_text(page["description"])
                if text:
                    values[column["index"]] = make_value(text, source=url, method="page")
                continue
            if name == "country of origin":
                if rules.country_from_brand(template.get("name")):
                    continue                           # the brand's headquarters, never a page's 'Made in'
                said, note = rules.origin_from_page(page, wine)
                country, code = rules.country_label_and_code(column, said)
                if code:
                    values[column["index"]] = make_value(country, code, url, "page", note=note)
                continue
            for label, value in facts_for_column(column, page["facts"]):
                if re.search(r"\b(?:unrecognized|unrecognised|unknown|other languages?)\b", normalize_text(label)):
                    continue                           # 'Unrecognized ingredients: sucre, lait ...'
                if column["kind"] == "text":           # 'Farbe: rot' -> Red
                    english = rules.FACT_VALUE_WORDS.get(normalize_text(value))
                    value = english.title() if english else value
                if fill_column_from_text(column, value, url, "page", template, values, fact=True):
                    values[column["index"]]["note"] = f"{label}: {value}"[:160]
                    break
            if column["index"] not in values and name == "gender":
                gender = rules.gender_from_text(page["title"])     # 'Chopard Ladies Tuberose ...', 'pour Homme'
                if gender:
                    fill_column_from_text(column, gender, url, "page", template, values)
    return values


# ---------------------------------------------------------------- 4. page titles, metal colour
def fill_from_page_titles(product, template, records, values):
    """Columns still empty, from what the proven pages' titles say ('... Dial Black Stainless Steel
    Band'), and a jewellery piece's metal colour ('Metal: 18K Rose Gold', RG in the description)."""
    columns = {normalize_text(c["attribute"]): c for c in columns_to_fill(template)
               if c["kind"] not in SKIPPED_COLUMN_KINDS}
    for page in records:
        # the title first, then the start of the page description - the note names the one used
        for where, text in (("page title", page.get("title", "")),
                            ("page description", page.get("description", "")[:200])):
            for name, value in rules.watch_facts_from_title(text).items():
                column = columns.get(name)
                if column is not None and column["index"] not in values:
                    if fill_column_from_text(column, value, page.get("url", ""), "page", template, values, fact=True):
                        values[column["index"]]["note"] = f"{where}: {text[:160]}"
    _fill_metal_colour(product, template, records, values, columns)


def _fill_metal_colour(product, template, records, values, columns):
    column = columns.get("color") or columns.get("metal color") or columns.get("metal colour")
    if column is None or column["index"] in values \
            or normalize_text(template.get("name", "")) not in rules.METAL_COLOUR_TEMPLATES:
        return
    for page in records:                               # 'Metal: 18K Rose Gold'
        for label, value in page.get("facts", []):
            if "metal" in normalize_text(label):
                colour = rules.metal_colour_in(value)
                if colour and fill_column_from_text(column, colour, page.get("url", ""), "page", template,
                                                    values, fact=True):
                    values[column["index"]]["note"] = f"{label}: {value}"[:160]
                    return
    colour = rules.metal_colour_from_description(product.get("ITEM_DESC", ""))
    if colour and fill_column_from_text(column, colour, "input file: ITEM_DESC", "desc", template, values, fact=True):
        values[column["index"]]["note"] = product.get("ITEM_DESC", "")


# ---------------------------------------------------------------- the brand column
def brand_for_template(product, template, records=()) -> tuple:
    """(brand, source, note) for the brand column.
    1. a page of this product names the brand in full and every word of it is in our description
       ('Chateau Lafite Rothschild' for 'CHATEAU LAFITE ROTHSCHILD PAUILLAC 2022 750ML');
    2. a known brand of the description (search name, multi-word brand, trusted shop);
    3. a wine: the estate's name = our description up to its appellation, year, size, grape or
       classification ('LES CARRUADES DE LAFITE PAUILLAC 2017' -> Les Carruades de Lafite), never
       just 'Chateau'."""
    description = item_description.dejunk(product.get("ITEM_DESC", ""))
    base = item_shorthand.search_brand(description) or item_description.brand_of(description)
    brand_words = normalize_text(base).split()
    description_words = set(normalize_text(description).split())
    for page in records:
        for label, value in page.get("facts", []):
            words = normalize_text(value).split()
            if (normalize_text(label) in rules.BRAND_LABELS and len(brand_words) < len(words) <= 6
                    and words[:len(brand_words)] == brand_words and set(words) <= description_words):
                return " ".join(str(value).split()), page.get("url", ""), f"{label}: {value}"
    known = {k.upper() for k in list(config.TRUSTED_DOMAINS) + list(rules.MULTIWORD_BRANDS)
             + list(rules.BRAND_SEARCH_NAMES)}
    try:
        known |= {k.upper() for k in brand_websites.official_sites()}
    except Exception:                                   # the sites file is optional
        pass
    if rules.is_wine(product, template) and item_description.brand_of(description).upper() not in known:
        name = rules.wine_name(description, template)
        if name:
            return name, "input", "wine name from the description"
    if base:
        return (base.title() if base.isupper() else base), "input", ""
    return "", "", ""
