"""Fill a product's row of its DDF template - the compulsory (coloured) columns first.

Cheapest source first; every value keeps where it came from (shown in the review sheet):
  1. auto      what we already know: GTIN, category id, status, brand, description, barcode type,
               the saved front image file name
  2. desc      our own shop description: 'MQ' = men, 'BLKDL' = black dial, '41MM' = case size,
               'SSBRC' = stainless steel bracelet, 'EDP 100ML' ...
  3. page      the product pages saved by the image search (JSON-LD product data, spec tables,
               'Key: Value' lines, the product description) - only pages that are THIS product
               (page_evidence: no other barcode / vintage / size / sibling model)
  4. llm       (template_llm.py) a model reads the saved facts, only for columns still empty
A value that can't be written the way the column wants (a code from its sheet, a number + unit)
is not written: it is listed in the review instead. Nothing is guessed."""
import json
import logging
import re

from bs4 import BeautifulSoup

import categories
import config
import fuzzy
import query_builder as Q
import template_reader as T

log = logging.getLogger(__name__)

_BARCODE_TYPE = {12: "UPC-A", 13: "EAN-13", 8: "EAN-8", 14: "ITF-14"}
_UNIT_LABELS = {"ml": ["Milliliter", "Millilitre", "ml"], "cl": ["Centiliter", "Centilitre"],
                "l": ["Liter", "Litre"], "g": ["Gram", "Grams", "g"], "kg": ["Kilogram"],
                "oz": ["Fluid Ounce", "Ounce", "oz"], "mm": ["Millimeters", "Millimetres", "Millimeter"],
                "cm": ["centimeters", "Centimeters"], "m": ["Meters", "meters"], "in": ["Inch", "inches"],
                "gb": ["Gigabyte"], "tb": ["Terabyte"], "mb": ["Megabyte"], "%": ["Percent", "%"],
                "atm": ["Atmospheres", "Atmosphere"], "bar": ["Bar", "Bars"], "ft": ["Feet", "Foot"]}
# page labels that name the brand / producer
_BRAND_LABELS = ("brand", "marke", "marque", "marca", "producer", "produttore", "erzeuger", "winery", "weingut",
                 "manufacturer", "hersteller")


def _val(value, code="", source="", method="", note=""):
    return {"value": str(value), "code": str(code if code != "" else value), "source": source,
            "method": method, "note": note}


def fill_columns(tpl) -> list:
    """The columns to fill: the compulsory (coloured) ones, then - with TEMPLATE_FILL_OPTIONAL - the
    optional ones that describe the product (not our business data, packaging or contacts:
    TEMPLATE_OPTIONAL_SKIP)."""
    import template_prompts as TP
    cols = [c for c in T.required_columns(tpl) if TP.fill_mode(tpl, c) != "never"]
    if getattr(config, "TEMPLATE_FILL_OPTIONAL", False):
        skip = re.compile(getattr(config, "TEMPLATE_OPTIONAL_SKIP", r"$^"))
        groups = ("customer service information", "distributors and importers information")
        cols += [c for c in tpl["columns"] if not c["required"] and c["kind"] not in ("image", "fixed")
                 and not skip.search(T.norm(c["attribute"])) and T.norm(c["group"]) not in groups
                 and TP.fill_mode(tpl, c) != "never"]
    return cols


def translate(text) -> str:
    """Folded text with foreign value words in English ('rot' -> 'red', 'trocken' -> 'dry')."""
    t = T.norm(text)
    for k, v in sorted(getattr(config, "FACT_VALUE_WORDS", {}).items(), key=lambda kv: -len(kv[0])):
        t = re.sub(rf"\b{re.escape(k)}\b", v, t)
    return t


def is_wine(p, tpl=None) -> bool:
    """A wine-like product: its template has a Region column (Wine)."""
    tpl = tpl or (T.read(p["DDF_TEMPLATE"]) if p.get("DDF_TEMPLATE") else None)
    return bool(tpl) and any(T.norm(c["attribute"]) == "region" for c in tpl["columns"])


def _rx_any(patterns, text) -> list:
    return [rx for rx in patterns if re.search(rx, text)]


def wine_conflict(desc, page_text) -> str:
    """Why a wine page (title + URL) is another wine than our description, else ''.
    A second wine (Chapelle d'Ausone for Chateau Ausone - or the other way round) or another bottle
    (double magnum for a 750 ml)."""
    d, t = T.norm(Q.dejunk(desc)), T.norm(page_text)
    for rx in getattr(config, "WINE_IDENTITY_WORDS", []):
        if bool(re.search(rx, d)) != bool(re.search(rx, t)):
            return "another wine (second wine)"
    if [rx for rx in _rx_any(getattr(config, "WINE_OTHER_BOTTLE_WORDS", []), t) if not re.search(rx, d)]:
        return "another bottle size"
    return ""


def region_country(text) -> str:
    """The country of a wine region / appellation named in the text ('PAUILLAC' -> France), else ''."""
    t = " " + T.norm(text) + " "
    for country, names in getattr(config, "WINE_REGION_COUNTRY", {}).items():
        if any(f" {n} " in t for n in names):
            return country
    return ""


def appellation(text):
    """(name, (region, sub region)) of the longest wine appellation named in the text, else None."""
    t = " " + T.norm(text) + " "
    table = getattr(config, "WINE_APPELLATION_REGION", {})
    for name in sorted(table, key=len, reverse=True):
        if f" {name} " in t:
            return name, table[name]
    return None


