"""TEMPORARY hard-coded product rules - all in ONE file, to be improved later.

Every rule here works today and is used as it is, but it is hand-written knowledge (word lists,
watch shorthand, wine names ...), not general logic. Kept together so a later improvement (data
files, per-template rules, learning from the DDF samples) changes this file only.

Each block says what it does and which module uses it:
    1. COLUMN WORDS        page labels per column, model guidance, which columns are (not) asked
    2. VALUE WORDS         foreign value words, units, barcode types, brand labels
    3. PAGE TEXT           promotion / shop-text patterns
    4. GENDER              gender words and how a text states a gender
    5. COUNTRY OF ORIGIN   country words / aliases, how a page states where a product is made
    6. WATCHES             watch shorthand ('BLKLTHRSTRP', 'MQ'), watch facts in a description / title
    7. JEWELLERY           metal colour (Rose Gold, RG ...)
    8. WINE                appellations, regions, second wines, bottle sizes, the wine's name
    9. MODEL ANSWER WORDS  words the model-answer checks use (watch parts, colour/finish/material)
"""
import re

from template_filling.template_file import encode_value, normalize_text, read_template


# =====================================================================================================
# 1. COLUMN WORDS
# TEMPORARY (hard-coded): which page labels mean a column, what the model is told per column, which
# columns are filled / asked. Used by template_filling/value_matching.py and fill_by_model.py.
# =====================================================================================================
# Page labels that mean a template column (lower case, accents ignored), beyond the column's own name
TEMPLATE_FIELD_SYNONYMS = {
    "case size": ["case diameter", "diameter", "case width", "case size mm", "dial size"],
    "dial color": ["dial colour", "dial", "face colour", "face color"],
    "strap color": ["strap colour", "band colour", "band color", "bracelet colour", "bracelet color"],
    "strap material": ["band material", "bracelet material", "strap", "band"],
    "movement": ["movement type", "mechanism", "calibre", "caliber", "movement mechanism"],
    "watch case": ["case shape", "shape"],
    "model number": ["reference", "reference number", "ref", "model", "mpn", "model no"],
    "gender": ["for", "target group", "suitable for", "ideal for"],
    "country of origin": ["made in", "origin", "manufactured in", "countryoforigin", "country", "land",
                          "herkunftsland", "pays"],
    "size": ["volume", "capacity", "content", "net content", "size ml"],
    "color": ["colour", "shade", "color family"],
    "fragrance type": ["concentration", "type", "fragrance concentration"],
    "fragrance family": ["olfactory family", "scent family", "scent type", "fragrance notes family"],
    "skin type": ["suitable for skin type", "for skin type"],
    "region": ["appellation", "wine region", "origin", "country region", "anbaugebiet", "weinregion"],
    "sub region": ["appellation", "sub-region", "village", "cru", "unterregion", "lage"],
    "grape variety": ["grape", "grapes", "grape varieties", "varietal", "blend", "cepage", "cepages",
                      "grape blend", "rebsorte", "rebsorten", "uvaggio", "uva", "grape variety"],
    "tasting notes": ["aromas", "aroma", "nose", "palate", "tasting note", "tasting notes", "wine notes"],
    "alcohol by volume": ["alcohol", "abv", "alc", "alcohol content", "alkoholgehalt", "alkohol", "alcool",
                          "alcohol vol", "alc vol"],
    # Style = sweetness (Dry / Medium / Sweet); 'body' (medium-bodied) is NOT this column
    "style": ["wine style", "sweetness", "geschmacksrichtung", "geschmack", "dryness", "sweetness level"],
    "wine type": ["type", "wine type", "type of wine", "category", "weinart", "weintyp", "typ"],
    "product color": ["color", "colour", "wine color", "wine colour", "farbe", "couleur", "weinfarbe"],
    "vintage year": ["vintage", "jahrgang", "millesime", "year", "annata"],
    "allergens": ["allergen", "allergens", "allergenkennzeichnung", "allergy information",
                  "allergen information", "contains", "allergene"],
    "flavour": ["flavor", "taste", "variant"],
    "ingredients": ["ingredient list", "contains", "composition"],
}
TEMPLATE_FIELD_GUIDANCE = {      # notes given to the model next to a field (from the senior's tool)
    "watch case": "the case outline (Round, Rectangle, Square, Tonneau ...), only if a source names it",
    "dial finish": "dial texture/treatment (Sunray, Brushed, Mother-Of-Pearl, Textured) only if a source names it; "
                   "hour markers and hands are not a finish",
    "case size value": "case diameter in millimetres; not thickness, not lug width",
    "product marketing": "copy 2-4 sentences of the source's own product description; never write new text",
    "country of origin": "only if a source states where it is made ('Made in ...', 'Swiss Made')",
    "strap material": "the strap/bracelet material, e.g. Stainless Steel, Leather, Rubber, Silicone",
    "style": "the wine's sweetness: Dry, Medium (off-dry / medium-sweet) or Sweet; 'medium-bodied' is the body, "
             "not the style",
    "wine type": "the colour/kind the source states (red, white, rose, sparkling, fortified, dessert)",
    "tasting notes": "copy the source's sentences about aromas, palate and finish; never write new text",
    "grape variety": "every grape the source names, comma-separated",
}
TEMPLATE_LLM_GROQ_ONLY = ["Product Marketing", "Tasting Notes", "Ingredients"]   # long text: not for the small local model
# Optional columns never filled from the web: our own business data, packaging, contacts
TEMPLATE_OPTIONAL_SKIP = (r"^(?:product id|product variants?|primary packaging|secondary packaging|tertiary packaging|"
                          r"price|cost price|retail price|customer price|vendor item|item division|item category|"
                          r"product group|brand code|brand owner|subbrand|sub brand|quantity per case|"
                          r"descriptive category|sub product type|custom category|item tracking|hs code|tariff|"
                          r"package code|package type|supplementary unit|manufacturer sku|email|manufacturers address|"
                          r"return to|telephone|web address|distributor|importer|link|mobile link|bottler|"
                          r"item group id|certificate number|warranty)")
