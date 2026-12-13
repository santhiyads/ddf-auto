"""Shade cosmetics rules: Foundations & Concealers (TEMPORARY, hard-coded; user 2026-12-14). Re-exported by
temporary_rules, so `rules.X` works everywhere. Edit freely. This file must not import temporary_rules.

Every shade of a foundation has its own barcode, and shop pages often list all shades on one page. So:
- the SHADE in our description (NC35, 1N14, 7W, '110 Vanille Rose', 'Honey', 'Shade 06') is part of the
  product's identity: a page whose title / address names ANOTHER shade, or another product type (concealer
  vs foundation, refill, palette ...), is not this product;
- Color = our shade code + the brand's shade name as a page writes it ('10N Light Medium', the client's
  sample), read from the pages by a rule - never another shade from a page that lists them all.
"""
import re

SHADE_TEMPLATES = ("Foundations & Concealers", "Eyeliner")       # Eyeliner added 2026-12-14 (user)

# words that name the product type: a page title naming one our description does not is another product
TYPE_WORDS = {"FOUNDATION", "CONCEALER", "PRIMER", "REFILL", "PALETTE", "BLUSH", "BRONZER", "HIGHLIGHTER",
              "CUSHION", "POWDER", "STICK", "SPRAY", "MASCARA", "LIPSTICK", "LIQUID", "FLUID", "TINT", "SETTING",
              "CORRECTOR", "BALM", "SERUM", "COMPACT"}
# shorthand of the descriptions -> the word a page writes
TYPE_ALIASES = {"CONCLR": "CONCEALER", "CONCEAL": "CONCEALER", "SKINCEAL": "CONCEALER", "FOUN": "FOUNDATION",
                "FDN": "FOUNDATION", "FOUND": "FOUNDATION", "PWDR": "POWDER", "PREFILL": "", "FC": "",
                "LIQ": "LIQUID", "COSMETICS": "", "PNL": "PENCIL", "PENCILS": "PENCIL", "FLUIDLIN": "LINER",
                "EYELINER": "LINER", "KHOL": "KAJAL", "KOHL": "KAJAL"}
# Eyeliner: liner / pencil / kajal / marker / ink are one family (shops mix the words: 'Gel Pencil Eye Liner');
# a page naming another make-up product is not ours (a lip liner, a brow pencil, a kit ...)
TEMPLATE_CONFLICT_WORDS = {
    "Eyeliner": {"LIP", "LIPS", "BROW", "BROWS", "EYEBROW", "MASCARA", "SHADOW", "EYESHADOW", "KIT", "SET", "REFILL",
                 "FOUNDATION", "CONCEALER", "BLUSH", "LIPSTICK", "SHARPENER", "REMOVER", "PRIMER", "PALETTE", "DUO",
                 "TRIO"},
}
# where the shade part of a description starts: after its last type word
SHADE_AFTER = re.compile(r"\b(?:FOUNDATION|CONCEALER|CONCLR|CONCEAL AND CORRECT|SKIN TINT|TINT|FOUND|FOUN"
                         r"|EYE ?LINER|LINER|PENCILS?|PNL|KAJAL|KHOL|KOHL|MARKER|INK|FLUIDLIN)\b"
                         r"(?:-\d{2}\b)?", re.I)
SIZE = re.compile(r"\b\d+(?:[.,]\d+)?\s*(?:ML|G|GR|GM|OZ|FL\.?\s?OZ)\b", re.I)
DDF_ARTICLE = re.compile(r"\b9935\d{6,8}\b")
SHADE_SHORTHAND = {"CRM": "CREAM", "BGE": "BEIGE", "LT": "LIGHT", "MED": "MEDIUM", "DK": "DARK"}
NOT_SHADE_WORDS = {"SHADE", "PREFILL", "REFILL", "AND", "CORRECT", "SPF", "WITH", "NEW", "TESTER", "MINI",
                   "EXPR", "DUO", "TRIO", "SET", "KIT"}
# shade codes by brand system: MAC NC35 / NW25, MUFE 1N14 / 1Y08 / 1.1(N), Kylie 7W / 8WN / 7.5W,
# Clinique CN74 / WN01, numbers (L'Oreal 110, D&G 18, Revlon 001, MUFE tint 03)
SHADE_CODE = re.compile(r"^(?:N[CW]\d{1,3}(?:\.\d)?|[NCW]\d{1,2}(?:\.\d)?|\d[NYRWC]\d{2}|\d\.\d\([A-Z]\)"
                        r"|\d{1,2}(?:\.\d)?(?:WN|[NWC])|C?[NW]{1,2}\d{2}|\d{1,3})$")
