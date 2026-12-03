"""DDF search categories: which of the 37 (+ Other) categories a product belongs to, and the
search queries the category's prompt produces.

Category order (cheapest first, first answer wins):
  1. the input's Template label (a DDF template name or a category name),
  2. config.TEMPLATE_ALIASES (labels as the input really writes them: 'Perfume', 'Watches-31'),
  3. conservative keyword rules on ITEM_DESC,
  4. Ollama picks one of the category names (cached per product),
  5. "Other Product Categories".

The category list (data/search_quries.py) and the prompts (data/CATEGORY_SEARCH_QUERY_PROMPTS.py)
are data files: they are read with ast.literal_eval, never executed.

This is a separate layer from categories.py (watch / cosmetics / game ...), whose rules for
model codes, variants and sizes are what verification uses. This module only decides which
search prompt a product gets and the category shown in the report."""
from __future__ import annotations

import ast
import hashlib
import logging
import re
import unicodedata
from functools import lru_cache
from pathlib import Path

import config

log = logging.getLogger(__name__)
OTHER = "Other Product Categories"


# ---------------------------------------------------------------- data files
def _read_dict(path: Path, name: str) -> dict:
    """The value of `NAME = {...}` in a data file, without running the file."""
    tree = ast.parse(Path(path).read_text(encoding="utf-8"))
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(getattr(t, "id", "") == name for t in node.targets):
            return ast.literal_eval(node.value)
    raise ValueError(f"{name} not found in {path}")


@lru_cache(maxsize=1)
def categories() -> dict:
    """{category: [DDF template names]} - the 37 search categories (without Other)."""
    return _read_dict(config.DDF_CATEGORIES_FILE, "DDF_SEARCH_CATEGORIES")


@lru_cache(maxsize=1)
def prompts() -> dict:
    """{category: prompt text}; every category and Other must have one."""
    out = _read_dict(config.DDF_PROMPTS_FILE, "CATEGORY_SEARCH_QUERY_PROMPTS")
    missing = [c for c in list(categories()) + [OTHER] if c not in out]
    if missing:
        raise ValueError(f"{config.DDF_PROMPTS_FILE} has no prompt for: {missing}")
    return out


def all_names() -> list:
    return list(categories()) + [OTHER]


# ---------------------------------------------------------------- label lookup
def _singular(tok: str) -> str:
    if len(tok) <= 3:
        return tok
    if tok.endswith("ies") and len(tok) > 4:
        return tok[:-3] + "y"
    if tok.endswith(("ches", "shes", "xes", "zes", "sses")):
        return tok[:-2]
    if tok == "scarves":
        return "scarf"
    if tok.endswith("s") and not tok.endswith(("ss", "us", "is")):
        return tok[:-1]
    return tok


def normalise_label(value) -> str:
    text = unicodedata.normalize("NFKD", str(value or "").strip().casefold())
    text = "".join(ch for ch in text if not unicodedata.combining(ch)).replace("&", " and ")
    return " ".join(_singular(t) for t in re.findall(r"[a-z0-9]+", text))


def _label_variants(value) -> list:
    """'Watches-31' / 'Watches_4' / 'Watch-nandhini' / 'Lipstick_1' -> also try the part before
    the last '-' or '_'. A label that is only a number ('42') is no label."""
    raw = str(value or "").strip()
    if not raw or re.fullmatch(r"[\d.\s]+", raw):
        return []
    out = [raw]
    m = re.match(r"^(.*?[A-Za-z].*?)[-_][^-_]*$", raw)
    if m and m.group(1).strip():
        out.append(m.group(1).strip())
    return out


@lru_cache(maxsize=1)
def _lookups():
    template = {}
    for cat, labels in categories().items():
        template[normalise_label(cat)] = cat
        for lab in labels:
            template[normalise_label(lab)] = cat
    names = set(categories())
    alias = {}
    for lab, cat in getattr(config, "TEMPLATE_ALIASES", {}).items():
        if cat not in names and cat != OTHER:
            raise ValueError(f"TEMPLATE_ALIASES: '{lab}' -> unknown category '{cat}'")
        alias[normalise_label(lab)] = cat
    return template, alias


