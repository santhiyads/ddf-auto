"""What an ITEM_DESC says about the product: brand, model codes, size, variant (colour / flavour
...), the clean description used in searches, and which codes in an image URL are ours or another
product's.

    brand_of / brand_forms        'E LAUDER ...' -> 'Estee Lauder' (and the spellings a page may use)
    model_codes / model_tokens    'GA-2100-1A1DR', 'AJ6207X1' ... (sizes and shorthand are never codes)
    size_info / size_check        '100ML', '1.5L', '15X440GMS' and whether a page shows the same size
    variant_info / variant_check  the colour / flavour words a page must show (another one = wrong variant)
    clean_description             the description without shop shorthand, for a search query
    image_ids / foreign_codes     codes an image file name may carry: ours, or another product's
"""
import re

import config
import temporary_rules

from search_queries import barcode_numbers, item_shorthand


# Tokens that contain digits but are sizes/units/seasons, not model numbers.
_UNIT = re.compile(
    r"^(\d+(\.\d+)?(MM|CM|M|ML|L|GM|GMS|G|KG|OZ|CT|GB|TB|MAH|W|V|IN|PCS|X\d+.*)|"
    r"(FW|SS|AW)\d{2}|\d{1,4}(\.\d+)?|\d+X\d+.*|\d+(ST|ND|RD|TH))$")


# ---- sizes: the unit size (220 g, 50 ml) is part of the product; the pack count (15 x) is only
# a preference. Forms: '15X220GMS', '100*35G', '3X30ML', '100 X 35 GM', '220GMS', '1.2GM', '50ML'.
# A bare 'G' only counts inside a pack ('5G' alone is a phone network); spaces around X only
# with a unit ('L1212-00-59X 4' is a Lacoste colour + size, not a pack).
_UNITS = r"GMS|GM|G|GR|GRAMS?|KG|ML|L|LTR|CL|OZ"


_LB = r"(?<![A-Z0-9\-/.])"


_PACK = re.compile(_LB + r"(?:(?P<n2>\d+)\s*[X*×]\s*(?P<s2>\d+(?:[.,]\d+)?)\s*(?P<u2>" + _UNITS + r")"
                   r"|(?P<n1>\d+)[X*×](?P<s1>\d+(?:[.,]\d+)?)(?P<u1>" + _UNITS + r")?)(?![A-Z0-9])", re.I)


_MEASURE = re.compile(_LB + r"(?P<s>\d+(?:[.,]\d+)?)\s*(?P<u>GMS|GM|GR|GRAMS?|KG|ML|LTR|CL|OZ)(?![A-Z0-9])", re.I)


_FAMILY = {"G": "g", "GM": "g", "GMS": "g", "GR": "g", "GRAM": "g", "GRAMS": "g", "KG": "kg",
           "ML": "ml", "L": "l", "LTR": "l", "CL": "cl", "OZ": "oz"}


# how a page may write each unit family
_UNIT_WORDS = {"g": r"g|gm|gms|gr|grs|gram|grams|grammes?", "kg": r"kg|kgs|kilo|kilos",
               "ml": r"ml|mls|millilit(?:er|re)s?", "l": r"l|ltr|lit(?:er|re)s?", "cl": r"cl",
               "oz": r"oz|fl\.?\s*oz"}


_SAME_MEASURE = [{"ml": 1, "cl": 10, "l": 1000}, {"g": 1, "kg": 1000}]


_ANY_SIZE = {fam: re.compile(r"(?<![\d.,])(\d+(?:[.,]\d+)?)\s*(?:" + w + r")(?![a-z])", re.I)
             for fam, w in _UNIT_WORDS.items()}


