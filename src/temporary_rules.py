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
# Search questions for empty compulsory columns (template_filling/gap_search.py): one per missing field,
# naming the field directly, in the words spec tables use (user, 2026-12-06: 'country of origin', not
# 'where is it made'). {product} = '<Brand> <model code> <thing>' ('Tissot T1504103639100 watch').
# Columns not listed get SEARCH_QUESTION_DEFAULT. Edit freely - one line per column.
SEARCH_QUESTIONS = {
    "dial finish": "what is the dial finish of the {product}",
    "dial color": "what is the dial colour of the {product}",
    "country of origin": "what is the country of origin of the {product}",
    "watch case": "what is the case shape of the {product}",
    "case size": "what is the case size of the {product}",
    "strap color": "what is the strap colour of the {product}",
    "strap material": "what is the strap material of the {product}",
    "movement": "what is the movement of the {product}",
    "gender": "what is the gender of the {product}",
    "product marketing": "{product} product description",
}
SEARCH_QUESTION_DEFAULT = "what is the {column} of the {product}"
# one question for several missing fields at once (user 2026-12-09: fewer searches, fewer robot checks)
SEARCH_QUESTION_ALL = "{product} specifications"
# the thing a product of the template is called in a question ('watch', not 'watches')
SEARCH_QUESTION_NOUN = {"Watches": "watch", "Smartwatch": "smartwatch", "Watch Bands": "watch band"}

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
                          "herkunftsland", "pays", "country of manufacture"],
    "size":["volume", "capacity", "content", "net content", "size ml"],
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


# British and US spelling are the same word: 'Contains sulphites' states the allergen 'Sulfites'.
# Word starts, so plurals and other endings follow ('sulphites', 'colours', 'flavoured').
SPELLING_VARIANTS = {"sulphite": "sulfite", "sulphur": "sulfur", "colour": "color", "flavour": "flavor",
                     "aluminium": "aluminum", "grey": "gray", "fibre": "fiber", "centre": "center",
                     "litre": "liter", "metre": "meter", "odour": "odor"}


def us_spelling(text) -> str:
    """The text with British spellings in US form ('sulphites' -> 'sulfites', 'colour' -> 'color')."""
    for british, american in SPELLING_VARIANTS.items():
        text = re.sub(rf"\b{british}", american, text, flags=re.I)
    return text


def translate_foreign_words(text) -> str:
    """Folded text with foreign value words in English ('rot' -> 'red', 'trocken' -> 'dry') and
    British spellings in US form ('sulphites' -> 'sulfites')."""
    t = us_spelling(normalize_text(text))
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
# a number column -> {unit on the page: (unit we write, multiplier)}. The client writes water resistance in
# metres (user 2026-12-08): 5 ATM / 5 bar -> 50 m (1 ATM = 10 m, the watch industry's rating).
UNIT_CONVERSIONS = {"water resistance": {"atm": ("m", 10), "bar": ("m", 10)}}
# a page that is not a product page, whatever product it names: videos, live streams, support / manual /
# FAQ pages, magazine articles (2026-12-09: 'amazon.in/live/video/...' was kept as an information page)
NOT_PRODUCT_PAGE_URL = re.compile(r"/live/video|/videos?/|youtube\.com|youtu\.be|/support/|/manuals?/|/faqs?\b"
                                  r"|/magazine/|/help/|/hc/|\.pdf$", re.I)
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
                    r"^shop for |\bat jomashop\b|: amazon\.|"
                    # shop / seller text, not the product (watch test 2026-12-04)
                    r"^buy (?:the )?|^comprar |\benv[ií]o\b|\bofficial warranty\b|\bdelivery across\b|"
                    r"\bwarranty\b.*\bdelivery\b|\bauthori[sz]ed (?:dealer|distributor|retailer)\b|"
                    r"\bdistribuidor\b|\bgarant[ií]a\b|\b(?:at|from) [a-z]+ watches\.?$|^about this item\b|"
                    r"\btrue manufacture d.horlogerie\b|\bexperience luxury with\b|"
                    # 'Shop Ladies Quartz ... Watch - EU6062-50D by Citizen. Buy Citizen ...' (2026-12-06)
                    r"^shop\b|\bbuy [a-z]+ (?:online|watch(?:es)?|at|from)\b|\bbuy [a-z]+\.")
# One sentence of a page description that is about buying, not the product: never sent to a model
# ('Processing time: 1-3 business days', 'Buy ... at lowest prices ... EMI option, Cash on Delivery').
SHOP_SENTENCE = (r"^(?:shop|buy|order)\b|\bprocessing time\b|\bbusiness days\b|\bcash on delivery\b|"
                 r"\bfree (?:shipping|delivery|returns?)\b|\bemi\b|\blowest prices?\b|\badd to (?:cart|bag)\b|"
                 r"\b(?:in|out of) stock\b|\breturn policy\b|\beasy returns?\b|\bpayment is received\b")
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
        if normalize_text(label) in labels and 0 < len(value.split()) <= 4 \
                and not is_shop_market_fact(label, value):          # 'Country: US' = the shop's market
            return ORIGIN_WORDS.get(normalize_text(value), value.strip().title()), f"{label}: {value}"[:160]
    # a fact answered 'No' says the opposite: 'Swiss Made: No' (hollandwatchgroup) is not Swiss Made
    text = " ".join([page.get("title", ""), page.get("description", "")]
                    + [f"{label} {value}" for label, value in page["facts"]
                       if normalize_text(value) not in ("no", "false", "none", "n", "0", "nein", "non")])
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
                 "SLV": "silver", "SIL": "silver", "SILV": "silver", "GLD": "gold", "GLDN": "golden", "GL": "gold", "YG": "yellow gold",
                 "RG": "rose gold", "ROS": "rose", "GRN": "green", "GRY": "grey", "BRN": "brown", "BRWN": "brown",
                 "NVY": "navy", "NAVY": "navy", "CHAMP": "champagne", "CHMP": "champagne", "GUN": "gunmetal",
                 "BEIG": "beige", "YLW": "yellow", "TURQ": "turquoise", "PNK": "pink", "RED": "red", "PRPL": "purple",
                 "PRP": "purple", "MOP": "mother of pearl", "WHMOP": "white mother of pearl", "BLSH": "blush",
                 "ORG": "orange", "CRM": "cream", "IVR": "ivory", "SILWH": "silver white", "GRNDL": "green"}
