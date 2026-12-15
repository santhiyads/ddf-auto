"""The rule category of a description (watch, wine, perfume, cosmetics ...) and the shop shorthand
it uses: abbreviations per category, glued tokens ('BLKLTHRSTRP'), tokens that are never model codes,
sizes, and the variant words (shade, edition, pack) a page must show.

    category_of / search_brand    'CASIO MQ ...' -> 'watch'; the brand as written in a search
    abbreviations / split_glued   category shorthand -> words a page uses
    adjust_codes / never_code     which description tokens are real model codes
    variant_spec / label_found    the variant a page must name (shade 'TERRA', 'PS5', '15X440G')
Word lists: temporary_rules.py section 10."""
import re

import config
import temporary_rules


LEGACY_ABBREV_CATS = ("watch", "jewellery", "apparel")   # the original (watch) shorthand applies


_COLOUR_CATS = ("watch", "jewellery", "apparel", "electronics", "accessory", "pen", "other")


_GENDER_CATS = ("watch", "apparel")


def _upper(desc):
    return " ".join((desc or "").upper().split())


def category_of(desc: str) -> str:
    """watch | jewellery | apparel | cosmetics | electronics | battery | accessory | game | food |
    pen | health | other"""
    from search_queries.item_description import brand_of
    d = _upper(desc)
    if not d:
        return "other"
    kw = temporary_rules.CATEGORY_KEYWORDS
    for cat, rx in kw:
        if cat == "game" and re.search(rx, d):
            return "game"
    brand = brand_of(d)
    words = d.split()
    rng = words[len(brand.split())] if len(words) > len(brand.split()) else ""
    by_range = temporary_rules.BRAND_RANGE_CATEGORY.get((brand, rng))
    if by_range:
        return by_range
    by_brand = temporary_rules.BRAND_CATEGORY.get(brand)
    if by_brand:
        return by_brand
    for cat, rx in kw:
        if re.search(rx, d):
            return cat
    if re.search(r"\b\d{2}(\.\d+)?MM\b", d) and re.search(r"DL\b|DIAL|STRP|BRC", d):
        return "watch"
    return "other"


def search_brand(desc: str, cat: str = None) -> str:
    """The brand as a page would write it: 'E LAUDER' -> 'Estee Lauder', MAC (cosmetics) ->
    'MAC Cosmetics', 'FC' (game) -> 'EA Sports FC'."""
    from search_queries.item_description import brand_of
    brand = brand_of(desc)
    cat = cat or category_of(desc)
    return (temporary_rules.BRAND_SEARCH_NAMES_BY_CATEGORY.get((brand, cat))
            or temporary_rules.BRAND_SEARCH_NAMES.get(brand) or brand)


def abbreviations(cat: str) -> dict:
    """Shorthand -> words for this category. Watch-style shorthand (M = men, GD = gold, L = women)
    is used only where it means that (watches, jewellery, apparel)."""
    from search_queries.item_description import ABBREV
    own = temporary_rules.CATEGORY_ABBREV.get(cat, {})
    if cat in LEGACY_ABBREV_CATS:
        return {**ABBREV, **own}
    return dict(own)


def split_glued(token: str):
    """Glued cosmetics shorthand -> words, or None when it can't be fully split.
    'SIPMATTEPOWDERFOUN' -> 'stay-in-place matte powder foundation'"""
    frags = temporary_rules.COSMETIC_FRAGMENTS
    t = re.sub(r"[^A-Z]", "", token.upper())
    if len(t) < 8 or not frags:
        return None
    keys = sorted(frags, key=len, reverse=True)
    out, i = [], 0
    while i < len(t):
        for k in keys:
            if t.startswith(k, i):
                out.append(frags[k])
                i += len(k)
                break
        else:
            return None
    return " ".join(out)


# ---- model codes
_NEVER_CODE = [
    re.compile(r"^\d{1,3}/\d{1,4}(GB|TB)?$"),     # 6/128GB, 8/256  (RAM/storage; not 4317727/4304280)
    re.compile(r"\d(\.\d+)?CT$"),                  # 0.10CT, 2DMD0.10CT (carat)
    re.compile(r"="),                              # 1DI=0.08CT
    re.compile(r"^\d+(\.\d+)?(-\d+(\.\d+)?)?CM$"),  # 31.5-41CM (length)
    re.compile(r"^\d+-IN-\d+$"),                   # 2-IN-1
    re.compile(r"^\d+(\.\d+)?DIA$"),               # 0.19DIA
    re.compile(r"^SZ\d+$"),                        # ring size
    re.compile(r"^PEGI"),
    re.compile(r"^[UI]\d-\d{3,4}[A-Z]{0,2}$"),     # CPU names U7-258V, I5-1235U
    re.compile(r"^\d{1,2}C$"),                     # 12C CPU cores
    re.compile(r"^SPF\d+"),                        # SPF10 (sun protection)
    re.compile(r"^\d+DMD|^\d+DIA$|^\d+X?DMD"),      # 2DMD, 5DIA (stone counts)
]