# shade codes a page title may name (a number alone is too common there: '24H', '30 ml')
PAGE_SHADE_CODE = re.compile(r"(?<![A-Z0-9.])(N[CW]\d{1,3}(?:\.\d)?|\d[NYR]\d{2}|\d{1,2}(?:\.\d)?(?:WN|[NWC])"
                             r"|C[NW]\d{2}|WN\d{2})(?![A-Z0-9])")


def is_shade_product(product, template=None) -> bool:
    name = (template or {}).get("name") or (product or {}).get("DDF_TEMPLATE") or ""
    return name in SHADE_TEMPLATES


def _model_codes(description) -> set:
    from search_queries.item_description import model_codes      # here: item_description imports temporary_rules
    return {c.upper() for c in model_codes(description)}


def shade_of(description) -> dict:
    """{'code': 'NC35' | '110' | '', 'name': 'VANILLE ROSE' | 'HONEY' | ''} - the shade our description names
    (both '' when it names none: 'MAC STUDIO RADIANCE SERUM-POWERED FOUNDATION SYP850')."""
    text = str(description or "").upper().replace("\xa0", " ")
    parts = list(SHADE_AFTER.finditer(text))
    if not parts:
        return {"code": "", "name": ""}
    tail = text[parts[-1].end():]
    codes = {c for c in _model_codes(description) if not SHADE_CODE.match(c)}     # 'NC11.5' is a shade
    tail = DDF_ARTICLE.sub(" ", SIZE.sub(" ", tail))
    tail = re.sub(r"\bSHADE\b", " ", tail)
    tokens = [t.strip("-–:,") for t in re.split(r"[\s]+|(?<=\w)-(?=[A-Z])|\s-|-\s", tail) if t.strip("-–:,")]
    tokens = [t for t in tokens if t not in codes and t not in NOT_SHADE_WORDS and not re.fullmatch(r"\d{5,}", t)]
    code = next((t for t in tokens if SHADE_CODE.match(t)), "")
    # a name word has 3+ letters: MAC's 'PENCILS-HI-D' / '-GL' are shop shorthand, not a shade name we can write
    name = [SHADE_SHORTHAND.get(t, t) for t in tokens if t != code and re.fullmatch(r"[A-Z][A-Z'&]{2,}", t)]
    return {"code": code, "name": " ".join(name)}


def _words(text) -> set:
    return set(re.findall(r"[A-Z0-9]+(?:\.\d)?", str(text or "").upper().replace("-", " ")))


def type_words(text) -> set:
    words = set()
    for w in _words(text):
        w = TYPE_ALIASES.get(w, w)
        if w in TYPE_WORDS:
            words.add(w)
    return words


# a shade number in a page title ('Artist Color Pencil 604 Up & Down Tan'), not a duration / size / pack
PAGE_SHADE_NUMBER = re.compile(r"(?<![\d.,#])(\d{2,3})(?![\d.,])(?!\s*(?:H|HR|HRS|HOURS?|ML|G|GM|GR|OZ|%|MM|CM|PCS?"
                               r"|PIECES?|IN|X)\b)")


def shade_conflict(description, head, template="") -> str:
    """Why a page whose title / address is `head` is NOT our shade product ('' when nothing conflicts):
    another shade code of the same kind, or a product type our description does not name."""
    ours = shade_of(description)
    head_up = str(head or "").upper()
    if ours["code"] and PAGE_SHADE_CODE.fullmatch(ours["code"]):
        named = set(PAGE_SHADE_CODE.findall(head_up))
        if named and ours["code"] not in named:
            return f"another shade ({', '.join(sorted(named))[:30]}; ours {ours['code']})"
    if re.fullmatch(r"\d{2,3}", ours["code"] or ""):           # a numbered shade (600, 05, 211)
        named = {n.lstrip("0") for n in PAGE_SHADE_NUMBER.findall(head_up)}
        if named and ours["code"].lstrip("0") not in named:
            return f"another shade ({', '.join(sorted(named))[:30]}; ours {ours['code']})"
    if template in TEMPLATE_CONFLICT_WORDS:
        other = (_words(head_up) & TEMPLATE_CONFLICT_WORDS[template]) - _words(description) - {
            TYPE_ALIASES.get(w, w) for w in _words(description)}
        return f"another product ({', '.join(sorted(other))})" if other else ""
    other = type_words(head_up) - type_words(description)
    # 'liquid' / 'fluid' / 'powder' are a formula: a page naming another formula is another product, but
    # only when our description names a formula at all ('Studio Fix Fluid' vs our 'Studio Fix Powder Plus')
    formulas = {"LIQUID", "FLUID", "POWDER", "STICK", "CUSHION"}
    if not (type_words(description) & formulas):
        other -= formulas
    other -= {"SERUM"}                                            # 'serum foundation' is a foundation
    if other:
        return f"another product type ({', '.join(sorted(other))})"
    return ""


