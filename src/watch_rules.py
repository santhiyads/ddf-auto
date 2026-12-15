"""Watch rules (TEMPORARY, hard-coded; user 2026-12-09: the watch rule-filled fields in their own file).
Watch shorthand in our descriptions, watch facts in shop titles, and the Watches template rules from the
records delivered to the client. Re-exported by temporary_rules, so `rules.X` keeps working everywhere.
The columns these rules fill are listed in data/prompt/Watches/rule_filled_fields.txt (never asked).
Edit freely. This file must not import temporary_rules (it is imported by it)."""
import re

# Watch descriptions glue colour + material + part into one word ('BLKLTHRSTRP' = black leather
# strap, 'WHMOPDL' = white mother of pearl dial). Split for template filling only (search queries
# keep their own shorthand). 'SIL' = silver before DL, silicone before STRP / BRC.
WATCH_PARTS = {"DL": "dial", "STRP": "strap", "STP": "strap", "BRC": "bracelet", "BRCT": "bracelet", "BRCLT": "bracelet",
               "BNGL": "bangle"}
WATCH_COLOURS = {"BLK": "black", "BLU": "blue", "BLUE": "blue", "WH": "white", "WHT": "white", "WHITE": "white",
                 "SLV": "silver", "SIL": "silver", "SILV": "silver", "GLD": "gold", "GLDN": "golden", "GL": "gold", "YG": "yellow gold",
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


# Watches template rules from the records delivered to the client (2026-12-07), used by
# template_filling/fill_by_rules.fill_brand_rules: gender only for WATCH_BRAND_RULE_TEMPLATES.
WATCH_BRAND_RULE_TEMPLATES = ("Watches",)   # the gender rule below
# Gender from the maker's model-code prefix, used only when no page states it
# (client delivery: Fossil ES = women 14/14, FS = men 13/13; Skagen SKW = women 7/7).
WATCH_GENDER_BY_CODE = {
    "fossil": {"ES": "Women's", "FS": "Men's"},
    "skagen": {"SKW": "Women's"},
}


def gender_from_code(brand, codes) -> str:
    """'Fossil', ['ES5490'] -> "Women's" (WATCH_GENDER_BY_CODE), '' when no prefix rule matches."""
    prefixes = WATCH_GENDER_BY_CODE.get(str(brand or "").strip().lower(), {})
    for code in codes or []:
        for prefix in sorted(prefixes, key=len, reverse=True):
            if re.match(rf"{prefix}\d", str(code).upper()):
                return prefixes[prefix]
    return ""


# user 2026-12-10: a colour column left empty takes this colour when its material column says so
# (no page states the colour of a plain steel bracelet; the client writes Silver). {colour: (material, {material value: colour})}
COLOUR_FROM_MATERIAL = {"strap color": ("strap material", {"stainless steel": "Silver", "steel": "Silver"}),
                        "case color": ("case material", {"stainless steel": "Silver", "steel": "Silver"})}

# user 2026-12-10: a coded column's option the client never uses -> the option they use (the client wrote
# Stainless Steel on all 58 delivered watches; pages say 'steel'). {column: {option: client option}}
CLIENT_OPTION = {"case material": {"steel": "Stainless Steel"}}
