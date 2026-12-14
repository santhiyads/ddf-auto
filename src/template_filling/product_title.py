"""Clean product title for the template's 'description' column, in the template's own order.

The DDF samples (data/DDF_Templates_Sample) write e.g.
    'Longines Mens Automatic Spirit Flyback Blue Dial 42mm Steel L38214936 Grey'
    'SanDisk Ultra Luxe USB 3.2 1TB Flash Drive 400MB/S SDCZ74-1T00-G46'
while our input has shop shorthand ('CASIO MQ EDIFICE ANLG 48.2MM BLK ECB-2200RC-1A3DF').

derive_order(): (generator) the slot order of a template's sample titles: brand, gender, line, dial,
                type, specs, ref, colour ...
build_title():  (run time) the title from OUR description only - shorthand expanded, brand written the
                brand's way, gender from the filled Gender value - put in that order. No word is invented:
                every word comes from our description, its known shorthand expansion, or a filled value."""
import re
from collections import Counter

import config
import temporary_rules as rules
from template_filling import prompt_files
from template_filling.template_file import normalize_text

SLOTS = ("brand", "gender", "line", "dial", "type", "specs", "ref", "colour")
_GENDER_WORDS = {"mens": "gender", "men": "gender", "ladies": "gender", "womens": "gender", "women": "gender",
                 "unisex": "gender", "kids": "gender", "boys": "gender", "girls": "gender"}
_SPEC = re.compile(r"^\d+(?:[.,]\d+)?(?:x\d+(?:[.,]\d+)?)?(?:mm|cm|m|ml|cl|l|g|gm|gms|gr|kg|oz|gb|tb|mb|mah|w|v|"
                   r"in|inch|\"|pcs|pc|mbps|mb/s|hz|mp)$", re.I)
_SEASON = re.compile(r"^(?:SS|FW|AW)\d{2}$|^(?:NOS|OS|OSZ)$", re.I)      # shop season / stock codes
_NETWORK = {"2G", "3G", "4G", "5G"}


def _common():
    return prompt_files.common_settings().get("TITLE") or {}


def _colours() -> set:
    words = {w.lower() for g in config.VARIANT_GROUPS[1:2] for w in g}
    words |= {w.lower() for w in config.EXTRA_COLOURS}
    words |= {str(v).lower() for v in rules.WATCH_COLOURS.values()}
    return words | {"grey", "gray", "silver", "gold", "rose", "champagne", "multicolor", "multicolour", "transparent"}


def _is_ref(tok: str, refs: set) -> bool:
    t = re.sub(r"[^A-Za-z0-9]", "", tok).upper()
    if t and any(t == r or (len(t) >= 5 and (t in r or r in t)) for r in refs):
        return True
    return len(t) >= 6 and bool(re.search(r"\d", t)) and bool(re.search(r"[A-Z]", t)) and not _SPEC.match(tok)


# ---------------------------------------------------------------- order from the samples (generator)
def tag_title(title: str, row: dict, template: str) -> list:
    """Slot of every word of a sample title, using that row's own values. row: {folded attribute: label}."""
    words = str(title or "").replace(" ", " ").replace("�", "").split()
    brand = normalize_text(row.get("brand name", ""))
    refs = {re.sub(r"[^A-Za-z0-9]", "", str(row.get(k, ""))).upper()
            for k in ("model number", "manufacturer sku") if row.get(k)} - {""}
    colours = _colours()
    type_words = {w for w in normalize_text(template).split() if len(w) > 2} | \
                 {w.rstrip("s") for w in normalize_text(template).split() if len(w) > 3}
    out, i = [], 0
    squash = lambda s: re.sub(r"[^a-z0-9]", "", normalize_text(s).replace("and", ""))  # noqa: E731  'Dolce&Gabbana' = 'Dolce & Gabbana'
    if brand:
        for k in range(1, min(5, len(words)) + 1):            # the brand may be written in 1-5 words
            if squash(" ".join(words[:k])) == squash(brand):
                out += ["brand"] * k
                i = k
                break
    while i < len(words):
        w = words[i]
        f = normalize_text(w)
        nxt = normalize_text(words[i + 1]) if i + 1 < len(words) else ""
        if f in colours and nxt == "dial":
            out += ["dial", "dial"]
            i += 2
            continue
        if _SPEC.match(w.replace(" ", "")):
            out.append("specs")
        elif _is_ref(w, refs):
            out.append("ref")
        elif f in _GENDER_WORDS:
            out.append("gender")
        elif f in colours or any(f == c for c in colours):
            out.append("colour")
        elif f in type_words or f.rstrip("s") in type_words:
            out.append("type")
        else:
            out.append("line")
        i += 1
    return out


