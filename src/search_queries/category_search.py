"""Category search rules (data/CATEGORY_SEARCH_RULES.py, read as data): the queries of a product's
DDF category and the results its exclusions push down.

    category_queries(p)       brand site (BRAND_SITE_FIRST) -> exact product -> variant -> product image
                              -> fallback
    expand_shorthand          the category's 'abbrev' words written out
    exclusion / apply_exclusions   results that break the category's exclude / conflicts / strict rules"""
from __future__ import annotations

import re
from functools import lru_cache

import config

from search_queries import ddf_classify


# ---------------------------------------------------------------- search queries
# Rule-based, one rule block per category in data/CATEGORY_SEARCH_RULES.py, written from the
# prompts in data/CATEGORY_SEARCH_QUERY_PROMPTS.py (same names; no LLM, all regex). Each prompt
# asks for the same query kinds, in this order: exact product -> variant -> official site ->
# product image -> fallback; each category adds the attributes its prompt names (concentration +
# volume, shade, case size + dial, storage, platform + edition, vintage ...). Only words found in
# the description are used, never invented ones. Section 7 (exclusion and mismatch) is applied
# to the search results by apply_exclusions(). The barcode query always runs first; with
# BRAND_SITE_FIRST the brand-site query ('<code> site:<brand site>', or '<brand> <code> official site'
# when the site is not known) comes right after it, before the exact-product query.
_SIZE_CODE = re.compile(r"^\d+\s*X\s*\d|^\d+(?:[.,]\d+)?(?:ML|CL|L|G|GM|GMS|GR|KG|OZ|MG)$", re.I)


_CONNECTORS = {"eau", "de", "du", "des", "la", "le", "of", "and", "&", "+", "with", "the", "a", "for", "in", "-"}


@lru_cache(maxsize=1)
def rules() -> dict:
    """{category: rule block} from config.DDF_RULES_FILE; '_ALL' applies to every category."""
    out = ddf_classify._read_dict(config.DDF_RULES_FILE, "CATEGORY_SEARCH_RULES")
    missing = [c for c in ddf_classify.all_names() if c not in out]
    if missing:
        raise ValueError(f"{config.DDF_RULES_FILE} has no rule block for: {missing}")
    return out


def _profile(cat) -> dict:
    blk = rules().get(cat) or rules().get(ddf_classify.OTHER) or {}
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


_OPEN_END = {"grand", "premier", "petit", "saint", "st", "chateau", "domaine", "clos", "le", "la", "les",
             "body", "hair", "face", "eye", "lip"}          # "BODY" -> "BODY MIST" (2026-12-14)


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
    from search_queries import item_shorthand
    from search_queries import brand_websites, item_description
    desc = p.get("ITEM_DESC", "") or ""
    if not desc.strip():
        return []
    cat = p.get("DDF_CATEGORY") or ddf_classify.OTHER
    prof = _profile(cat)
    type_word, image_word = prof["type"], prof["image"]
    rule_cat = item_shorthand.category_of(desc)
    codes = [c for c in item_description.model_codes(desc) if not _SIZE_CODE.match(c)]
    code = codes[0] if codes else ""
    clean = expand_shorthand(cat, item_description.clean_description(desc) or desc)
    if prof["no_brand"]:                                  # book / game title: no brand word
        brand = ""
        clean = re.sub(r"(?:\s+\d{1,3})+\s*$", "", clean)  # trailing shop numbers ('... LIF 97')
    else:
        brand = item_shorthand.search_brand(desc, rule_cat) or ""
    name = clean[len(brand):].strip() if brand and clean.lower().startswith(brand.lower()) else clean
    name = " ".join(w for w in name.split() if w.upper() != code.upper())
    words = name.split()
    n = _cut(words, int(prof["name_words"]), type_word)
    short = " ".join(words[:n]).rstrip("-+&,/: ")        # the product line / name
    si = item_description.size_info(desc)
    size = item_description.size_label(si) if si else ""
    vi = item_description.variant_info(desc)
    variant = " ".join((vi or {}).get("required", []))
    attrs = attributes(cat, clean + " | " + expand_shorthand(cat, desc))
    tw = "" if _has_type(clean, type_word) else type_word

    def sz(text):                       # the size, unless the text already says it ('100 ML')
        return "" if not size or re.sub(r"[^a-z0-9]", "", size.lower()) in re.sub(r"[^a-z0-9]", "", text.lower()) else size

    head = _join(brand, short)          # brand + product line: 'PRETTY MISS HAIR BRUSH', not 'PRETTY'
    # attributes the line already says are not repeated, nor one inside another ('eau de parfum' + 'parfum'
    # gave 'ADIDAS UEFA 11 eau de parfum eau de 100ml', 2026-12-14)
    attrs = [a for a in attrs if a.lower() not in head.lower()
             and not any(a.lower() != b.lower() and a.lower() in b.lower() for b in attrs)]
    key_attrs = " ".join(attrs[:2])

    qs = [
        # 1. exact product: brand + line + "model code" + the two main attributes + size
        _join(head, f'"{code}"' if code else "", key_attrs, sz(head + " " + key_attrs)),
        # 2. variant: every attribute the prompt names + colour / platform + size + code
        _join(head, " ".join(attrs[:4]), variant, sz(head + " " + " ".join(attrs[:4])), code)
        if (attrs or variant or size) else "",
    ]
    if config.BRAND_SITE_FIRST:
        # the brand's own site first (the first trusted source): '<code> site:<brand site>' when the
        # site is known, else '<brand> <line> <code> official site' (the brand site it finds is
        # learned - brand_site_learning)
        domains = (brand_websites.official_domains(desc)
                   or [d for d in brand_websites.trusted_domains(desc) if brand_websites.named_after_brand(d, desc)])[:1]
        qs.insert(0, _join(code or short, f"site:{domains[0]}") if domains else _join(brand, code or short, "official site"))
    else:
        domains = brand_websites.trusted_domains(desc)[:1]             # 3. official website
        qs.append(_join(code or short, f"site:{domains[0]}") if domains else _join(head, code, "official"))
    qs.append(_join(head, code, variant, tw, image_word))  # 4. product image
    qs.append(_join(brand, name, tw, sz(name)))           # 5. fallback: whole description + type
    have = [_word_set(q) for q in existing]
    qs = [item_description.tidy_query(q) for q in qs]          # no DDF number, no word said twice
    out = [q for q in drop_redundant([q for q in qs if len(q.split()) >= 2])
           if not any(_word_set(q) <= h for h in have)]
    return out[:config.CATEGORY_QUERIES_MAX]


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
    if not config.DDF_EXCLUSIONS or not ranked:
        return ranked
    from search_queries import item_description
    cat = p.get("DDF_CATEGORY") or ddf_classify.OTHER
    desc_text = f"{item_description.clean_description(p.get('ITEM_DESC', '')) or ''} {p.get('ITEM_DESC', '')}"
    factor = config.DDF_EXCLUDE_FACTOR
    out = []
    for r in ranked:
        why = exclusion(cat, desc_text, r)
        if why:
            r = {**r, "relevance": round(r["relevance"] * factor, 3), "excluded": why}
            ddf_classify.log.info("    pushed down (%s, %s): %s", cat, why, r.get("url", "")[:100])
        out.append(r)
    return sorted(out, key=lambda x: (x["relevance"], x.get("is_trusted", False), x.get("is_official", False)),
                  reverse=True)