# Optional columns the models may also be asked for (after the compulsory ones), at most this many per call
TEMPLATE_LLM_OPTIONAL = ["wine type", "vintage year", "product color", "allergens", "awards", "gender",
                         "fragrance family", "fragrance type", "skin type", "fragrance top note",
                         "fragrance middle note", "fragrance base note", "case material", "clasp type",
                         "strap type", "ingredients", "how to use", "how to apply", "material"]
TEMPLATE_LLM_NEVER_ASK = (r"^(?:brand marketing|manufacturer marketing|enhanced marketing|enhanced product marketing|"
                          r"pack type|languages on pack|packed in|prop ?65|parentage|relationship type|estate period|"
                          r"other item attribute|manufacturer sku|product awards (?:jury|description|year))$")   # pages rarely state these: tokens saved
# Compulsory columns the models are never asked for: rules always know them
COLUMNS_NEVER_ASKED = ("gtin", "description", "brand name", "status", "barcode type", "target markets")


# =====================================================================================================
# 2. VALUE WORDS
# TEMPORARY (hard-coded): turning page words into template values. Used by template_filling/
# value_matching.py (translate, units) and fill_by_rules.py (barcode type, brand labels).
# =====================================================================================================
# Words of a page fact value in another language -> English, before it is matched to a column's
# allowed values ('Farbe: rot' -> Red, 'Geschmacksrichtung: trocken' -> Dry)
FACT_VALUE_WORDS = {"rot": "red", "rotwein": "red wine", "weiss": "white", "weisswein": "white wine",
                    "rose": "rose", "rosewein": "rose wine", "schaumwein": "sparkling wine", "sekt": "sparkling wine",
                    "trocken": "dry", "halbtrocken": "medium", "feinherb": "medium", "lieblich": "sweet",
                    "suss": "sweet", "edelsuss": "sweet", "rouge": "red", "blanc": "white", "sec": "dry",
                    "demi sec": "medium", "doux": "sweet", "moelleux": "sweet", "tinto": "red", "blanco": "white",
                    "seco": "dry", "dulce": "sweet", "rosso": "red", "bianco": "white", "secco": "dry",
                    "dolce": "sweet", "enthalt": "contains", "sulfite": "sulfites", "schwefel": "sulfites",
                    "herren": "men", "damen": "women", "homme": "men", "femme": "women"}


def translate_foreign_words(text) -> str:
    """Folded text with foreign value words in English ('rot' -> 'red', 'trocken' -> 'dry')."""
    t = normalize_text(text)
    for word, english in sorted(FACT_VALUE_WORDS.items(), key=lambda kv: -len(kv[0])):
        t = re.sub(rf"\b{re.escape(word)}\b", english, t)
    return t


# barcode length -> the template's barcode type label
BARCODE_TYPE_BY_LENGTH = {12: "UPC-A", 13: "EAN-13", 8: "EAN-8", 14: "ITF-14"}
# a unit as written on a page -> the labels a template's unit sheet may use for it
UNIT_LABELS = {"ml": ["Milliliter", "Millilitre", "ml"], "cl": ["Centiliter", "Centilitre"],
               "l": ["Liter", "Litre"], "g": ["Gram", "Grams", "g"], "kg": ["Kilogram"],
               "oz": ["Fluid Ounce", "Ounce", "oz"], "mm": ["Millimeters", "Millimetres", "Millimeter"],
               "cm": ["centimeters", "Centimeters"], "m": ["Meters", "meters"], "in": ["Inch", "inches"],
               "gb": ["Gigabyte"], "tb": ["Terabyte"], "mb": ["Megabyte"], "%": ["Percent", "%"],
               "atm": ["Atmospheres", "Atmosphere"], "bar": ["Bar", "Bars"], "ft": ["Feet", "Foot"]}
# page labels that name the brand / producer
BRAND_LABELS = ("brand", "marke", "marque", "marca", "producer", "produttore", "erzeuger", "winery", "weingut",
                "manufacturer", "hersteller")


# =====================================================================================================
# 3. PAGE TEXT
# TEMPORARY (hard-coded): patterns of text that is not the product's own description.
# Used by template_filling/text_checks.py.
# =====================================================================================================
# Marketing text from a page is rejected when it reads like a promotion
MARKETING_REJECT = (r"diskon|discount|% off|\bsale\b|buy now|free (?:shipping|delivery)|cashback|coupon|"
                    r"shop now|best price|add to (?:cart|bag)|in stock|out of stock|\bEMI\b|installment|"
                    r"^shop for |\bat jomashop\b|: amazon\.")
# Template text that is about the shop, not the product: never marketing / tasting text
SHOP_TEXT = (r"^(?:we are|we're|we offer|we sell|our (?:shop|store|company|team))\b|\bwine merchant\b|"
             r"^(?:explore|discover|shop|browse) (?:our|the|all)\b|\b(?:our|the) [a-z ]{0,20}collection featuring\b|"
             r"\bwholesaler\b|\bbroking\b|\bcompare (?:the )?(?:best )?prices?\b|\bprice comparison\b|"
             r"\bmerchants? in the world\b|\binvestment potential\b|\bsavvy investors?\b|\bfree delivery\b|"
             r"\bsign up\b|\bnewsletter\b|\bcookies?\b|\bour customers\b")