# Colour columns take a value only when it names a colour ('Dial: Crystal Glass' is the glass, not the
# dial colour - watch test 2026-12-06). Used by template_filling/value_matching.py for every source.
COLOUR_CHECKED_COLUMNS = ("dial color", "strap color", "case color")
COLOUR_WORDS = set(WATCH_COLOURS.values()) | {
    "silver", "gold", "golden", "rose", "two tone", "two-tone", "bicolor", "bi-color", "multicolour", "multicolor",
    "multi", "transparent", "clear", "bronze", "teal", "copper", "tan", "camel", "burgundy", "maroon", "khaki",
    "olive", "aqua", "lilac", "violet", "anthracite", "charcoal", "slate", "mint", "coral", "salmon", "rhodium",
    "pearl", "nude", "taupe", "cognac", "steel", "platinum", "skeleton", "gray", "midnight", "sky", "ice"}


# A colour cell holds a colour only: 'Silver-tone stainless steel' names the material too (2026-12-06)
MATERIAL_WORDS = {"leather", "silicone", "rubber", "stainless", "steel", "mesh",
                     "ceramic", "nylon", "titanium", "resin", "glass", "crystal", "plastic", "metal", "brass",
                     "alloy", "sapphire", "mineral", "acetate", "fabric", "canvas", "aluminium", "aluminum"}


def names_a_material(text) -> bool:
    """True when the text names a material ('stainless steel', 'leather') - not a colour value."""
    return bool(set(re.findall(r"[a-z]+", str(text or "").lower())) & MATERIAL_WORDS)


# A finish cell holds a finish: 'Silver-tone stainless steel' is a colour + material (2026-12-06)
FINISH_CHECKED_COLUMNS = ("case finish", "strap finish", "bezel finish")
FINISH_WORDS = {"polished", "brushed", "satin", "satined", "matte", "matt", "gloss", "glossy", "sandblasted",
                "blasted", "bead", "hammered", "mirror", "pvd", "ip", "plated", "coated", "lacquered",
                "textured", "engraved", "guilloche", "frosted", "microblasted", "dlc", "sunray", "vertical",
                "circular", "grained", "smooth", "shiny"}
# 'plated'/'coated' with a material ('blue-plated stainless steel') still name the colour + material
FINISH_ONLY_WITH = {"plated", "coated", "pvd", "ip", "dlc"}


def is_finish_value(text) -> bool:
    """True when the text names a surface finish ('Brushed, Polished', 'Gloss') and not only a
    colour + material ('Silver-tone stainless steel', 'blue-plated stainless steel')."""
    words = set(re.findall(r"[a-z]+", str(text or "").lower()))
    found = words & FINISH_WORDS
    if not found:
        return False
    return not (found <= FINISH_ONLY_WITH and words & MATERIAL_WORDS)


# 'Country: US' on some shops (hollandwatchgroup, auer) is the shop's market, not the origin
# (2026-12-06): a bare 'country' label with a 2-letter code is never the country of origin
MARKET_COUNTRY_LABELS = {"country", "land", "pays"}


def is_shop_market_fact(label, value) -> bool:
    """'Country: US' - a shop's market code, not where the product is made."""
    folded = re.sub(r"[^a-z ]", "", str(label or "").lower()).strip()
    return folded in MARKET_COUNTRY_LABELS and bool(re.fullmatch(r"\s*[A-Za-z]{2}\s*", str(value or "")))


# 'Water Proof: Yes' needs a waterproof watch: a splash / shower / hand-wash rating is only
# water RESISTANT ('This means the watch is splash waterproof.', 3 bar) (2026-12-06)
WATER_PROOF_COLUMNS = ("water proof", "waterproof")
SPLASH_WORDS = re.compile(r"\b(?:splash\w*|shower|wash(?:ing)? (?:your )?hands|rain\w*|resistan\w*)\b", re.I)


