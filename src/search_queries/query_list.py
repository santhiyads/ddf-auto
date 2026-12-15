"""The search queries of a product, in order: barcode, then brand + model code / description, then
site:<official shop> queries (category queries are added by category_search)."""
import re

import config

from search_queries import barcode_numbers, brand_websites, item_description, item_shorthand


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
    codes = item_description.model_codes(desc)
    cat = item_shorthand.category_of(desc)
    brand = item_shorthand.search_brand(desc, cat) if desc else ""
    name = " ".join(item_description.clean_description(desc).split())
    si = item_description.size_info(desc)
    if si:
        name = " ".join(item_description.product_desc(name).split())
    key = codes[0] if codes else (name or barcode_numbers.search_barcode(barcode))
    if codes and brand and brand.upper() not in key.upper():
        key = f"{brand} {key}"
    return [f"{key} site:{d}" for d in brand_websites.trusted_domains(desc)[:n]] if key else []


_JOINED_CODE = re.compile(r"\b([A-Z0-9][A-Z0-9.\-]*\d[A-Z0-9.\-]*)\+[A-Z0-9][A-Z0-9.\-]*")
_LAST_NUMBER = re.compile(r"(?<![\d.])(\d{4,6})\s*$")
_GENDER_WORDS = {"men", "women", "unisex", "kids", "ladies", "gents"}
_WATCH_GENDER_CODE = re.compile(r"[MLUKGA][QA]")                 # gender + movement code after the brand
# a Samsung code's Middle East region ending: other shops list the same product without it (2026-12-15)
_REGION_END = re.compile(r"^(SM-[A-Z0-9]{6,})(?:MEA|XSG)$")


def watch_search_code(desc: str, brand: str) -> str:
    """The code a watch search uses (search only; item_description.model_codes stays the identity code):
    'TB82181+7CF-01' -> 'TB82181' (the reference before '+'), else the first model code, else a plain
    number that ends the description of a known brand ('SEKONDA ... BRC 49004' -> '49004')."""
    text = str(desc or "").upper()
    m = _JOINED_CODE.search(text)
    if m:
        return m.group(1)
    codes = item_description.model_codes(desc)
    if codes:
        return codes[0]
    m = _LAST_NUMBER.search(text)
    return m.group(1) if (m and brand) else ""


def _watch_word(word: str) -> str:
    """One word of the name search: shop shorthand written out ('LTHRSTRP' -> 'leather strap',
    'BRC' -> 'bracelet'), '' when it is shorthand no shop writes ('GPBRC', 'REDDLTHRSTRP', 'SLEKDL')."""
    import temporary_rules as rules
    parts = []
    for part in word.split("/"):
        up = re.sub(r"[^A-Z]", "", part.upper())
        if not up:
            parts.append(part)                       # a size or number: '44.5MM' stays
        elif up in rules.WATCH_PARTS:
            parts.append(rules.WATCH_PARTS[up])
        elif up in item_description.ABBREV and part.isupper():
            parts.append(item_description.ABBREV[up])
        elif rules.split_watch_token(up):
            parts.append(rules.split_watch_token(up))
        elif part.isupper() and any(up.endswith(s) for s in rules.WATCH_PARTS):
            continue                                 # glued shorthand we cannot read: left out
        else:
            parts.append(part)
    return " ".join(p for p in parts if p)


def watch_queries(barcode: str, desc: str) -> list:
    """The short watch plan (config.SHORT_SEARCH_PLANS, user 2026-12-15), at most
    config.SHORT_SEARCH_MAX searches: barcode -> '<code> site:<brand site>' -> '<BRAND> <code>' -> one name
    search ('LONGINES MASTER mother of pearl dial 30MM watch L24495892')."""
    bc = barcode_numbers.search_barcode(barcode)
    cat = item_shorthand.category_of(desc)
    brand = item_shorthand.search_brand(desc, cat) if desc else ""
    code = watch_search_code(desc, brand)
    domains = (brand_websites.official_domains(desc)
               or [d for d in brand_websites.trusted_domains(desc) if brand_websites.named_after_brand(d, desc)])[:1]
    clean = item_description.clean_description(desc)
    rest = clean[len(brand):] if brand and clean.upper().startswith(brand.upper()) else clean
    words = []
    for w in rest.split():
        if w.lower() in _GENDER_WORDS or (code and code.upper() in w.upper()) or "+" in w:
            continue
        if _WATCH_GENDER_CODE.fullmatch(w.upper()):   # 'UQ' unisex quartz, 'KQ', 'AQ': no shop writes it
            continue
        w = _watch_word(w)
        if w:
            words.extend(w.split())
    line = " ".join(words[:8])
    if "watch" not in line.lower():
        line = f"{line} watch".strip()
    qs = []
    if domains:
        qs.append(f"{code or line} site:{domains[0]}")
    elif code and brand:
        qs.append(f"{brand} {code} official site")       # the brand site it finds is learned
    if code and brand:
        qs.append(f"{brand} {code}")
    qs.append(" ".join(x for x in (brand, line, code) if x))
    return _finish_plan(bc, qs)