# Words that show a Latin-script line is NOT English: such a line is translated (Groq) before a model
# reads it (template_filling/translate_sources.py). Lines with non-Latin letters are always translated.
# Only words that are never English (not blanc / noir / rouge: Sauvignon Blanc, Pinot Noir, Mont Blanc). German, French, Spanish, Italian, Dutch, Portuguese, Indonesian/Malay.
FOREIGN_WORDS = {
    # German
    "und", "mit", "für", "aus", "farbe", "größe", "grösse", "gehäuse", "zifferblatt", "armband", "uhrwerk",
    "wasserdicht", "herren", "damen", "rebsorte", "alkoholgehalt", "weinregion", "weintyp", "inhalt",
    "herkunft", "herkunftsland", "nettofüllmenge", "geschmack", "verschluss", "durchmesser", "schwarz",
    "weiß", "weiss", "silber", "rot", "grün", "blau", "edelstahl", "leder", "jahrgang", "trocken",
    # French
    "avec", "sans", "couleur", "taille", "matière", "homme", "femme", "boîtier", "cadran",
    "étanche", "étanchéité", "cépage", "cépages", "vert", "bleu", "acier", "cuir",
    "contenance", "origine", "fabriqué",
    # Spanish / Portuguese / Italian
    "con", "sin", "hombre", "mujer", "tamaño", "esfera", "correa", "negro", "blanco", "rojo", "acero",
    "cuero", "uva", "cor", "tamanho", "masculino", "feminino", "preto", "colore", "uomo", "donna",
    "cassa", "quadrante", "cinturino", "nero", "bianco", "acciaio", "vitigno", "uvaggio",
    # Dutch
    "kleur", "maat", "heren", "dames", "voor", "zwart", "wit", "staal", "druif",
    # Indonesian / Malay
    "pria", "wanita", "warna", "hitam", "putih", "ukuran", "bahan", "jenis", "dan", "untuk", "dengan",
    "yang", "tali", "kaca", "mesin", "garansi", "berat",
}


# =====================================================================================================
# 4. GENDER
# TEMPORARY (hard-coded): gender words. Used by fill_by_rules.py, answer_checks.py, info_pages.py.
# =====================================================================================================
# Words on a page (title / facts) that state the gender -> the word the template's Gender sheet uses
GENDER_WORDS = {"ladies": "women", "lady": "women", "womens": "women", "woman": "women", "female": "women",
                "for her": "women", "pour femme": "women", "femme": "women", "her": "women",
                "gents": "men", "gentlemen": "men", "mens": "men", "man": "men", "male": "men", "for him": "men",
                "pour homme": "men", "homme": "men", "him": "men", "uomo": "men", "donna": "women"}


def gender_from_text(text) -> str:
    """'men' / 'women' / 'unisex' when the text states it ('Ladies', "Men's", 'pour Homme',
    'for Her'), else ''. Both men and women named -> unisex."""
    t = " " + normalize_text(text) + " "
    found = set()
    for word, gender in sorted(GENDER_WORDS.items(), key=lambda kv: -len(kv[0])):
        if f" {word} " in t:
            found.add(gender)
            t = t.replace(f" {word} ", " ")
    for gender in ("men", "women", "unisex"):
        if f" {gender} " in t:
            found.add(gender)
    if "unisex" in found or {"men", "women"} <= found:
        return "unisex"
    return found.pop() if len(found) == 1 else ""


# =====================================================================================================
# 5. COUNTRY OF ORIGIN
# TEMPORARY (hard-coded): country words, aliases and origin wording. Used by fill_by_rules.py,
# answer_checks.py, info_pages.py. The country is filled only when a page (or, for wine, the
# appellation) states it - never guessed from the brand.
# =====================================================================================================
# 'Swiss Made' / 'Made in Japan' on a product page -> country of origin (only when the page says it)
ORIGIN_WORDS = {"swiss": "Switzerland", "japanese": "Japan", "german": "Germany", "french": "France",
                "italian": "Italy", "american": "United States", "danish": "Denmark", "chinese": "China",
                "uk": "United Kingdom", "usa": "United States", "korean": "Korea, Republic of",
                "spanish": "Spain", "portuguese": "Portugal", "australian": "Australia", "chilean": "Chile",
                "argentinian": "Argentina", "argentine": "Argentina", "austrian": "Austria",
                "frankreich": "France", "italien": "Italy", "spanien": "Spain", "deutschland": "Germany",
                "osterreich": "Austria", "schweiz": "Switzerland", "portugal": "Portugal", "australien": "Australia",
                "suisse": "Switzerland", "espagne": "Spain", "italie": "Italy", "allemagne": "Germany",
                "francia": "France", "espana": "Spain", "alemania": "Germany"}
# Country names as a page writes them -> the label of the templates' Country Codes sheet
COUNTRY_ALIASES = {"united states": "United States of America", "usa": "United States of America",
                   "us": "United States of America", "america": "United States of America",
                   "united kingdom": "United Kingdom of Great Britain and Northern Ireland",
                   "uk": "United Kingdom of Great Britain and Northern Ireland",
                   "great britain": "United Kingdom of Great Britain and Northern Ireland",
                   "england": "United Kingdom of Great Britain and Northern Ireland",
                   "scotland": "United Kingdom of Great Britain and Northern Ireland",
                   "korea": "Korea (the Republic of)", "south korea": "Korea (the Republic of)",
                   "korea republic of": "Korea (the Republic of)", "uae": "United Arab Emirates",
                   "russia": "Russian Federation", "vietnam": "Viet Nam", "turkey": "Türkiye"}
