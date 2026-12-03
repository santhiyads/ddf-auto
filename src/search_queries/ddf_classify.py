"""The DDF category and the DDF template of a product, cheapest proof first:
    1. the input's Template label (from_template; temporary_rules.TEMPLATE_ALIASES)
    2. the description rules (from_description; DESCRIPTION_RULES)
    3. the local model (llm_category), only when 1 and 2 give nothing
    template_of / template_from_description   the template file (data/DDF_Templates/<name>.xlsx); without a
                                              label, temporary_rules.TEMPLATE_DESC_RULES; no rule = NO_TEMPLATE
    annotate(df)                              adds DDF_CATEGORY / CATEGORY_SOURCE / DDF_TEMPLATE to the input
The category list is data/search_quries.py, the prompts data/CATEGORY_SEARCH_QUERY_PROMPTS.py."""
from __future__ import annotations

import ast
import hashlib
import logging
import re
import unicodedata
from functools import lru_cache
from pathlib import Path

import config
import temporary_rules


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
    for lab, cat in temporary_rules.TEMPLATE_ALIASES.items():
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
    for lab, name in temporary_rules.TEMPLATE_FILE_ALIASES.items():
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
    for name, rx, cats in temporary_rules.TEMPLATE_DESC_RULES:
        if name not in files:
            raise ValueError(f"TEMPLATE_DESC_RULES: no file '{name}.xlsx' in {config.DDF_TEMPLATES_DIR}")
        out.append((name, re.compile(rx, re.I), tuple(cats) if cats else None))
    return out


def template_from_description(desc, category=None) -> str:
    """The DDF template file for a product from its description alone (input without a Template
    label): the first temporary_rules.TEMPLATE_DESC_RULES rule that matches (and is allowed for the product's
    rule category), else the template of a DDF category that has exactly one. '' = no template."""
    from search_queries import item_shorthand
    d = " ".join(str(desc or "").upper().split())
    if not d:
        return ""
    rule_cat = item_shorthand.category_of(d)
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
