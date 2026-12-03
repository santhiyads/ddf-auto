"""Fuzzy name matching without a model: does a piece of page text (an image's alt text, a title)
name THIS product, ANOTHER product, or neither?

Standard library only (difflib + unicodedata). Accents are ignored ('Tache' = 'TACHE'), small
typos pass ('BECHAM' ~ 'BECKHAM'), glued words are found ('2011DomainedelaRomanee-ContiLaTache').

  judge(text, desc) -> ("match" | "other" | "unknown", reason)
    other   - the text names a different year (wine vintage), size or variant, or it is a real
              product name (>= 3 non-generic words) sharing < FUZZY_OTHER_MAX of our key words
    match   - >= FUZZY_MATCH_MIN of our key words, and every year of our description
    unknown - neither (empty alt, 'Front view', a partial name): other checks decide
"""
import re
import unicodedata
from difflib import SequenceMatcher

import config

# words that say nothing about WHICH product it is (shop texts, views, packaging, generic types)
GENERIC = set("""
a an and the of de du des la le les el di da del for with in on by to from at or et und
front back side top bottom view views image images img photo photos picture pic product products
main zoom detail details gallery thumbnail thumb large small medium new buy shop online store
sale price best official original genuine authentic free delivery uae dubai
bottle bottles box pack packs packshot case set kit gift edition item items unit
ml l cl g gm gms kg oz pcs pc x
wine red white rose sparkling champagne grand cru classe vin
eau parfum toilette cologne edp edt perfume fragrance spray mist
men women man woman unisex ladies mens womens
black white silver gold blue green grey gray brown pink purple yellow orange beige
stainless steel leather strap bracelet dial watch watches
""".split())
_YEAR = re.compile(r"(?<!\d)(?:19|20)\d{2}(?!\d)")


def fold(text) -> str:
    """'Romanée-Conti La Tâche' -> 'romanee conti la tache'."""
    t = unicodedata.normalize("NFKD", str(text or ""))
    t = "".join(c for c in t if not unicodedata.combining(c)).lower()
    return " ".join(re.sub(r"[^a-z0-9]+", " ", t).split())


def file_words(url) -> str:
    """Words of an image's file name: '210000023736FlaskWildernessTrail01.jpg' ->
    '210000023736 Flask Wilderness Trail 01'. Hashed names ('xerwhwfiye0rvpokbihq') give no real words."""
    from urllib.parse import unquote, urlparse
    name = unquote(urlparse(str(url or "")).path).rsplit("/", 1)[-1].rsplit(".", 1)[0]
    name = re.sub(r"(?<=[a-z])(?=[A-Z])", " ", name)
    name = re.sub(r"(?<=[A-Za-z])(?=\d)|(?<=\d)(?=[A-Za-z])", " ", name)
    return " ".join(re.sub(r"[_\-+.]+", " ", name).split())


def judge_image(alt, url, desc, checks=("year", "variant")):
    """judge() on an image's alt text, or on its file name words when it has no alt text."""
    return judge(alt, desc, checks) if (alt or "").strip() else judge(file_words(url), desc, checks)


def _compact(text) -> str:
    return fold(text).replace(" ", "")


def key_tokens(desc) -> list:
    """The product's identifying words: brand, product line, model codes, years - from the
    cleaned description (shorthand expanded), without generic words."""
    from search_queries import item_description
    words = fold(item_description.clean_description(desc) or desc).split()
    words += [fold(c).replace(" ", "") for c in item_description.model_codes(desc)]
    words += _YEAR.findall(desc or "")
    out = []
    for w in words:
        if (len(w) >= 2 and w not in GENERIC and not re.fullmatch(r"\d{1,3}", w)
                and not re.fullmatch(r"\d+(?:ml|cl|l|g|gm|gms|kg|oz|mm)", w) and w not in out):
            out.append(w)
    return out


def _has(tok, words, glued) -> bool:
    if tok in words:
        return True
    if len(tok) >= 4 and tok in glued:                      # 'tache' in '2011domainedelaromaneecontilatache'
        return True
    if re.search(r"\d", tok):
        return False         # codes, years, sizes: exact only (AJ6207X1 is not its sibling AJ6209X1)
    ratio = getattr(config, "FUZZY_TOKEN_RATIO", 0.85)
    return len(tok) >= 4 and any(abs(len(w) - len(tok)) <= 2 and SequenceMatcher(None, tok, w).ratio() >= ratio
                                 for w in words)