def from_template(value):
    """(category, 'template' | 'alias') or (None, None)."""
    template, alias = _lookups()
    for v in _label_variants(value):
        key = normalise_label(v)
        if key in template:
            return template[key], "template"
        if key in alias:
            return alias[key], "alias"
    return None, None


# ---------------------------------------------------------------- description rules
# Conservative: a rule fires only on clear product-type words. More specific rules first.
_R = [
    ("Smart wearables and activity trackers", r"\bsmart\s*watch(?:es)?\b|\bfitness tracker|\bactivity monitor|\bgalaxy watch\b|\bapple watch\b"),
    ("Watch straps and bands", r"\bwatch\s*(?:strap|band)s?\b"),
    ("Traditional watches", r"\bwrist\s*watch(?:es)?\b|\bwatch(?:es)?\b"),
    ("Fragrance products", r"\baftershave\b|\bperfume\b|\bcologne\b|\beau de (?:parfum|toilette)\b|\bEDP\b|\bEDT\b|\bparfum\b"),
    ("Colour cosmetics", r"\blipstick\b|\blip ?gloss\b|\blip ?liner\b|\bmascara\b|\beye ?liner\b|\beye ?shadow\b|\bfoundation\b|\bconcealer\b|\bblush(?:er)?\b|\bbronzer\b|\bhighlighter\b|\bnail (?:polish|lacquer)\b"),
    ("Skincare, body and hair products", r"\bskin ?care\b|\banti[- ]?aging\b|\bbar soap\b|\bbody (?:oil|wash|lotion)\b|\bdeodorant\b|\banti[- ]?perspirant\b|\bcleanser\b|\bmoisturi[sz]er\b|\bserum\b|\bshampoo\b|\bconditioner\b|\bsunscreen\b|\bspf ?\d"),
    ("Personal-care electrical devices", r"\bepilator\b|\bhair (?:clipper|trimmer|dryer|straightener|curler)s?\b|\bcurling iron\b|\bairwrap\b|\bipl\b|\blaser hair removal\b|\bmassager\b|\bmassage gun\b"),
    ("Shaving products and accessories", r"\brazor blades?\b|\belectric razor\b|\bshaving (?:brush|gel|cream|foam)\b|\bshaver\b"),
    ("Oral-care devices", r"\b(?:power|water) flosser\b|\belectric toothbrush\b|\btoothbrush\b"),
    ("Jewellery", r"\bjewel(?:lery|ry)\b|\banklet\b|\bbracelet\b|\bbangle\b|\bcharm\b|\bpendant\b|\bearrings?\b|\bnecklace\b"),
    ("Laptops", r"\blaptop\b|\bnotebook computer\b|\bchromebook\b|\bmacbook\b"),
    ("Toys, board games and puzzles", r"\bboard game\b|\bmechanical puzzle\b|\bjigsaw\b|\brobotic toy\b|\btoy drawing tablet\b"),
    ("Mobile phone protection, stands and stylus", r"\bphone case\b|\bsmartphone case\b|\bscreen protector\b|\bphone stand\b|\bstylus\b|\biphone \d+.*\bcase\b"),
    ("Camera batteries and chargers", r"\bcamera (?:battery|charger)\b"),
    ("Camera accessories and support", r"\bcamera (?:accessory|bag|case)\b|\btripod\b|\bmonopod\b|\bgimbal\b"),
    ("Digital and surveillance cameras", r"\b(?:surveillance|security|cctv|digital|mirrorless|compact|action) camera\b|\bgopro\b"),
    ("Camera film", r"\bcamera film\b|\b35mm film\b|\binstax (?:mini )?film\b|\bphotographic film\b"),
    ("Digital storage", r"\bmemory card\b|\bmicro ?sd\b|\bhard drive\b|\bflash drive\b|\bexternal ssd\b|\bportable ssd\b"),
    ("Computer input peripherals", r"\bkeyboard\b|\bcomputer mouse\b|\bwireless mouse\b"),
    ("Power adapters and chargers", r"\bpower (?:adapter|bank)\b|\bwall charger\b|\busb[- ]?c? charger\b|\bcharging adapter\b|\bphone charger\b|\bcharger\b"),
    ("Audio and wireless devices", r"\bheadphones?\b|\bheadsets?\b|\bearbuds?\b|\bairpods\b|\bbluetooth transmitter\b|\bspeaker\b"),
    ("Mobile phones and tablets", r"\bsmartphone\b|\bmobile phone\b|\bcell ?phone\b|\btablet\b|\bipad\b|\bgalaxy (?:s|a|z)\d|\biphone \d+(?: pro| plus| max)*\b"),
    ("GPS navigation devices", r"\bgps navigat|\bsat ?nav\b"),
    ("Multimedia projectors", r"\bprojector\b"),
    ("Video game consoles", r"\b(?:video game|gaming) console\b|\bplaystation \d\b|\bps5 console\b|\bxbox series\b|\bnintendo switch(?: 2)? console\b"),
    ("Portable game console accessories", r"\bcontroller\b|\bdualsense\b|\bjoy-?con\b|\bconsole (?:case|dock)\b"),
    ("Video game software", r"\bvideo game\b|\bgame cartridge\b|\b(?:ps5|ps4|nsw2?|xbox) game\b"),
    ("Bags and luggage", r"\bbackpack\b|\bbriefcase\b|\bduffel\b|\bhandbag\b|\bsuitcase\b|\bluggage\b|\btrolley\b|\btote bag\b"),
    ("Fashion and personal accessories", r"\bcard (?:case|holder)\b|\bkey ?(?:chain|ring)\b|\bscarf\b|\bscarves\b|\bshawl\b|\bwallet\b|\bmoney clip\b|\bcosmetic bag\b|\btoiletry bag\b"),
    ("Sunglasses", r"\bsun ?glasses\b"),
    ("Swimming goggles and masks", r"\bswim(?:ming)? (?:goggles?|mask)\b"),
    ("Books and publications", r"\bbooks?\b|\bnovel\b|\bmagazine\b"),
    ("Writing instruments", r"\bpens?\b|\bfountain pen\b|\bball ?point\b|\brollerball\b|\bpen refill\b"),
    ("Packaged food and confectionery", r"\bchocolates?\b|\bcandy\b|\bconfectionery\b|\bcheese\b|\bchips\b|\bcookies?\b|\bdried fruits?\b|\bhoney\b|\bdates\b|\bpralines?\b|\bbiscuits?\b"),
    ("Wine", r"\b(?:red |white |rose |sparkling )?wine\b|\bchampagne\b|\bprosecco\b"),
    ("Air fresheners", r"\bair freshener\b|\bcar freshener\b|\breed diffuser\b"),
    ("Vehicle magnets", r"\b(?:vehicle|car) magnet\b"),
]
DESCRIPTION_RULES = [(c, re.compile(rx, re.I)) for c, rx in _R]


