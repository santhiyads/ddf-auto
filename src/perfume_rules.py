"""Perfume rules (TEMPORARY, hard-coded; user 2026-12-11: "add perfume rule based", like the watch rules).
What our own shop description states about a fragrance: its type (EDP, EDT, body mist, set ...) and who it
is for. Re-exported by temporary_rules, so `rules.X` works everywhere. Edit freely.
This file must not import temporary_rules (it is imported by it).

The description is the product's own name, so a word there IS stated - but only words that name the TYPE:
'INTENSE', 'ELIXIR', 'ABSOLU' are not standard concentrations (the user's library, Perfume Domain_Knowledge)
and give nothing; a scent word in a name ('MJ FRESH', 'PARADOXE FLORAL') is never a fragrance family."""
import re

PERFUME_TEMPLATES = ("Perfume & Cologne",)
# columns these rules fill from the description (fill_by_rules.fill_from_description)
PERFUME_DESCRIPTION_COLUMNS = ("fragrance type", "gender")

# (pattern on the upper-case description, Fragrance Type option): the FIRST that fits wins, so the more
# exact one comes first. Marked JUDGEMENT = our reading of a shop word; check them in the review.
FRAGRANCE_TYPE_WORDS = [
    # a gift set / miniature kit is a set, whatever its pieces are (JUDGEMENT: 'Perfume Set' over its EDT)
    (r"\b(GIFT )?SET\b|\b(PRM|TR|PRMTR)SET\b|\bKIT\b|\bCOFFRET\b|\bMINIATURES?\b|\bDISCOVERY\b|\bTRIO\b"
     r"|\b(DUO|TRIPLE|QUAD) ?PACKS?\b|\bQUADPACK\b", "Perfume Set"),
    (r"\bSOLID (PERFUME|PARFUM)\b", ""),                     # a solid perfume: no option says it
    (r"\bEXTRAIT( DE PARFUM)?\b", "Extrait de Parfum"),
    (r"\bESPRIT DE PARFUM\b", "Esprit de Parfum"),
    (r"\b(EAU DE PARFUM|EDP) INT(ENSE)?\b|EDPI\b", "Eau de Parfum Intense"),     # 'DEVOTIONEDPI', 'EDP INT'
    (r"\bEAU DE PARFUM\b|\bEDP\b", "Eau de Parfum"),
    (r"\bEAU DE TOILETTE\b|\bEDT\b", "Eau de Toilette"),
    (r"\bEAU FRAICHE\b", "Eau Fraiche"),
    (r"\bEAU DE COLOGNE\b|\bEDC\b", "Eau de Cologne"),
    (r"\bHAIR ?(&|AND) ?BODY MIST\b", ""),                    # two uses in one: no single option, left to pages
    (r"\bHAIR MIST\b", "Hair Mist"),
    (r"\bHAIR PERFUME\b|\bHAIR PARFUM\b", "Hair Perfume"),
    (r"\b(BODY|FRAGRANCE|PERFUME|PARFUM|SCENTED) MIST\b|\bMIST\b", "Perfume Mist"),    # JUDGEMENT: body mist
    (r"\bBODY SPRAY\b", "Body Spray"),
    (r"\bDEHN (AL|EL) OUDH?\b", "Dehn el Oud"),
    (r"\b(PERFUME|PARFUM) OIL\b|\bCONCENTRATED PERFUME\b|\bATTAR\b", "Pefume Oil"),  # JUDGEMENT: concentrated
    (r"\bSHOWER GEL\b", "Shower Gel"),
    (r"\bBODY LOTION\b|\bBODY MILK\b", "Body Lotion"),
    (r"\bAFTER ?SHAVE BALM\b", "After-Shave Balm"),
    (r"\bAFTER ?SHAVE( LOTION)?\b", "After-Shave Lotion"),
    (r"\bDEODORANT\b|\bDEO\b", "Deodorant"),
    (r"\bDIFFUSER\b", "Diffuser"),
    (r"\bCOLOGNE\b", "Eau de Cologne"),
    (r"\bPARFUM\b|\bPRFM\b|\bPERFUME\b", "Parfum"),
]