# Page fact labels that state the country of origin ('Country: France' on a wine page, 'Land: Frankreich')
ORIGIN_LABELS = ["country of origin", "made in", "origin", "countryoforigin", "manufactured in", "country",
                 "land", "herkunftsland", "herkunft", "pays", "pays d origine", "pais", "paese"]
# a quote must say the country AS the origin ('Made in', 'Origin'), not only name a country
ORIGIN_WORDING = re.compile(r"\bmade in\b|\borigin\b|\bmanufactured in\b|\bproduced in\b|\bproduct of\b|"
                            r"\bcountry\b|\bswiss made\b|\bassembled in\b|\bhergestellt in\b|\bfabriqu[ée] en\b|"
                            r"\bherkunft|\bprovenance\b", re.I)


def country_label_and_code(column, name):
    """(sheet label, code) of a country as a page writes it ('USA', 'Frankreich'), else ('', '')."""
    if not name:
        return "", ""
    folded = normalize_text(name)
    for candidate in (name, ORIGIN_WORDS.get(folded), COUNTRY_ALIASES.get(folded)):
        if candidate:
            alias = COUNTRY_ALIASES.get(normalize_text(candidate), candidate)
            for label in (candidate, alias):
                code = encode_value(column, label)
                if code:
                    return label, code
    return "", ""


def country_in_text(text, column=None) -> str:
    """The country a text states: a country word ('France', 'French', 'Frankreich', 'Swiss Made') or
    a wine region of one country. '' when none. With `column`, the names of its Country sheet count too."""
    t = " " + normalize_text(text) + " "
    for label in sorted((column or {}).get("codes") or {}, key=len, reverse=True):
        folded = normalize_text(label)
        if len(folded) > 3 and f" {folded} " in t:
            return label
    for word, country in sorted(ORIGIN_WORDS.items(), key=lambda kv: -len(kv[0])):
        if f" {word} " in t:
            return country
    for word, country in COUNTRY_ALIASES.items():
        if len(word) > 2 and f" {word} " in t:
            return country
    return wine_region_country(text)


def origin_from_page(page, wine=False) -> tuple:
    """(country, note) the page itself states: a 'Made in' / 'Country of origin' / 'Country' fact,
    'Swiss Made', 'Made in Japan'; for a wine also its Region / Appellation fact (an appellation
    belongs to one country). ('', '') when the page says nothing (never guessed from the brand)."""
    labels = [normalize_text(x) for x in ORIGIN_LABELS]
    for label, value in page["facts"]:
        if normalize_text(label) in labels and 0 < len(value.split()) <= 4:
            return ORIGIN_WORDS.get(normalize_text(value), value.strip().title()), f"{label}: {value}"[:160]
    text = " ".join([page.get("title", ""), page.get("description", "")]
                    + [f"{label} {value}" for label, value in page["facts"]])
    m = re.search(r"\b(swiss|japanese|german|french|italian|danish)\s+made\b", text, re.I)
    if m:
        return ORIGIN_WORDS.get(m.group(1).lower(), ""), m.group(0)
    m = re.search(r"\bmade in (the )?([A-Z][a-zA-Z]+(?: [A-Z][a-zA-Z]+)?)", text)
    if m:
        country = m.group(2)
        return ORIGIN_WORDS.get(country.lower(), country), m.group(0)
    if wine:
        for label, value in page["facts"]:
            if normalize_text(label) in ("region", "appellation", "sub region", "subregion", "unterregion",
                                         "anbaugebiet"):
                country = wine_region_country(value)
                if country:
                    return country, f"{label}: {value}"[:160]
    return "", ""


# =====================================================================================================
# 6. WATCHES
# TEMPORARY (hard-coded): watch shorthand in our descriptions and watch facts in shop titles.
# Used by template_filling/fill_by_rules.py and product_title.py.
# =====================================================================================================
# Watch descriptions glue colour + material + part into one word ('BLKLTHRSTRP' = black leather
# strap, 'WHMOPDL' = white mother of pearl dial). Split for template filling only (search queries
# keep their own shorthand). 'SIL' = silver before DL, silicone before STRP / BRC.
WATCH_PARTS = {"DL": "dial", "STRP": "strap", "STP": "strap", "BRC": "bracelet", "BRCT": "bracelet",
               "BNGL": "bangle"}
WATCH_COLOURS = {"BLK": "black", "BLU": "blue", "BLUE": "blue", "WH": "white", "WHT": "white", "WHITE": "white",
                 "SLV": "silver", "SIL": "silver", "GLD": "gold", "GLDN": "golden", "GL": "gold", "YG": "yellow gold",
                 "RG": "rose gold", "ROS": "rose", "GRN": "green", "GRY": "grey", "BRN": "brown", "BRWN": "brown",
                 "NVY": "navy", "NAVY": "navy", "CHAMP": "champagne", "CHMP": "champagne", "GUN": "gunmetal",
                 "BEIG": "beige", "YLW": "yellow", "TURQ": "turquoise", "PNK": "pink", "RED": "red", "PRPL": "purple",
                 "PRP": "purple", "MOP": "mother of pearl", "WHMOP": "white mother of pearl", "BLSH": "blush",
                 "ORG": "orange", "CRM": "cream", "IVR": "ivory", "SILWH": "silver white", "GRNDL": "green"}
WATCH_MATERIALS = {"LTHR": "leather", "SILC": "silicone", "SLCN": "silicone", "RUB": "rubber", "RBR": "rubber",
                   "SS": "stainless steel", "MSH": "mesh", "MESH": "mesh", "CER": "ceramic", "NYL": "nylon",
                   "TI": "titanium", "RES": "resin", "SIL": "silicone"}