def is_colour_value(text) -> bool:
    """True when the text names a colour: 'Midnight Blue', 'Silver & Gold', 'Mother of Pearl', 'Two Tone'."""
    t = " " + re.sub(r"[^a-z]+", " ", str(text or "").lower()) + " "
    return any(f" {w.replace('-', ' ')} " in t for w in COLOUR_WORDS)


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
    from search_queries import item_description
    words = str(description or "").upper().split()
    for word in words[len(item_description.brand_of(description).split()):][:2]:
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
        colours = {v.lower() for v in WATCH_COLOURS.values()} | {
            "silver", "gold", "rose", "two tone", "multicolour", "multicolor", "transparent", "bronze", "teal"}
        # only a colour word ('ECODRIVE LTHRSTRP' gave strap colour 'Ecodrive', 2026-12-04)
        # ... and 'SNOWFLAKEDL' is a dial pattern, not a colour
        if m and m.group(1) not in ("the", "with", "and") and (m.group(1) in colours or m.group(1).endswith("of pearl")):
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
    # '/', '|', ',' and dashes between words separate parts: in 'Sedna Gold / Black / Bracelet'
    # Black is not the bracelet's colour ('_' stays as a boundary word)
    t = re.sub(r"\s*[/|,;–—]\s*|\s+-\s+", " _ ", str(text or "").lower())
    t = " " + " ".join(re.sub(r"[^a-z0-9_ ]", " ", t).split()) + " "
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
# A watch description's metal word is its COLOUR ('Fossil Harlow Black Dial 22mm ES5496 Black/Yellow Gold'
# is a gold-tone steel watch, not gold - delivered records, 2026-12-06). The material columns read from a
# description ignore it unless it says real gold ('18K', 'karat', 'solid gold').
MATERIAL_FROM_DESCRIPTION_COLUMNS = ("case material", "strap material", "top ring material")
METAL_COLOUR_IN_NAME = re.compile(r"\b(?:yellow |rose |pink |white |champagne )?(?:gold|silver)(?:[- ]?tone)?\b", re.I)
REAL_METAL = re.compile(r"\b(?:\d{1,2}\s?k|\d{1,2}\s?kt|karat|carat|solid gold|sterling)\b", re.I)


def description_for_material(text) -> str:
    """The description with its metal colour words removed, unless it names real gold / silver."""
    return text if REAL_METAL.search(text or "") else METAL_COLOUR_IN_NAME.sub(" ", text or "")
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
    from search_queries import item_description
    ours, theirs = normalize_text(item_description.dejunk(description)), normalize_text(page_text)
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
    from search_queries import item_description
    words = item_description.dejunk(description).split()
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


# =====================================================================================================
# 10. BRANDS AND CATEGORIES (search)
# TEMPORARY (hard-coded): brand spellings, multi-word brands, the rule category of a description,
# category shorthand, region suffixes. Used by src/search_queries/.
# =====================================================================================================
# Ingredient phrases that contain a variant word but are not the variant ('camel milk' chocolate
# can be the DARK edition). Removed before variant words are looked for.
NON_VARIANT_PHRASES = ["CAMEL MILK", "COCONUT MILK", "ALMOND MILK", "OAT MILK", "WHITE BOX"]
# ---- Product categories (src/search_queries/item_shorthand.py). Each category has its own abbreviations, model-code
# rules, variant attributes (what must match: colour, shade, platform, edition, pack) and queries.
# Brand -> category; brands not listed are found by keywords (CATEGORY_KEYWORDS), else "other".
BRAND_CATEGORY = {
    "LACOSTE": "apparel",
    "MAC": "cosmetics", "E LAUDER": "cosmetics", "ESTEE LAUDER": "cosmetics", "CLINIQUE": "cosmetics",
    "CHOPARD": "jewellery",
    **{b: "watch" for b in ["CASIO", "GUESS", "ALBA", "ORIENT", "MOVADO", "WESTAR", "VERSACE", "TISSOT",
                            "CONTINENTAL", "SWATCH", "MIDO", "KENNETH COLE", "OMEGA", "AIGNER",
                            "FLIK FLAK", "BAUME & MERCIER", "SEIKO", "RADO", "CERRUTI", "ICE WATCH",
                            "LONGINES", "TAG HEUER", "CITIZEN", "HUGO BOSS"]},
    **{b: "electronics" for b in ["APPLE", "SAMSUNG", "BOSE", "SKULLCANDY", "XIAOMI", "PANASONIC",
                                  "BEATS", "KINDLE", "LOGITECH", "DYSON", "NINTENDO", "LENOVO", "NOKIA",
                                  "THERABODY", "HTC", "MICROSOFT", "GOOGLE"]},
    **{b: "accessory" for b in ["PANZERGLASS", "PROMATE", "INVISIBLE", "MR LIGHT"]},
    "DURACELL": "battery",
    "ACCU-CHEK": "health", "ACCUCHECK": "health",
    "PATCHI": "food", "SAMHA": "food",
    "MONT BLANC": "pen", "MONTBLANC": "pen",
}
# (category, regex on the upper-case description), first match wins; checked BEFORE the brand
# when the regex is decisive (a game title starts with any word, e.g. "CALL OF DUTY ... PS5 GAME")
CATEGORY_KEYWORDS = [
    ("game", r"\bGAME\b|\b(PS4|PS5|NSW2|XBSX|XB1)\b.*\bGAME"),
    ("battery", r"\bBATTER(Y|IES)\b"),
    ("food", r"\b(CHOC|CHOCO|CHOCOLATE|KUNAFA|BON BON|BISCUIT|DATES)\b"),
    ("cosmetics", r"\b(LIPSTICK|FOUNDATION|CONCEALER|MASCARA|EDP|EDT|EAU DE PARFUM|SERUM|BLUSH|LIP OIL)\b"),
]
# Category of POLICE depends on the range code: 'BP' = bags/belts/pens (leather goods)
BRAND_RANGE_CATEGORY = {("POLICE", "BP"): "accessory", ("POLICE", "MQ"): "watch",
                        ("POLICE", "MA"): "watch", ("POLICE", "LQ"): "watch"}