def never_code(tok: str) -> bool:
    t = tok.upper()
    return any(r.search(t) for r in _NEVER_CODE)


_COLOUR_PREFIX = re.compile(r"^[A-Z]+-(\d{5,}-\d{3,})$")     # Bose 'WHITE-897806-0020'


# a size or a pack, never a model code: 750ML, 3X750ML, 14X145GMS, 27X240/256GMS, 8.4OZ, 1X6, 72X12`S
SIZE_TOKEN = re.compile(r"^\d+(?:[.,]\d+)?(?:/\d+(?:[.,]\d+)?)?(?:ML|CL|L|LTR|G|GM|GMS|GR|KG|OZ|MG)(?:/.*)?$"
                        r"|^\d+\s*[X*]\s*\d", re.I)       # also '75ML/2.5LG' (one size written two ways)


def is_size_token(tok: str) -> bool:
    return bool(SIZE_TOKEN.match(tok.strip(",;").upper()))


_LAST_TOKEN_CATS = ("electronics", "accessory", "battery", "health", "pen", "other", "cosmetics")


def adjust_codes(desc: str, cat: str, codes: list) -> list:
    """Category corrections to the generic model-code list (item_description.model_codes)."""
    d = _upper(desc)
    out = []
    for c in codes:
        if never_code(c) or is_size_token(c):
            continue
        m = _COLOUR_PREFIX.match(c)
        c = m.group(1) if m else c
        m = re.match(r"^(?:TRIMS?|TRMS)([A-Z]{3,6}\d{6,})$", c)   # POLICE '...W/SS TRIMSPERGB0000512'
        out.append(m.group(1) if m else c)
    for t in d.split():                              # the same glued codes when no code was found
        m = re.match(r"^(?:TRIMS?|TRMS)([A-Z]{3,6}\d{6,})$", t)
        if m and m.group(1) not in out:
            out.append(m.group(1))
    toks = [t.strip(",;") for t in d.split()]
    if toks and cat in _LAST_TOKEN_CATS:
        last = toks[-1]
        if (len(last) >= 5 and not never_code(last) and not is_size_token(last) and last not in out
                and ((re.fullmatch(r"\d{5}", last) and cat in ("battery", "accessory", "pen", "other"))
                     or (re.fullmatch(r"[A-Z0-9]+", last) and re.search(r"\d", last)
                         and re.search(r"[A-Z]", last)))):
            out.append(last)
    from search_queries.item_description import brand_of
    if brand_of(d) in temporary_rules.STYLE_COLOUR_BRANDS:
        # 'LACOSTE M POLO PH4012 001 NOS:8' / 'NF2991AA A91 OSZ' -> style + separate colour code
        for i, t in enumerate(toks[:-1]):
            nxt = toks[i + 1].split(":")[0]
            if (t in out and "-" not in t and re.fullmatch(r"[A-Z0-9]{3}", nxt)
                    and re.search(r"\d", t) and not re.fullmatch(r"(FW|SS|AW)\d\d|OSZ|NOS|\d{1,2}", nxt)):
                out = [f"{t}-{nxt}"] + out
                break
    if cat in LEGACY_ABBREV_CATS:
        return list(dict.fromkeys(out))
    # electronics & co. put the SKU at the end: the last code is the most specific one
    pos = {c: d.rfind(c) for c in out}
    return sorted(dict.fromkeys(out), key=lambda c: -pos[c])


# ---- variant attributes
def _word_rx(w):
    return r"(?<![A-Z0-9])" + re.escape(w).replace(r"\ ", r"[\s\-_/]*") + r"(?:'?S)?(?![A-Z0-9])"


_PLATFORMS = {   # label -> (regex in a description, regex on a page)
    "PS5": (r"\bPS5\b", r"PS\s?5|PLAYSTATION\s?5"),
    "PS4": (r"\bPS4\b", r"PS\s?4|PLAYSTATION\s?4"),
    "SWITCH 2": (r"\bNSW2\b|\bNS 2\b|\bSWITCH 2\b", r"SWITCH\s?2|NSW\s?2|NS\s?2(?!\d)"),
    "SWITCH": (r"\bNSW\b|\bSWITCH\b(?! 2)", r"SWITCH(?!\s?2)|NSW(?!\s?2)"),
    "XBOX SERIES X": (r"\bXBSX\b|XBOX SERIES", r"XBOX\s*SERIES|XBSX|XSX"),
    "XBOX ONE": (r"\bXB1\b|XBOX ONE", r"XBOX\s*ONE|XB1"),
}