# Watch code after the brand: M men / L ladies / U unisex / K kids / G gents + Q quartz / A automatic
WATCH_GENDER_CODES = {"M": "men", "L": "women", "U": "unisex", "K": "kids", "G": "men"}
WATCH_MOVEMENT_CODES = {"Q": "Quartz", "A": "Automatic"}
WATCH_TEMPLATES = ("Watches", "Watch Bands", "Smartwatch")
WATCH_CATEGORY = "Traditional watches"
# watch columns our description can answer (fill_by_rules.fill_from_description)
WATCH_DESCRIPTION_COLUMNS = ("dial color", "strap color", "color", "strap material", "movement")
WATCH_MATERIAL_WORDS = ["stainless steel", "leather", "rubber", "silicone", "resin", "nylon", "titanium",
                        "ceramic", "mesh", "fabric", "canvas", "gold", "steel"]


def split_watch_token(token):
    """'BLKLTHRSTRP' -> 'black leather strap', 'WHMOPDL' -> 'white mother of pearl dial',
    'SILSTRP' -> 'silicone strap' but 'SILDL' -> 'silver dial'. None when it can't be split."""
    t = re.sub(r"[^A-Z]", "", str(token).upper())
    suffix = next((s for s in sorted(WATCH_PARTS, key=len, reverse=True) if t.endswith(s) and len(t) > len(s)), None)
    if not suffix:
        return None
    keys = sorted(set(WATCH_COLOURS) | set(WATCH_MATERIALS), key=len, reverse=True)
    rest, words = t[:-len(suffix)], []
    while rest:
        key = next((k for k in keys if rest.startswith(k)), None)
        if not key:
            return None
        last = len(rest) == len(key)
        if key in WATCH_COLOURS and key in WATCH_MATERIALS:          # SIL: silver dial, silicone strap
            words.append(WATCH_MATERIALS[key] if (suffix != "DL" and last) else WATCH_COLOURS[key])
        else:
            words.append(WATCH_COLOURS.get(key) or WATCH_MATERIALS[key])
        rest = rest[len(key):]
    return " ".join(words + [WATCH_PARTS[suffix]])


def watch_gender_and_movement(description):
    """('men', 'Quartz') from the code after the brand ('MQ', 'LQ', 'MA', 'UQ', 'KQ'), else (None, None)."""
    import query_builder
    words = str(description or "").upper().split()
    for word in words[len(query_builder.brand_of(description).split()):][:2]:
        m = re.fullmatch(r"([MLUKG])([QA])", word.strip(",."))
        if m:
            return WATCH_GENDER_CODES.get(m.group(1)), WATCH_MOVEMENT_CODES.get(m.group(2))
    return None, None


def is_watch_product(product) -> bool:
    return product.get("DDF_TEMPLATE") in WATCH_TEMPLATES or (product.get("DDF_CATEGORY") or "") == WATCH_CATEGORY


def watch_words_of_description(description) -> str:
    """Our description with glued watch words split ('BLKLTHRSTRP' -> 'black leather strap') and the
    gender of the watch code added ('MQ' -> 'men')."""
    words = " ".join(split_watch_token(w) or w for w in description.split())
    gender, _movement = watch_gender_and_movement(description)
    if gender:
        words += f" {gender}"
    return words


def watch_value_from_description(attribute, text, description) -> str:
    """Dial colour / strap colour / strap material / movement our description states, else ''.
    `text` is the description in words (shorthand expanded), `description` the raw ITEM_DESC."""
    low = text.lower()
    if attribute in ("dial color", "strap color", "color"):
        m = re.search({"dial color": r"\b([a-z]+(?: of pearl)?) dial\b",
                       "strap color": r"\b([a-z]+) (?:leather |rubber |silicone |resin )?strap\b",
                       "color": r"$^"}[attribute], low)
        if m and m.group(1) not in ("the", "with", "and"):
            return m.group(1).title()
        return ""
    if attribute == "strap material":
        m = re.search(r"\b(stainless steel|leather|rubber|silicone|resin|nylon|titanium|ceramic|mesh|"
                      r"canvas|fabric|gold|plastic)\b(?= (?:bracelet|strap|band)|$)|"
                      r"\b(stainless steel|leather|rubber|silicone|resin|nylon|titanium|ceramic|mesh)\b", low)
        return (m.group(1) or m.group(2)).title() if m else ""
    if attribute == "movement":
        m = re.search(r"\b(automatic|quartz|solar|eco-?drive|mechanical|kinetic|hand-?wound)\b", low)
        movement = m.group(1).title() if m else watch_gender_and_movement(description)[1]   # MQ = men quartz
        return movement or ""
    return ""


def colour_words() -> list:
    """Colour words, longest first: config VARIANT_GROUPS colours + EXTRA_COLOURS + a few more."""
    import config
    colours = {w.lower() for group in config.VARIANT_GROUPS[1:2] for w in group}
    return sorted(colours | {w.lower() for w in config.EXTRA_COLOURS} | {"champagne", "gunmetal"},
                  key=len, reverse=True)