def from_description(desc):
    text = str(desc or "")
    if text.strip():
        for cat, rx in DESCRIPTION_RULES:
            if rx.search(text):
                return cat
    return None


# ---------------------------------------------------------------- LLM
def _key(prefix, *parts) -> str:
    return prefix + hashlib.sha1("\x1f".join(str(p or "") for p in parts).encode()).hexdigest()


def _category_prompt(desc, template) -> str:
    lines = [f'- "{c}": {", ".join(subs)}' for c, subs in categories().items()]
    return (
        "You sort duty-free shop products into search categories.\n"
        f"Product description (retail shorthand): {desc}\n"
        f"Shop template label (may be empty or unhelpful): {template or '-'}\n\n"
        "Categories (name: example product types):\n" + "\n".join(lines) +
        f'\n- "{OTHER}": anything that fits none of the above\n\n'
        'Answer JSON only: {"category": "<exact category name from the list>", '
        '"confidence": <0-100>, "reason": "<short>"}')


def llm_category(desc, template, llm, cache=None):
    """Ollama's pick, or None. Only an exact category name with enough confidence counts."""
    key = _key("ddfcat:", desc, template)
    ans = cache.get_llm(key) if cache else None
    if ans is None:
        if llm is None:
            return None
        try:
            ans = llm.text(_category_prompt(desc, template),
                           timeout=getattr(config, "DDF_LLM_TIMEOUT", 90))
        except Exception as e:                   # Ollama down / resting: not cached, asked again later
            log.warning("  DDF category LLM failed: %s", e)
            return None
        if cache:
            cache.put_llm(key, ans)
    cat = str((ans or {}).get("category") or "").strip().strip('"')
    try:
        conf = float((ans or {}).get("confidence") or 0)
    except (TypeError, ValueError):
        conf = 0
    names = {c.casefold(): c for c in all_names()}
    if cat.casefold() not in names:
        cat = from_template(cat)[0] or ""      # a small model often answers 'Watches' (a template name)
    if cat.casefold() not in names or conf < getattr(config, "DDF_LLM_MIN_CONF", 60):
        return None
    return names[cat.casefold()]