def _finish_plan(bc, qs) -> list:
    """The barcode where config.BARCODE_QUERY puts it, each search once, at most config.SHORT_SEARCH_MAX."""
    mode = config.BARCODE_QUERY
    if bc and (mode == "first" or not qs):
        qs.insert(0, bc)
    elif bc and mode == "last":
        qs.append(bc)
    seen, out = set(), []
    for q in (item_description.tidy_query(q) for q in qs):
        # an inch sign ('14"') is a lone quote mark: the engine would read an exact phrase (2026-12-15)
        q = " ".join(re.sub(r'(?<=\d)"', " inch", q).replace('"', " ").split())
        k = " ".join(q.lower().split())
        if k and k not in seen:
            seen.add(k)
            out.append(q)
    return out[:config.SHORT_SEARCH_MAX]


_SEASON_CODE = re.compile(r"^(?:SP|SS|FW|AW|SU|HO)\d{2}$", re.I)       # 'VS SP25 8.4OZ LOVE SPELL MIST'
# the type words left out of the name alone; 'intense', 'elixir', 'absolu', 'parfum' stay: they name another
# perfume ('PERFECT ABSOLU' is not 'PERFECT', 'BOMBSHELL INTENSE' is not 'BOMBSHELL')
_PERFUME_TYPES = re.compile(r"\b(?:eau de (?:parfum|toilette|cologne)|extrait de parfum|body mist|hair mist|mist|"
                            r"spray|travel|perfume)\b", re.I)


def perfume_queries(barcode: str, desc: str) -> list:
    """The short perfume plan (config.SHORT_SEARCH_PLANS, user 2026-12-15): barcode -> '<name> site:<brand
    site>' -> '<BRAND> <name> <type> <size>' -> '<BRAND> <code>' (else '<BRAND> <name> perfume'). The name
    leads: a perfume's code is mostly a supplier number no shop prints (2 of 22 perfumes had it on a page)."""
    from search_queries import category_search
    bc = barcode_numbers.search_barcode(barcode)
    cat = item_shorthand.category_of(desc)
    brand = item_shorthand.search_brand(desc, cat) if desc else ""
    codes = item_description.model_codes(desc)
    si = item_description.size_info(desc)
    size = item_description.size_label(si) if si else ""
    clean = item_description.clean_description(desc)
    if si:
        clean = item_description.product_desc(clean)            # no size in the name
    clean = category_search.expand_shorthand("Fragrance products", clean)
    rest = clean[len(brand):] if brand and clean.upper().startswith(brand.upper()) else clean
    words = [w for w in rest.split() if not _SEASON_CODE.match(w) and w.lower() not in _GENDER_WORDS
             and not any(c.upper() in w.upper() for c in codes)
             and not w.startswith("/") and not item_shorthand.is_size_token(w.upper())]   # '75ML/2.5LG' rest
    line = " ".join(words[:8])                                  # name + type ('PRIVATE TALK eau de parfum')
    name = " ".join(_PERFUME_TYPES.sub(" ", line).split())      # the name alone ('PRIVATE TALK')
    domains = (brand_websites.official_domains(desc)
               or [d for d in brand_websites.trusted_domains(desc) if brand_websites.named_after_brand(d, desc)])[:1]
    qs = []
    if domains and (name or codes):
        qs.append(f"{name or codes[0]} site:{domains[0]}")
    elif brand and name:
        qs.append(f"{brand} {name} official site")              # the brand site it finds is learned
    if line:
        qs.append(" ".join(x for x in (brand, line, size) if x))
    if codes and brand:
        qs.append(f"{brand} {codes[0]}")
    elif name:
        qs.append(" ".join(x for x in (brand, name, "perfume") if x))
    return _finish_plan(bc, qs)