def watch_facts_from_title(text) -> dict:
    """Watch facts a shop writes in its product TITLE (no 'Label: value' line):
    'Dial Black' / 'Black Dial' -> dial color; 'Stainless Steel Band / Strap / Bracelet' -> strap
    material; a colour right before the band ('Brown Leather Strap') -> strap color - but never the
    colour that belongs to the dial ('Dial Black Stainless Steel Band': Black is the dial's)."""
    t = " " + " ".join(re.sub(r"[^a-z0-9 ]", " ", str(text or "").lower()).split()) + " "
    colour = "|".join(re.escape(c) for c in colour_words())
    material = "|".join(re.escape(m) for m in WATCH_MATERIAL_WORDS)
    out = {}
    dial_span, colour_after_dial = (-1, -1), False
    m = re.search(rf" dial (?:colou?r )?({colour})(?= )|(?<= )({colour}) dial ", t)
    if m:
        g = 1 if m.group(1) else 2
        out["dial color"] = m.group(g).title()
        dial_span = m.span(g)                   # this word is the dial's colour, not the strap's
        colour_after_dial = g == 1              # the shop writes 'Dial Black', not 'Black Dial'
    m = re.search(rf" ({material}) (?:strap|band|bracelet) ", t)
    if m:
        out["strap material"] = m.group(1).title()
    for m in re.finditer(rf"(?<= )({colour}) (?:(?:{material}) )?(?:strap|band|bracelet) ", t):
        # 'Dial Black Stainless Steel Band' (also when the shop repeats its title): Black is the dial's;
        # 'Blue Dial Brown Leather Strap': Brown is the strap's
        if m.span(1) != dial_span and not (colour_after_dial and re.search(r"\bdial (?:colou?r )?$", t[:m.start(1)])):
            out["strap color"] = m.group(1).title()
            break
    return out


# =====================================================================================================
# 7. JEWELLERY
# TEMPORARY (hard-coded): a jewellery piece's metal colour. Used by fill_by_rules.py.
# =====================================================================================================
METAL_COLOUR_TEMPLATES = ("earrings", "necklaces", "bracelets", "anklets", "charms pendants")
METAL_WORDS = {"rose gold": "Rose Gold", "pink gold": "Rose Gold", "white gold": "White Gold",
               "yellow gold": "Yellow Gold", "platinum": "Platinum", "sterling silver": "Silver"}
METAL_CODES = {"RG": "Rose Gold", "PG": "Rose Gold", "WG": "White Gold", "YG": "Yellow Gold"}


def metal_colour_in(text):
    """'18K Rose Gold' -> 'Rose Gold', else None."""
    return next((label for word, label in METAL_WORDS.items() if word in normalize_text(text)), None)


def metal_colour_from_description(description) -> str:
    """The one metal colour our description's codes name (RG / WG / YG / PG), else ''."""
    colours = [METAL_CODES[w] for w in str(description or "").upper().split() if w in METAL_CODES]
    return colours[0] if len(set(colours)) == 1 else ""