def shade_named(description, brands, head) -> bool:
    """The page title / heading / address names our brand (any of its spellings: 'MUFE' / 'Make Up For Ever'),
    our product line and (when we have one) our shade code: this product, even without our barcode."""
    words = _words(head)
    brands = [brands] if isinstance(brands, str) else list(brands or [])
    if brands and not any(_words(b) and all(w in words for w in _words(b)) for b in brands):
        return False
    line = line_words(description, " ".join(brands))
    if not line or sum(w in words for w in line) < max(2, round(0.75 * len(line))):
        return False
    code = shade_of(description)["code"]
    return not code or code in words or code.replace(".", "") in words


def line_words(description, brand="") -> list:
    """Our product line's words: the description before the shade part, without brand, type shorthand,
    sizes and codes ('MAC STUDIO FIX 36HR SMOOTH ANGLES CONCEALER S31S05 NC35' -> STUDIO FIX 36HR SMOOTH ANGLES)."""
    text = str(description or "").upper()
    parts = list(SHADE_AFTER.finditer(text))
    head = text[:parts[-1].start()] if parts else text
    codes = _model_codes(description)
    brand_words = _words(brand)
    words = [w for w in re.findall(r"[A-Z0-9]+", SIZE.sub(" ", head))
             if w not in brand_words and w not in codes and w not in TYPE_ALIASES and len(w) > 1]
    tail = text[parts[-1].start():parts[-1].end()] if parts else ""
    return words + [w for w in re.findall(r"[A-Z]+", tail) if w in ("SKIN",) and w not in words]   # 'SKIN TINT'



def expand_shorthand(words) -> list:
    """The client's cosmetics shorthand as shops write it ('INF' -> 'INFAILLIBLE', 'CLR EXCSS GL PNL' ->
    'COLOUR EXCESS GEL PENCIL'; temporary_rules.CATEGORY_ABBREV['cosmetics'])."""
    from search_queries import item_shorthand                       # here: it imports temporary_rules
    ab = item_shorthand.abbreviations("cosmetics")
    out = []
    for w in words:
        e = ab.get(w.upper()) if len(w) >= 2 else None
        out += e.upper().split() if e else ([] if e == "" else [w])
    return out


def search_name(description, brand="") -> str:
    """What a shop calls the product: line + type + shade ('Studio Fix 36Hr Smooth Angles Concealer NC35')."""
    shade = shade_of(description)
    parts = list(SHADE_AFTER.finditer(str(description or "").upper()))
    kind = re.sub(r"-\d{2}$", "", parts[-1].group(0)) if parts else ""           # 'CONCEALER-25' -> 'CONCEALER'
    kind = {"CONCLR": "CONCEALER", "FOUN": "FOUNDATION", "FOUND": "FOUNDATION", "PNL": "PENCIL",
            "FLUIDLIN": "FLUIDLINE", "KHOL": "KOHL"}.get(kind, kind)
    line = [w for w in expand_shorthand(line_words(description, brand)) if w not in kind.split()]
    return " ".join(x for x in (" ".join(line).title(), kind.title(), shade["code"], shade["name"].title())
                    if x).strip()