def country_code(col, name):
    """(sheet label, code) of a country as a page writes it ('USA', 'Frankreich'), else ('', '')."""
    if not name:
        return "", ""
    n = T.norm(name)
    for cand in (name, getattr(config, "ORIGIN_WORDS", {}).get(n), getattr(config, "COUNTRY_ALIASES", {}).get(n)):
        if cand:
            alias = getattr(config, "COUNTRY_ALIASES", {}).get(T.norm(cand), cand)
            for c in (cand, alias):
                code = T.encode(col, c)
                if code:
                    return c, code
    return "", ""


def country_in_text(text, col=None) -> str:
    """The country a text states: a country word ('France', 'French', 'Frankreich', 'Swiss Made') or
    a wine region of one country. '' when none. With `col`, the names of its Country sheet count too."""
    t = " " + T.norm(text) + " "
    for label in sorted((col or {}).get("codes") or {}, key=len, reverse=True):
        n = T.norm(label)
        if len(n) > 3 and f" {n} " in t:
            return label
    for w, c in sorted(getattr(config, "ORIGIN_WORDS", {}).items(), key=lambda kv: -len(kv[0])):
        if f" {w} " in t:
            return c
    for w, c in getattr(config, "COUNTRY_ALIASES", {}).items():
        if len(w) > 2 and f" {w} " in t:
            return c
    return region_country(text)


# ---------------------------------------------------------------- 1. auto-fill
def autofill(p, tpl, rec=None) -> dict:
    """{column index: value} for the columns we can fill without reading any page."""
    from pathlib import Path
    rec = rec or {}
    out = {}
    desc, bc = p.get("ITEM_DESC", ""), str(p.get("BARCODE", "")).strip()
    for col in tpl["columns"]:
        h = T.norm(col["header"])
        if col["kind"] == "fixed":
            out[col["index"]] = _val(col["fixed"], source="template", method="auto")
        elif h == "product id" and getattr(config, "TEMPLATE_PRODUCT_ID_FROM_ITEM", True):
            item = str(p.get("ITEM") or "").strip()
            if item.endswith(".0") and item[:-2].isdigit():
                item = item[:-2]
            if item and item.lower() not in ("nan", "none") and item != bc:   # ITEM = the shop's product id
                out[col["index"]] = _val(item, source="input (ITEM)", method="auto")
        elif T.norm(col["attribute"]) in ("manufacturer sku", "manufacturer part number", "mpn") \
                and Q.model_codes(desc):
            # the maker's reference is the model code in our description ('129768'), never a shop's
            # own SKU ('5700008129768' on salvadori.it)
            out[col["index"]] = _val(Q.model_codes(desc)[0], source="description", method="desc", note=desc)
        elif h == "gtin" and bc:
            out[col["index"]] = _val(bc, source="input", method="auto")
        elif h == "status":
            label = getattr(config, "TEMPLATE_STATUS", "Draft")
            out[col["index"]] = _val(label, T.encode(col, label), "config", "auto")
        elif h == "brand name":
            brand = categories.search_brand(desc) or Q.brand_of(desc)
            if brand:
                out[col["index"]] = _val(brand.title() if brand.isupper() else brand, source="input", method="auto")
        elif h == "description" and desc:
            out[col["index"]] = _val(desc, source="input", method="auto")
        elif h == "target markets":
            tm = getattr(config, "TEMPLATE_TARGET_MARKETS", "")
            code = T.encode(col, tm) if tm else ""
            if code:
                out[col["index"]] = _val(tm, code, "config", "auto")
        elif h == "barcode type":
            label = _BARCODE_TYPE.get(len(bc)) if bc.isdigit() else None
            code = T.encode(col, label) if label else ""
            if code:
                out[col["index"]] = _val(label, code, "input", "auto")
        elif h == "front face image" and rec.get("IMAGE_PATH") and getattr(config, "TEMPLATE_FRONT_IMAGE_NAME", False):
            out[col["index"]] = _val(Path(rec["IMAGE_PATH"]).name, source="image search", method="auto")
    return out


# ---------------------------------------------------------------- facts: label -> value
def _clean_text(s, limit=600):
    return " ".join(str(s or "").split())[:limit]


def page_facts(html, url="") -> dict:
    """{'facts': [(label, value)], 'description': str, 'title': str} from one product page:
    JSON-LD Product fields + additionalProperty, spec tables (th/td, dt/dd), 'Key: Value' lines."""
    from image_extractor import _product_cards, parse_html
    soup = parse_html(html)                  # shared with page_ok / page_evidence (read-only)
    facts, desc_parts = [], []
    for card in _product_cards(soup):
        for k in ("brand", "color", "material", "size", "weight", "gtin13", "gtin", "sku", "mpn", "model",
                  "countryOfOrigin", "gender", "category", "pattern"):
            v = card.get(k)
            if isinstance(v, dict):
                v = v.get("name") or v.get("value")
            if isinstance(v, (str, int, float)) and str(v).strip():
                facts.append((k, _clean_text(v)))
        for prop in card.get("additionalProperty") or []:
            if isinstance(prop, dict) and prop.get("name") and prop.get("value") not in (None, ""):
                facts.append((_clean_text(prop["name"], 80), _clean_text(prop["value"])))
        if isinstance(card.get("description"), str):
            desc_parts.append(card["description"])
    for row in soup.find_all("tr"):
        cells = row.find_all(["th", "td"])
        if len(cells) == 2:
            k, v = cells[0].get_text(" ", strip=True), cells[1].get_text(" ", strip=True)
            if 1 < len(k) <= 60 and v and len(v) <= 300:
                facts.append((k, v))
    for dl in soup.find_all("dl"):
        for dt in dl.find_all("dt"):
            dd = dt.find_next_sibling("dd")
            if dd:
                k, v = dt.get_text(" ", strip=True), dd.get_text(" ", strip=True)
                if 1 < len(k) <= 60 and v and len(v) <= 300:
                    facts.append((k, v))
    for el in soup.find_all(["li", "p", "span", "div"]):
        if el.find(["li", "p", "div", "table"]):
            continue
        t = el.get_text(" ", strip=True)
        m = re.match(r"^([A-Za-z][A-Za-z /&()\-]{1,40}?)\s*[:：]\s*(.{1,200})$", t)
        if m:
            facts.append((m.group(1).strip(), m.group(2).strip()))
    for m in soup.find_all("meta", attrs={"property": "og:description"}) + soup.find_all("meta", attrs={"name": "description"}):
        if m.get("content"):
            desc_parts.append(m["content"])
    title = soup.title.get_text(" ", strip=True) if soup.title else ""
    # descriptions that are really fact lists: 'Movement: Quartz • Swiss Made • Water Resistant: 30M'
    for d in desc_parts:
        for piece in re.split(r"\s*[•·|;]\s*|\s+-\s+", BeautifulSoup(str(d), "html.parser").get_text(" ")):
            m = re.match(r"^([A-Za-z][A-Za-z /&()\-]{1,40}?)\s*[:：]\s*(.{1,120})$", piece.strip())
            if m:
                facts.append((m.group(1).strip(), m.group(2).strip()))
    seen, uniq = set(), []
    for k, v in facts:
        key = (T.norm(k), v.lower())
        if key not in seen:
            seen.add(key)
            uniq.append((k, v))
    best = max((_clean_text(d, 2000) for d in desc_parts), key=len, default="")
    return {"facts": uniq, "description": best, "title": title, "url": url}