# How to write the brand in a search query (the description's shorthand finds little)
BRAND_SEARCH_NAMES = {"E LAUDER": "Estee Lauder", "MONT BLANC": "Montblanc", "MONTBLANC": "Montblanc",
                      "ACCUCHECK": "Accu-Chek", "FC": "EA Sports FC", "MR LIGHT": "Mr Light",
                      "INVISIBLE": "InvisibleShield",
                      # shop abbreviations of brands (input file, 2026-11-30)
                      "B BROWN": "Bobbi Brown", "E ARDEN": "Elizabeth Arden", "T MUGLER": "Mugler",
                      "P RABANNE": "Rabanne", "N RODRIGUEZ": "Narciso Rodriguez", "H BOSS": "Hugo Boss",
                      "NIV": "Nivea", "LAMER": "La Mer", "L OREAL": "L'Oreal", "VS": "Victoria's Secret",
                      "MUFE": "Make Up For Ever", "MAKEUP FOREVER": "Make Up For Ever",
                      "D&G": "Dolce & Gabbana", "JPG": "Jean Paul Gaultier", "CK": "Calvin Klein",
                      "GLOW & LOVELY": "Glow & Lovely", "COOL & COOL": "Cool & Cool",
                      "DAVID BECHAM": "David Beckham"}     # typo in the input
# Shop notations rewritten before a description is read (codes, sizes, search text):
# (regex, replacement). 'EP2016' = en primeur 2016 -> the vintage 2016, not a model code.
DESC_REWRITES = [(r"\bEP((?:19|20)\d{2})\b", r"\1")]
# Brands of more than one word: the first word alone would be ambiguous ('PRETTY', 'MY', 'LA').
# tools\brand_candidates.py lists candidates from a new input file.
MULTIWORD_BRANDS = ["E LAUDER", "ESTEE LAUDER", "MONT BLANC", "KENNETH COLE", "FLIK FLAK",
                    "MR LIGHT", "BAUME & MERCIER", "ICE WATCH", "TOMMY HILFIGER",
                    "MICHAEL KORS", "CALVIN KLEIN", "HUGO BOSS", "ARMANI EXCHANGE",
                    "B BROWN", "E ARDEN", "T MUGLER", "P RABANNE", "N RODRIGUEZ", "H BOSS", "L OREAL",
                    "LA MER", "MERLIN CRAFT", "ELIE SAAB", "PRETTY MISS", "EMIRATES PRIDE", "SOL DE JANEIRO",
                    "FREDERIQUE CONSTANT", "AMAZING CREATION", "JUST CAVALLI", "COLOUR ME", "BOBBI BROWN",
                    "DAVID BECKHAM", "DAVID BECHAM", "DR PAWPAW", "KARL LAGERFELD", "MAKEUP FOREVER", "TOXIC WASTE",
                    "GRAND SEIKO", "BANANA BOAT", "JIMMY CHOO", "MARC JACOBS", "PACO RABANNE",
                    "ROBERTO CAVALLI", "JELLY BELLY", "MOUTON CADET", "CLOS FOURTET", "MAISON MARGIELA",
                    "MY ARCADE", "LE LABO", "GLOW & LOVELY", "GLOW&LOVELY", "COOL & COOL", "COOL&COOL", "CREME 21",
                    "KINGDOM DATES"]
BRAND_SEARCH_NAMES_BY_CATEGORY = {("MAC", "cosmetics"): "MAC Cosmetics"}
# Category shorthand -> words a page uses ("" = drop). The global ABBREV in search_queries/item_description (watch
# shorthand: M=men, GD=gold, ...) is used only for watch / jewellery / apparel.
CATEGORY_ABBREV = {
    "cosmetics": {"DW": "double wear", "FU": "futurist", "FUT": "futurist", "ESSNTL": "essential",
                  "RN": "re-nutriv", "UD": "ultimate diamond", "LTN": "lotion", "SER": "serum",
                  "PWR": "power", "CLLCTN": "collection", "MOIST": "moisture", "EXF": "exfoliating",
                  "BRT": "bright", "SOL": "solar", "MU": "makeup", "BRIL": "brilliance", "AQUA": "aqua",
                  "VIT": "vitamin", "CH": "chubby", "BAL": "balm", "S25": "", "PREFILL": "",
                  "EDP": "eau de parfum", "EDT": "eau de toilette", "NEUT": "neutral", "ES": "eyeshadow",
                  "TINT": "tint", "MAC": "", "USLIGHT": "light", "USMED": "medium", "USDEEP": "deep",
                  "MED": "medium", "DP": "deep"},
    "game": {"XBSX": "Xbox Series X", "XB1": "Xbox One", "PS5": "PS5", "PS4": "PS4",
             "NSW2": "Nintendo Switch 2", "NSW": "Nintendo Switch", "NS": "Nintendo Switch",
             "GAME": "", "GD": "", "ZM": "", "PEGI": "", "PEGI-EN": "", "NMA": "", "CIB": "",
             "CATRIDGE": "", "CARTRIDGE": "", "SWITCH": "Nintendo Switch"},
    "pen": {"FP": "fountain pen", "RB": "rollerball", "BP": "ballpoint pen", "LE": "limited edition",
            "SE": "special edition", "MST": "meisterstuck", "MOA": "masters of art", "GCH": "great characters",
            "WE": "writers edition", "MOP": "mother of pearl"},
    "jewellery": {"NL": "necklace", "NE": "necklace", "NLC": "necklace", "PE": "pendant", "PD": "pendant",
                  "PNDT": "pendant", "PEDT": "pendant", "BR": "bracelet", "BRC": "bracelet", "BG": "bangle",
                  "BNG": "bangle", "BNGL": "bangle", "RI": "ring", "RNG": "ring", "ER": "earrings",
                  "H": "happy", "HDIA": "happy diamonds", "HHEART": "happy hearts", "DMD": "diamond",
                  "DIA": "diamond", "SAPH": "sapphire", "MAL": "malachite", "RND": "round",
                  "BRILL": "brilliant", "SZM": "", "MOP": "mother of pearl"},
    "electronics": {"TWS": "true wireless", "WLS": "wireless", "ANC": "noise cancelling", "W11": "",
                    "WI11": "", "DS": "dual sim", "AE/A": "", "ZM/A": ""},
    "accessory": {"BP": "", "W/SS": "with stainless steel", "TRIMS": "trims", "TXTRD": "textured",
                  "MONOGRM": "monogram", "UB": "", "LB": "", "MR": ""},
    "battery": {"PACK": "pack"},
    "health": {},
    "food": {"CHOCO": "chocolate", "CHOC": "chocolate", "PIST": "pistachio"},
}
# Glued cosmetics shorthand split into words ('SIPMATTEPOWDERFOUN' -> stay-in-place matte powder foundation)
COSMETIC_FRAGMENTS = {"SIP": "stay-in-place", "MATTE": "matte", "POWDER": "powder", "FOUN": "foundation",
                      "FUT": "futurist", "SOFT": "soft", "TOUCH": "touch", "SKIN": "skin",
                      "CEAL": "concealer", "SKINCEAL": "skincealer", "LIP": "lip", "LINER": "liner",
                      "BALM": "balm", "GLOW": "glow", "BRIGHT": "bright", "PRIMER": "primer"}