def derive_order(samples: list, template: str) -> dict:
    """{'order': [...], 'confidence': '...', 'samples': [[title, slots], ...]} from (title, row) pairs."""
    seqs, shown = [], []
    for title, row in samples:
        tags = tag_title(title, row, template)
        seq = [t for k, t in enumerate(tags) if k == 0 or t != tags[k - 1]]
        seq = list(dict.fromkeys(seq))                      # first place of every slot
        seqs.append(tuple(seq))
        shown.append([title, " ".join(seq)])
    if len(seqs) < 2:
        order = list(seqs[0]) if seqs else list(_common().get("generic_order", SLOTS))
        conf = f"low ({len(seqs)} sample)"
    else:
        order = list(Counter(seqs).most_common(1)[0][0])
        conf = f"{'medium' if len(seqs) < 5 else 'high'} ({len(seqs)} samples)"
    for s in ("brand", "line", "specs", "ref", "colour"):     # every slot has a place
        if s not in order:
            order.append(s)
    return {"order": order, "confidence": conf, "samples": shown[:4]}


# ---------------------------------------------------------------- the title (run time)
def _case(word: str, keep: bool = False) -> str:
    c = _common()
    up = set(c.get("upper", []))
    units = set(c.get("lower_units", []))
    if re.fullmatch(r"\d+(?:ST|ND|RD|TH)", word.upper()):
        return word.lower()                                  # 2ND -> 2nd
    if keep or re.search(r"\d", word) and re.search(r"[A-Za-z]", word) and not _SPEC.match(word):
        return word                                          # codes / models as written (S10, M4, ECB-2200RC)
    m = re.match(r"^(\d+(?:[.,]\d+)?)(x\d+(?:[.,]\d+)?)?([a-zA-Z\"/]+)$", word)
    if m:                                                    # 48.2MM -> 48.2mm, 128GB -> 128GB, 220GMS -> 220g
        unit = m.group(3).lower()
        unit = {"gms": "g", "gm": "g", "gr": "g", "inch": "in"}.get(unit, unit)
        unit = unit.upper() if unit in ("gb", "tb", "mb", "mah", "mp") else unit
        unit = "mAh" if unit == "MAH" else unit
        return m.group(1) + (m.group(2) or "").lower() + unit
    if word.upper() in up or re.fullmatch(r"[A-Za-z]{1,3}(?:/[A-Za-z]{1,3})+", word):
        return word.upper()                                  # GB, USB, 5G ... and sizes 'M/L', 'S/M
    if word.lower() in units:
        return word.lower()
    w = re.sub(r"[A-Za-z]+(?:'[A-Za-z]+)?", lambda m: m.group(0)[:1].upper() + m.group(0)[1:].lower(), word)
    return re.sub(r"\b([ODL])'([a-z])", lambda m: f"{m.group(1)}'{m.group(2).upper()}", w)   # O'Leary, D'Or
    # (each part after '-', ':' or '/' gets its capital: 'Mesmera:Bracelet', 'Two-Tone', "O'Leary")