_EDITIONS = ["DELUXE", "GOLD", "ULTIMATE", "LAUNCH", "DEFINITIVE", "COMPLETE", "PREMIUM", "COLLECTOR",
             "D1", "STANDARD"]


_SHADE_RX = [   # (shade regex in a description, family regex for other shades on a page)
    # Make Up For Ever '1.1(N)' (user 2026-12-15: in 'MUFE HD SKIN CONCEALER-23 5ML 1.1(N)' the shade is 1.1(N))
    (r"(?<![A-Z0-9.])(\d\.\d{1,2}\s?\([NWCRY]\))", r"(?<![A-Z0-9.])\d\.\d{1,2}\s?\(?[NWCRY]\)?(?![0-9A-Z])"),
    (r"(?<![A-Z0-9])((?:NC|NW|CN|WN)\s?\d{1,2}(?:\.\d)?)(?![0-9])", r"(?<![A-Z0-9])(?:NC|NW|CN|WN)\s?\d{1,2}(?:\.\d)?(?![0-9])"),
    (r"(?<![A-Z0-9])([CNW]\d{1,2}(?:\.\d)?)(?![0-9A-Z])", r"(?<![A-Z0-9])[CNW]\d{1,2}(?:\.\d)?(?![0-9A-Z])"),
    # '2N2', MUFE '1N14' / '1R06' / '2Y32' (2026-12-15)
    (r"(?<![A-Z0-9])(\d[NWCRY]\d{1,2})(?![0-9A-Z])", r"(?<![A-Z0-9])\d[NWCRY]\d{1,2}(?![0-9A-Z])"),
    (r"(?<![A-Z0-9.])(\d{1,2}[NWC])(?![0-9A-Z])", r"(?<![A-Z0-9.])\d{1,2}[NWC](?![0-9A-Z])"),
]


_SHADE_WORDS = {"USLIGHT": "LIGHT", "USMED": "MEDIUM", "USDEEP": "DEEP", "MED": "MEDIUM", "DP": "DEEP"}


def _shade(desc, codes):
    """Cosmetics shade: a shade code (NW47, 2N2, 8W) and/or the words after ' - '."""
    d = _upper(desc)
    from search_queries.item_description import _MEASURE
    items = {}
    for rx, fam in _SHADE_RX:
        m = re.search(rx, d.replace("-", " "))
        if m:
            code = re.sub(r"\s", "", m.group(1))
            items[code] = {"rx": _word_rx(code).replace(re.escape(code), re.escape(code)),
                           "family": fam}
            # 'NW 57' on the description = 'NW57' on a page and vice versa
            letters, num = re.match(r"([A-Z]*)(.*)", code).groups()
            items[code]["rx"] = r"(?<![A-Z0-9])" + re.escape(letters) + r"[\s\-]?" + re.escape(num) + r"(?![0-9])"
            m2 = re.fullmatch(r"(\d\.\d{1,2})\(([A-Z])\)", code)
            if m2:                                   # '1.1(N)' = '1.1 (N)' = '1.1N' on a page, never '1.12'
                items[code]["rx"] = (r"(?<![A-Z0-9.])" + re.escape(m2.group(1)) + r"\s?\(?" + m2.group(2)
                                     + r"\)?(?![0-9A-Z])")
            break
    if not items:
        tail = re.split(r"\s-\s*|-(?=\d{3}\b)", d)
        if len(tail) > 1:
            words = []
            for w in tail[-1].split():
                if w in codes or _MEASURE.fullmatch(w) or re.fullmatch(r"\d+(ML|GM|G)", w):
                    continue
                words.append(_SHADE_WORDS.get(w, w))
            phrase = " ".join(words).strip()
            if phrase and len(phrase) >= 3:
                items[phrase] = {"rx": _word_rx(phrase), "family": None}
    return items