def word_share(words_wanted, text) -> float:
    """Share of `words_wanted` found in `text` the fuzzy way (accents, small typos, glued words)."""
    if not words_wanted:
        return 0.0
    words, glued = set(fold(text).split()), _compact(text)
    return sum(_has(fold(w).replace(" ", ""), words, glued) for w in words_wanted) / len(words_wanted)


def coverage(text, desc) -> float:
    """Share of the product's key words found in `text` (0..1); 1.0 when there are none."""
    keys = key_tokens(desc)
    if not keys:
        return 1.0
    words, glued = set(fold(text).split()), _compact(text)
    return sum(_has(k, words, glued) for k in keys) / len(keys)


def conflict(text, desc, checks=("year", "variant")) -> str:
    """Why `text` names another year (wine vintage) or - only where that is proof, as in
    verify_image.context_verify - another hard variant (chocolate type, shade, platform), or ''.
    Sizes and colours are NOT judged here: another size of the right product is kept for review,
    and colour words in an alt text often describe the strap / case (context_verify handles both)."""
    from search_queries import item_shorthand
    from search_queries import item_description
    if not text:
        return ""
    if "year" in checks:
        want, got = set(_YEAR.findall(desc or "")), set(_YEAR.findall(text))
        if want and got and not (want & got):
            return f"other year {'/'.join(sorted(got))}"
    if "variant" in checks:
        from image_search.verify_image import PROVEN_VARIANT_CATS
        vi = item_description.variant_info(desc)
        if (vi and item_shorthand.category_of(desc) in PROVEN_VARIANT_CATS
                and item_description.variant_check(str(text).upper(), vi).get("conflict")):
            return "other variant"
    return ""


def _siblings(text, desc) -> list:
    """Code-like words in `text` of our code's family that are not ours: same first 3 characters,
    about the same length ('M0A10480' next to our 'M0A10878'). Our own shortened / longer forms
    ('GAB21001A1' for 'GAB21001A1DR') are ours, not siblings."""
    from search_queries import item_description
    ours = [re.sub(r"[^A-Z0-9]", "", c.upper()) for c in item_description.model_codes(desc)]
    ours = [w for w in ours if len(w) >= 5]
    if not ours:
        return []
    out = []
    for raw in re.split(r"[\s,;|()]+", str(text or "").upper()):
        tok = re.sub(r"[^A-Z0-9]", "", raw)
        if len(tok) < 5 or not re.search(r"\d", tok) or not re.search(r"[A-Z]", tok):
            continue
        if any(tok == w or w.startswith(tok) or tok.startswith(w) for w in ours):
            continue
        if any(tok[:3] == w[:3] and abs(len(tok) - len(w)) <= 2 for w in ours):
            out.append(tok)
    return out


def judge(text, desc, checks=("year", "variant")):
    """('match' | 'other' | 'unknown', reason) for a text that may describe the product.
    checks: the conflicts that make it 'other' (see conflict())."""
    text = (text or "").strip()
    if not text or not desc:
        return "unknown", ""
    why = conflict(text, desc, checks)
    if why:
        return "other", why
    from search_queries import item_description
    # a code of OUR family that is not ours (Classima M0A10480 for M0A10878, ALBA AJ6209X1 for
    # AJ6207X1): a sibling model - the same check the file names already get (foreign_codes)
    sib = item_description.foreign_codes("https://x/" + re.sub(r"[/\\?#]", " ", text) + ".txt", "", desc) or _siblings(text, desc)
    if sib:
        return "other", f"another model code {'/'.join(sib[:2])}"
    cov = coverage(text, desc)
    real = [w for w in fold(text).split() if w not in GENERIC and not w.isdigit() and len(w) >= 3]
    if len(real) >= 3 and cov < getattr(config, "FUZZY_OTHER_MAX", 0.25):
        return "other", f"names another product ({cov:.0%} of our words)"
    years = set(_YEAR.findall(desc or ""))
    if cov >= getattr(config, "FUZZY_MATCH_MIN", 0.6) and all(y in text for y in years):
        return "match", f"{cov:.0%} of our words"
    return "unknown", f"{cov:.0%} of our words"