def classify(template, desc, llm=None, cache=None):
    """(category, source): source is template | alias | rule | llm | other.
    With llm=None only an earlier cached LLM answer is used (report-only runs)."""
    cat, src = from_template(template)
    if cat:
        return cat, src
    cat = from_description(desc)
    if cat:
        return cat, "rule"
    if getattr(config, "DDF_LLM_CLASSIFY", True) and (desc or template):
        cat = llm_category(desc, template, llm, cache)
        if cat:
            return cat, "llm"
    return OTHER, "other"


@lru_cache(maxsize=1)
def _template_files() -> dict:
    """{normalised label: template file name} for data/DDF_Templates/*.xlsx + TEMPLATE_FILE_ALIASES."""
    folder = Path(getattr(config, "DDF_TEMPLATES_DIR", ""))
    files = {p.stem for p in folder.glob("*.xlsx") if not p.name.startswith("~$")} if folder.is_dir() else set()
    out = {normalise_label(f): f for f in files}
    for lab, name in getattr(config, "TEMPLATE_FILE_ALIASES", {}).items():
        if name not in files:
            raise ValueError(f"TEMPLATE_FILE_ALIASES: '{lab}' -> no file '{name}.xlsx' in {folder}")
        out.setdefault(normalise_label(lab), name)
    return out


def template_of(label) -> str:
    """The DDF template file (name without .xlsx) the input's Template label names, or ''."""
    files = _template_files()
    for v in _label_variants(label):
        name = files.get(normalise_label(v))
        if name:
            return name
    return ""


@lru_cache(maxsize=1)
def _desc_rules():
    files = set(_template_files().values())
    out = []
    for name, rx, cats in getattr(config, "TEMPLATE_DESC_RULES", []):
        if name not in files:
            raise ValueError(f"TEMPLATE_DESC_RULES: no file '{name}.xlsx' in {config.DDF_TEMPLATES_DIR}")
        out.append((name, re.compile(rx, re.I), tuple(cats) if cats else None))
    return out


def template_from_description(desc, category=None) -> str:
    """The DDF template file for a product from its description alone (input without a Template
    label): the first config.TEMPLATE_DESC_RULES rule that matches (and is allowed for the product's
    rule category), else the template of a DDF category that has exactly one. '' = no template."""
    import categories as C
    d = " ".join(str(desc or "").upper().split())
    if not d:
        return ""
    rule_cat = C.category_of(d)
    for name, rx, cats in _desc_rules():
        if cats and rule_cat not in cats:
            continue
        if rx.search(d):
            return name
    subs = categories().get(category or "", [])
    if len(subs) == 1 and template_of(subs[0]):
        return template_of(subs[0])
    return ""


