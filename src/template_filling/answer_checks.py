"""Check a model's answer before it is written - Python decides, the model is not trusted.

An answer is {'value', 'line'} (or 'quote'): the value and the numbered source line that states it.
accept_answer() writes it into the row only when:
  - the quoted line really is in the sources (accents / case / spacing ignored) - blocks invented values
  - the line is ABOUT this column ('Case Material: Steel' is not a strap colour)
  - a coded column: the value is one of the column's labels and the line states that label
  - Yes / No: the line states it (silence is never 'No')
  - a number: the number is in the line, with a unit the column allows
  - country of origin: the line says it as the origin ('Made in', 'Origin'), not just a shop's country
  - marketing / long text: copied from the page, product prose (not shop text)"""
import re

import config
import fuzzy
import temporary_rules as rules
from template_filling import client_values
from template_filling.template_file import allowed_labels, encode_value, normalize_text
from template_filling.text_checks import is_latin_text, is_product_prose, is_shop_text, marketing_text
from template_filling.value_matching import (DIMENSIONS, colour_problem, column_synonyms, fill_column_from_text, finish_problem,
                                             is_body_word, is_long_text_column, labels_named_in, make_value)

NEGATION = re.compile(r"\b(?:no|not|non|without|none|n/a)\b|\bnon-", re.I)
LABEL_LINE = re.compile(r"^\s*([A-Za-z][A-Za-z /&()\-]{1,40}?)\s*:\s*\S")


def numbered_source_lines(sources) -> dict:
    """{line number: text} of a numbered source text ('[7] Alcohol: 13.5%')."""
    return {int(m.group(1)): m.group(2) for m in re.finditer(r"^\[(\d+)\] (.*)$", sources or "", re.M)}