def is_perfume_product(product, template=None) -> bool:
    name = (template or {}).get("name") or product.get("DDF_TEMPLATE") or ""
    return name in PERFUME_TEMPLATES


def perfume_words(description) -> str:
    """The description upper-case with glued sizes split ('EDT100' -> 'EDT 100', 'EDP150ML' -> 'EDP 150ML')
    and non-breaking spaces removed."""
    text = str(description or "").replace("\xa0", " ").upper()
    text = re.sub(r"\b(EDPI|EDP|EDT|EDC|PRFM)(?=\d)", r"\1 ", text)
    text = re.sub(r"(\d\s*ML)(?=[A-Z0-9])", r"\1 ", text)             # '75ML99350247228', '100 MLKL008A04'
    return re.sub(r"\s+", " ", text).strip()


def fragrance_type_from_description(description) -> str:
    """The Fragrance Type option our description names ('ADIDAS UEFA 11 EDP 100 ML' -> 'Eau de Parfum'), ''."""
    text = perfume_words(description)
    for pattern, option in FRAGRANCE_TYPE_WORDS:
        if re.search(pattern, text):
            return option
    return ""


# =====================================================================================================
# THE PERFUME IDENTITY CHECK (user 2026-12-13: "frances is different so we need sep validation for fragrance").
# A watch page is proven by its model code; a perfume has none - DDF's 9935... number is DDF's own article
# number, never on a shop page. So a perfume page (or the page text the online search tool fetched) is THIS
# product when it names our barcode, or - without the barcode - when it names the brand and every word of
# our name, and nothing on it says another product: another type (EDT for our EDP, a mist, a set), another
# gender (Femme for our Homme), another edition (Intense, Elixir, II ...). Used for information pages and
# online answers, NEVER for photos (a VERIFIED photo still needs the barcode or a model code).
# =====================================================================================================
DDF_ARTICLE = re.compile(r"(?<!\d)9935\d{7}(?!\d)")         # DDF's own article number (also temporary_rules)

# the type words a PAGE title / URL may say, the exact ones only ('Perfume' alone names no type)
PAGE_TYPE_WORDS = [
    (r"\bGIFT SET\b|\bSET\b|\bCOFFRET\b|\bKIT\b|\bMINIATURES?\b|\bDISCOVERY\b", "Perfume Set"),
    (r"\bEXTRAIT( DE PARFUM)?\b", "Extrait de Parfum"),
    (r"\b(EAU DE PARFUM|EDP) INT(ENSE)?\b|\bEDPI\b", "Eau de Parfum Intense"),
    (r"\bEAU DE PARFUM\b|\bEDP\b", "Eau de Parfum"),
    (r"\bEAU DE TOILETTE\b|\bEDT\b", "Eau de Toilette"),
    (r"\bEAU DE COLOGNE\b|\bEDC\b", "Eau de Cologne"),
    (r"\b(BODY|FRAGRANCE|PERFUME|PARFUM|SCENTED|HAIR) MIST\b|\bBODY SPRAY\b", "Perfume Mist"),
    (r"\bSHOWER GEL\b|\bBODY LOTION\b|\bDEODORANT\b|\bAFTER ?SHAVE\b", "Body care"),
]
# a mist / body spray / hair mist count as one kind for the check (shops call a body mist a body spray)
SAME_KIND = {"Hair Mist": "Perfume Mist", "Body Spray": "Perfume Mist", "Eau de Parfum Intense": "Eau de Parfum Intense",
             "Shower Gel": "Body care", "Body Lotion": "Body care", "Deodorant": "Body care",
             "After-Shave Balm": "Body care", "After-Shave Lotion": "Body care"}