def title_description(desc: str) -> str:
    """Our description as a title starts from it (user 2026-12-14): DDF's own article number ('99350225023')
    is never written, and a brand glued to the next word is split ('ADIDASVIBES HAPPY' -> 'ADIDAS VIBES HAPPY')."""
    import temporary_rules as rules
    from search_queries import item_description
    desc = " ".join(rules.DDF_ARTICLE_NUMBER.sub(" ", desc or "").split())
    first = desc.split(" ", 1)[0] if desc else ""
    glued = item_description.glued_brand(first)
    if glued:
        desc = f"{first[:len(glued)]} {first[len(glued):]}{desc[len(first):]}"
    return desc


def build_title(p: dict, tpl: dict, values: dict) -> str:
    """Clean title from our description in the template's order. values: the filled template values
    ({column index: value dict}) - only brand, gender and colour-free facts of it are used."""
    from search_queries import item_shorthand
    from search_queries import item_description
    desc = " ".join(str(p.get("ITEM_DESC", "")).replace(" ", " ").split())
    desc = title_description(desc)
    if not desc:
        return ""
    spec = prompt_files.title_spec(tpl)
    order = list(spec.get("order") or _common().get("generic_order", SLOTS))
    by_attr = {}
    for c in tpl["columns"]:
        v = values.get(c["index"]) or values.get(str(c["index"]))
        if v and v.get("value"):
            by_attr.setdefault(normalize_text(c["attribute"]), v["value"])
    brand = by_attr.get("brand name") or item_description.brand_of(desc)
    import temporary_rules as rules
    if rules.is_shade_product(p, tpl):                    # foundations: brand + range + type + shade + size
        return rules.shade_title(desc, brand, by_attr.get("color", ""), by_attr.get("size value", ""),
                                 by_attr.get("size unit", ""))
    bw = item_description.brand_of(desc).split()
    words = desc.split()
    if bw and [w.upper() for w in words[:len(bw)]] == [w.upper() for w in bw]:
        words = words[len(bw):]
    refs = {re.sub(r"[^A-Za-z0-9]", "", c).upper() for c in item_description.model_codes(desc)}
    ab = item_shorthand.abbreviations(item_shorthand.category_of(desc))
    colours = _colours()
    food = normalize_text(tpl.get("name", "")) in {"candy chocolate", "cookies", "chips", "cheese", "honey", "dried fruits",
                                            "bakery assortments"}
    if order and order[0] != "brand":
        # the template's samples do not start with the brand (Books: title then author; games: title
        # first): reordering would mangle them - keep OUR word order, only cleaned
        return _clean_in_order(words, desc, ab)
    slots = {s: [] for s in SLOTS}
    gender_codes = {k for k, v in ab.items() if v in ("men", "women", "")} | {"M", "L", "U"}
    words = [w for w in words if w.strip(",") and not _SEASON.match(w.upper().strip(","))]

    def colourish(tok):
        e = ab.get(tok.upper()) if len(tok) >= 2 else None
        return tok.lower() in colours or bool(e) and all(x in colours for x in e.split())

    # colour words go to the colour place only where shops write the colour: at the end, or next to the
    # model code ('... BLK ECB-2200RC-1A3DF', '5G BLUE SM-A276...'); 'WHITE LINEN' stays in the name
    is_ref = [bool(_is_ref(w.upper(), refs) and re.sub(r"[^A-Z0-9]", "", w.upper()) in refs) for w in words]
    tail_colour = set()
    i = 0
    while i < len(words):
        if colourish(words[i]):
            j = i
            while j < len(words) and colourish(words[j]):
                j += 1
            if j == len(words) or (j < len(words) and is_ref[j]) or (i > 0 and is_ref[i - 1]) \
                    or all(is_ref[k] for k in range(j, len(words))):
                tail_colour.update(range(i, j))
            i = j
        else:
            i += 1
    colour_run = []
    for n, w in enumerate(words):
        u = w.upper().strip(",")
        if n in tail_colour:
            e = ab.get(u) if len(u) >= 2 else None
            colour_run.append((e or u).title())
            continue
        if _is_ref(u, refs) and re.sub(r"[^A-Z0-9]", "", u) in refs | {r for r in refs}:
            slots["ref"].append(w)
            continue
        if u in _NETWORK:
            slots["line"].append(u)                           # '5G' is the network, not 5 grams
            continue
        if u in gender_codes:
            if "gender" in order and by_attr.get("gender"):
                continue                                      # the gender word comes from the filled Gender value
            if len(u) <= 2 and u not in ("LA", "LE", "DE", "MA"):
                continue                                      # bare M / L / MQ code: no word for it
            slots["line"].append(_case(u))                    # 'LA' in 'Tissot La Ballade' is a word
            continue
        if _SPEC.match(u):
            if food:
                u = re.sub(r"^\d+X", "", u)                   # '100X145GMS' (carton) -> '145GMS'
            slots["specs"].append(_case(u))
            continue
        exp = ab.get(u) if len(u) >= 2 else None              # 'ER' earrings, 'RG' rose gold, 'FP' ...
        if exp:
            exp_words = exp.split()
            if len(exp_words) == 2 and exp_words[0] in colours and exp_words[1] == "dial":
                slots["dial"].append(f"{exp_words[0].title()} Dial")
                continue
            slots["line"].append(" ".join(_case(x) for x in exp_words))
            continue
        slots["line"].append(_case(u))
    if colour_run:
        slots["colour"].append(" ".join(colour_run))
    g = by_attr.get("gender", "")
    if g and "gender" in order:
        gw = normalize_text(g)
        slots["gender"] = [{"men": "Mens", "mens": "Mens", "women": "Ladies", "womens": "Ladies", "woman": "Ladies",
                            "unisex": "Unisex", "children": "Kids", "kids": "Kids"}.get(gw, g)]
    if "dial" not in order and slots["dial"]:
        slots["line"] += slots["dial"]
        slots["dial"] = []
    parts = []
    for s in order:
        if s == "brand":
            parts.append(str(brand))
        elif s in slots:
            parts += slots[s]
            slots[s] = []
    parts += [w for s in SLOTS if s != "brand" for w in slots.get(s, [])]   # anything left, never lost
    seen, out = set(), []
    for w in " ".join(x for x in parts if x).split():
        k = w.lower()
        if k in seen and not re.search(r"\d", w):
            continue
        seen.add(k)
        out.append(w)
    small = set(_common().get("small_words", []))
    first = len(str(brand).split())                          # a word right after the brand starts the name ('Tissot La Ballade')
    return " ".join(w.lower() if i > first and w.lower() in small else w for i, w in enumerate(out))