def evidence_of(quote, value, limit=120) -> str:
    """The quote as the cell's evidence: its start, or - when the value comes later in a long line -
    the part around the value ('… [Frederique Constant 2025 new release]'), so the proof is visible."""
    quote = str(quote or "")
    if len(quote) <= limit:
        return quote
    at = quote.lower().find(str(value or "").lower()[:40]) if value else -1
    if at < 0 or at + len(str(value)) <= limit:
        return quote[:limit]
    start = max(0, at - limit // 3)
    return "… " + quote[start:start + limit]


def is_in_sources(quote, sources) -> bool:
    folded = fuzzy.fold(quote)
    return len(folded) >= 3 and folded in fuzzy.fold(sources)


def is_not_a_finish(value) -> bool:
    """A finish (Sunray, Brushed, Matte, Mother-of-pearl ...) is not a colour or the hour markers."""
    v = normalize_text(value)
    if re.search(r"numer|index|indices|marker|hands?\b|arabic|roman", v):
        return True
    colours = {w.lower() for group in config.VARIANT_GROUPS[1:2] for w in group}
    colours |= {w.lower() for w in config.EXTRA_COLOURS} | {"champagne", "silver", "gold"}
    words = [w for w in v.split() if w not in ("and", "with", "dial")]
    return bool(words) and all(w in colours for w in words)


def why_yes_no_not_stated(column, label, heard) -> str:
    """'' when the quote states this Yes/No for the column, else why not. Silence is never 'No':
    'No' only when the page says no / not / without about the feature; 'Yes' when it says yes or
    names the feature without a negation. Water Proof needs 'waterproof' (water resistant is not)."""
    name = normalize_text(column["attribute"])
    heard_folded = normalize_text(heard)
    feature = [w for w in name.split() if len(w) > 2 and w not in ("display", "type")]
    if name in rules.WATER_PROOF_COLUMNS:
        if label == "Yes" and rules.SPLASH_WORDS.search(heard):
            return "a splash / shower / water-resistant rating is not waterproof"
        named = bool(re.search(r"\bwater ?-?proof\b", heard, re.I))
    else:
        tokens = re.findall(r"[a-z]+", heard_folded)
        named = bool(feature) and all(any(t.startswith(w[:7]) or w.startswith(t[:7]) for t in tokens if len(t) > 2)
                                      for w in feature)
    negated = bool(NEGATION.search(heard))
    said_yes = bool(re.search(r"\byes\b", heard_folded))
    if label == "Yes":
        if said_yes or (named and not negated):
            return ""
        return f"the quote does not say the product has {column['attribute']}"
    if label == "No":
        if named and (negated or re.search(r":\s*no\b", heard, re.I)):
            return ""
        return f"'No' for {column['attribute']} needs the page to say so (silence is not 'No')"
    return f"'{label}' is not Yes / No"


def accept_answer(column, template, answer, sources, method, values) -> str:
    """Write the answer into `values` if it passes the checks; '' when accepted, else why not."""
    value = str((answer or {}).get("value") or "").strip()
    if not value:
        return "no value"
    quote, from_lines = _quote_of(answer, sources, column, value)
    if not quote or not (from_lines or is_in_sources(quote, sources)):
        return "quote not found in the sources"
    name = normalize_text(column["attribute"])
    # a line the client-values file names as proof ('Hands: hour and minute hands' -> Dial Function Analog)
    proven_by_rule = rule_proves((template or {}).get("name", ""), column, value, quote)
    why = "" if proven_by_rule else _why_line_is_about_something_else(column, name, quote)
    if why:
        return why
    if name in rules.FAMILY_COLUMNS and not rules.states_a_family(               # also with a page-word rule
            quote, lambda text: is_family_words(tname_of(template), column, text)):
        return "the line does not state a fragrance family (notes or a scent description are no family)"
    if "finish" in name.split() and is_not_a_finish(value):
        return f"'{value}' is a colour / markers, not a finish"
    if name == "product marketing":
        return _accept_marketing(column, value, quote, sources, method, values)
    if name == "country of origin":
        return _accept_country(column, template, value, quote, method, values)
    if column["kind"] == "code":
        return _accept_code(column, template, name, value, quote, method, values)
    if column["kind"] == "number":
        return _accept_number(column, template, value, quote, method, values)
    return _accept_text(column, name, value, quote, method, values, template)


def rule_proves(template_name, column, value, quote) -> bool:
    """A page-word rule of client_values.txt says this value in the quote, and the quote does not negate it
    ('Water Resistant: No', 'Chronograph: No', 'not water resistant' prove nothing)."""
    return client_values.rule_says(template_name, column, value, quote) and not NEGATION.search(quote)


def _quote_of(answer, sources, column, value):
    """(quote, from_lines): the source lines the answer points at, or its quoted text."""
    quote = str((answer or {}).get("quote") or "").strip()
    line = (answer or {}).get("line")
    from_lines = False
    if line not in (None, "", 0, "0"):
        found = []
        for number in (line if isinstance(line, list) else [line]):       # one line, or several ([8, 12])
            try:
                found.append(numbered_source_lines(sources).get(int(number), ""))
            except (TypeError, ValueError):
                pass
        found = [x for x in found if x]
        if found:
            quote, from_lines = " ".join(found), True                     # the lines themselves are the quote
    if (not quote or not is_in_sources(quote, sources)) and not from_lines and column["kind"] == "text" \
            and len(value) >= 40 and is_in_sources(value[:80], sources):
        quote = value               # free text copied word for word from a page: the copy is the proof
    return quote, from_lines


def _why_line_is_about_something_else(column, name, quote) -> str:
    """A 'Label: value' line must be ABOUT this column: 'Case Material: Stainless Steel' is not a strap colour."""
    m = LABEL_LINE.match(quote)
    if not m or name in ("product marketing", "country of origin"):
        return ""
    label_words = {w for w in normalize_text(m.group(1)).split() if len(w) > 2}
    column_words = {w for synonym in column_synonyms(column) for w in synonym.split()
                    if len(w) > 2 and w not in ("value", "unit", "the", "and", "type")}
    if label_words and column_words and not (label_words & column_words):
        return f"the line is about '{m.group(1)}', not {column['attribute']}"
    # 'Case Color' / 'Strap Material' / 'Top Ring Color': a bare 'color:' line could be the dial,
    # the strap or the case - the line must name the part too
    part = [w for w in name.split() if w in rules.PART_WORDS]
    if part and not (label_words & set(part)) and label_words <= rules.GENERIC_LABEL_WORDS:
        return f"the line '{m.group(1)}' does not say which part ({' '.join(part)})"
    # 'Dial Color: Black' is the colour, not the Dial Finish: the property must be the same
    line_property = {rules.PROPERTY_OF_WORD[w] for w in label_words if w in rules.PROPERTY_OF_WORD}
    column_property = {rules.PROPERTY_OF_WORD[w] for w in name.split() if w in rules.PROPERTY_OF_WORD}
    if line_property and column_property and not (line_property & column_property):
        return f"the line gives the {'/'.join(sorted(line_property))}, not the {'/'.join(sorted(column_property))}"
    return ""


def _accept_marketing(column, value, quote, sources, method, values) -> str:
    text = marketing_text(quote) or marketing_text(value)
    if not text or not is_in_sources(text[:60], sources):
        return "marketing text not taken from a source"
    values[column["index"]] = make_value(text, source="sources", method=method, note="quoted")
    return ""


def _accept_country(column, template, value, quote, method, values) -> str:
    label, code = rules.country_label_and_code(column, value)
    if not code:                                   # 'Swiss made' -> Switzerland
        label, code = rules.country_label_and_code(column, rules.country_in_text(value, column))
    if not code:
        return f"'{value}' is not a country in the sheet"
    # the quote must state this country ('Country: France', 'French', 'Pauillac'), not just a place
    _said_label, said_code = rules.country_label_and_code(column, rules.country_in_text(quote, column))
    if said_code != code:
        return f"the quote does not say '{label}'"
    # ... AS the origin: 'Alba Philippines (Official Store)' names the shop's country, not where
    # the product was made. A wine's region / appellation line is the origin itself.
    if not rules.ORIGIN_WORDING.search(quote) and normalize_text(template.get("name", "")) != "wine":
        return f"the quote names '{label}' but not as the origin (no 'made in' / 'origin')"
    values[column["index"]] = make_value(label, code, "sources", method, note=evidence_of(quote, value))
    return ""


def tname_of(template) -> str:
    return (template or {}).get("name", "")


FAMILY_JOINERS = {"and", "&", "with", "notes", "note"}


def is_family_words(template_name, column, text) -> bool:
    """Every word of the text is a fragrance family (an option or a page word the client-values file maps):
    'Floral', 'Aquatic', 'Oriental Woody' yes; 'Spark Up', 'Lavender', 'captivating' no."""
    words = [w for w in re.split(r"[\s,/;]+", str(text or "").strip().lower()) if w and w not in FAMILY_JOINERS]
    return bool(words) and all(labels_named_in(w, column) or client_values.mapped(template_name, column, w)
                               for w in words)


def family_labels(template_name, column, value, labels) -> list:
    """The options a fragrance-family answer means: its own option words plus the family words the
    client-values file translates ('Citrus' -> Fresh, 'Amber Woody' -> Warm + Woody, 'Spicy Amber' ->
    Warm & Spicy; user 2026-12-14, Michael Edwards' Fragrance Wheel)."""
    found = list(labels) + labels_named_in(value, column, many=True)        # the options' own words
    for part in re.split(r",|/|;|\band\b|&(?! spicy)", str(value or ""), flags=re.I):
        part = part.strip()
        if not part:
            continue
        # the whole part ('spicy amber' -> Warm & Spicy) and each word ('oriental woody' -> Warm + Woody)
        mapped = [client_values.mapped(template_name, column, part)]
        mapped += [client_values.mapped(template_name, column, w) for w in part.split()] if " " in part else []
        found += [m for m in mapped if m and m in (column.get("codes") or {})]
    found = list(dict.fromkeys(found))
    if "Warm & Spicy" in found:                       # the combined option already says both
        found = [f for f in found if f not in ("Warm", "Spicy")]
    return found if column.get("multi") else found[:1]


def _accept_code(column, template, name, value, quote, method, values) -> str:
    many = bool(column.get("multi"))
    if encode_value(column, value):
        labels = [x.strip() for x in value.split(",")] if many else [value]
    else:
        labels = (labels_named_in(value, column, many)
                  or labels_named_in(rules.translate_foreign_words(value), column, many))
    if name in rules.FAMILY_COLUMNS:
        labels = family_labels(tname_of(template), column, value, labels)
    if not labels:
        return f"'{value}' is not an allowed value"
    # the quote must state THIS label: 'Parfum Intense' does not prove 'Eau de Parfum Intense'
    heard = f"{quote} {rules.translate_foreign_words(quote)}"
    tname = (template or {}).get("name", "")
    if set(allowed_labels(column)) == {"Yes", "No"}:
        # a page-word rule of the client-values file ('[Water Resistant] waterproof up to, atm -> Yes') proves it
        rule = rule_proves(tname, column, labels[0], quote)
        why = "" if rule else why_yes_no_not_stated(column, labels[0], heard)
        if why:
            return why
        values[column["index"]] = make_value(labels[0], encode_value(column, labels[0]), "sources", method,
                                             note=evidence_of(quote, value))
        return ""
    for label in labels:
        if rule_proves(tname, column, label, quote):
            continue                       # page words that mean this option ('three hands' -> Analog), see the file
        if name == "gender":
            said = rules.gender_from_text(heard)
            # the whole gender: 'men' is inside 'women', so a part of the text proves nothing (review 2026-12-13)
            if not said or said != rules.gender_from_text(label):
                return f"the quote does not say '{label}'"
        else:
            words = [w for w in normalize_text(label).split() if len(w) > 1]
            generic = set(normalize_text(column["attribute"]).split()) | set(normalize_text(template.get("name", "")).split())
            needed = [w for w in words if w not in generic] or words      # 'Red Wine' <- 'Wine Type: Red'
            if needed and fuzzy.word_share(needed, heard) < 1.0:
                return f"the quote does not say '{label}'"
        if is_body_word(label, quote):
            return f"'{label}' in the quote is the body ('medium-bodied'), not {column['attribute']}"
    code = encode_value(column, ", ".join(labels)) if many else encode_value(column, labels[0])
    if not code:
        return f"'{value}' is not an allowed value"
    values[column["index"]] = make_value(", ".join(labels), code, "sources", method, note=evidence_of(quote, value))
    return ""


def unit_in_label(quote) -> str:
    """The unit a page label gives in brackets before the value: 'Water Resistance (M): 100' -> 'm',
    'Case Size (mm): 40' -> 'mm'; '' when none."""
    m = re.match(r"\s*[^:]{0,60}\((mm|cm|m|ml|cl|l|g|kg|oz|in|inch|atm|bar|ft)\)\s*:", str(quote or ""), re.I)
    return m.group(1).lower() if m else ""


def _accept_number(column, template, value, quote, method, values) -> str:
    # the number itself must be in the quoted line (13.5 / 13,5), not only somewhere in the answer
    number = re.search(r"\d+(?:[.,]\d+)?", value)
    digits = re.split(r"[.,]", number.group(0)) if number else []
    number_pattern = r"(?<![\d.,])" + r"[.,]".join(digits) + r"(?![.,]?\d)"     # '5' is not in '5.5 cm
    if not number or not re.search(number_pattern, quote):
        return f"the number '{value}' is not in its quote"
    if DIMENSIONS.search(quote):              # '42.5 × 28.5 × 6.7 mm': which one is the size is a guess
        return "the quote lists several dimensions - not one value"
    filled = {}
    text = value if re.search(r"[a-zA-Z\"]", value) else f"{value} {quote}"
    if not re.search(r"[a-zA-Z\"]", value) and unit_in_label(quote):
        text = f"{value} {unit_in_label(quote)}"            # 'Water Resistance (M): 100' -> '100 M'
    if not fill_column_from_text(column, text, "sources", method, template, filled):
        return f"'{value}' has no number with an allowed unit"
    for index, cell in filled.items():
        cell["note"] = evidence_of(quote, value)
        values[index] = cell
    return ""


def colour_without_material(name, value) -> str:
    """A colour column's answer that also names the material ('black leather', 'silver stainless
    steel') -> the colour words only ('black'); other answers unchanged. The quote check still runs."""
    if name not in rules.COLOUR_CHECKED_COLUMNS or not rules.names_a_material(value):
        return value
    words = [w for w in re.split(r"\s+", str(value).strip()) if not rules.names_a_material(w)]
    colour = " ".join(words).strip(" ,-/")
    return colour if colour and rules.is_colour_value(colour) else value


def _accept_text(column, name, value, quote, method, values, template=None) -> str:
    value = colour_without_material(name, value)          # 'black leather' -> 'black' (strap colour)
    if colour_problem(name, value):
        return colour_problem(name, value)
    if finish_problem(name, value):
        return finish_problem(name, value)
    tname = (template or {}).get("name", "")
    if client_values.choices(tname, column):
        # the client's wording (data/prompt/<Template>/client_values.txt): 'Sunray Dial' is proven by the line
        # 'silver sunray dial'; page words the model copied ('calfskin strap') become the client value
        client = client_values.mapped(tname, column, value)
        if client and (client_values.stated(tname, column, client, quote)
                       or fuzzy.fold(value) in fuzzy.fold(quote)):
            values[column["index"]] = make_value(client, source="sources", method=method,
                                                 note=evidence_of(quote, value))
            return ""
        value, why = client_values.to_client(tname, column, value)
        if not value:
            return why
    if "year" in name.split() and re.search(r"\d{4}\s*(?:-|–|to)\s*(?:\d{2,4}|now|present|today)\b", value, re.I):
        return "a range of years ('2010-Now') is not one model year"
    if "year" in name.split() and len(re.findall(r"\b(?:19|20)\d{2}\b", value)) == 1:
        value = re.search(r"\b(?:19|20)\d{2}\b", value).group(0)          # '2026 Fall / Winter' -> '2026'
    said, heard = rules.us_spelling(value), rules.us_spelling(quote)          # 'Grey' is stated by 'Gray'
    if fuzzy.fold(said) not in fuzzy.fold(heard) and fuzzy.word_share(said.split(), heard) < 0.6:
        return "value is not in its quote"
    if is_shop_text(value):
        return "the text is about the shop, not the product"
    if not is_latin_text(value):
        return "the text is not in English / Latin letters"
    long_text = is_long_text_column(column)
    if long_text and name != "ingredients" and not is_product_prose(value):
        return "not a sentence about the product"
    values[column["index"]] = make_value(value[:1500 if long_text else 200], source="sources", method=method,
                                         note=evidence_of(quote, value))
    return ""