def size_info(desc: str):
    """Unit size of the product, or None. 'X 15X220GMS' -> {'count': 15, 'size': '220',
    'unit': 'g'}; 'E LAUDER ... 1.2GM' -> {'count': None, 'size': '1.2', 'unit': 'g'}."""
    d = desc or ""
    m = _PACK.search(d)
    if m and (m.group("u1") or m.group("u2")):
        unit = (m.group("u1") or m.group("u2")).upper()
        return {"count": int(m.group("n1") or m.group("n2")),
                "size": (m.group("s1") or m.group("s2")).replace(",", "."), "unit": _FAMILY[unit]}
    m = _MEASURE.search(d)
    if m:
        return {"count": None, "size": m.group("s").replace(",", "."), "unit": _FAMILY[m.group("u").upper()]}
    # make-up weights: '1,4G' / '1.2G' (a decimal before a bare G; '5G' stays the network) and '.35GM'
    m = _SMALL_WEIGHT.search(d)
    if m:
        size = m.group("s").replace(",", ".")
        return {"count": None, "size": "0" + size if size.startswith(".") else size, "unit": "g"}
    return None


_SMALL_WEIGHT = re.compile(r"(?<![A-Z0-9\-/.,])(?P<s>\d+[.,]\d+|[.]\d+)\s*(?:G|GM)(?![A-Z0-9])", re.I)


def size_label(info) -> str:
    """{'size': '220', 'unit': 'g'} -> '220g' (search-friendly)."""
    return f'{info["size"]}{info["unit"]}' if info else ""


def _num(s):
    try:
        return float(s.replace(",", "."))
    except ValueError:
        return None


def size_check(text: str, info) -> dict:
    """Which sizes a text (page title/h1/meta/URL, or a search result) shows, compared with the
    wanted unit size - within the same unit family only ('50 ml / 1.7 fl oz' is no conflict for
    50 ml). match: our size appears; pack: our 'N x size' appears; conflict: other sizes of the
    same family appear and ours does not."""
    if not info:
        return {"match": False, "pack": False, "conflict": False, "seen": []}
    want = _num(info["size"])
    # one measure, several units: 750 ml = 75 cl = 0.75 l, 1 kg = 1000 g (sizes given in our unit)
    group = next((g for g in _SAME_MEASURE if info["unit"] in g), {info["unit"]: 1})
    seen = []
    for fam, factor in group.items():
        for x in _ANY_SIZE[fam].findall(text or ""):
            v = _num(x)
            if v:                            # drop None and 0 ('0 g sugar' in nutrition text)
                seen.append(round(v * factor / group[info["unit"]], 3))
    match = want is not None and any(abs(x - want) < 1e-6 for x in seen)
    pack = bool(info.get("count")) and bool(re.search(
        rf'(?<!\d){info["count"]}\s*[x×*]\s*{re.escape(info["size"])}', text or "", re.I))
    return {"match": match, "pack": pack, "conflict": bool(seen) and not match,
            "seen": sorted(set(seen))}


def product_desc(desc: str) -> str:
    """Description without pack counts and sizes - the product name itself, for name matching.
    The size is checked separately (size_info / size_check).
    'SAMHA ... DARK EDITION 15X220GMS' -> 'SAMHA ... DARK EDITION'"""
    d = _PACK.sub(" ", desc or "")
    d = _MEASURE.sub(" ", d)
    return " ".join(d.split())


def desc_tokens(desc: str) -> list:
    return [t for t in re.findall(r"[A-Za-z0-9]+", product_desc(desc).upper()) if len(t) >= 3]


# Excel formula junk glued to a code: 'FALSEFALSE1502865' -> '1502865'
_EXCEL_JUNK = re.compile(r"(?<![A-Z])(?:TRUE|FALSE)+(?=\d)", re.I)


def dejunk(desc: str) -> str:
    """Description with Excel junk removed and temporary_rules.DESC_REWRITES applied ('EP2016' -> '2016')."""
    d = _EXCEL_JUNK.sub("", desc or "")
    for rx, repl in temporary_rules.DESC_REWRITES:
        d = re.sub(rx, repl, d, flags=re.I)
    return d


def brand_of(desc: str) -> str:
    """Brand = longest TRUSTED_DOMAINS key / known multi-word brand (temporary_rules.MULTIWORD_BRANDS)
    the description starts with, else the first word."""
    d = " ".join((desc or "").upper().split())
    keys = sorted(list(config.TRUSTED_DOMAINS.keys())
                  + list(temporary_rules.MULTIWORD_BRANDS), key=len, reverse=True)
    for k in keys:
        if d == k.upper() or d.startswith(k.upper() + " "):
            return k.upper()
    m = re.match(r"\s*([A-Za-z0-9&'.-]+)", d)
    first = m.group(1).upper() if m else ""
    return glued_brand(first) or first