# =====================================================================================================
# 8. WINE
# TEMPORARY (hard-coded): appellations, regions, second wines, bottle sizes, the wine's name.
# Used by template_filling/page_facts.py and fill_by_rules.py.
# =====================================================================================================
# Wine appellations / regions -> their country. Used for country of origin of templates that have a
# Region column (wine), from our description ('PAUILLAC', 'ST EMILION') or a page's Region fact.
# Only names that belong to one country (an appellation is a legal place name, not a guess).
WINE_REGION_COUNTRY = {
    "France": ["bordeaux", "pauillac", "margaux", "saint julien", "st julien", "saint estephe", "st estephe",
               "saint emilion", "st emilion", "pomerol", "lalande de pomerol", "haut medoc", "medoc",
               "pessac leognan", "graves", "sauternes", "barsac", "fronsac", "bourgogne", "burgundy",
               "montrachet", "chablis", "meursault", "puligny montrachet", "chassagne montrachet",
               "gevrey chambertin", "chambertin", "vosne romanee", "nuits saint georges", "corton",
               "champagne", "rhone", "cotes du rhone", "chateauneuf du pape", "hermitage", "cote rotie",
               "rivesaltes", "roussillon", "languedoc", "alsace", "loire", "sancerre", "pouilly fume",
               "beaujolais", "provence", "cahors", "madiran", "jurancon", "banyuls", "vouvray"],
    "Italy": ["toscana", "tuscany", "bolgheri", "barolo", "barbaresco", "piemonte", "piedmont", "chianti",
              "brunello", "montalcino", "veneto", "amarone", "valpolicella", "sicilia", "sicily",
              "montepulciano", "friuli", "alto adige", "franciacorta", "prosecco"],
    "Spain": ["rioja", "ribera del duero", "priorat", "rias baixas", "toro", "jerez", "penedes", "cava"],
    "Portugal": ["douro", "porto", "dao", "alentejo", "vinho verde", "madeira"],
    "Germany": ["mosel", "rheingau", "pfalz", "rheinhessen", "nahe", "franken"],
    "Austria": ["wachau", "kamptal", "burgenland"],
    "Hungary": ["tokaj", "tokaji"],
    "United States of America": ["napa", "napa valley", "sonoma", "california", "oregon", "willamette",
                                 "paso robles", "washington state", "oakville", "rutherford"],
    "Australia": ["barossa", "barossa valley", "margaret river", "mclaren vale", "coonawarra", "eden valley",
                  "hunter valley", "yarra valley", "clare valley"],
    "New Zealand": ["marlborough", "central otago", "hawkes bay"],
    "Chile": ["maipo", "colchagua", "aconcagua", "casablanca valley", "rapel", "puente alto"],
    "Argentina": ["mendoza", "uco valley", "lujan de cuyo", "salta"],
    "South Africa": ["stellenbosch", "franschhoek", "paarl", "swartland", "constantia"],
    "Lebanon": ["bekaa"],
}
# Appellation in our description (folded) -> (Region, Sub region) for the Wine template, so
# 'ST EMILION' gives Bordeaux / Saint-Émilion without any page. Longest name wins.
WINE_APPELLATION_REGION = {
    "pauillac": ("Bordeaux", "Pauillac"), "margaux": ("Bordeaux", "Margaux"),
    "saint julien": ("Bordeaux", "Saint-Julien"), "saint estephe": ("Bordeaux", "Saint-Estèphe"),
    "saint emilion": ("Bordeaux", "Saint-Émilion"), "pomerol": ("Bordeaux", "Pomerol"),
    "lalande de pomerol": ("Bordeaux", "Lalande-de-Pomerol"), "haut medoc": ("Bordeaux", "Haut-Médoc"),
    "medoc": ("Bordeaux", "Médoc"), "pessac leognan": ("Bordeaux", "Pessac-Léognan"),
    "graves": ("Bordeaux", "Graves"), "sauternes": ("Bordeaux", "Sauternes"), "barsac": ("Bordeaux", "Barsac"),
    "fronsac": ("Bordeaux", "Fronsac"), "montrachet": ("Burgundy", "Montrachet"),
    "le montrachet": ("Burgundy", "Montrachet"), "chablis": ("Burgundy", "Chablis"),
    "meursault": ("Burgundy", "Meursault"), "puligny montrachet": ("Burgundy", "Puligny-Montrachet"),
    "chassagne montrachet": ("Burgundy", "Chassagne-Montrachet"),
    "gevrey chambertin": ("Burgundy", "Gevrey-Chambertin"), "vosne romanee": ("Burgundy", "Vosne-Romanée"),
    "nuits saint georges": ("Burgundy", "Nuits-Saint-Georges"), "corton": ("Burgundy", "Corton"),
    "chateauneuf du pape": ("Rhône", "Châteauneuf-du-Pape"), "hermitage": ("Rhône", "Hermitage"),
    "cote rotie": ("Rhône", "Côte-Rôtie"), "rivesaltes": ("Roussillon", "Rivesaltes"),
    "banyuls": ("Roussillon", "Banyuls"), "bolgheri": ("Tuscany", "Bolgheri"),
    "brunello di montalcino": ("Tuscany", "Montalcino"), "montalcino": ("Tuscany", "Montalcino"),
    "chianti classico": ("Tuscany", "Chianti Classico"), "barolo": ("Piedmont", "Barolo"),
    "barbaresco": ("Piedmont", "Barbaresco"), "napa valley": ("California", "Napa Valley"),
    "napa": ("California", "Napa Valley"), "oakville": ("California", "Oakville"),
    "rutherford": ("California", "Rutherford"), "sonoma": ("California", "Sonoma"),
    "margaret river": ("Western Australia", "Margaret River"), "barossa valley": ("South Australia", "Barossa Valley"),
    "barossa": ("South Australia", "Barossa Valley"), "mclaren vale": ("South Australia", "McLaren Vale"),
    "coonawarra": ("South Australia", "Coonawarra"), "ribera del duero": ("Castilla y León", "Ribera del Duero"),
    "rioja": ("Rioja", ""), "priorat": ("Catalonia", "Priorat"), "toscana": ("Tuscany", ""),
    "maipo": ("Central Valley", "Maipo Valley"), "puente alto": ("Central Valley", "Puente Alto"),
    "aconcagua": ("Aconcagua", ""), "mendoza": ("Mendoza", ""), "marlborough": ("Marlborough", ""),
}
# Wine names: words that end the estate name in our description (the brand is the words before them:
# 'CHATEAU LAFITE ROTHSCHILD PAUILLAC 2022' -> Chateau Lafite Rothschild). Appellations above, grape
# names of the template and any word with a digit also end it.
WINE_NAME_STOP = ["grand", "cru", "classe", "gcc", "gc", "1er", "1gcc", "2gcc", "3gcc", "4gcc", "5gcc",
                  "1ergcca", "1ergccb", "1ergcc", "pgcca", "pgccb", "gcca", "gccb", "vdn", "aoc", "doc", "docg",
                  "red", "white", "rouge", "rose", "brut", "magnum", "bin", "lny", "ep", "ltd", "ed", "limited",
                  "edition", "decanter", "release", "cabernet", "merlot", "shiraz", "syrah", "chardonnay", "pinot",
                  "sauvignon", "moscato", "prosecco", "malbec", "riesling", "tempranillo", "cuvee", "igp", "vdp"]
# Second wines: a page whose title / URL names one of these while our description doesn't - or the
# other way round - is ANOTHER wine (Chapelle d'Ausone is not Chateau Ausone). Matched on folded text.
WINE_IDENTITY_WORDS = [r"\bchapelle\b", r"\bcarruades\b", r"\bpavillon (?:rouge|blanc)\b", r"\ble petit\b",
                       r"\bpetit (?:mouton|cheval|lion)\b", r"\bles forts\b", r"\bclarence\b", r"\balter ego\b",
                       r"\bsecond (?:wine|vin)\b", r"\bconnetable\b", r"\bsirene\b", r"\bclos du marquis\b",
                       r"\bblason\b", r"\bfleur de\b", r"\bdame de\b", r"\bblanc\b"]
# Other bottle sizes: a page naming one that our description doesn't is another bottle
WINE_OTHER_BOTTLE_WORDS = [r"\b(?:double|d) ?magnum\b", r"\bmagnum\b", r"\bjeroboam\b", r"\bimperial\b",
                           r"\bhalf bottle\b", r"\bmathusalem\b", r"\bmethuselah\b", r"\bsalmanazar\b"]
