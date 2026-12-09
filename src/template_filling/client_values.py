"""The client's wording for free-text columns (user 2026-12-10: AI columns must read like the delivered file).

data/prompt/<Template>/client_values.txt (the user's file, read by prompt_folder.client_value_rules):

    [Movement] Quartz | Quartz Three-Hand | Automatic          the client's values: the model writes one of them
    [Movement] quartz + three hand -> Quartz Three-Hand        page words that mean a value ('+' = all of them,
    [Strap Material] calfskin, alligator -> Leather             ',' = any of them); the first rule that fits wins

Every value of such a column passes to_client() before it is written, whatever filled it (page rules, a model,
the online search): a client value or a mapped page word becomes the client value; a short value that maps to
nothing is kept, title-cased, with a note for the review; a phrase (more than MAX_WORDS words) is not written.
Coded columns (template options) are not touched: the template's codes stay the only authority there."""
import re

import fuzzy
from template_filling import prompt_folder
from template_filling.template_file import normalize_text

MAX_WORDS = 3            # 'Black rubber strap with seamless design' is a sentence, not a value


def _plain(text) -> str:
    """'Rose Gold-tone' -> ' rose gold tone ' (case, accents, hyphens and punctuation do not matter)."""
    return " " + " ".join(re.sub(r"[^a-z0-9]+", " ", fuzzy.fold(str(text or ""))).split()) + " "


def _has(words, plain) -> bool:
    """The page words start words of the text: '3 hand' is in '3 hands', 'calf' in 'calfskin'."""
    return (" " + _plain(words).strip()) in plain


def choices(template_name, column) -> list:
    """The client's values of this column ([] when the file names none). Coded columns: always []."""
    if column.get("codes"):
        return []
    return list(prompt_folder.client_value_rules(template_name).get(normalize_text(column["attribute"]), {})
                .get("values", ()))


def _rules(template_name, column) -> tuple:
    return prompt_folder.client_value_rules(template_name).get(normalize_text(column["attribute"]), {}) \
        .get("maps", ())


def mapped(template_name, column, text) -> str:
    """The client value the text means: the value itself, or the first page-word rule that fits; ''."""
    plain = _plain(text)
    for value in choices(template_name, column):
        if _plain(value) == plain:
            return value
    for alternatives, value in _rules(template_name, column):
        if any(all(_has(word, plain) for word in words) for words in alternatives):
            return value
    return ""


def to_client(template_name, column, value):
    """(value to write, note) for a free-text column with client values; (value, '') when it has none.
    value '' = not written (a phrase that is no client value)."""
    if not choices(template_name, column) or not str(value or "").strip():
        return value, ""
    client = mapped(template_name, column, value)
    if client:
        return client, ""
    if len(str(value).split()) > MAX_WORDS:
        return "", f"'{str(value)[:60]}' is a phrase, not a client value of {column['attribute']} - not written"
    return str(value).strip().title(), f"'{value}' is not in the client's list for {column['attribute']} - check it"


def stated(template_name, column, value, quote) -> bool:
    """The quote states this client value: its own words, or page words that map to it."""
    plain = _plain(quote)
    if all(_has(w, plain) for w in str(value).replace("/", " ").split()):
        return True
    return rule_says(template_name, column, value, quote)


def rule_says(template_name, column, value, quote) -> bool:
    """A page-word rule of the file says this value in the quote. Also for coded columns (template options):
    '[Dial Function] hour + minute hands -> Analog'."""
    plain = _plain(quote)
    return any(target == value and any(all(_has(w, plain) for w in words) for words in alternatives)
               for alternatives, target in _rules(template_name, column))


def more_exact(template_name, column, client, about) -> str:
    """A longer client value that starts with this one ('Quartz' -> 'Quartz Three-Hand'), when a page-word
    rule for it fits the value + `about` (this product's page titles); else the value."""
    if not about:
        return client
    longer = [v for v in choices(template_name, column) if v.lower().startswith(client.lower() + " ")]
    text = f"{client} {about}"
    for alternatives, target in _rules(template_name, column):
        if target in longer and rule_says(template_name, column, target, text):
            return target
    return client


def apply(template, values, about="") -> list:
    """Every free-text value of `values` in the client's wording (rules, pages, models). Returns notes.
    about: this product's page titles + descriptions (see more_exact)."""
    notes = []
    by_index = {c["index"]: c for c in template["columns"]}
    for index in list(values):
        column = by_index.get(int(index))
        cell = values[index]
        if not column or column.get("codes") or not isinstance(cell, dict) or not cell.get("value"):
            continue
        new, note = to_client(template.get("name", ""), column, cell["value"])
        if new and not note:
            new = more_exact(template.get("name", ""), column, new, about)
        if note:
            notes.append(note)
        if not new:
            del values[index]
        elif new != cell["value"]:
            cell["value"] = cell["code"] = new          # free text: what is written is the value itself
    return notes