def shade_name_on_page(code, text) -> str:
    """The brand's name for our shade code on a page: 'NC35 - Medium Beige ...' / '10N Light Medium' ->
    'Medium Beige' / 'Light Medium'; '' when the page names none."""
    if not code:
        return ""
    m = re.search(rf"(?<![A-Za-z0-9.]){re.escape(code)}(?![A-Za-z0-9])\s*[-–:/|]?\s*"
                  r"((?:[A-Z][a-zé]+|[A-Z]{3,})(?:\s(?:[A-Z][a-zé]+|[A-Z]{3,})){0,2})", str(text or ""))
    if not m:
        return ""
    words = [w for w in m.group(1).split() if w.upper() not in TYPE_WORDS | NOT_SHADE_WORDS
             and w.upper() not in {"ML", "OZ", "SPF", "BY", "FOR", "IN", "OF"}]
    return " ".join(w.title() if w.isupper() else w for w in words[:3])


def shade_color(description, pages) -> tuple:
    """(Color, source url, quote) for our shade: code + the brand's shade name from a page (pages with our
    barcode first), else what our description says ('110 Vanille Rose', 'NC35', 'Honey'). ('', '', '') when
    the description names no shade (then only a page with our barcode may give one)."""
    shade = shade_of(description)
    code, name = shade["code"], shade["name"].title()
    ordered = sorted(pages or [], key=lambda p: 0 if p.get("identity") == "barcode" else 1)
    if code:
        for page in ordered:
            facts = " | ".join(f"{a}: {b}" for a, b in (page.get("facts") or []) if isinstance(a, str))
            text = f"{page.get('title', '')} | {facts} | {page.get('description', '')}"
            found = shade_name_on_page(code, text)
            if found and len(found) > 2:
                return f"{code} {found}", page.get("url", ""), f"{code} {found}"
        return (f"{code} {name}".strip(), "", description)
    if name:
        return name, "", description
    for page in ordered:                                    # no shade in our description: a barcode page only
        if page.get("identity") != "barcode":
            continue
        for label, value in (f for f in page.get("facts") or [] if isinstance(f, (list, tuple)) and len(f) == 2):
            if re.fullmatch(r"\s*(?:shade|colou?r|shade name)\s*", str(label), re.I) and 1 < len(str(value)) <= 40:
                return str(value).strip(), page.get("url", ""), f"{label}: {value}"     # the library's 'Shade' label
        m = PAGE_SHADE_CODE.search(str(page.get("title", "")).upper())
        if m:
            found = shade_name_on_page(m.group(1), page.get("title", ""))
            return f"{m.group(1)} {found}".strip(), page.get("url", ""), page.get("title", "")
    return "", "", ""


SHADE_TITLE_WITH_SIZE = True     # user 2026-12-14: keep the library order with size. The library: 'Brand + Range + Foundation/Concealer + Shade Code + Shade Name
                                 # + Size' (the client's 5 samples leave the size out: set False to match them)
UNIT_SHORT = {"milliliter": "ml", "gram": "g", "ounce": "oz", "liter": "l", "centiliter": "cl"}


def shade_title(description, brand, colour, size_value="", size_unit="") -> str:
    """The template description (title) of a foundation / concealer, in the user's library order:
    'Make Up For Ever HD Skin Concealer 1N14 Light Neutral 9 ml' (client sample: 'Dolce&Gabbana Blueberry
    Nutri-Tint 10N Light Medium'). Shop SKUs (S31S05, I000021614) and DDF numbers are left out."""
    shade = shade_of(description)
    from search_queries.item_description import brand_of          # here: item_description imports temporary_rules
    name = search_name(description, brand_of(description))         # the description's brand words ('MUFE') out
    for part in (shade["name"].title(), shade["code"]):              # the shade comes from Color (with its name)
        if part and name.endswith(" " + part):
            name = name[: -len(part) - 1]
    words = [w.upper() if len(w) <= 3 and re.search(r"\d", w) or w.upper() in {"HD", "BB", "CC", "SPF"} else w
             for w in name.split()]
    size = ""
    if SHADE_TITLE_WITH_SIZE and size_value:
        size = f"{size_value} {UNIT_SHORT.get(str(size_unit).lower(), size_unit)}".strip()
    return " ".join(x for x in (str(brand or "").strip(), " ".join(words), colour or " ".join(
        x for x in (shade["code"], shade["name"].title()) if x), size) if x)


# what the page-reading question adds to a column's line, per template (fill_by_model.field_lines)
TEMPLATE_FIELD_HINTS = {
    ("Foundations & Concealers", "color"): " (the shade of THIS product only - its code + the brand's shade name, "
                                           "e.g. 'NC35' or '10N Light Medium'; a page listing many shades: ours only)",
}