def annotate(df, llm=None, cache=None):
    """Adds DDF_TEMPLATE, DDF_CATEGORY and CATEGORY_SOURCE columns (shown in the report).
    A row with no Template label gets its template from the description
    (TEMPLATE_FROM_DESCRIPTION); its category then follows the template (source 'description')."""
    tmpl = list(df["Template"]) if "Template" in df.columns else [""] * len(df)
    pairs = [classify(t, d, llm, cache) for t, d in zip(tmpl, df["ITEM_DESC"])]
    files = [template_of(t) for t in tmpl]
    if getattr(config, "TEMPLATE_FROM_DESCRIPTION", True):
        for i, (t, d) in enumerate(zip(tmpl, df["ITEM_DESC"])):
            if files[i] or str(t or "").strip() not in ("", "nan", "None"):
                continue                         # a Template label is the shop's own word: it wins
            got = template_from_description(d, pairs[i][0])
            if got:
                files[i] = got
                cat, _ = from_template(got)
                if cat and pairs[i][0] != cat:
                    pairs[i] = (cat, "description")
    df["DDF_TEMPLATE"] = files
    df["DDF_CATEGORY"] = [c for c, _ in pairs]
    df["CATEGORY_SOURCE"] = [s for _, s in pairs]
    return df


# ---------------------------------------------------------------- search queries
# Rule-based, one rule block per category in data/CATEGORY_SEARCH_RULES.py, written from the
# prompts in data/CATEGORY_SEARCH_QUERY_PROMPTS.py (same names; no LLM, all regex). Each prompt
# asks for the same query kinds, in this order: exact product -> variant -> official site ->
# product image -> fallback; each category adds the attributes its prompt names (concentration +
# volume, shade, case size + dial, storage, platform + edition, vintage ...). Only words found in
# the description are used, never invented ones. Section 7 (exclusion and mismatch) is applied
# to the search results by apply_exclusions(). The barcode query always runs first.
_SIZE_CODE = re.compile(r"^\d+\s*X\s*\d|^\d+(?:[.,]\d+)?(?:ML|CL|L|G|GM|GMS|GR|KG|OZ|MG)$", re.I)
_CONNECTORS = {"eau", "de", "du", "des", "la", "le", "of", "and", "&", "+", "with", "the", "a", "for", "in", "-"}


@lru_cache(maxsize=1)
def rules() -> dict:
    """{category: rule block} from config.DDF_RULES_FILE; '_ALL' applies to every category."""
    out = _read_dict(config.DDF_RULES_FILE, "CATEGORY_SEARCH_RULES")
    missing = [c for c in all_names() if c not in out]
    if missing:
        raise ValueError(f"{config.DDF_RULES_FILE} has no rule block for: {missing}")
    return out


def _profile(cat) -> dict:
    blk = rules().get(cat) or rules().get(OTHER) or {}
    return {"type": "", "image": "product image", "attrs": [], "name_words": 4, "no_brand": False,
            "abbrev": {}, "exclude": [], "conflicts": [], "strict": [], **blk}


@lru_cache(maxsize=None)
def _attr_rx(cat):
    return [re.compile(rx, re.I) for rx in _profile(cat)["attrs"]]


def attributes(cat, text) -> list:
    """The attributes the category's prompt asks for, in description order, each once."""
    hits = []
    for rx in _attr_rx(cat):
        for m in rx.finditer(text or ""):
            v = " ".join(m.group(0).split())
            if v:
                hits.append((m.start(), v))
    out, seen = [], set()
    for _, v in sorted(hits):
        k = v.lower()
        if k not in seen and not any(k in s for s in seen):
            seen.add(k)
            out.append(v)
    return out


def _join(*parts) -> str:
    """Words in order, each once ('50ML ... 50ml', 'HERITAGE ... -HERITAGE'); only connector words
    may repeat ('DOMAINE DE LA ROMANEE CONTI LA TACHE')."""
    out, seen = [], set()
    for w in " ".join(str(x) for x in parts if x).split():
        k = re.sub(r"[^a-z0-9]", "", w.lower()) or w
        if k in seen and k not in _CONNECTORS and k not in _OPEN_END:
            continue
        seen.add(k)
        out.append(w)
    return " ".join(out)


@lru_cache(maxsize=None)
def _abbrev_rx(cat):
    """[(regex, words)] for the category's shop shorthand, longest first ('T/PASTE' before 'T')."""
    ab = _profile(cat)["abbrev"]
    # whole words only, never part of a code: 'TB-200' / 'PK/12' stay as they are
    return [(re.compile(rf"(?<![A-Za-z0-9\-/]){re.escape(k)}(?![A-Za-z0-9\-/])", re.I), v)
            for k, v in sorted(ab.items(), key=lambda kv: -len(kv[0]))]


