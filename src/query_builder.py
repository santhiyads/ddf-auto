"""Builds search queries and the identifiers (barcode forms, model codes, brand) used for matching."""
import re
import unicodedata
from functools import lru_cache
from pathlib import Path
from urllib.parse import urlparse

import categories
import config

# Tokens that contain digits but are sizes/units/seasons, not model numbers.
_UNIT = re.compile(
    r"^(\d+(\.\d+)?(MM|CM|M|ML|L|GM|GMS|G|KG|OZ|CT|GB|TB|MAH|W|V|IN|PCS|X\d+.*)|"
    r"(FW|SS|AW)\d{2}|\d{1,4}(\.\d+)?|\d+X\d+.*|\d+(ST|ND|RD|TH))$")


def _check_digit_ok(code: str) -> bool:
    """GTIN check digit (works for UPC-A / EAN-8 / EAN-13 / GTIN-14 after zero padding)."""
    if not code.isdigit() or len(code) < 8:
        return False
    d = [int(c) for c in code.zfill(14)]
    total = sum(x * (3 if i % 2 == 0 else 1) for i, x in enumerate(d[:13]))
    return (10 - total % 10) % 10 == d[13]


def barcode_variants(barcode: str) -> list:
    """The barcode as given, plus equivalent GTIN forms.

    Excel stored the barcodes as numbers, so 11-digit UPC-A codes lost their leading zero
    (e.g. 91661148910 -> 091661148910). Order: best search form first."""
    b = re.sub(r"\D", "", barcode or "")
    if not b:
        return []
    out = []
    if len(b) == 11 and _check_digit_ok("0" + b):
        out.append("0" + b)                     # restored UPC-A
    out.append(b)
    if len(b) == 12:
        out.append("0" + b)                     # same UPC as EAN-13
    if len(b) == 13 and b.startswith("0"):
        out.append(b[1:])
    seen, res = set(), []
    for x in out:
        if x not in seen:
            seen.add(x)
            res.append(x)
    return res


def search_barcode(barcode: str) -> str:
    v = barcode_variants(barcode)
    return v[0] if v else ""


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
    return None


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
    """Description with Excel junk removed and config.DESC_REWRITES applied ('EP2016' -> '2016')."""
    d = _EXCEL_JUNK.sub("", desc or "")
    for rx, repl in getattr(config, "DESC_REWRITES", []):
        d = re.sub(rx, repl, d, flags=re.I)
    return d


def brand_of(desc: str) -> str:
    """Brand = longest TRUSTED_DOMAINS key / known multi-word brand (config.MULTIWORD_BRANDS)
    the description starts with, else the first word."""
    d = " ".join((desc or "").upper().split())
    keys = sorted(list(getattr(config, "TRUSTED_DOMAINS", {}).keys())
                  + list(getattr(config, "MULTIWORD_BRANDS", [])), key=len, reverse=True)
    for k in keys:
        if d == k.upper() or d.startswith(k.upper() + " "):
            return k.upper()
    m = re.match(r"\s*([A-Za-z0-9&'.-]+)", d)
    return m.group(1).upper() if m else ""