# Region / market suffixes after a model code ('GBD-200SM-1A5DR' is sold as 'GBD-200SM-1A5'):
# file names often carry the code without them
CODE_REGION_SUFFIXES = ["VDF", "VDR", "DR", "DF", "ER", "JF", "PR", "CR", "CF", "EF"]
# Brands whose colour code may follow the style code as a separate token ('PH4012 001')
STYLE_COLOUR_BRANDS = ["LACOSTE"]


# =====================================================================================================
# 11. DDF TEMPLATE OF A PRODUCT
# TEMPORARY (hard-coded): input Template labels -> DDF category, template file aliases, and the
# description rules that give a template when the input has none. Used by search_queries/ddf_classify.py.
# TEMPLATE_DESC_RULES: (template file, regex on the upper-case description, rule categories it may
# apply to or None = any); first match wins; no rule = NO_TEMPLATE (see config.TEMPLATE_FROM_DESCRIPTION).
# =====================================================================================================
TEMPLATE_FILE_ALIASES = {        # input label -> template file name (without .xlsx)
    "Perfume": "Perfume & Cologne", "Fragrance": "Perfume & Cologne", "After Shave": "Aftershave",
    "Watch": "Watches", "Case": "Mobile Phone Cases", "Charm": "Charms & Pendants",
    "Tab": "Tablet Computers", "Headphone": "Headphones & Headsets", "Mobile": "Mobile Phones",
    "Screen Pro": "Screen Protectors", "Foundation": "Foundations & Concealers",
    "Concealer": "Foundations & Concealers", "Blusher & Bronzer": "Blushes & Bronzers",
    "Candy": "Candy & Chocolate", "Chocolate": "Candy & Chocolate", "Necklace": "Necklaces",
    "Pen": "Pens", "Hairdry": "Hair Dryers",
}
TEMPLATE_DESC_RULES = [
    # watches family: bands and smart watches before plain watches
    ("Smartwatch", r"\bSMART ?WATCH|\bAPPLE WATCH\b|\bGALAXY WATCH\b|\bWATCH ?(?:ULTRA|SE|SERIES)\b|"
                   r"\bTAG HEUER\b.*\bCONNECTED\b|\bGARMIN\b.*\b(?:FENIX|FORERUNNER|VENU|EPIX)\b", None),
    ("Watch Bands", r"\bWATCH ?(?:BAND|STRAP)S?\b|\b\d{2}MM\b.*\b(?:SPORT|SOLO|MILANESE|BRAIDED|TRAIL|ALPINE|OCEAN) ?LOOP|"
                    r"\b\d{2}MM\b.*\b(?:SPORT|LINK|LEATHER|NIKE SPORT|OCEAN) ?BAND\b", ("electronics", "watch", "accessory")),
    ("Watches", r".", ("watch",)),
    # a watch written the shop's way (gender code / dial + case size) under a jeweller's brand
    ("Watches", r"\b(?:MQ|LQ|MA|LA|GQ|UQ)\b.*\b\d{2}(?:\.\d+)?MM\b|[A-Z]{2,}DL\b.*\b\d{2}(?:\.\d+)?MM\b", ("jewellery", "accessory")),
    # fragrance
    ("Aftershave", r"\bAFTER ?SHAVE\b|\bA/S\b", None),
    ("Perfume & Cologne", r"\bEDP\b|\bEDT\b|\bEDC\b|\bPARFUM\b|\bPERFUME\b|\bEAU DE\b|\bCOLOGNE\b", None),
    # colour cosmetics (lip liner / brow pencil fit no template: left out)
    ("Lipstick", r"\bLIP ?STICK\b|\bLIPSTICK\b|\bLUSTREGLASS\b|\bMATTE LIP\b(?!.*LINER)", ("cosmetics",)),
    ("Mascara", r"\bMASCARA\b", ("cosmetics",)),
    ("Eyeliner", r"\bEYE ?LINER\b|\bKOHL\b|\bKAJAL\b|\bEYE PENCIL\b", ("cosmetics",)),
    ("Foundations & Concealers", r"\bFOUND(?:ATION)?\b|POWDERFOUN|\bCONCEALER\b|\bCONCLR\b|SKINCEAL|\bSTUDIO FIX FLUID\b|"
                                 r"\bSKIN TINT\b|\bDOUBLE WEAR STAY-IN-PLACE (?:SPF|MAKEUP)", ("cosmetics",)),
    ("Blushes & Bronzers", r"\bBLUSH(?:ER)?\b|\bBRONZER\b", ("cosmetics",)),
    ("Highlighters & Luminizers", r"\bHIGHLIGHTER\b|\bLUMINI[SZ]ER\b|\bSTROBE\b", ("cosmetics",)),
    ("Nail Polishes", r"\bNAIL (?:POLISH|LACQUER|COLOU?R)\b|\bNAIL ENAMEL\b", None),
    # skincare / body / hair
    ("Deodorant & Anti-Perspirant", r"\bDEO(?:DORANT)?\b|\bANTI-?PERSPIRANT\b", None),
    ("Shampoo & Conditioner", r"\bSHAMPOO\b|\bCONDITIONER\b", None),
    ("Body Wash", r"\bBODY WASH\b|\bSHOWER GEL\b", None),
    ("Body Oil", r"\bBODY OIL\b", None),
    ("Bar Soap", r"\bBAR SOAP\b|\bSOAP BAR\b", None),
    # jewellery (retail shorthand: NL/NE necklace, ER earrings, PNDT pendant, BRC/BRCLT bracelet)
    ("Earrings", r"\bEARRINGS?\b|\bER\b|\bEAR ?STUDS?\b", ("jewellery",)),
    ("Necklaces", r"\bNECKLACE\b|\bNLC?\b|\bNKLC\b|\bNE\b|\bCHOKER\b", ("jewellery",)),
    ("Charms & Pendants", r"\bPENDANT\b|\bPNDT\b|\bPEND\b|\bPEDT\b|\bPE\b|\bCHARM\b", ("jewellery",)),
    ("Bracelets", r"\bBRACELET\b|\bBRCLT\b|\bBANGLE\b|\bBNGL\b|\bBG\b|\bBRC\b|\bBR\b", ("jewellery",)),
    ("Anklets", r"\bANKLET\b", ("jewellery",)),
    # phones, tablets, audio, power (accessories before the device itself)
    ("Screen Protectors", r"\bSCREEN ?PROTECTOR\b|\bTEMPERED GLASS\b", None),
    ("Mobile Phone Cases", r"\b(?:PHONE|IPHONE|GALAXY|SMARTPHONE)\b.*\bCASE\b|\bCASE\b.*\b(?:IPHONE|GALAXY)\b", ("electronics", "accessory")),
    ("Mobile Phone Stands", r"\bPHONE (?:STAND|HOLDER)\b", None),
    ("Stylus Pens", r"\bSTYLUS\b|\bAPPLE PENCIL\b|\bS ?PEN\b|\bDIGITAL PENCIL\b|\bCRAYON\b", ("electronics",)),
    ("Power Adapters & Chargers", r"\bCHARGER\b|\bPOWER ?(?:ADAPTER|BANK)\b|\bTRAVEL ADAPTER\b", ("electronics",)),
    ("Headphones & Headsets", r"\bHEADPHONES?\b|\bHEADSETS?\b|\bEARBUDS?\b|\bEARPHONES?\b|\bAIRPODS\b|\bBUDS\d?\b", None),
    ("Speakers", r"\bSPEAKERS?\b|\bSOUNDBAR\b", ("electronics",)),
    # a keyboard / folio / case FOR an iPad is not a tablet (keyboards fall through to Keyboards below)
    ("Tablet Computers", r"^(?!.*\b(?:KEYBOARD|FOLIO|CASE|COVER|PENCIL|STAND|SLEEVE)\b).*(?:\bIPAD\b|\bGALAXY TAB\b|\bTABLET\b)",
     ("electronics",)),
    ("Mobile Phones", r"\bIPHONE \d+\b(?!.*\bCASE\b)|\bGALAXY (?:S|A|Z ?(?:FOLD|FLIP))\d+\b.*\d+GB|\bSMARTPHONE\b|\bMOBILE PHONE\b", ("electronics",)),
    ("Laptops", r"\bMACBOOK\b|\bLAPTOP\b(?!.*\bSTAND\b)|\bNOTEBOOK PC\b", ("electronics",)),
    ("Keyboards", r"\bKEYBOARD\b", ("electronics",)),
    ("USB Flash Drives", r"\bUSB FLASH\b|\bFLASH DRIVE\b|\bPEN ?DRIVE\b", None),
    ("Flash Memory Cards", r"\bMICRO ?SD\b|\bSD ?CARD\b|\bMEMORY CARD\b", None),
    ("Hard Drives", r"\bHARD DRIVE\b|\bPORTABLE SSD\b|\bEXTERNAL SSD\b|\bHDD\b", ("electronics",)),
    ("Massagers", r"\bMASSAGER\b|\bTHERAGUN\b|\bMASSAGE GUN\b", None),
    ("Hair Dryers", r"\bHAIR ?DRYER\b|\bSUPERSONIC\b", None),
    ("Hair Clippers & Trimmers", r"\bCLIPPER\b|\bTRIMMER\b", None),
    ("Toothbrushes", r"\bTOOTHBRUSH\b", None),
    # games
    ("Video Game Consoles", r"\bCONSOLE\b(?!.*\b(?:CASE|DOCK|CONTROLLER)\b)", ("game", "electronics")),
    ("Portable Game Console Accessories", r"\bCONTROLLER\b|\bDUALSENSE\b|\bJOY-?CON\b", ("game", "electronics")),
    ("Video Game Software", r"\bGAME\b", ("game",)),
    # pens: FP fountain pen, BP ballpoint, RB rollerball (ink bottles / refills are not pens)
    ("Pens", r"\b(?:FP|BP|RB|FINELINER)\b(?!.*\bINK\b)|\bPEN\b(?!.*\b(?:DRIVE|STAND)\b)|\bFOUNTAIN PEN\b|\bBALL ?POINT\b|\bROLLER ?BALL\b", ("pen",)),
    # food
    ("Candy & Chocolate", r"\bCHOC(?:O|OLATE)?S?\b|\bKUNAFA\b|\bBON ?BON\b|\bPRALINES?\b|\bCANDY\b|\bTRUFFLES?\b", ("food",)),
    ("Cookies", r"\bCOOKIES?\b|\bBISCUITS?\b", ("food",)),
    ("Dried Fruits", r"\bDATES\b|\bDRIED FRUITS?\b", ("food",)),
    ("Honey", r"\bHONEY\b", ("food",)),
    # bags and small leather goods
    ("Backpacks", r"\bBACKPACK\b|\bBACK PACK\b", None),
    ("Suitcases", r"\bSUITCASE\b|\bTROLLEY\b|\bCABIN LUGGAGE\b|\bCHECK-?IN LUGGAGE\b", None),
    ("Wallets & Money Clips", r"\bWALLET\b|\bMONEY CLIP\b|\bBILLFOLD\b", None),
    ("Business Card Cases", r"\b(?:BUSINESS )?CARD (?:CASE|HOLDER)\b|\bCC HOLDER\b", None),
    ("Keychains", r"\bKEY ?(?:CHAIN|RING|FOB)\b", None),
    ("Sunglasses", r"\bSUNGLASS(?:ES)?\b", None),
    ("Scarves & Shawls", r"\bSCARF\b|\bSCARVES\b|\bSHAWL\b|\bSTOLE\b", None),
    ("Wine", r"\bWINE\b|\bCHATEAU\b|\bGRAND CRU\b|\bAOC\b|\bDOCG?\b", None),
]
# Template labels as written in the input -> DDF category. Keys are compared after
# normalisation (case, '&' -> 'and', plurals, suffixes like 'Watches-31' / 'Watches_4' removed).
TEMPLATE_ALIASES = {
    # fragrance
    "Perfume": "Fragrance products", "After Shave": "Fragrance products",
    "Fragrance": "Fragrance products", "Cologne": "Fragrance products",
    # colour cosmetics
    "Lip Gloss": "Colour cosmetics", "Lip Liner": "Colour cosmetics", "Lip Primer": "Colour cosmetics",
    "Lip & Cheek Stains": "Colour cosmetics", "Eyebrow Enhancers": "Colour cosmetics",
    "Eye Shadow": "Colour cosmetics", "Blusher & Bronzer": "Colour cosmetics",
    "Face Powder": "Colour cosmetics", "Face Primer": "Colour cosmetics",
    "Foundation": "Colour cosmetics", "Concealer": "Colour cosmetics",
    "Makeup Finishing Sprays": "Colour cosmetics", "Makeup Brushes": "Colour cosmetics",
    "False Eyelash Applicators": "Colour cosmetics",
    # skincare, body and hair
    "Lotion": "Skincare, body and hair products", "Lotion & Moisturizer": "Skincare, body and hair products",
    "Lip Balms & Treatments": "Skincare, body and hair products", "Sunscreen": "Skincare, body and hair products",
    "Facial Cleansers": "Skincare, body and hair products", "Skin Care Masks & Peels": "Skincare, body and hair products",
    "Makeup Removers": "Skincare, body and hair products", "Makeup Pads": "Skincare, body and hair products",
    "Liquid Hand Soap": "Skincare, body and hair products", "Soap": "Skincare, body and hair products",
    "Petroleum Jelly": "Skincare, body and hair products", "Bath Additives": "Skincare, body and hair products",
    "Bath Sponges & Loofahs": "Skincare, body and hair products",
    "Acne Treatments & Kits": "Skincare, body and hair products",
    "Toners & Astringents": "Skincare, body and hair products",
    "Facial Pore Strips": "Skincare, body and hair products", "Skin Care Rollers": "Skincare, body and hair products",
    "Hair Loss Treatments": "Skincare, body and hair products", "Hair Care Kits": "Skincare, body and hair products",
    "Hair Styling Products": "Skincare, body and hair products", "Hair Color": "Skincare, body and hair products",
    "Hand Sanitizers & Wipes": "Skincare, body and hair products", "Baby Wipes": "Skincare, body and hair products",
    "Foot Odor Removers": "Skincare, body and hair products",
    # devices
    "Hair Styling Tools": "Personal-care electrical devices", "Hairdry": "Personal-care electrical devices",
    "Hair Curlers": "Personal-care electrical devices",
    "Shaving Cream": "Shaving products and accessories", "Electric Razors": "Shaving products and accessories",
    # jewellery, watches
    "Charm": "Jewellery", "Jewelry Sets": "Jewellery", "Jewellery": "Jewellery",
    "Watch": "Traditional watches",
    # electronics
    "Headphone": "Audio and wireless devices",
    "Mobile": "Mobile phones and tablets", "Tab": "Mobile phones and tablets",
    "Case": "Mobile phone protection, stands and stylus", "Screen Pro": "Mobile phone protection, stands and stylus",
    # other
    "Notebook": "Writing instruments", "Pen": "Writing instruments", "Pen Ink & Refills": "Writing instruments",
    "Candy": "Packaged food and confectionery", "Sweet Box": "Packaged food and confectionery",
    "Marshmallows": "Packaged food and confectionery", "Chocolate": "Packaged food and confectionery",
    "Hair Combs": "Fashion and personal accessories", "Hair Pins, Claws & Clips": "Fashion and personal accessories",
    "Headbands": "Fashion and personal accessories",
    # labels whose words would fool the description rules ('STONE/BLUSH' fan, 'reading pen')
    "Powered Hand Fans & Misters": "Other Product Categories", "Reading Pen": "Other Product Categories",
}