def code_queries(barcode: str, desc: str, category: str) -> list:
    """The short plan of a product whose code shops print (config.SHORT_SEARCH_PLANS 'code', user 2026-12-15;
    jewellery, pens, electronics): barcode -> '<code> site:<brand site>' -> '<BRAND> <code>' -> one name search
    ('PANDORA moon silver double dangle 794272C01'). Without a code: the name on the brand site, then the name."""
    from search_queries import category_search
    bc = barcode_numbers.search_barcode(barcode)
    cat = item_shorthand.category_of(desc)
    brand = item_shorthand.search_brand(desc, cat) if desc else ""
    codes = item_description.model_codes(desc)
    code = codes[0] if codes else ""
    clean = category_search.expand_shorthand(category, item_description.clean_description(desc))
    rest = clean[len(brand):] if brand and clean.upper().startswith(brand.upper()) else clean
    words = [w for w in rest.split() if w.lower() not in _GENDER_WORDS and "+" not in w
             and not any(c.upper() in w.upper() for c in codes)]
    line = " ".join(words[:8])
    domains = (brand_websites.official_domains(desc)
               or [d for d in brand_websites.trusted_domains(desc) if brand_websites.named_after_brand(d, desc)])[:1]
    short = code or " ".join(words[:5])
    qs = []
    if domains and short:
        qs.append(f"{short} site:{domains[0]}")
    elif brand and short:
        qs.append(f"{brand} {short} official site")            # the brand site it finds is learned
    if code and brand:
        qs.append(f"{brand} {code}")
    if line or code:                                           # the name search: code without a region ending
        qs.append(" ".join(x for x in (brand, line, _REGION_END.sub(r"\1", code)) if x))
    return _finish_plan(bc, qs)


_SPACED_SIZE = re.compile(r"\b(\d+(?:[.,]\d+)?)\s+(ML|G|GM|GMS|GR|OZ|KG|L)\b", re.I)    # 'POWDER 10 G' -> '10G'
_IMAGE_WORDS = re.compile(r"\b(?:makeup swatch|swatch|product image|packshot|bottle)\b", re.I)


def name_queries(barcode: str, desc: str, category: str) -> list:
    """The short plan of a product whose code is a supplier number (config.SHORT_SEARCH_PLANS 'name', user
    2026-12-15; cosmetics, skincare, food): barcode -> '<name> site:<brand site>' -> '<BRAND> <name> <shade /
    size>' -> '<BRAND> <code>' (else '<BRAND> <name>'). A foundation / concealer is searched by its shade name
    ('MAC Cosmetics Studio Radiance Serum Powered Concealer NC25'); food by the unit size, not the carton."""
    from search_queries import category_search
    desc = _SPACED_SIZE.sub(r"\1\2", str(desc or ""))
    if category == "Colour cosmetics":                          # MUFE 'PRESSED POWDER-25', 'SKIN TINT-24', 'CONCEALER-23':
        desc = re.sub(r"(?<=[A-Za-z])-2\d(?=\s|$)", "", desc)  # a version ending, not part of the name (user 2026-12-15)
    bc = barcode_numbers.search_barcode(barcode)
    cat = item_shorthand.category_of(desc)
    brand = item_shorthand.search_brand(desc, cat) if desc else ""
    codes = item_description.model_codes(desc)
    si = item_description.size_info(desc)
    size = item_description.size_label(si) if si else ""
    clean = item_description.clean_description(desc)
    if si:
        clean = item_description.product_desc(clean)            # the size is added once, as the unit size
    clean = category_search.expand_shorthand(category, clean)
    rest = clean[len(brand):] if brand and clean.upper().startswith(brand.upper()) else clean
    words = [w for w in _IMAGE_WORDS.sub(" ", rest).split()
             if not _SEASON_CODE.match(w) and w.lower() not in _GENDER_WORDS
             and not any(c.upper() in w.upper() for c in codes)
             and not w.startswith("/") and not item_shorthand.is_size_token(w.upper())]
    shade_name = shade_search_name(desc, brand, cat)            # brand + line + type + shade, as shops write it
    if shade_name:
        full = shade_name
        name = shade_name[len(brand):].strip() if shade_name.upper().startswith(brand.upper()) else shade_name
    else:
        name = " ".join(words[:8])
        full = " ".join(x for x in (brand, name, size) if x)
    domains = (brand_websites.official_domains(desc)
               or [d for d in brand_websites.trusted_domains(desc) if brand_websites.named_after_brand(d, desc)])[:1]
    qs = []
    if domains and name:
        qs.append(f"{name} site:{domains[0]}")
    elif brand and name:
        qs.append(f"{brand} {name} official site")              # the brand site it finds is learned
    if name:
        qs.append(full)
    if codes and brand:
        qs.append(f"{brand} {codes[0]}")
    elif name and size:
        qs.append(f"{brand} {name}".strip())                     # without the size: other sizes' pages name it too
    return _finish_plan(bc, qs)