WOMEN_WORDS = {"HER", "FEMME", "WOMEN", "WOMAN", "WOMENS", "LADIES", "LADY", "ELLE", "DONNA", "MUJER", "SHE"}
MEN_WORDS = {"HIM", "HOMME", "MEN", "MAN", "MENS", "UOMO", "HOMBRE", "HE"}
# words that make a different edition of the same perfume (a 'flanker'): on the page but not in our name
FLANKER_WORDS = {"INTENSE", "ELIXIR", "ABSOLU", "ABSOLUE", "EXTREME", "SPORT", "NIGHT", "NOIR", "PRIVE", "PRIVEE",
                 "PURE", "LEGERE", "FRAICHE", "COLOGNE", "OUD", "ROUGE", "BLANC", "GOLD", "SILVER", "PLATINUM",
                 "II", "III", "IV", "2", "3", "LIMITED", "COLLECTOR", "REFILL", "TESTER"}
# words of our description that are no part of the perfume's name (type, size, packaging shorthand)
NOT_NAME_WORDS = {"EDP", "EDT", "EDC", "EDPI", "PRFM", "EAU", "DE", "PARFUM", "TOILETTE", "COLOGNE", "SPRAY", "VAPO",
                  "VAPORISATEUR", "BM", "ML", "FL", "OZ", "G", "GM", "NATURAL", "PERFUME", "FOR", "POUR", "THE",
                  "AND", "&", "LTD", "EDITION", "NEW", "INT", "INTENSE", "BODY", "MIST", "HAIR"}   # type words
WORD = re.compile(r"[A-Z0-9]+")
SIZE_WORDS = re.compile(r"\b\d+(?:[.,]\d+)?\s*(?:ML|G|GM|GR|OZ|FL\.?\s?OZ|FLOZ|L)\b")


def _type_of_page(text) -> str:
    up = str(text or "").upper().replace("-", " ")
    return next((option for pattern, option in PAGE_TYPE_WORDS if re.search(pattern, up)), "")


def _kind(option) -> str:
    return SAME_KIND.get(option, option)


def _gender_words(words) -> str:
    women, men = bool(set(words) & WOMEN_WORDS), bool(set(words) & MEN_WORDS)
    return "women" if women and not men else "men" if men and not women else ""


def name_words(description, brand="") -> list:
    """The words of OUR perfume's name: the description without DDF's article number, the barcode tail
    ('… 75ML 1124'), sizes, type / packaging shorthand, gender words and the brand's own words."""
    text = DDF_ARTICLE.sub(" ", perfume_words(description))
    text = SIZE_WORDS.sub(" ", text)                                                  # sizes
    text = re.sub(r"(?<=\s)\d{4,}\s*$", " ", text)                                    # a barcode tail at the end
    brand_words = set(WORD.findall(str(brand or "").upper()))
    return [w for w in WORD.findall(text) if w not in NOT_NAME_WORDS and w not in WOMEN_WORDS | MEN_WORDS
            and w not in brand_words and not (w.isdigit() and len(w) >= 4)]


def _flat(text) -> str:
    return re.sub(r"[^A-Z0-9]", "", str(text or "").upper())


def perfume_conflict(description, head) -> str:
    """'' when nothing in the page's title / heading / URL (`head`) says another product, else why: another
    type, gender or edition. Not used when the page shows our barcode (the barcode proves it)."""
    ours_type = _kind(fragrance_type_from_description(description))
    page_type = _kind(_type_of_page(head))
    if ours_type and page_type and ours_type != page_type:
        return f"another type ({page_type}; ours {ours_type})"
    if page_type == "Perfume Set" and ours_type != "Perfume Set":
        return "a set (ours is one bottle)"
    ours_words = WORD.findall(perfume_words(description))
    page_text = SIZE_WORDS.sub(" ", str(head or "").upper().replace("-", " ").replace("_", " "))   # '3.4 oz' is no '3'
    page_words = WORD.findall(page_text)
    ours_g, page_g = _gender_words(ours_words), _gender_words(page_words)
    if ours_g and page_g and ours_g != page_g:
        return f"another gender ({page_g}; ours {ours_g})"
    extra = [w for w in FLANKER_WORDS if w in page_words and w not in ours_words
             and not (w == "INTENSE" and "INT" in ours_words) and not (w == "COLOGNE" and ours_type == "Eau de Cologne")]
    if extra:
        return f"another edition ({', '.join(sorted(extra))})"
    return ""