def glued_brand(word: str) -> str:
    """A known brand glued to the next word: 'ADIDASVIBES' -> 'ADIDAS' (user 2026-12-14). Known = a one-word
    brand of the official-sites file or TRUSTED_DOMAINS, at least 4 letters, with 3+ letters after it."""
    from search_queries import brand_websites        # here: brand_websites imports this module
    word = (word or "").upper()
    if len(word) < 7 or not word.isalpha():
        return ""
    known = {k.upper() for k in brand_websites.official_sites()} | {k.upper() for k in config.TRUSTED_DOMAINS}
    fits = [k for k in known if k.isalpha() and len(k) >= 4 and word.startswith(k) and len(word) - len(k) >= 3
            and word not in known]
    return max(fits, key=len) if fits else ""


def brand_forms(desc: str) -> list:
    """Every spelling of the brand a page may use, upper case: the description's own ('E ARDEN')
    and the search name ('ELIZABETH ARDEN'). Brand checks on pages and links accept any of them."""
    b = brand_of(desc)
    forms = [b] if b else []
    name = (item_shorthand.search_brand(desc) or "").upper()
    if name and name not in forms:
        forms.append(name)
    return forms


def model_tokens(desc: str) -> list:
    """Tokens that look like model/reference numbers (contain a digit, len>=3)."""
    return [t for t in re.findall(r"[A-Za-z0-9.\-]+", (desc or "").upper())
            if len(t) >= 3 and any(c.isdigit() for c in t)]


_CODES_CACHE = {}


def model_codes(desc: str) -> list:
    """Strong model/reference codes: letters+digits (or long digit runs), not sizes/units/seasons,
    corrected per product category (item_shorthand.adjust_codes).

    'LACOSTE M POLO L1212-00-F9F 5 FW25' -> ['L1212-00-F9F']
    'CASIO MQ G-SHOCK BLKDL BLKSTRP GDG-B100-1DR' -> ['GDG-B100-1DR']
    'BOSE SPORT OPEN EARBUDS WHITE-901149-0020' -> ['901149-0020']
    'DURACELL ALKALINE AA BATTERIES 4 PACK 32044' -> ['32044']"""
    key = desc or ""
    if key in _CODES_CACHE:
        return list(_CODES_CACHE[key])
    out = []
    # DDF's own article number (99350243998, also glued: '99350247228KL008A04') is on no shop page: no model
    # code (user 2026-12-13; no watch description has one)
    text = temporary_rules.DDF_ARTICLE_NUMBER.sub(" ", dejunk(key).upper())
    for t in re.findall(r"[A-Za-z0-9][A-Za-z0-9.\-/]*[A-Za-z0-9]", text):
        t = t.strip(".-/")
        if len(t) < 5 or not any(c.isdigit() for c in t) or _UNIT.match(t):
            continue
        has_alpha = any(c.isalpha() for c in t)
        digits = sum(c.isdigit() for c in t)
        if re.search(r"[A-Z]{9,}", t):          # glued words, e.g. SIPMATTEPOWDERFOUN-6N
            continue
        if re.fullmatch(r"\d{5,}(?:/\d{5,})+", t):   # two item codes joined: 4317727/4304280
            out += t.split("/")
            continue
        if (has_alpha and (digits >= 2 or len(t) >= 6)) or digits >= 6:
            out.append(t)
    # longest / most specific first
    out = sorted(dict.fromkeys(out), key=lambda x: (-("-" in x), -len(x)))
    out = item_shorthand.adjust_codes(text, item_shorthand.category_of(key), out)
    if len(_CODES_CACHE) > 20000:
        _CODES_CACHE.clear()
    _CODES_CACHE[key] = out
    return list(out)


def compact(s: str) -> str:
    """Upper-case and drop separators so 'GDG-B100-1DR' matches 'GDGB1001DR'."""
    return re.sub(r"[^A-Z0-9]", "", (s or "").upper())