def _clean_in_order(words, desc, ab) -> str:
    """Our description in its own order: shorthand expanded, Title Case, codes as written, shop
    season / stock codes left out. Used where the template's titles don't start with the brand."""
    from search_queries import item_description
    full = [w for w in desc.split() if not _SEASON.match(w.upper())]
    refs = {re.sub(r"[^A-Za-z0-9]", "", c).upper() for c in item_description.model_codes(desc)}
    out = []
    for w in full:
        u = w.upper()
        if re.sub(r"[^A-Z0-9]", "", u) in refs:
            out.append(w)
            continue
        exp = ab.get(u) if len(u) >= 3 else None
        out.append(" ".join(_case(x) for x in exp.split()) if exp else (u if u in _NETWORK else _case(u)))
    small = set(_common().get("small_words", []))
    words2 = " ".join(x for x in out if x).split()
    return " ".join(w.lower() if i and w.lower() in small else w for i, w in enumerate(words2))


def apply_clean_title(p: dict, tpl: dict, res: dict) -> None:
    """Replace the raw ITEM_DESC in the 'description' column by the clean title (TEMPLATE_DESCRIPTION_STYLE)."""
    if config.TEMPLATE_DESCRIPTION_STYLE != "title":
        return
    col = next((c for c in tpl["columns"] if normalize_text(c["attribute"]) == "description"), None)
    if col is None:
        return
    title = build_title(p, tpl, res.get("values", {}))
    if title:
        res["values"][col["index"]] = {"value": title, "code": title, "source": "description", "method": "title",
                                       "note": f"clean title from: {p.get('ITEM_DESC', '')}"}
