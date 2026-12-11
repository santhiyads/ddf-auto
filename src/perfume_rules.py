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