def split_watch_token(tok):
    """'BLKLTHRSTRP' -> 'black leather strap', 'WHMOPDL' -> 'white mother of pearl dial',
    'SILSTRP' -> 'silicone strap' but 'SILDL' -> 'silver dial'. None when it can't be split."""
    t = re.sub(r"[^A-Z]", "", str(tok).upper())
    parts = getattr(config, "WATCH_PARTS", {})
    suffix = next((s for s in sorted(parts, key=len, reverse=True) if t.endswith(s) and len(t) > len(s)), None)
    if not suffix:
        return None
    colours, materials = getattr(config, "WATCH_COLOURS", {}), getattr(config, "WATCH_MATERIALS", {})
    keys = sorted(set(colours) | set(materials), key=len, reverse=True)
    rest, words = t[:-len(suffix)], []
    while rest:
        k = next((k for k in keys if rest.startswith(k)), None)
        if not k:
            return None
        last = len(rest) == len(k)
        if k in colours and k in materials:            # SIL: silver dial, silicone strap
            words.append(materials[k] if (suffix != "DL" and last) else colours[k])
        else:
            words.append(colours.get(k) or materials[k])
        rest = rest[len(k):]
    return " ".join(words + [parts[suffix]])


def watch_code(desc):
    """('men', 'Quartz') from the code after the brand ('MQ', 'LQ', 'MA', 'UQ', 'KQ'), else (None, None)."""
    words = str(desc or "").upper().split()
    for w in words[len(Q.brand_of(desc).split()):][:2]:
        m = re.fullmatch(r"([MLUKG])([QA])", w.strip(",."))
        if m:
            return (getattr(config, "WATCH_GENDER_CODES", {}).get(m.group(1)),
                    getattr(config, "WATCH_MOVEMENT_CODES", {}).get(m.group(2)))
    return None, None


def desc_text(p) -> str:
    """Our description in words: shorthand expanded for its category ('MQ BLKDL' -> 'men black dial'),
    glued watch words split ('BLKLTHRSTRP' -> 'black leather strap')."""
    import ddf_categories as D
    desc = p.get("ITEM_DESC", "")
    cat = p.get("DDF_CATEGORY") or D.OTHER
    raw = desc
    if p.get("DDF_TEMPLATE") in ("Watches", "Watch Bands", "Smartwatch") or cat == "Traditional watches":
        raw = " ".join(split_watch_token(w) or w for w in desc.split())
        gender, _mv = watch_code(desc)
        if gender:
            raw += f" {gender}"
    return D.expand_shorthand(cat, Q.clean_description(desc) or desc) + " | " + D.expand_shorthand(cat, raw)