def _pack(desc, cat):
    """Pack count that changes the product: '4 PACK', 'STRIPS 50', '50 TEST STRIPS'."""
    d = _upper(desc)
    m = (re.search(r"(?<!\d)(\d{1,3})\s*-?\s*(?:PACK|PK)\b", d)
         or re.search(r"(?<!\d)(\d{1,3})\s+(?:TEST\s+)?STRIPS?\b", d)
         or re.search(r"\bSTRIPS?\s+(\d{1,3})\b", d))
    if not m:
        return {}
    n = m.group(1)
    rx = (rf"(?<!\d){n}\s*-?\s*(?:PACK|PK|COUNT|CT|PCS|PIECES|(?:TEST\s*)?STRIPS?)\b"
          rf"|\bPACK\s*OF\s*{n}(?!\d)|\bSTRIPS?\s*(?:X\s*)?{n}(?!\d)")
    fam = (r"(?<!\d)\d{1,3}\s*-?\s*(?:PACK|PK|COUNT|PCS|(?:TEST\s*)?STRIPS?)\b|\bPACK\s*OF\s*\d+")
    return {f"{n} PACK": {"rx": rx, "family": fam}}


def variant_spec(desc: str, cat: str, codes: list, expanded_text: str) -> dict:
    """What must match for the exact variant.

    Returns {'required': [labels], 'siblings': [labels], 'forbid': [labels], 'alts': {label: regex}}
    or None. A required label missing from a page = 'missing'; a sibling present while ours is
    missing, or a forbidden label present = 'conflict'. expanded_text = description with
    shorthand expanded (BLKDL -> black dial), as used for colour/gender words."""
    required, siblings, forbid, alts = [], set(), [], {}
    d = _upper(desc)

    def groups_hit(groups, text):
        for group in groups:
            g = [w.upper() for w in group]
            hits = [w for w in g if re.search(_word_rx(w), text)]
            if hits:
                required.extend(w for w in hits if w not in required)
                siblings.update(w for w in g if w not in hits)

    all_groups = config.VARIANT_GROUPS
    choc = [g for g in all_groups if "MILK" in [w.upper() for w in g]]
    gender = [g for g in all_groups if "MEN" in [w.upper() for w in g]]
    colours = [g for g in all_groups if g not in choc and g not in gender]
    if colours:
        colours = [list(colours[0]) + list(config.EXTRA_COLOURS)] + colours[1:]

    if cat == "food":
        groups_hit(choc, expanded_text)
    if cat in _COLOUR_CATS:
        groups_hit(colours, expanded_text)
        for a, b in (("GREY", "GRAY"), ("GRAY", "GREY")):     # one colour, two spellings
            if a in required:
                siblings.discard(b)
                alts[a] = r"(?<![A-Z0-9])GR[AE]Y(?![A-Z0-9])"
    if cat in _GENDER_CATS:
        groups_hit(gender, expanded_text)
    if cat == "jewellery":                           # the stone is the variant ('BEAR RUBY/DIA')
        groups_hit([["RUBY", "SAPPHIRE", "EMERALD", "ONYX", "MALACHITE", "TURQUOISE", "AMETHYST"]],
                   expanded_text)
    if cat == "game":
        mine = [p for p, (drx, _) in _PLATFORMS.items() if re.search(drx, d)]
        if mine:
            p = mine[0]
            required.append(p)
            alts[p] = _PLATFORMS[p][1]
            for o, (_, prx) in _PLATFORMS.items():
                if o != p:
                    siblings.add(o)
                    alts[o] = prx
        eds = [e for e in _EDITIONS if re.search(_word_rx(e) + r"(?=.*EDITION)|" + _word_rx(e + " EDITION"), d)]
        want = eds[0] if eds else None
        if want and want != "STANDARD":
            required.append(want)
            alts[want] = _word_rx(want)
        for e in _EDITIONS:
            if e not in ("STANDARD", want):
                forbid.append(e)
                alts[e] = _word_rx(e) + r"[\s\-_]*(?:EDITION|ED\b)"
    if cat == "cosmetics":
        for label, it in _shade(desc, codes).items():
            required.append(label)
            alts[label] = it["rx"]
            if it["family"]:
                siblings.add("OTHER SHADE")
                alts["OTHER SHADE"] = it["family"]
    if cat in ("battery", "health", "accessory"):
        for label, it in _pack(desc, cat).items():
            required.append(label)
            alts[label] = it["rx"]
            siblings.add("OTHER PACK")
            alts["OTHER PACK"] = it["family"]
    if not required and not forbid:
        return None
    return {"required": required, "siblings": sorted(siblings - set(required)), "forbid": forbid,
            "alts": alts}


def label_found(text_upper: str, label: str, alts: dict) -> bool:
    rx = (alts or {}).get(label) or _word_rx(label)
    return bool(re.search(rx, text_upper))