# =====================================================================================================
# TEMPORARY (hard-coded): Watches template rules from the records delivered to the client (2026-12-07).
# Used by template_filling/fill_by_rules.fill_brand_rules (gender: only the templates in
# WATCH_BRAND_RULE_TEMPLATES; country: every template but COUNTRY_FROM_PAGE_TEMPLATES). Edit freely.
# =====================================================================================================
WATCH_BRAND_RULE_TEMPLATES = ("Watches",)   # the gender rule below
# Country of origin = the brand's HEADQUARTERS country, for EVERY template (user 2026-12-08; the client
# delivery does the same: Fossil US 27/27, Longines CH 24/24, Skagen DK 7/7). A page's 'Made in' is
# no longer used and models are not asked; a brand not listed here is looked up ONCE online, with a
# URL + quote as evidence, and kept in data/brand_headquarters.json (review / edit it there).
# Except COUNTRY_FROM_PAGE_TEMPLATES: a wine's origin is its region, not the company's seat.
COUNTRY_FROM_PAGE_TEMPLATES = ("Wine",)
BRAND_HEADQUARTERS_FILE = "data/brand_headquarters.json"
# PROVEN by the delivery: fossil, skagen, longines. The others: the brand company's home country -
# TO CONFIRM with the client (e.g. Movado: US company, Swiss-made watches).
BRAND_COUNTRY = {
    "fossil": "United States", "skagen": "Denmark", "longines": "Switzerland", "tissot": "Switzerland",
    "swatch": "Switzerland", "omega": "Switzerland", "rado": "Switzerland", "mido": "Switzerland",
    "certina": "Switzerland", "hamilton": "Switzerland", "tag heuer": "Switzerland", "breitling": "Switzerland",
    "frederique constant": "Switzerland", "victorinox": "Switzerland", "citizen": "Japan", "seiko": "Japan",
    "casio": "Japan", "orient": "Japan", "alba": "Japan", "michael kors": "United States",
    "movado": "United States", "guess": "United States", "timex": "United States", "kenneth cole": "United States",
}
# Gender from the maker's model-code prefix, used only when no page states it
# (client delivery: Fossil ES = women 14/14, FS = men 13/13; Skagen SKW = women 7/7).
WATCH_GENDER_BY_CODE = {
    "fossil": {"ES": "Women's", "FS": "Men's"},
    "skagen": {"SKW": "Women's"},
}