def short_plan_queries(category: str, barcode: str, desc: str) -> list:
    """The short plan of a category in config.SHORT_SEARCH_PLANS."""
    plan = config.SHORT_SEARCH_PLANS.get(category)
    if plan == "perfume":
        return perfume_queries(barcode, desc)
    if plan == "code":
        return code_queries(barcode, desc, category)
    if plan == "name":
        return name_queries(barcode, desc, category)
    return watch_queries(barcode, desc)


def shade_search_name(desc, brand, cat) -> str:
    """A foundation / concealer (user 2026-12-14): brand + line + type + shade, as shops write it
    ('Make Up For Ever Hd Skin Concealer 1N14'), instead of the shorthand description; '' otherwise."""
    import temporary_rules as rules
    if cat != "cosmetics" or not rules.SHADE_AFTER.search(str(desc or "").upper()):
        return ""
    name = rules.search_name(desc, item_description.brand_of(desc))
    return f"{brand} {name}".strip() if name else ""


def build_queries(barcode: str, desc: str) -> list:
    """Ordered queries for one product (the caller stops once results are sufficient):
    brand + model code -> cleaned description (+ model code) -> site:<trusted domain>.
    The barcode query is placed by config.BARCODE_QUERY ("first" | "last" | "never"); with
    "never" it is still used when the description gives nothing to search with. The barcode
    is always used afterwards to confirm the page (page_evidence), whatever this setting is."""
    bc = barcode_numbers.search_barcode(barcode)
    cat = item_shorthand.category_of(desc)
    brand = item_shorthand.search_brand(desc, cat) if desc else ""
    codes = item_description.model_codes(desc)
    plain = clean = item_description.clean_description(desc)
    si = item_description.size_info(desc)
    if si and clean and clean != brand and not item_description.size_check(clean, si)["match"]:
        clean = f"{clean} {item_description.size_label(si)}"      # '15X220GMS' was dropped: search the unit size
    shade_name = shade_search_name(desc, brand, cat)
    if shade_name:
        clean = plain = shade_name                 # 'MAC Cosmetics Studio Fix 36Hr Smooth Angles Concealer NC35'
    vi = item_description.variant_info(desc)
    if vi and not codes and clean and clean != brand and not shade_name:
        # no model code: force the variant word so the engine returns the exact variant
        # ('... BON BON "DARK" EDITION 220g'); a model code already identifies the variant
        for w in vi["required"]:
            clean = re.sub(rf"(?<![A-Za-z\"]){re.escape(w)}(?![A-Za-z\"])", f'"{w}"', clean,
                           count=1, flags=re.I)
            plain = re.sub(rf"(?<![A-Za-z\"]){re.escape(w)}(?![A-Za-z\"])", f'"{w}"', plain,
                           count=1, flags=re.I)
    mode = config.BARCODE_QUERY
    qs = []
    if codes:
        qs.append(f"{brand} {codes[0]}".strip())
    if clean and clean != brand:
        qs.append(f"{clean} {codes[0]}" if codes and not shade_name else clean)   # shade name: no shop SKU
        # no plain-name fallback (user): it returns many loosely related pages, and every image
        # from them costs a slow vision check
    key = codes[0] if codes else (plain or bc)
    for dom in brand_websites.trusted_domains(desc)[:config.MAX_SITE_QUERIES]:
        qs.append(f"{key} site:{dom}")
    if bc:
        if mode == "first":
            qs.insert(0, bc)
        elif mode == "last" or not qs:
            qs.append(bc)
    if cat == "food" and si and si.get("count") and plain and plain != brand \
            and config.FOOD_NAME_ONLY_QUERY:
        # carton listed ('100X145GMS'), shops often sell another unit size of the same bar:
        # a last query without the size. Other-size pages stay REVIEW_REQUIRED (size_guard).
        qs.append(plain)
    seen, out = set(), []
    for q in (item_description.tidy_query(q) for q in qs):
        k = " ".join(q.lower().split())
        if k and k not in seen:
            seen.add(k)
            out.append(q)
    return out[:config.MAX_QUERIES_PER_PRODUCT]