_APPLE_PART = re.compile(r"^([A-Z0-9]{5})[A-Z]{1,3}/A$")


def image_ids(barcode: str, desc: str) -> list:
    """Compact identity strings that, when found in an image URL/file name, tie that image to
    this exact product: barcode forms, model codes, style+colour (Lacoste 'L1212-00-F9F' ->
    'L1212F9F', file 'L1212_F9F_20.jpg'), Apple part stem ('MKTU4ZM/A' -> 'MKTU4')."""
    ids = [b for b in barcode_numbers.barcode_variants(barcode) if len(b) >= 8]
    for c in model_codes(desc):
        ids.append(compact(c))
        parts = [x for x in c.split("-") if x]
        if len(parts) >= 3:
            ids.append(compact(parts[0] + parts[-1]))
        m = _APPLE_PART.match(c)
        if m:
            ids.append(m.group(1))
        base = strip_region(c)
        if base:
            ids.append(base)
    return [i for i in dict.fromkeys(ids) if len(i) >= 5]


def strip_region(code: str) -> str:
    """'GBD-200SM-1A5DR' -> 'GBD200SM1A5' (the code without its market suffix), or ''."""
    flat = compact(code)
    for suf in sorted(temporary_rules.CODE_REGION_SUFFIXES, key=len, reverse=True):
        if flat.endswith(suf) and len(flat) - len(suf) >= 6 and flat[-len(suf) - 1].isalnum() \
                and any(ch.isdigit() for ch in flat[-len(suf) - 3:-len(suf)]):
            return flat[:-len(suf)]
    return ""


def url_has_id(url: str, ids: list) -> bool:
    flat = compact(url)
    return any(i in flat for i in ids)


def _family(code: str) -> str:
    """Leading letters of a compact code ('AH7DD4X1' -> 'AH', 'AGW271005L' -> 'AGW')."""
    m = re.match(r"[A-Z]+", compact(code))
    return m.group(0) if m else ""


def foreign_codes(image_url: str, barcode: str, desc: str) -> list:
    """Codes in an image FILE NAME that belong to another product of the same family:
    'AH7DD6X1.PNG' when we want ALBA AH7DD4X1, 'AGW.258002.jpg' when we want AGW.271005.L.
    Such an image shows another product (a related-products strip in the same CDN folder)."""
    from urllib.parse import unquote, urlparse
    codes = model_codes(desc)
    if not codes:
        return []
    ids = image_ids(barcode, desc)
    name = unquote(urlparse(image_url).path.rsplit("/", 1)[-1])
    stem = name.rsplit(".", 1)[0] if "." in name else name
    if url_has_id(stem, ids):
        return []
    fams = {_family(c) for c in codes
            if len(_family(c)) >= 2 or re.match(r"[A-Z]\d{4}", compact(c))} - {""}
    wanted = {compact(c) for c in codes}
    out = []
    # the whole stem without separators ('AGW.258002' -> 'AGW258002') and its pieces
    raw = [stem] + [x for x in re.split(r"[_\s]+", stem) if x]
    mine = wanted | set(ids)

    def ours(tok):
        """A shortened / longer / reordered form of our own code: 'SMA276' for 'SMA276BZKIMEA',
        'DW90521V' (file 'dw-9052-1v') for 'DW9052V1' (catalogue 'DW9052V-1')."""
        m = re.match(r".*\d", tok)                 # code part: up to the last digit
        core = m.group(0) if m else tok             # ('SMA276GALAXY' -> 'SMA276')
        for w in mine:
            if len(w) < 5:
                continue
            for x in (tok, core):
                if len(x) < 5:
                    continue
                if x.startswith(w) or sorted(w) == sorted(x):
                    return True
                # shorter form: what is missing must be a letters-only market/colour suffix
                # ('SMA276' + 'BZKIMEA'); 'GA21001A' + '2DR' is another model (GA-2100-1A)
                if w.startswith(x) and re.fullmatch(r"[A-Z]+", w[len(x):]):
                    return True
        return False

    pieces = set()
    for x in raw:
        no_photo_no = compact(re.sub(r"[-_.]\d{1,2}$", "", x))    # photo number: 'EFV-150D-1A-2'
        if not ours(no_photo_no):
            pieces.add(compact(x))
    for tok in pieces:
        if len(tok) < 5 or not re.search(r"\d", tok) or tok in wanted or ours(tok):
            continue
        if re.fullmatch(r"[A-Z]?\d{2,4}X\d{2,4}[A-Z]?", tok):      # image size 'R1024X1024'
            continue
        fam = _family(tok)
        if fam in fams or any(tok.startswith(f) and re.match(r"\d", tok[len(f):] or "x") for f in fams):
            if len(re.sub(r"[A-Z]", "", tok)) >= 2:          # at least 2 digits: a real code
                out.append(tok)
    if not fams:        # numeric codes (Mont Blanc 133429): another 6+ digit number of the same start
        for c in codes:
            cc = compact(c)
            if cc.isdigit():
                for tok in re.findall(r"\d{6,}", stem):
                    if tok != cc and len(tok) == len(cc) and tok[:3] == cc[:3] \
                            and not any(tok in b for b in barcode_numbers.barcode_variants(barcode)):
                        out.append(tok)
    return sorted(set(out))