WINE_NAME_PREFIXES = {"chateau", "ch", "domaine", "dom", "clos", "tenuta", "castello", "bodegas", "bodega", "weingut",
                      "maison", "quinta", "vieux", "cave", "cantina", "vina", "vinedo", "le", "la", "les", "di", "de"}
WINE_NAME_SMALL_WORDS = {"de", "du", "des", "d", "la", "le", "les", "di", "del", "della"}


def is_wine(product, template=None) -> bool:
    """A wine-like product: its template has a Region column (Wine)."""
    template = template or (read_template(product["DDF_TEMPLATE"]) if product.get("DDF_TEMPLATE") else None)
    return bool(template) and any(normalize_text(c["attribute"]) == "region" for c in template["columns"])


def wine_conflict(description, page_text) -> str:
    """Why a wine page (title + URL) is another wine than our description, else ''.
    A second wine (Chapelle d'Ausone for Chateau Ausone - or the other way round) or another bottle
    (double magnum for a 750 ml)."""
    import query_builder
    ours, theirs = normalize_text(query_builder.dejunk(description)), normalize_text(page_text)
    for pattern in WINE_IDENTITY_WORDS:
        if bool(re.search(pattern, ours)) != bool(re.search(pattern, theirs)):
            return "another wine (second wine)"
    if [p for p in WINE_OTHER_BOTTLE_WORDS if re.search(p, theirs) and not re.search(p, ours)]:
        return "another bottle size"
    return ""


def wine_region_country(text) -> str:
    """The country of a wine region / appellation named in the text ('PAUILLAC' -> France), else ''."""
    t = " " + normalize_text(text) + " "
    for country, names in WINE_REGION_COUNTRY.items():
        if any(f" {name} " in t for name in names):
            return country
    return ""


def wine_appellation(text):
    """(name, (region, sub region)) of the longest wine appellation named in the text, else None."""
    t = " " + normalize_text(text) + " "
    for name in sorted(WINE_APPELLATION_REGION, key=len, reverse=True):
        if f" {name} " in t:
            return name, WINE_APPELLATION_REGION[name]
    return None


# A quality class is not a place: 'Appellation: AOP (AOC)' must not fill Region / Sub region.
WINE_CLASSIFICATION_ONLY = re.compile(
    r"^(?:(?:aop|aoc|doc|docg|igp|igt|ava|vdp|vqa|do|doca|pdo|pgi|ac|vin de france|vin de pays|"
    r"appellation d.?origine (?:contr[oô]l[eé]e|prot[eé]g[eé]e)|indicazione geografica tipica|"
    r"denominazione di origine controllata(?: e garantita)?)[\s,/()]*)+$", re.I)


def is_wine_classification_only(text) -> bool:
    """'AOP (AOC)', 'DOCG', 'Appellation d'Origine Contrôlée': a quality class, no region named."""
    return bool(WINE_CLASSIFICATION_ONLY.match(str(text or "").strip()))

def wine_name(description, template) -> str:
    """The wine's name: description words before the first appellation / year / size / grape /
    classification word, at most 5 words, in title case ('de', 'du', 'des' lower case)."""
    import query_builder
    words = query_builder.dejunk(description).split()
    stop = {w.lower() for w in WINE_NAME_STOP}
    places = [n for names in WINE_REGION_COUNTRY.values() for n in names] + list(WINE_APPELLATION_REGION)
    grape_column = next((c for c in template["columns"] if normalize_text(c["attribute"]) == "grape variety"), None)
    grapes = [normalize_text(g) for g in (grape_column or {}).get("codes", {}) if len(normalize_text(g)) >= 5]
    # 'ST' = Saint in wine names: 'ST EMILION' is the appellation
    folded = [normalize_text({"ST": "SAINT", "STE": "SAINTE"}.get(w.upper(), w)) for w in words]
    out = []
    for i, word in enumerate(folded):
        rest = " ".join(folded[i:]) + " "
        named = [x for x in out if normalize_text(x) not in WINE_NAME_PREFIXES]   # 'CHATEAU MARGAUX': Margaux
        if words[i] == "&" and named:                                              # 'BARRETT & BARRETT'
            out.append("&")
            continue
        if (not word or re.search(r"\d", word) or word in stop or any(rest.startswith(n + " ") for n in places)
                or any(rest.startswith(g + " ") for g in grapes)):
            if named:
                break
            if re.search(r"\d", word or "0"):
                return ""
        out.append(words[i])
        if len(out) >= 5:
            break
    return " ".join(w.lower() if (j and w.lower() in WINE_NAME_SMALL_WORDS - {"la", "le", "les"})
                    else "-".join(x.capitalize() for x in w.split("-")) for j, w in enumerate(out))


# =====================================================================================================
# 9. MODEL ANSWER WORDS
# TEMPORARY (hard-coded): words the checks of a model's answer use. Used by answer_checks.py.
# =====================================================================================================
# parts of a product a 'Color' / 'Material' line may be about
PART_WORDS = {"case", "strap", "dial", "bezel", "ring", "band", "bracelet", "crystal", "buckle", "clasp", "lens",
              "frame", "cap", "barrel", "nib", "lining", "sole", "handle"}
# a line label made only of these does not say which part it is about
GENERIC_LABEL_WORDS = {"color", "colour", "material", "materials", "finish", "size", "type", "colors", "colours"}
# label word -> the property it gives ('Dial Color' gives a colour, not a finish)
PROPERTY_OF_WORD = {"color": "colour", "colour": "colour", "colors": "colour", "colours": "colour",
                    "finish": "finish", "material": "material", "materials": "material", "size": "size",
                    "shape": "shape", "width": "size", "diameter": "size", "thickness": "thickness"}