def brand_forms(desc: str) -> list:
    """Every spelling of the brand a page may use, upper case: the description's own ('E ARDEN')
    and the search name ('ELIZABETH ARDEN'). Brand checks on pages and links accept any of them."""
    b = brand_of(desc)
    forms = [b] if b else []
    name = (categories.search_brand(desc) or "").upper()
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
    corrected per product category (categories.adjust_codes).

    'LACOSTE M POLO L1212-00-F9F 5 FW25' -> ['L1212-00-F9F']
    'CASIO MQ G-SHOCK BLKDL BLKSTRP GDG-B100-1DR' -> ['GDG-B100-1DR']
    'BOSE SPORT OPEN EARBUDS WHITE-901149-0020' -> ['901149-0020']
    'DURACELL ALKALINE AA BATTERIES 4 PACK 32044' -> ['32044']"""
    key = desc or ""
    if key in _CODES_CACHE:
        return list(_CODES_CACHE[key])
    out = []
    for t in re.findall(r"[A-Za-z0-9][A-Za-z0-9.\-/]*[A-Za-z0-9]", dejunk(key).upper()):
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
    out = categories.adjust_codes(dejunk(key), categories.category_of(key), out)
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
    ids = [b for b in barcode_variants(barcode) if len(b) >= 8]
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
    for suf in sorted(getattr(config, "CODE_REGION_SUFFIXES", []), key=len, reverse=True):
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
                            and not any(tok in b for b in barcode_variants(barcode)):
                        out.append(tok)
    return sorted(set(out))


def _fold(text) -> str:
    """'Château' -> 'Chateau' (the input writes brands without accents)."""
    t = unicodedata.normalize("NFKD", str(text or ""))
    return "".join(c for c in t if not unicodedata.combining(c))


def _brand_key(name) -> str:
    return re.sub(r"[^a-z0-9]", "", _fold(name).lower().replace("&", "and"))


@lru_cache(maxsize=1)
def official_sites() -> dict:
    """{brand key: [official domains]} from config.OFFICIAL_SITES_FILE (brand, URL per row).
    Regional sub-domains of a domain already listed are left out (uk.afnan.com under afnan.com)."""
    path = getattr(config, "OFFICIAL_SITES_FILE", None)
    if not path or not Path(path).exists():
        return {}
    import openpyxl
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    out = {}
    try:
        for row in wb.worksheets[0].iter_rows(min_row=2, values_only=True):
            if not row or len(row) < 2 or not row[0] or not row[1]:
                continue
            url = str(row[1]).strip()
            host = urlparse(url if "//" in url else "https://" + url).netloc.lower().removeprefix("www.")
            key = _brand_key(row[0])
            if not key or not host:
                continue
            hosts = out.setdefault(key, [])
            if host not in hosts and not any(host.endswith("." + h) for h in hosts):
                hosts.append(host)
    finally:
        wb.close()
    return out


def official_domains(desc: str) -> list:
    """The brand's official sites from the file: the longest start of the description that names a
    brand in it ('CHATEAU AUSONE 2000 ...' -> Château Ausone), else the search name / brand."""
    sites = official_sites()
    if not sites or not desc:
        return []
    words = _fold(desc).split()
    keys = [_brand_key(" ".join(words[:n])) for n in range(min(6, len(words)), 0, -1)]
    keys += [_brand_key(categories.search_brand(desc)), _brand_key(brand_of(desc))]
    for k in keys:
        if k and k in sites:
            return list(sites[k])
    return []


def trusted_domains(desc: str) -> list:
    """Official sites (OFFICIAL_SITES_FILE) first, then the brand's TRUSTED_DOMAINS, then GLOBAL_TRUSTED."""
    brand = brand_of(desc)
    td = {k.upper(): v for k, v in getattr(config, "TRUSTED_DOMAINS", {}).items()}
    doms = official_domains(desc)
    doms += [d for d in td.get(brand, []) if d not in doms]
    doms += [d for d in getattr(config, "GLOBAL_TRUSTED", []) if d not in doms]
    return doms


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
           "PNK": "pink", "YLW": "yellow", "CAPCNO": "cappuccino", "DIA": "diamond", "2T": "two tone"}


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


def clean_description(desc: str) -> str:
    """Readable search text from the retail description: expands shorthand, drops sizes,
    seasons, pack counts and the model code (searched separately).
    'LACOSTE M POLO L1212-00-F9F 5 FW25' -> 'LACOSTE men POLO'"""
    d = " ".join(dejunk(desc).split())
    brand = brand_of(d)
    cat = categories.category_of(d)
    ab = categories.abbreviations(cat)
    legacy = cat in categories.LEGACY_ABBREV_CATS
    rest = d[len(brand):] if d.upper().startswith(brand) else d
    codes = set(model_codes(d))
    raw_codes = {t.strip(".-/") for t in re.findall(r"[A-Za-z0-9][A-Za-z0-9.\-/]*[A-Za-z0-9]", d.upper())
                 if any(compact(t) == compact(c) or compact(t).endswith(compact(c)) for c in codes)}
    words = []
    for raw in rest.split():
        t = raw.upper().strip(",;")
        if t in codes or t in raw_codes or _SEASON.match(t) or re.fullmatch(r"NOS(:\d+)?|OSZ?|-+", t):
            continue                              # model code / season / stock flags
        if categories.never_code(t) and not legacy_keep(t, cat):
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
            glued = categories.split_glued(head)
            if glued:                              # SIPMATTEPOWDERFOUN-2C -> words + shade
                words.append(glued + (f" {tail}" if tail else ""))
                continue
        parts = [x for x in t.split("/") if x]
        expanded = [ab.get(x) if x in ab else (_colour_part(x) if legacy else None) for x in parts]
        if all(e is not None for e in expanded):   # e.g. BLUDL/DIABEZ
            words += [e for e in expanded if e]
            continue
        words.append(raw)
    name = categories.search_brand(d, cat)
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
    for ph in getattr(config, "NON_VARIANT_PHRASES", []):
        t = re.sub(rf"\b{re.escape(ph.upper())}\b", " ", t)
    return t


def _has_word(text: str, w: str) -> bool:
    return bool(re.search(rf"(?<![A-Z]){re.escape(w)}(?:'?S)?(?![A-Z])", text))


def variant_info(desc: str):
    """Variant attributes of the product, or None, per category (categories.variant_spec):
    chocolate type (food), colour (+ gender for watches/apparel), shade (cosmetics), platform and
    edition (games), pack count (batteries, test strips).
    {'required': ['DARK'], 'siblings': [...], 'forbid': [...], 'alts': {label: regex}}"""
    cat = categories.category_of(desc)
    ab = categories.abbreviations(cat)
    legacy = cat in categories.LEGACY_ABBREV_CATS
    # raw words + expansions of shorthand with 3+ letters (BLKDL -> black dial, BLU -> blue);
    # 1-2 letter codes (GD, RG, M, L) are too ambiguous ('GAME GD' is not gold)
    words = []
    for raw in (desc or "").upper().split():
        parts = [x for x in re.split(r"[/]", raw) if x]
        for x in parts:
            exp = ab.get(x) if len(x) >= 3 else None
            words.append(exp if exp else ((_colour_part(x) if legacy else None) or x))
    t = _variant_text(" ".join(words))
    return categories.variant_spec(desc, cat, model_codes(desc), t)