# Retail shorthand -> words a web page would use. Codes mapped to "" are dropped.
ABBREV = {
    # gender / range codes
    "M": "men", "L": "women", "MQ": "men", "LQ": "women", "MA": "men", "LA": "women",
    "UA": "", "U": "", "NOS": "", "OS": "", "OSZ": "", "FIX": "",
    # dial colours
    "BLKDL": "black dial", "BLUDL": "blue dial", "WHTDL": "white dial", "SILDL": "silver dial",
    "GRNDL": "green dial", "GRYDL": "grey dial", "BRNDL": "brown dial", "REDDL": "red dial",
    "GLDDL": "gold dial", "PNKDL": "pink dial", "CAPCNODL": "cappuccino dial", "DL": "dial",
    # champagne: query wording only - CHAMPAGNE is not a variant colour (shops call it 'gold' too)
    "CHMPNDL": "champagne dial", "CHMPDL": "champagne dial", "CHAMPDL": "champagne dial",
    # materials / parts
    "SSL": "stainless steel", "SS": "stainless steel", "SSBRC": "stainless steel bracelet",
    "BRCT": "bracelet", "LTHR": "leather", "STRP": "strap", "BLKSTRP": "black strap",
    "SIL": "silicone", "CS": "case", "CHR": "chronograph", "AUT": "automatic", "ANLG": "analog",
    "SOLR": "solar", "LMTD": "limited", "MOP": "mother of pearl", "DIA": "diamond",
    "HDIA": "happy diamonds", "DMD": "diamond", "PEND": "pendant", "NLC": "necklace",
    "RNG": "ring", "ER": "earrings", "BLK": "black", "WHT": "white", "GRN": "green",
    "BLU": "blue", "GRY": "grey", "RG": "rose gold", "YG": "yellow gold", "WG": "white gold",
    "PG": "pink gold", "GD": "gold", "TRMS": "", "BP": "", "LB": "", "MR": "", "H": "",
    # food shorthand
    "CHOCO": "chocolate", "CHOC": "chocolate", "PIST": "pistachio",
}


_SEASON = re.compile(r"^(FW|SS|AW)\d{2}$")


_SIZE = re.compile(r"^(XXS|XS|S|M|L|XL|XXL|XXXL|\d?XL)(/(XXS|XS|S|M|L|XL|XXL|XXXL|\d?XL))+$")