def perfume_named(description, brand, head) -> bool:
    """The page's title / heading / URL names the brand and EVERY word of our perfume's name (letters and
    digits only, so 'ADIDASVIBES' = 'adidas vibes', 'get-comfy' = 'GET COMFY')."""
    words = name_words(description, brand)
    head_up = str(head or "").upper()
    flat, head_words = _flat(head_up), set(WORD.findall(head_up))
    brand_flat = _flat(brand)
    return bool(words) and bool(brand_flat) and brand_flat in flat and all(
        any(_flat(f) in flat for f in NAME_WORD_FORMS.get(w, (w,))) for w in words)


# every description of the run's input file (storage.read_input.read_products): a page title naming ANOTHER
# perfume of the input is not ours, even with our barcode (user 2026-12-14: two shops listed All SZN's
# barcode as 'Dream Glaze'; an amazon 'Get Comfy' page was kept for Chill Zone)
_INPUT_DESCRIPTIONS = []
_MIST_WORDS = {"MIST", "SPRAY", "SPLASH"}


def remember_input(descriptions):
    _INPUT_DESCRIPTIONS[:] = list(dict.fromkeys(str(d or "").strip() for d in descriptions if str(d or "").strip()))


# shorthand of perfume names in the client's descriptions -> how shops write them too (user 2026-12-14:
# 'All SZN' is sold as 'All Season'); either spelling names the perfume
NAME_WORD_FORMS = {"SZN": ("SZN", "SEASON"), "NITE": ("NITE", "NIGHT"), "LTD": ("LTD", "LIMITED")}


def _names_word(word, title_flat, title_words) -> bool:
    """A name word in a title: a number exactly ('11' is not in '110 ml'), letters also glued ('ALLSZN')."""
    if any(ch.isdigit() for ch in word):
        return word in title_words
    return any(_flat(form) in title_flat for form in NAME_WORD_FORMS.get(word, (word,)))


def other_input_product(description, brand, title) -> str:
    """The name of ANOTHER product of the input file that the page title names while it does not name all of
    ours ('' when none): 'BODY MIST ADIDAS VIBES DREAM GLAZE X 236 ML' for our 'ADIDAS VIBES ALL SZN'."""
    brand_flat = _flat(brand)
    title_up = SIZE_WORDS.sub(" ", str(title or "").upper().replace("-", " ").replace("_", " "))
    title_flat, title_words = _flat(title_up), set(WORD.findall(title_up))
    ours = name_words(description, brand)
    if not brand_flat or brand_flat not in title_flat or not ours:
        return ""
    if all(_names_word(w, title_flat, title_words) for w in ours):
        return ""                                               # the title names us (and maybe a set of both)
    for other in _INPUT_DESCRIPTIONS:
        if other == description or brand_flat not in _flat(other):
            continue
        words = name_words(other, brand)
        own = [w for w in words if w not in ours]               # what tells the other product from ours
        if own and all(_names_word(w, title_flat, title_words) for w in words):
            return " ".join(words).title()
    return ""


def why_not_this_perfume(description, brand, head) -> str:
    """'' when a page WITHOUT our barcode is this perfume by its name (and names nothing else), else why not."""
    why = perfume_conflict(description, head)
    if why:
        return why
    if not perfume_named(description, brand, head):
        return "the page does not name this perfume (brand + every name word)"
    return ""


# =====================================================================================================
# FRAGRANCE FAMILY: only from a line that STATES the family (user's library: "a note alone does not establish
# family"). 'Fragrance Family: Woody', 'Fragrance category floral, woody', 'Olfactory Families Floral' and
# fragrantica's 'X is a Floral Woody Musk fragrance' state it; 'With floral notes of lavender', 'Heart: Floral'
# or 'opening in a floral scent of rosewood' do not (2026-12-13, from the perfume prompt logs).
# =====================================================================================================
FAMILY_COLUMNS = ("fragrance family",)
FAMILY_STATEMENT = re.compile(
    r"\b(?:fragrance|olfactory|olfactive|scent|perfume)\s+(?:famil(?:y|ies)|group|category|categories)\b"
    r"|\bfamil(?:y|ies)\s*:"
    r"|\bis\s+an?\s+(?!(?:note|heart|base|top)\b)[a-z ,&-]{0,60}?\b(?:fragrance|scent|perfume)s?\b", re.I)