def marketing_text(text) -> str:
    """Product description prose, cleaned: HTML removed, promotions and non-English text rejected."""
    import html as _html
    t = BeautifulSoup(_html.unescape(_html.unescape(str(text or ""))), "html.parser").get_text(" ", strip=True)
    t = " ".join(t.split())
    if not 80 <= len(t) <= 3000 or re.search(getattr(config, "MARKETING_REJECT", r"$^"), t, re.I):
        return ""
    # a spec list ('Finish: Natural, Satin Formulation: Balm Colour: ...') is not marketing prose
    # also glued lists: 'Finish: Natural, SatinFormulation: Balm, StickBenefits: ...'
    labels = len(re.findall(r"[A-Z][a-z][A-Za-z /&-]{0,24}\s?:\s", t))
    sentences = len(re.findall(r"[a-z][.!?](?:\s|$)", t))
    if labels >= 3 and sentences < labels:
        return ""
    # shop boilerplate, not this product's text
    if re.match(r"^(everything you need to know|discover our|shop (?:the|our)|browse|welcome to)", t, re.I):
        return ""
    words = re.findall(r"[a-z]+", t.lower())
    english = sum(w in ("the", "and", "with", "of", "a", "to", "in", "for", "is", "this", "its", "your", "an")
                  for w in words)
    if len(words) < 12 or english < max(2, len(words) // 25):
        return ""
    if is_shop_text(t) or is_critic_note(t) or not latin_text(t):
        return ""
    return t[:1500]


def latin_text(t) -> bool:
    """Text in Latin letters (English / European pages); Cyrillic, Arabic, CJK ... text is not used."""
    letters = [ch for ch in str(t or "") if ch.isalpha()]
    return not letters or sum(ord(ch) < 0x250 for ch in letters) / len(letters) >= 0.9


def is_shop_text(t) -> bool:
    """Text about the shop ('We are a Fine Wine merchant ...', 'Compare the best price'), not the product."""
    return bool(re.search(getattr(config, "SHOP_TEXT", r"$^"), str(t or ""), re.I))


def is_critic_note(t) -> bool:
    """A critic's tasting note ('In bottle, the 2022 ... than I anticipated', 'Wine Advocate 95-97/100'):
    a review, not the product's own description."""
    t = str(t or "")
    if re.match(r"""^\s*(?:["“”]|(?:RP|WA|JS|WS|JR|VM|JD|NM|AG)\s?\d{2,3}\b)""", t):
        return True                   # a quoted review / a critic's score first ('RP100 "One of ...')
    return bool(re.search(r"(?:^|[\s,(])I(?:'ve|'m| have| had| was| am| think| expect| anticipated)?\s", t)
                or re.search(r"\b(?:wine advocate|james suckling|vinous|jancis robinson|wine spectator|jeb dunnuck|"
                             r"robert parker|antonio galloni|neal martin|lisa perrotti)\b|\b\d{2,3}\s*-?\s*\d{0,3}\s*/\s*100\b|"
                             r"\b\d{2,3}\s*(?:points|pts)\b", t, re.I))


def prose_ok(t, min_words=6) -> bool:
    """Free text that reads like a sentence about the product: enough words, not shop text,
    not a heading ('Vintages 1998-2021')."""
    t = " ".join(str(t or "").split())
    words = re.findall(r"[A-Za-zÀ-ÿ]+", t)
    return len(words) >= min_words and sum(w.islower() for w in words) >= 3 and not is_shop_text(t)


# ---------------------------------------------------------------- 2/3. columns from text and facts
def _synonyms(col) -> list:
    attr = T.norm(col["attribute"]).replace(" value", "").replace(" unit", "")
    extra = getattr(config, "TEMPLATE_FIELD_SYNONYMS", {}).get(attr, [])
    words = [attr, attr.replace("color", "colour")] + [T.norm(x) for x in extra]
    return list(dict.fromkeys(w for w in words if w))


def _labels_in(text, col, many=False) -> list:
    """The code labels of `col` named in `text`, longest first (word match; 'Men's' finds 'men').
    One label, or with `many` every label found ('cabernet franc, merlot' -> both), each part of
    the text used once."""
    t = " " + re.sub(r"s\b", "", T.norm(text)) + " "
    found = []
    for label in sorted(col.get("codes") or {}, key=lambda x: -len(x)):
        n = re.sub(r"s\b", "", T.norm(label))
        if n and f" {n} " in t:
            found.append(label)
            if not many:
                break
            t = t.replace(f" {n} ", " | ")
    return found


def _label_in(text, col):
    got = _labels_in(text, col)
    return got[0] if got else None


def _label_for_value(value, col, tpl) -> str:
    """The one label a short page value means when the label only adds the column's own words:
    'Red' -> 'Red Wine' (Wine Type), 'Rose' -> 'Rose Wine'. '' when none or several."""
    v = set(re.sub(r"s\b", "", translate(value)).split())
    if not v or len(v) > 3:
        return ""
    generic = set(T.norm(col["attribute"]).split()) | set(T.norm(tpl.get("name", "")).split())
    hits = []
    for label in col.get("codes") or {}:
        lw = set(re.sub(r"s\b", "", T.norm(label)).split())
        if v <= lw and (lw - v) <= {re.sub(r"s\b", "", g) for g in generic}:
            hits.append(label)
    return hits[0] if len(hits) == 1 else ""


def _body_sense(label, text) -> bool:
    """'medium' in 'medium to full-bodied' is the body of a wine, not its style (sweetness)."""
    return bool(re.search(rf"\b{re.escape(T.norm(label))} (?:to [a-z]+ )?(?:bod(?:y|ied)|weight)\b", T.norm(text)))


def _number_unit(text):
    m = re.search(r"(\d+(?:[.,]\d+)?)\s*(?:(%)|(mm|cm|ml|cl|l|g|kg|oz|fl\.?\s*oz|gb|tb|mb|m|in|inch|atm|bar|ft|feet|\")\b)",
                  text or "", re.I)
    if not m:
        return None, None
    unit = (m.group(2) or m.group(3)).lower().replace(" ", "").replace("fl.oz", "oz").replace("floz", "oz")
    unit = {"\"": "in", "inch": "in", "feet": "ft"}.get(unit, unit)
    return m.group(1).replace(",", "."), unit


def _unit_code(unit_col, unit):
    for label in _UNIT_LABELS.get(unit, []):
        code = T.encode(unit_col, label)
        if code:
            return label, code
    return None, ""


def _from_text(col, text, source, method, tpl, out, fact=False):
    """Try to fill `col` (and its unit partner) from free text. True when filled.
    fact=True: `text` is a page fact's value - foreign words are translated ('rot' -> red), a short
    value may name a label without the column's own words ('Red' -> 'Red Wine'), and a long value
    (prose) never gives a code."""
    kind = col["kind"]
    if kind == "code":
        if fact and len(str(text).split()) > 10:
            return False
        many = bool(col.get("multi"))
        labels = _labels_in(text, col, many)
        if not labels and fact:
            labels = _labels_in(translate(text), col, many)
            if not labels:
                one = _label_for_value(text, col, tpl)
                labels = [one] if one else []
        labels = [lb for lb in labels if not _body_sense(lb, text)]
        if labels:
            code = T.encode(col, ", ".join(labels)) if many else T.encode(col, labels[0])
            if code:
                out[col["index"]] = _val(", ".join(labels), code, source, method)
                return True
        return False
    if kind == "number":
        unit_col = next((c for c in tpl["columns"] if c["kind"] == "unit"
                         and T.norm(c["attribute"]).replace(" unit", "") == T.norm(col["attribute"]).replace(" value", "")), None)
        num, unit = _number_unit(text)
        if num is None:
            return False
        if unit_col is not None:
            label, code = _unit_code(unit_col, unit)
            if not code:
                return False
            out[unit_col["index"]] = _val(label, code, source, method)
        out[col["index"]] = _val(num, source=source, method=method)
        return True
    if kind == "text" and text:
        attr = T.norm(col["attribute"])
        if is_shop_text(text) or not latin_text(text):
            return False
        if ("color" in attr or "colour" in attr) and len(str(text).split()) > 4:
            return False                  # 'Dense and imposing. Dark... RED' is a tasting note, not a colour
        if attr in ("region", "sub region", "subregion"):
            parts = [x.strip() for x in str(text).split(",")]
            countries = {T.norm(k) for k in getattr(config, "WINE_REGION_COUNTRY", {})} | {"usa", "us", "united states"}
            if len(parts) > 1 and T.norm(parts[-1]) in countries:
                text = ", ".join(parts[:-1])          # 'Bordeaux, France' -> 'Bordeaux'
        long_text = attr in [T.norm(x) for x in getattr(config, "TEMPLATE_LLM_GROQ_ONLY", [])]
        if attr == "ingredients":
            if len(re.findall(r"[A-Za-z]+", str(text))) < 3:
                return False
        elif long_text and not prose_ok(text):
            return False
        out[col["index"]] = _val(_clean_text(text, 1500 if long_text else 200), source=source, method=method)
        return True
    return False


def _desc_rules(p, tpl, out):
    """Columns our own description answers (no web): gender, sizes, colours, materials, model ..."""
    text = desc_text(p)
    desc = p.get("ITEM_DESC", "")
    wine = is_wine(p, tpl)
    for col in fill_columns(tpl):
        if col["index"] in out or col["kind"] in ("image", "fixed", "unit"):
            continue
        attr = T.norm(col["attribute"])
        codes = col.get("codes") or {}
        if attr == "country of origin" and wine:
            # a wine's appellation is a legal place name of one country: 'PAUILLAC' -> France
            country, code = country_code(col, region_country(text))
            if code:
                out[col["index"]] = _val(country, code, "description", "desc", note="appellation in the description")
        elif attr in ("region", "sub region") and wine and col["kind"] == "text":
            found = appellation(text)
            if found:
                value = found[1][0] if attr == "region" else found[1][1]
                if value:
                    out[col["index"]] = _val(value, source="description", method="desc",
                                             note=f"appellation in the description: {found[0]}")
        elif col["kind"] == "code" and attr not in ("target markets", "country of origin", "status", "barcode type"):
            # yes/no columns are never read from a name ('NO 5' is not 'no'); huge optional lists
            # (1000 grape names) only for the compulsory columns
            if set(codes) <= {"yes", "no"} or (not col["required"] and len(codes) > 80):
                continue
            _from_text(col, text, "description", "desc", tpl, out)
        elif attr in ("case size value", "size value", "display size value", "screen size value"):
            if attr.startswith("size"):
                si = Q.size_info(desc)
                if si:
                    _from_text(col, f"{si['size']}{si['unit']}", "description", "desc", tpl, out)
            else:
                _from_text(col, text, "description", "desc", tpl, out)
        elif attr == "model number":
            codes = Q.model_codes(desc)
            if codes:
                out[col["index"]] = _val(codes[0], source="description", method="desc")
        elif attr in ("dial color", "strap color", "color"):
            m = re.search({"dial color": r"\b([a-z]+(?: of pearl)?) dial\b",
                           "strap color": r"\b([a-z]+) (?:leather |rubber |silicone |resin )?strap\b",
                           "color": r"$^"}[attr], text.lower())
            if m and m.group(1) not in ("the", "with", "and"):
                out[col["index"]] = _val(m.group(1).title(), source="description", method="desc")
        elif attr == "strap material":
            m = re.search(r"\b(stainless steel|leather|rubber|silicone|resin|nylon|titanium|ceramic|mesh|"
                          r"canvas|fabric|gold|plastic)\b(?= (?:bracelet|strap|band)|$)|"
                          r"\b(stainless steel|leather|rubber|silicone|resin|nylon|titanium|ceramic|mesh)\b",
                          text.lower())
            if m:
                out[col["index"]] = _val((m.group(1) or m.group(2)).title(), source="description", method="desc")
        elif attr == "movement":
            m = re.search(r"\b(automatic|quartz|solar|eco-?drive|mechanical|kinetic|hand-?wound)\b", text.lower())
            mv = m.group(1).title() if m else watch_code(desc)[1]      # MQ = men quartz, MA = men automatic
            if mv:
                out[col["index"]] = _val(mv, source="description", method="desc")
    return out


def _facts_for(col, facts) -> list:
    """The page facts whose label names this column, best first: the label IS the column's name or
    a synonym (in synonym order), then labels that start or end with one ('Case diameter' for
    'diameter') - but not long headings that merely end with a word ('A Legendary Vertical
    Tasting: Vintages 1998-2021' is not a tasting note)."""
    syns = _synonyms(col)
    exact, loose = [], []
    for s in syns:
        exact += [(k, v) for k, v in facts if T.norm(k) == s and (k, v) not in exact]
    for k, v in facts:
        nk = T.norm(k)
        if (k, v) in exact:
            continue
        for s in syns:
            if len(nk.split()) <= len(s.split()) + 2 and (nk.startswith(s + " ") or nk.endswith(" " + s)):
                loose.append((k, v))
                break
    return exact + loose


def _fact_for(col, facts):
    got = _facts_for(col, facts)
    return got[0] if got else None


def sibling_code(p, title, url) -> str:
    """A code of OUR code's family that is not ours, named by the page's own title or URL path
    ('837008-5002' when we are 837008-5001, 'ECB2200RC1A9DF' when we are ECB-2200RC-1A3DF), while our
    own code is not: the page is another model. '' when none."""
    from urllib.parse import unquote, urlparse
    text = f"{title or ''} {unquote(urlparse(url or '').path)}".upper()
    flat = re.sub(r"[^A-Z0-9]", "", text)
    for code in Q.model_codes(p.get("ITEM_DESC", "")):
        w = re.sub(r"[^A-Z0-9]", "", code.upper())
        if len(w) < 6 or w in flat:
            continue
        k = max(4, len(w) - 4)                 # same start, a different end of about the same length
        for m in re.finditer(re.escape(w[:k]) + r"[A-Z0-9]{%d}" % (len(w) - k), flat):
            if m.group(0) != w:
                return m.group(0)
    return ""


def page_ok(p, html, url) -> str:
    """'' when the page is THIS product (facts may be used), else why not."""
    from image_extractor import page_evidence
    from result_extractor import is_listing_url
    if url and is_listing_url(url):
        return "a listing / category page"
    ev = page_evidence(html, p.get("BARCODE", ""), p.get("ITEM_DESC", ""), url)
    if ev.get("foreign_gtin"):
        return "another barcode on the page"
    other = sibling_code(p, ev.get("page_title", ""), url)
    if other:
        return f"the page is another model ({other})"
    if ev.get("year_conflict"):
        return "another vintage"
    if ev.get("size_conflict") and not ev.get("barcode_match"):
        return "another size"
    if ev.get("variant_conflict") and not ev.get("barcode_match"):
        return "another variant"
    if fuzzy.judge(ev.get("page_title", ""), p.get("ITEM_DESC", ""), checks=("year",))[0] == "other":
        return "the page title names another product"
    if is_wine(p) and not ev.get("barcode_match"):
        why = wine_conflict(p.get("ITEM_DESC", ""), f"{ev.get('page_title', '')} {url}")
        if why:
            return why
    if not (ev.get("barcode_match") or ev.get("model_match") or ev.get("name_overlap", 0) >= 0.6):
        return "no barcode / model code / name on the page"
    return ""


def record_ok(p, pf) -> str:
    """'' when a saved fact record (no HTML) may be used, else why not: the checks that need only
    its title and URL - another vintage, size, second wine or bottle. Records were checked when they
    were collected; this repeats the checks added since."""
    from image_extractor import _year_conflict
    desc = p.get("ITEM_DESC", "")
    head = f"{pf.get('title', '')} {str(pf.get('url', '')).replace('-', ' ').replace('_', ' ')}"
    if _year_conflict(desc, head):
        return "another vintage"
    other = sibling_code(p, pf.get("title", ""), pf.get("url", ""))
    if other:
        return f"the page is another model ({other})"
    if Q.size_check(head, Q.size_info(desc))["conflict"]:
        return "another size"
    if is_wine(p):
        why = wine_conflict(desc, head)
        if why:
            return why
    return ""


def page_records(p, pages, notes=None) -> list:
    """The clean fact records of the pages that are THIS product. `pages` holds (url, html) pairs -
    checked with page_ok and parsed - or records already checked by the info collector
    (dicts with 'url', 'facts', 'description', 'title'), checked again with record_ok."""
    out = []
    for pg in pages:
        if isinstance(pg, dict):
            why = record_ok(p, pg)
            if why:
                if notes is not None:
                    notes.append(f"page not used ({why}): {str(pg.get('url', ''))[:90]}")
                continue
            out.append(pg)
            continue
        url, html = pg
        why = page_ok(p, html, url)
        if why:
            if notes is not None:
                notes.append(f"page not used ({why}): {url[:90]}")
            continue
        out.append(page_facts(html, url))
    return out


_MATERIALS = ["stainless steel", "leather", "rubber", "silicone", "resin", "nylon", "titanium", "ceramic",
              "mesh", "fabric", "canvas", "gold", "steel"]
_METALS = {"rose gold": "Rose Gold", "pink gold": "Rose Gold", "white gold": "White Gold",
           "yellow gold": "Yellow Gold", "platinum": "Platinum", "sterling silver": "Silver"}
_METAL_CODES = {"RG": "Rose Gold", "PG": "Rose Gold", "WG": "White Gold", "YG": "Yellow Gold"}


def _colour_words():
    cols = {w.lower() for g in getattr(config, "VARIANT_GROUPS", [])[1:2] for w in g}
    return sorted(cols | {w.lower() for w in getattr(config, "EXTRA_COLOURS", [])} | {"champagne", "gunmetal"},
                  key=len, reverse=True)


def title_phrases(text) -> dict:
    """Watch facts a shop writes in its product TITLE (no 'Label: value' line):
    'Dial Black' / 'Black Dial' -> dial color; 'Stainless Steel Band / Strap / Bracelet' -> strap
    material; a colour right before the band ('Brown Leather Strap') -> strap color - but never the
    colour that belongs to the dial ('Dial Black Stainless Steel Band': Black is the dial's)."""
    t = " " + " ".join(re.sub(r"[^a-z0-9 ]", " ", str(text or "").lower()).split()) + " "
    col = "|".join(re.escape(c) for c in _colour_words())
    mat = "|".join(re.escape(m) for m in _MATERIALS)
    out = {}
    dial_span, colour_after_dial = (-1, -1), False
    m = re.search(rf" dial (?:colou?r )?({col})(?= )|(?<= )({col}) dial ", t)
    if m:
        g = 1 if m.group(1) else 2
        out["dial color"] = m.group(g).title()
        dial_span = m.span(g)                   # this word is the dial's colour, not the strap's
        colour_after_dial = g == 1              # the shop writes 'Dial Black', not 'Black Dial'
    m = re.search(rf" ({mat}) (?:strap|band|bracelet) ", t)
    if m:
        out["strap material"] = m.group(1).title()
    for m in re.finditer(rf"(?<= )({col}) (?:(?:{mat}) )?(?:strap|band|bracelet) ", t):
        # 'Dial Black Stainless Steel Band' (also when the shop repeats its title): Black is the dial's;
        # 'Blue Dial Brown Leather Strap': Brown is the strap's
        if m.span(1) != dial_span and not (colour_after_dial and re.search(r"\bdial (?:colou?r )?$", t[:m.start(1)])):
            out["strap color"] = m.group(1).title()
            break
    return out


def _title_phrases(p, tpl, records, out):
    """Columns still empty, from what the proven pages' titles say ('... Dial Black Stainless Steel
    Band'), and a jewellery piece's metal colour ('Metal: 18K Rose Gold', RG in the description)."""
    cols = {T.norm(c["attribute"]): c for c in fill_columns(tpl) if c["kind"] not in ("image", "fixed", "unit")}
    for pf in records:
        found = title_phrases(f"{pf.get('title', '')} | {pf.get('description', '')[:200]}")
        for attr, value in found.items():
            col = cols.get(attr)
            if col is not None and col["index"] not in out:
                if _from_text(col, value, pf.get("url", ""), "page", tpl, out, fact=True):
                    out[col["index"]]["note"] = f"page title: {pf.get('title', '')[:120]}"
    col = cols.get("color") or cols.get("metal color") or cols.get("metal colour")
    if col is None or col["index"] in out or T.norm(tpl.get("name", "")) not in getattr(
            config, "TEMPLATE_METAL_COLOUR", ("earrings", "necklaces", "bracelets", "anklets", "charms pendants")):
        return
    for pf in records:                               # 'Metal: 18K Rose Gold'
        for k, v in pf.get("facts", []):
            if "metal" in T.norm(k):
                hit = next((lab for w, lab in _METALS.items() if w in T.norm(v)), None)
                if hit and _from_text(col, hit, pf.get("url", ""), "page", tpl, out, fact=True):
                    out[col["index"]]["note"] = f"{k}: {v}"[:160]
                    return
    codes = [_METAL_CODES[w] for w in str(p.get("ITEM_DESC", "")).upper().split() if w in _METAL_CODES]
    if len(set(codes)) == 1 and _from_text(col, codes[0], "input file: ITEM_DESC", "desc", tpl, out, fact=True):
        out[col["index"]]["note"] = p.get("ITEM_DESC", "")


def _page_rules(p, tpl, records, out, notes):
    """Fill empty columns (compulsory, then optional) from the facts of the pages that are this product."""
    wine = is_wine(p, tpl)
    for pf in records:
        url = pf.get("url", "")
        for col in fill_columns(tpl):
            if col["index"] in out or col["kind"] in ("image", "fixed", "unit"):
                continue
            attr = T.norm(col["attribute"])
            if attr == "product marketing":
                d = marketing_text(pf["description"])
                if d:
                    out[col["index"]] = _val(d, source=url, method="page")
                continue
            if attr == "country of origin":
                said, note = origin_from_page(pf, wine)
                country, code = country_code(col, said)
                if code:
                    out[col["index"]] = _val(country, code, url, "page", note=note)
                continue
            for k, v in _facts_for(col, pf["facts"]):
                if re.search(r"\b(?:unrecognized|unrecognised|unknown|other languages?)\b", T.norm(k)):
                    continue                           # 'Unrecognized ingredients: sucre, lait ...'
                if col["kind"] == "text":                  # 'Farbe: rot' -> Red
                    eng = getattr(config, "FACT_VALUE_WORDS", {}).get(T.norm(v))
                    v = eng.title() if eng else v
                if _from_text(col, v, url, "page", tpl, out, fact=True):
                    out[col["index"]]["note"] = f"{k}: {v}"[:160]
                    break
            if col["index"] not in out and attr == "gender":
                g = gender_from_text(pf["title"])          # 'Chopard Ladies Tuberose ...', 'pour Homme'
                if g:
                    _from_text(col, g, url, "page", tpl, out)
    return out


def brand_name(p, tpl, records=()) -> tuple:
    """(brand, source, note) for the brand column.
    1. a page of this product names the brand in full and every word of it is in our description
       ('Chateau Lafite Rothschild' for 'CHATEAU LAFITE ROTHSCHILD PAUILLAC 2022 750ML');
    2. a known brand of the description (search name, multi-word brand, trusted shop);
    3. a wine: the estate's name = our description up to its appellation, year, size, grape or
       classification ('LES CARRUADES DE LAFITE PAUILLAC 2017' -> Les Carruades de Lafite), never
       just 'Chateau'."""
    desc = Q.dejunk(p.get("ITEM_DESC", ""))
    base = categories.search_brand(desc) or Q.brand_of(desc)
    bw = T.norm(base).split()
    dwords = set(T.norm(desc).split())
    for pf in records:
        for k, v in pf.get("facts", []):
            w = T.norm(v).split()
            if T.norm(k) in _BRAND_LABELS and len(bw) < len(w) <= 6 and w[:len(bw)] == bw and set(w) <= dwords:
                return " ".join(str(v).split()), pf.get("url", ""), f"{k}: {v}"
    known = {k.upper() for k in list(getattr(config, "TRUSTED_DOMAINS", {}))
             + list(getattr(config, "MULTIWORD_BRANDS", [])) + list(getattr(config, "BRAND_SEARCH_NAMES", {}))}
    try:
        known |= {k.upper() for k in Q.official_sites()}
    except Exception:                                   # the sites file is optional
        pass
    if is_wine(p, tpl) and Q.brand_of(desc).upper() not in known:
        name = wine_name(desc, tpl)
        if name:
            return name, "input", "wine name from the description"
    if base:
        return (base.title() if base.isupper() else base), "input", ""
    return "", "", ""


def wine_name(desc, tpl) -> str:
    """The wine's name: description words before the first appellation / year / size / grape /
    classification word, at most 5 words, in title case ('de', 'du', 'des' lower case)."""
    words = Q.dejunk(desc).split()
    stop = {w.lower() for w in getattr(config, "WINE_NAME_STOP", [])}
    places = [n for names in getattr(config, "WINE_REGION_COUNTRY", {}).values() for n in names]         + list(getattr(config, "WINE_APPELLATION_REGION", {}))
    grape = next((c for c in tpl["columns"] if T.norm(c["attribute"]) == "grape variety"), None)
    grapes = [T.norm(g) for g in (grape or {}).get("codes", {}) if len(T.norm(g)) >= 5]
    # 'ST' = Saint in wine names: 'ST EMILION' is the appellation
    folded = [T.norm({"ST": "SAINT", "STE": "SAINTE"}.get(w.upper(), w)) for w in words]
    prefixes = {"chateau", "ch", "domaine", "dom", "clos", "tenuta", "castello", "bodegas", "bodega", "weingut",
                "maison", "quinta", "vieux", "cave", "cantina", "vina", "vinedo", "le", "la", "les", "di", "de"}
    out = []
    for i, w in enumerate(folded):
        rest = " ".join(folded[i:]) + " "
        named = [x for x in out if T.norm(x) not in prefixes]      # 'CHATEAU MARGAUX': Margaux is the name
        if words[i] == "&" and named:                               # 'BARRETT & BARRETT'
            out.append("&")
            continue
        if (not w or re.search(r"\d", w) or w in stop or any(rest.startswith(n + " ") for n in places)
                or any(rest.startswith(g + " ") for g in grapes)):
            if named:
                break
            if re.search(r"\d", w or "0"):
                return ""
        out.append(words[i])
        if len(out) >= 5:
            break
    small = {"de", "du", "des", "d", "la", "le", "les", "di", "del", "della"}
    return " ".join(w.lower() if (j and w.lower() in small - {"la", "le", "les"})
                    else "-".join(x.capitalize() for x in w.split("-")) for j, w in enumerate(out))


def gender_from_text(text) -> str:
    """'men' / 'women' / 'unisex' when the text states it ('Ladies', "Men's", 'pour Homme',
    'for Her'), else ''. Both men and women named -> unisex."""
    t = " " + T.norm(text) + " "
    words = getattr(config, "GENDER_WORDS", {})
    found = set()
    for w, g in sorted(words.items(), key=lambda kv: -len(kv[0])):
        if f" {w} " in t:
            found.add(g)
            t = t.replace(f" {w} ", " ")
    for g in ("men", "women", "unisex"):
        if f" {g} " in t:
            found.add(g)
    if "unisex" in found or {"men", "women"} <= found:
        return "unisex"
    return found.pop() if len(found) == 1 else ""


def origin_from_page(pf, wine=False) -> tuple:
    """(country, note) the page itself states: a 'Made in' / 'Country of origin' / 'Country' fact,
    'Swiss Made', 'Made in Japan'; for a wine also its Region / Appellation fact (an appellation
    belongs to one country). ('', '') when the page says nothing (never guessed from the brand)."""
    words = getattr(config, "ORIGIN_WORDS", {})
    labels = [T.norm(x) for x in getattr(config, "ORIGIN_LABELS", ["country of origin", "made in", "origin"])]
    for k, v in pf["facts"]:
        if T.norm(k) in labels and 0 < len(v.split()) <= 4:
            return words.get(T.norm(v), v.strip().title()), f"{k}: {v}"[:160]
    text = " ".join([pf.get("title", ""), pf.get("description", "")] + [f"{k} {v}" for k, v in pf["facts"]])
    m = re.search(r"\b(swiss|japanese|german|french|italian|danish)\s+made\b", text, re.I)
    if m:
        return words.get(m.group(1).lower(), ""), m.group(0)
    m = re.search(r"\bmade in (the )?([A-Z][a-zA-Z]+(?: [A-Z][a-zA-Z]+)?)", text)
    if m:
        c = m.group(2)
        return words.get(c.lower(), c), m.group(0)
    if wine:
        for k, v in pf["facts"]:
            if T.norm(k) in ("region", "appellation", "sub region", "subregion", "unterregion", "anbaugebiet"):
                c = region_country(v)
                if c:
                    return c, f"{k}: {v}"[:160]
    return "", ""


def fill(p, tpl, rec=None, pages=()) -> dict:
    """{'values': {col index: value dict}, 'missing': [required columns still empty], 'notes': [...]}"""
    out = autofill(p, tpl, rec)
    notes = []
    records = page_records(p, list(pages), notes)
    brand_col = next((c for c in tpl["columns"] if T.norm(c["header"]) == "brand name"), None)
    if brand_col is not None:
        brand, source, note = brand_name(p, tpl, records)
        if brand:
            out[brand_col["index"]] = _val(brand, source=source, method="page" if source.startswith("http")
                                           else "auto", note=note)
    _desc_rules(p, tpl, out)
    _page_rules(p, tpl, records, out, notes)
    _title_phrases(p, tpl, records, out)
    missing = [c for c in T.required_columns(tpl) if c["index"] not in out]
    return {"values": out, "missing": missing, "notes": notes}