def expand_shorthand(cat, text) -> str:
    """'NIVEA DEO RO DERMA' -> 'NIVEA deodorant roll-on DERMA' (the category's "abbrev" table)."""
    for rx, words in _abbrev_rx(cat):
        text = rx.sub(words, text)
    return " ".join(text.split())


_OPEN_END = {"grand", "premier", "petit", "saint", "st", "chateau", "domaine", "clos", "le", "la", "les"}


def _cut(words, limit, type_word):
    """How many words of the product line to keep: `limit`, but never ending on a connector
    ('eau de'), a bare number ('160W 3' -> '160W 3 PORTS') or an open phrase ('GRAND' -> 'GRAND CRU'),
    and up to the category's type word when it follows within 3 words ('MAGNET' -> 'MAGNET CASE')."""
    n = min(limit, len(words))
    while n < min(len(words), limit + 3):
        last = words[n - 1].lower().strip("-,:")
        if last in _CONNECTORS or last in _OPEN_END or re.fullmatch(r"\d+", last):
            n += 1
        else:
            break
    types = {w for w in type_word.lower().split() if len(w) > 2}
    for i in range(n, min(len(words), n + 3)):
        if words[i].lower().strip(".,") in types:
            n = i + 1
            break
    return n


def _word_set(q):
    return {re.sub(r"[^a-z0-9:.]", "", w.lower()) for w in q.split()} - {""}


def drop_redundant(queries) -> list:
    """Queries in order, without repeats: a query with the same words as an earlier one, or a long
    query (4+ words) that adds no word to the queries before it. Short precise queries
    ('ALBA AJ6207X1') are kept even when a longer query has the same words: they search differently."""
    out, sets, seen = [], [], set()
    for q in queries:
        ws = _word_set(q)
        if not ws or any(ws == prev for prev in sets) or (len(ws) > 3 and ws <= seen):
            continue
        out.append(q)
        sets.append(ws)
        seen |= ws
    return out


def _has_type(text: str, type_word: str) -> bool:
    t = text.lower()
    return any(re.search(rf"\b{re.escape(w)}", t) for w in type_word.lower().split() if len(w) > 2)


def category_queries(p, existing=()) -> list:
    """The category's rule-based search queries for one product (not the barcode query).
    Queries already in `existing` are left out."""
    import categories as C
    import query_builder as Q
    desc = p.get("ITEM_DESC", "") or ""
    if not desc.strip():
        return []
    cat = p.get("DDF_CATEGORY") or OTHER
    prof = _profile(cat)
    type_word, image_word = prof["type"], prof["image"]
    rule_cat = C.category_of(desc)
    codes = [c for c in Q.model_codes(desc) if not _SIZE_CODE.match(c)]
    code = codes[0] if codes else ""
    clean = expand_shorthand(cat, Q.clean_description(desc) or desc)
    if prof["no_brand"]:                                  # book / game title: no brand word
        brand = ""
        clean = re.sub(r"(?:\s+\d{1,3})+\s*$", "", clean)  # trailing shop numbers ('... LIF 97')
    else:
        brand = C.search_brand(desc, rule_cat) or ""
    name = clean[len(brand):].strip() if brand and clean.lower().startswith(brand.lower()) else clean
    name = " ".join(w for w in name.split() if w.upper() != code.upper())
    words = name.split()
    n = _cut(words, int(prof["name_words"]), type_word)
    short = " ".join(words[:n]).rstrip("-+&,/: ")        # the product line / name
    si = Q.size_info(desc)
    size = Q.size_label(si) if si else ""
    vi = Q.variant_info(desc)
    variant = " ".join((vi or {}).get("required", []))
    attrs = attributes(cat, clean + " | " + expand_shorthand(cat, desc))
    tw = "" if _has_type(clean, type_word) else type_word

    def sz(text):                       # the size, unless the text already says it ('100 ML')
        return "" if not size or re.sub(r"[^a-z0-9]", "", size.lower()) in re.sub(r"[^a-z0-9]", "", text.lower()) else size

    head = _join(brand, short)          # brand + product line: 'PRETTY MISS HAIR BRUSH', not 'PRETTY'
    key_attrs = " ".join(attrs[:2])

    qs = [
        # 1. exact product: brand + line + "model code" + the two main attributes + size
        _join(head, f'"{code}"' if code else "", key_attrs, sz(head + " " + key_attrs)),
        # 2. variant: every attribute the prompt names + colour / platform + size + code
        _join(head, " ".join(attrs[:4]), variant, sz(head + " " + " ".join(attrs[:4])), code)
        if (attrs or variant or size) else "",
    ]
    domains = Q.trusted_domains(desc)[:1]                 # 3. official website
    qs.append(_join(code or short, f"site:{domains[0]}") if domains else _join(head, code, "official"))
    qs.append(_join(head, code, variant, tw, image_word))  # 4. product image
    qs.append(_join(brand, name, tw, sz(name)))           # 5. fallback: whole description + type
    have = [_word_set(q) for q in existing]
    out = [q for q in drop_redundant([q for q in qs if len(q.split()) >= 2])
           if not any(_word_set(q) <= h for h in have)]
    return out[:getattr(config, "CATEGORY_QUERIES_MAX", 5)]