# 'Scent: Floral' (Amazon's attribute) is a family only when its value is family words alone - the same label
# often holds the product's name ('Scent: Spark Up') or a note ('Scent: Lavender'); see is_family_words
SCENT_LABEL = re.compile(r"\bscent(?:\s+type)?\s*[:\-]\s*([A-Za-z][A-Za-z ,&/'-]{1,40})", re.I)


def states_a_family(quote, is_family_words=None) -> bool:
    """The quote states a fragrance family (not only notes or a scent description). is_family_words(text):
    the 'Scent: <value>' case (accepted only when the value is family words alone)."""
    quote = str(quote or "")
    if FAMILY_STATEMENT.search(quote):
        return True
    m = SCENT_LABEL.search(quote)
    return bool(m and is_family_words and is_family_words(m.group(1)))


# where a page states its family (user 2026-12-14: read by a rule, the model often does not copy the line)
FAMILY_LABEL = re.compile(r"^\s*(?:(?:fragrance|olfactory|olfactive|scent|perfume)\s+(?:famil(?:y|ies)|group|category)"
                          r"|famil(?:y|ies)|scent(?:\s+type)?)\s*$", re.I)
FAMILY_IN_TEXT = re.compile(
    r"\b(?:(?:fragrance|olfactory|olfactive|scent|perfume)\s+(?:famil(?:y|ies)|group|category)|scent(?:\s+type)?)"
    r"\s*[:\-]\s*(?P<v>[A-Za-z][A-Za-z ,&/'-]{1,50}?)"
    r"(?=\s+(?:top|heart|middle|base|notes?|fragrance|scent|product|item|special|expiry|gender|concentration|"
    r"size|volume|for|with|by)\b|\s*[.;|\n(]|\s*$)"
    r"|\b(?:is\s+an?|of\s+the)\s+(?P<s>[A-Za-z][A-Za-z ,&-]{1,50}?)\s+(?:fragrance|scent|perfume)"
    r"(?:\s+famil(?:y|ies))?\b", re.I)


def family_statements(facts, text) -> list:
    """[(value words, quote)] a page states as its family: a label fact ('Fragrance Family': 'Citrus',
    'Scent': 'Aquatic') or a line of its text ('Fragrance Family: Citrus Top Notes: ...', 'is a Floral
    fragrance', 'of the oriental woody scent family'). The caller keeps only values made of family words."""
    found = []
    for fact in facts or []:
        if isinstance(fact, (list, tuple)) and len(fact) == 2 and FAMILY_LABEL.match(str(fact[0])):
            found.append((str(fact[1]).strip(), f"{fact[0]}: {fact[1]}"))
    for m in FAMILY_IN_TEXT.finditer(str(text or "")):
        value = m.group("v") or m.group("s")
        found.append((value.strip(), m.group(0).strip()))
    return found

# what the online question adds to a field's line (online_answer.field_line): the proof the check wants
ONLINE_FIELD_HINTS = {
    "fragrance family": " (several allowed, comma-separated; copy the line that names the fragrance family, e.g. 'Fragrance Family: Woody' or "
                        "'... is a Floral Woody fragrance'; notes or accords are not a family)",
}
# what the page-reading question adds to a field's line (fill_by_model.field_lines), Perfume only: a family word
# that is no option ('Citrus', 'Amber', 'Oriental') is answered as written, the program maps it (client_values.txt)
FIELD_HINTS = {
    "fragrance family": " (a family the page states in other words, e.g. 'Fragrance Family: Citrus' / 'Amber' / "
                        "'Oriental': answer that word as written)",
}