COLOURS = {"BLK": "black", "BLU": "blue", "WHT": "white", "SIL": "silver", "SLV": "silver",
           "GRN": "green", "GRY": "grey", "BRN": "brown", "RED": "red", "GLD": "gold",
           "PNK": "pink", "YLW": "yellow", "CAPCNO": "cappuccino", "DIA": "diamond", "2T": "two tone",
           # more watch dial / strap spellings of the input (2026-12-04: 'SILVDL', 'MOPDL', 'NVYDL' ...)
           "SILV": "silver", "BLUE": "blue", "NVY": "navy", "NAVY": "navy", "LBLU": "light blue",
           "MOP": "mother of pearl", "WHMOP": "white mother of pearl", "WHTMOP": "white mother of pearl",
           "GRNMOP": "green mother of pearl", "MOPBLK": "black mother of pearl", "GUN": "gunmetal",
           "BRWN": "brown", "SILWH": "silver white", "MULTI": "multicolour", "BEIG": "beige", "BEG": "beige",
           "GLDN": "golden", "GLDTONE": "gold tone", "TURQ": "turquoise", "BLSH": "blush", "IVORY": "ivory",
           "IVRY": "ivory", "BURG": "burgundy", "BURGN": "burgundy", "BRGY": "burgundy", "SALMN": "salmon",
           "CHAM": "champagne", "CHMPNE": "champagne", "PURP": "purple", "PURPL": "purple", "ORG": "orange",
           "YLLW": "yellow", "YLWBLK": "yellow black", "LVNDR": "lavender", "ROS": "rose", "OFWH": "off white",
           "BRNZ": "bronze", "TEAL": "teal"}


def _colour_part(t):
    """BLKDL -> 'black dial', BRNBEZ -> 'brown bezel', DIABEZ -> 'diamond bezel'."""
    for suffix, word in (("DL", "dial"), ("BEZ", "bezel"), ("STRP", "strap")):
        if t.endswith(suffix) and t[:-len(suffix)] in COLOURS:
            return f"{COLOURS[t[:-len(suffix)]]} {word}"
    return None


def legacy_keep(token: str, cat: str) -> bool:
    """Tokens never_code() flags that still help a search in this category: RAM/storage
    ('6/128GB') and screen data for electronics."""
    return cat in ("electronics", "accessory") and bool(re.match(r"^\d+/\d+(GB|TB)?$|^\d{1,2}C$|^[UI]\d-", token))


def tidy_query(query: str) -> str:
    """A search query without DDF's article number and without a word or sign said twice in a row
    ('NINTENDO Nintendo', 'ALIVE EAU eau de parfum', '+ +'; user 2026-12-14, query test of all input rows)."""
    q = " ".join(temporary_rules.DDF_ARTICLE_NUMBER.sub(" ", str(query or "")).split())
    words = []
    for w in q.split():
        if words and w.strip('"').lower() == words[-1].strip('"').lower():
            continue
        words.append(w)
    return " ".join(words)


def clean_description(desc: str) -> str:
    """Readable search text from the retail description: expands shorthand, drops sizes,
    seasons, pack counts and the model code (searched separately).
    'LACOSTE M POLO L1212-00-F9F 5 FW25' -> 'LACOSTE men POLO'"""
    # DDF's article number also when glued to a size ('75ML99350247228'), and a word the input repeats
    # ('CASIO MQ MQ EDIFICE', 'EDP EDP') once (user 2026-12-14, query test of all 6,178 input rows)
    d = " ".join(temporary_rules.DDF_ARTICLE_NUMBER.sub(" ", dejunk(desc)).split())
    d = re.sub(r"\b(\w+)(?:\s+\1\b)+", r"\1", d, flags=re.I)
    brand = brand_of(d)
    cat = item_shorthand.category_of(d)
    ab = item_shorthand.abbreviations(cat)
    legacy = cat in item_shorthand.LEGACY_ABBREV_CATS
    rest = d[len(brand):] if d.upper().startswith(brand) else d
    codes = set(model_codes(d))
    raw_codes = {t.strip(".-/") for t in re.findall(r"[A-Za-z0-9][A-Za-z0-9.\-/]*[A-Za-z0-9]", d.upper())
                 if any(compact(t) == compact(c) or compact(t).endswith(compact(c)) for c in codes)}
    words = []
    for raw in rest.split():
        t = raw.upper().strip(",;")
        if t in codes or t in raw_codes or _SEASON.match(t) or re.fullmatch(r"NOS(:\d+)?|OSZ?|-+", t):
            continue                              # model code / season / stock flags
        if temporary_rules.DDF_ARTICLE_NUMBER.fullmatch(t):
            continue                              # DDF's own article number: no shop page names it (2026-12-14)
        if item_shorthand.never_code(t) and not legacy_keep(t, cat):
            continue                              # carats, lengths, CPU names: noise in a search
        if legacy and re.fullmatch(r"\d{1,3}(\.\d)?", t):
            continue                              # clothing / ring size
        if re.fullmatch(r"\d+X\d+.*", t):        # pack count like 15X220GMS
            continue
        if _SIZE.match(t):                         # clothing size like M/L
            continue
        if t in ab:
            if ab[t]:
                words.append(ab[t])
            continue
        if cat == "cosmetics":
            head, _, tail = t.partition("-")
            glued = item_shorthand.split_glued(head)
            if glued:                              # SIPMATTEPOWDERFOUN-2C -> words + shade
                words.append(glued + (f" {tail}" if tail else ""))
                continue
        parts = [x for x in t.split("/") if x]
        expanded = [ab.get(x) if x in ab else (_colour_part(x) if legacy else None) for x in parts]
        if all(e is not None for e in expanded):   # e.g. BLUDL/DIABEZ
            words += [e for e in expanded if e]
            continue
        words.append(raw)
    name = item_shorthand.search_brand(d, cat)
    text = " ".join(words)
    if cat == "game" and brand and name != brand:   # 'FC 27 PS5' -> 'EA Sports FC 27 PS5'
        return f"{name} {text}".strip()
    if cat == "game":
        return f"{brand} {text}".strip()
    return f"{name} {text}".strip()