def variant_check(text: str, info) -> dict:
    """match: every required variant is in the text and nothing forbidden is; missing: required
    variants absent; conflict: a sibling (MILK when DARK is wanted, PS4 when PS5 is wanted) is
    present while ours is missing, or a forbidden one (DELUXE EDITION for the standard game) is."""
    if not info:
        return {"match": False, "missing": [], "conflict": []}
    t = _variant_text(text)
    alts = info.get("alts") or {}
    missing = [w for w in info["required"] if not categories.label_found(t, w, alts)]
    conflict = [w for w in info["siblings"] if categories.label_found(t, w, alts)] if missing else []
    conflict += [w for w in info.get("forbid", []) if categories.label_found(t, w, alts)]
    return {"match": not missing and not conflict, "missing": missing, "conflict": conflict}


def build_query(barcode: str, desc: str) -> str:
    """Legacy single query = BARCODE + ITEM_DESC."""
    desc = re.sub(r"\s+", " ", desc or "").strip()
    return " ".join(p for p in [(barcode or "").strip(), desc] if p)


def site_queries(barcode: str, desc: str, n: int) -> list:
    """Up to n '<model code or product name> site:<trusted shop>' searches (second chance only).
    The name is not quoted and has no size, so a shop page naming the size or chocolate type
    differently is still found; the page checks decide afterwards."""
    if n <= 0:
        return []
    codes = model_codes(desc)
    cat = categories.category_of(desc)
    brand = categories.search_brand(desc, cat) if desc else ""
    name = " ".join(clean_description(desc).split())
    si = size_info(desc)
    if si:
        name = " ".join(product_desc(name).split())
    key = codes[0] if codes else (name or search_barcode(barcode))
    if codes and brand and brand.upper() not in key.upper():
        key = f"{brand} {key}"
    return [f"{key} site:{d}" for d in trusted_domains(desc)[:n]] if key else []


def build_queries(barcode: str, desc: str) -> list:
    """Ordered queries for one product (the caller stops once results are sufficient):
    brand + model code -> cleaned description (+ model code) -> site:<trusted domain>.
    The barcode query is placed by config.BARCODE_QUERY ("first" | "last" | "never"); with
    "never" it is still used when the description gives nothing to search with. The barcode
    is always used afterwards to confirm the page (page_evidence), whatever this setting is."""
    bc = search_barcode(barcode)
    cat = categories.category_of(desc)
    brand = categories.search_brand(desc, cat) if desc else ""
    codes = model_codes(desc)
    plain = clean = clean_description(desc)
    si = size_info(desc)
    if si and clean and clean != brand and not size_check(clean, si)["match"]:
        clean = f"{clean} {size_label(si)}"      # '15X220GMS' was dropped: search the unit size
    vi = variant_info(desc)
    if vi and not codes and clean and clean != brand:
        # no model code: force the variant word so the engine returns the exact variant
        # ('... BON BON "DARK" EDITION 220g'); a model code already identifies the variant
        for w in vi["required"]:
            clean = re.sub(rf"(?<![A-Za-z\"]){re.escape(w)}(?![A-Za-z\"])", f'"{w}"', clean,
                           count=1, flags=re.I)
            plain = re.sub(rf"(?<![A-Za-z\"]){re.escape(w)}(?![A-Za-z\"])", f'"{w}"', plain,
                           count=1, flags=re.I)
    mode = getattr(config, "BARCODE_QUERY", "never")
    qs = []
    if codes:
        qs.append(f"{brand} {codes[0]}".strip())
    if clean and clean != brand:
        qs.append(f"{clean} {codes[0]}" if codes else clean)
        # no plain-name fallback (user): it returns many loosely related pages, and every image
        # from them costs a slow vision check
    key = codes[0] if codes else (plain or bc)
    for dom in trusted_domains(desc)[:getattr(config, "MAX_SITE_QUERIES", 2)]:
        qs.append(f"{key} site:{dom}")
    if bc:
        if mode == "first":
            qs.insert(0, bc)
        elif mode == "last" or not qs:
            qs.append(bc)
    if cat == "food" and si and si.get("count") and plain and plain != brand \
            and getattr(config, "FOOD_NAME_ONLY_QUERY", True):
        # carton listed ('100X145GMS'), shops often sell another unit size of the same bar:
        # a last query without the size. Other-size pages stay REVIEW_REQUIRED (size_guard).
        qs.append(plain)
    seen, out = set(), []
    for q in qs:
        k = " ".join(q.lower().split())
        if k and k not in seen:
            seen.add(k)
            out.append(q)
    return out[:getattr(config, "MAX_QUERIES_PER_PRODUCT", 5)]