# ---------------------------------------------------------------- section 7: exclusions
_YEAR = re.compile(r"(?<!\d)(?:19|20)\d{2}(?!\d)")
_CAPACITY = re.compile(r"(?<![\d.])(\d+)\s*(gb|tb)\b", re.I)


@lru_cache(maxsize=None)
def _excl_rx(cat):
    prof, common = _profile(cat), rules().get("_ALL", {})
    ex = [re.compile(rx, re.I) for rx in list(common.get("exclude", [])) + list(prof["exclude"])]
    cf = [(re.compile(a, re.I), re.compile(b, re.I)) for a, b in prof["conflicts"]]
    return ex, cf, set(prof["strict"])


def exclusion(cat, desc_text, result) -> str:
    """Why a search result breaks the category's section-7 rules, or '' if it doesn't.
    A word the product's own description contains never counts against it."""
    text = f"{result.get('title', '')} {re.sub(r'[-_/]+', ' ', result.get('url', ''))}"
    ex, cf, strict = _excl_rx(cat)
    for rx in ex:
        m = rx.search(text)
        if m and not rx.search(desc_text):
            return f"excluded: '{m.group(0)}'"
    for a, b in cf:
        m = b.search(text) if a.search(desc_text) else None
        if m and not b.search(desc_text):
            return f"mismatch: '{m.group(0)}'"
    if "year" in strict:
        want, got = set(_YEAR.findall(desc_text)), set(_YEAR.findall(text))
        if want and got and not (want & got):
            return f"other year: {'/'.join(sorted(got))}"
    if "capacity" in strict:
        cap = lambda t: {(n, u.lower()) for n, u in _CAPACITY.findall(t)}  # noqa: E731
        want, got = cap(desc_text), cap(text)
        if want and got and not (want & got):
            return "other capacity: " + "/".join(n + u for n, u in sorted(got))
    return ""


def apply_exclusions(ranked, p) -> list:
    """Results that break section 7 keep their place in the list but their relevance is cut to
    DDF_EXCLUDE_FACTOR, so they rank last and no longer make the results look 'sufficient'."""
    if not getattr(config, "DDF_EXCLUSIONS", True) or not ranked:
        return ranked
    import query_builder as Q
    cat = p.get("DDF_CATEGORY") or OTHER
    desc_text = f"{Q.clean_description(p.get('ITEM_DESC', '')) or ''} {p.get('ITEM_DESC', '')}"
    factor = getattr(config, "DDF_EXCLUDE_FACTOR", 0.2)
    out = []
    for r in ranked:
        why = exclusion(cat, desc_text, r)
        if why:
            r = {**r, "relevance": round(r["relevance"] * factor, 3), "excluded": why}
            log.info("    pushed down (%s, %s): %s", cat, why, r.get("url", "")[:100])
        out.append(r)
    return sorted(out, key=lambda x: (x["relevance"], x.get("is_trusted", False), x.get("is_official", False)),
                  reverse=True)