# ---- variant words (DARK vs MILK chocolate, BLACK vs BLUE dial, MEN vs WOMEN)
def _variant_text(text: str) -> str:
    """Upper-case text with ingredient phrases ('CAMEL MILK') removed and '-'/'_' as spaces."""
    t = " " + re.sub(r"[-_/]+", " ", (text or "").upper()) + " "
    for ph in temporary_rules.NON_VARIANT_PHRASES:
        t = re.sub(rf"\b{re.escape(ph.upper())}\b", " ", t)
    return t


def _has_word(text: str, w: str) -> bool:
    return bool(re.search(rf"(?<![A-Z]){re.escape(w)}(?:'?S)?(?![A-Z])", text))


def variant_info(desc: str):
    """Variant attributes of the product, or None, per category (item_shorthand.variant_spec):
    chocolate type (food), colour (+ gender for watches/apparel), shade (cosmetics), platform and
    edition (games), pack count (batteries, test strips).
    {'required': ['DARK'], 'siblings': [...], 'forbid': [...], 'alts': {label: regex}}"""
    cat = item_shorthand.category_of(desc)
    ab = item_shorthand.abbreviations(cat)
    legacy = cat in item_shorthand.LEGACY_ABBREV_CATS
    # raw words + expansions of shorthand with 3+ letters (BLKDL -> black dial, BLU -> blue);
    # 1-2 letter codes (GD, RG, M, L) are too ambiguous ('GAME GD' is not gold)
    words = []
    for raw in (desc or "").upper().split():
        parts = [x for x in re.split(r"[/]", raw) if x]
        for x in parts:
            exp = ab.get(x) if len(x) >= 3 else None
            words.append(exp if exp else ((_colour_part(x) if legacy else None) or x))
    t = _variant_text(" ".join(words))
    return item_shorthand.variant_spec(desc, cat, model_codes(desc), t)


def variant_check(text: str, info) -> dict:
    """match: every required variant is in the text and nothing forbidden is; missing: required
    variants absent; conflict: a sibling (MILK when DARK is wanted, PS4 when PS5 is wanted) is
    present while ours is missing, or a forbidden one (DELUXE EDITION for the standard game) is."""
    if not info:
        return {"match": False, "missing": [], "conflict": []}
    t = _variant_text(text)
    alts = info.get("alts") or {}
    missing = [w for w in info["required"] if not item_shorthand.label_found(t, w, alts)]
    conflict = [w for w in info["siblings"] if item_shorthand.label_found(t, w, alts)] if missing else []
    conflict += [w for w in info.get("forbid", []) if item_shorthand.label_found(t, w, alts)]
    return {"match": not missing and not conflict, "missing": missing, "conflict": conflict}