def brand_key(brand) -> str:
    """'  Victoria's  Secret ' -> "victoria's secret" (the key of BRAND_COUNTRY / the learned file)."""
    return re.sub(r"\s+", " ", str(brand or "").strip().lower())


def learned_headquarters() -> dict:
    """{brand key: {'country', 'url', 'quote'}} found online with evidence (BRAND_HEADQUARTERS_FILE)."""
    import json
    from pathlib import Path
    path = Path(__file__).resolve().parent.parent / BRAND_HEADQUARTERS_FILE
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def brand_country(brand) -> str:
    """'Fossil' -> 'United States': BRAND_COUNTRY first, then the learned file; '' when unknown."""
    key = brand_key(brand)
    return BRAND_COUNTRY.get(key) or (learned_headquarters().get(key) or {}).get("country", "")


def country_from_brand(template_name) -> bool:
    """True when this template's country of origin is the brand's headquarters (all but wine)."""
    return str(template_name or "") not in COUNTRY_FROM_PAGE_TEMPLATES


def gender_from_code(brand, codes) -> str:
    """'Fossil', ['ES5490'] -> "Women's" (WATCH_GENDER_BY_CODE), '' when no prefix rule matches."""
    prefixes = WATCH_GENDER_BY_CODE.get(str(brand or "").strip().lower(), {})
    for code in codes or []:
        for prefix in sorted(prefixes, key=len, reverse=True):
            if re.match(rf"{prefix}\d", str(code).upper()):
                return prefixes[prefix]
    return ""
