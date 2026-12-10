"""The user's prompt folder data/prompt/ (config.PROMPT_FOLDER), used by the models in
config.PROMPT_FOLDER_PROFILES.

    data/prompt/common/common_system_prompt.txt      the system prompt of Groq + Gemini (online: online_*_system.txt)
    data/prompt/<Template>/field_aware.txt           'Field: what it is; what it is not' (one line per field)
    data/prompt/<Template>/domain_knowledge.txt      '[Field, Field] fact' (sent only for the fields asked)
    data/prompt/<Template>/rule_filled_fields.txt    never sent; its columns are never asked (rule_filled_columns)
    data/prompt/<Template>/client_values.txt         the client's values of free-text columns (client_values.py)

Lines starting with # are notes. A missing file or field changes nothing: the old prompt text is used.

THE USER'S PROMPT LIBRARY (config.PROMPT_LIBRARY, user 2026-12-11): web research per template, one folder
'NN - <Template>/' for all 92 templates. When data/prompt/<Template>/ has no file of its own, the library's
is used (per FILE, so a corrected template - Watches - stays exactly as it is):
    field_aware.txt       <- Context_Aware_Fields.txt
    domain_knowledge.txt  <- Domain_Knowledge.txt
Lines of PROMPT_LIBRARY_SKIP fields are left out (country = the brand HQ rule; marketing is written).
A repeated column is named by its Excel letter there ('Processor [W]', 'Width Value (AK)')."""
import re
from functools import lru_cache
from pathlib import Path

import config
from template_filling.template_file import normalize_text


def reload():
    """Read the prompt files again (the web app runs for days: an edited file is used by the next run)."""
    for cached in (_lines, field_meanings, _knowledge, rule_filled_columns, client_value_rules, library_folder,
                   _library_lines, website_labels):
        cached.cache_clear()


# ---------------------------------------------------------------- the user's prompt library
LIBRARY_FILE_OF = {"field_aware.txt": "Context_Aware_Fields.txt", "domain_knowledge.txt": "Domain_Knowledge.txt"}
LETTER = re.compile(r"^(.*?)\s*[\[(]([A-Z]{1,3})[\])]\s*$")     # 'Width Value [AK]' / 'Width Value (AK)'


@lru_cache(maxsize=None)
def library_folder(template_name):
    """The library folder of a template ('02 - Perfume & Cologne'), None when there is none."""
    root = config.PROMPT_LIBRARY
    if not root or not Path(root).is_dir():
        return None
    for folder in Path(root).iterdir():
        if folder.is_dir() and folder.name.partition(" - ")[2].strip() == template_name:
            return folder
    return None


@lru_cache(maxsize=None)
def _library_lines(template_name, file_name) -> tuple:
    folder = library_folder(template_name)
    if folder is None:
        return ()
    try:
        text = (folder / file_name).read_text(encoding="utf-8-sig")
    except OSError:
        return ()
    return tuple(line.rstrip() for line in text.splitlines() if line.strip() and not line.lstrip().startswith("#"))


def template_lines(template_name, file_name) -> tuple:
    """The lines of data/prompt/<Template>/<file_name>; when that file is missing or empty, the library's."""
    own = _lines(f"{template_name}/{file_name}")
    if own or file_name not in LIBRARY_FILE_OF:
        return own
    return _library_lines(template_name, LIBRARY_FILE_OF[file_name])


def source_of(template_name, file_name) -> str:
    """Where a template's file comes from (the prompt log, tools): the own folder, the library or nothing."""
    if _lines(f"{template_name}/{file_name}"):
        return f"data/prompt/{template_name}/{file_name}"
    folder = library_folder(template_name)
    if folder is not None and _library_lines(template_name, LIBRARY_FILE_OF.get(file_name, "")):
        return f"{folder.name}/{LIBRARY_FILE_OF[file_name]}"
    return "-"


def _skipped(name) -> bool:
    return normalize_text(name) in {normalize_text(x) for x in config.PROMPT_LIBRARY_SKIP}


@lru_cache(maxsize=None)
def website_labels(template_name) -> dict:
    """{'@AK': ('top notes', 'head notes')}: the page labels the user's research found for each column
    ('Where fields appear on websites' in Reference_1-10.md, keyed by the row's Excel column letter).
    Kept only when SPECIFIC: the label names one column of this template and is not a general section word
    (PROMPT_LIBRARY_LABEL_STOP). None for a template with its own field_aware.txt (its rules stay as they are)."""
    if _lines(f"{template_name}/field_aware.txt"):
        return {}
    folder = library_folder(template_name)
    try:
        text = (folder / "Reference_1-10.md").read_text(encoding="utf-8-sig") if folder else ""
    except OSError:
        return {}
    section = text.partition("## 3. Where fields appear on websites")[2].split("\n## ", 1)[0]
    rows = []
    for row in section.splitlines():
        cells = [c.strip() for c in row.strip().strip("|").split("|")]
        if len(cells) >= 3 and re.fullmatch(r"[A-Z]{1,3}", cells[0]) and not _skipped(cells[1]):
            rows.append((cells[0], [normalize_text(x) for x in cells[2].split(";") if x.strip()]))
    used_by = {}
    for letter, labels in rows:
        for label in labels:
            used_by.setdefault(label, set()).add(letter)
    stop = {normalize_text(x) for x in config.PROMPT_LIBRARY_LABEL_STOP}
    return {f"@{letter}": tuple(x for x in labels if len(x) >= 4 and x not in stop and len(used_by[x]) == 1)
            for letter, labels in rows}


def is_used_by(profile_name) -> bool:
    """True when this model profile ('groq', 'local' ...) reads the prompt folder."""
    return profile_name in config.PROMPT_FOLDER_PROFILES


@lru_cache(maxsize=None)
def _lines(relative_path) -> tuple:
    """The text lines of a file in the folder, notes and blank lines left out; () when missing."""
    try:
        text = (config.PROMPT_FOLDER / relative_path).read_text(encoding="utf-8")
    except OSError:
        return ()
    return tuple(line.rstrip() for line in text.splitlines() if line.strip() and not line.lstrip().startswith("#"))


# a rule_filled_fields.txt line whose 'how it is filled' names a model or a page is a note only: that column
# may still be asked (Gender: 'when no page states it')
MAY_BE_ASKED = re.compile(r"\bmodels?\b|\bpages?\b", re.I)


@lru_cache(maxsize=None)
def rule_filled_columns(template_name) -> frozenset:
    """Columns rule_filled_fields.txt lists as filled by rules or left empty ('Column | how | where'):
    a model is never asked them. 'A, B', 'A / B' and 'A + B' name several columns. Empty when no file."""
    names = set()
    for line in _lines(f"{template_name}/rule_filled_fields.txt"):
        parts = [x.strip() for x in line.split("|")]
        if len(parts) < 2 or MAY_BE_ASKED.search(parts[1]):
            continue
        names |= {normalize_text(n) for n in re.split(r"[,/+]", parts[0]) if n.strip()}
    return frozenset(names)


@lru_cache(maxsize=None)
def client_value_rules(template_name) -> dict:
    """{'movement': {'values': (...), 'maps': ((alternatives, value), ...)}} from client_values.txt:
    '[Movement] Quartz | Automatic' = the values; '[Movement] self winding, automatic -> Automatic' = page
    words that mean a value ('+' joins words that must all be there)."""
    out = {}
    for line in _lines(f"{template_name}/client_values.txt"):
        m = re.match(r"\s*\[([^\]]+)\]\s*(.+)", line)
        if not m:
            continue
        entry = out.setdefault(normalize_text(m.group(1)), {"values": (), "maps": ()})
        body = m.group(2).strip()
        if "->" in body:
            words, _, value = body.rpartition("->")
            alternatives = tuple(tuple(w.strip() for w in alt.split("+") if w.strip())
                                 for alt in words.split(",") if alt.strip())
            entry["maps"] += ((alternatives, value.strip()),)
        else:
            entry["values"] += tuple(v.strip() for v in body.split("|") if v.strip())
    return out


SYSTEM_FILE_OF = {"local": "system_ollama.txt", "gemini_batch": "system_gemini_batch.txt"}


def common_system_prompt() -> str:
    """The shared system prompt, '' when the file is missing or empty."""
    return "\n".join(_lines("common/common_system_prompt.txt"))


def system_prompt(profile_name) -> str:
    """The system prompt of one model in the folder: its own file (system_ollama.txt for the local model,
    system_gemini_batch.txt for the Gemini batch), else common_system_prompt.txt for Groq; '' = none."""
    own = SYSTEM_FILE_OF.get(profile_name, f"system_{profile_name}.txt")
    text = "\n".join(_lines(f"common/{own}"))
    if text or profile_name not in ("groq", "gemini"):
        return text
    return common_system_prompt()


@lru_cache(maxsize=None)
def field_meanings(template_name) -> dict:
    """{'dial color': 'colour of the dial; not the hands or hour markers.'} from field_aware.txt (else the
    library). A repeated column named by its letter ('Width Value [AK]') is keyed '@AK' as well."""
    meanings = {}
    for line in template_lines(template_name, "field_aware.txt"):
        # 'Field: meaning'; a name may hold its own ': Value' / ': unit' ('External Capacity (Up to): Value: ...')
        m = re.match(r"^(.*?(?::\s*(?:Value|unit))?):\s*(.*)$", line)
        name, sep, meaning = (m.group(1), ":", m.group(2)) if m else (line, "", "")
        if not sep or not meaning.strip() or name.startswith("[") or _skipped(LETTER.sub(r"\1", name)):
            continue
        m = LETTER.match(name.strip())
        if m:                     # 'Width Value [AK]': by letter; 'Local Area Network (LAN)': by its full name
            meanings[f"@{m.group(2)}"] = meaning.strip()
            meanings.setdefault(normalize_text(name), meaning.strip())
            meanings.setdefault(normalize_text(m.group(1)), meaning.strip())
        else:
            meanings[normalize_text(name)] = meaning.strip()
    return meanings


def meaning_of(template_name, column) -> str:
    """The definition of one column: by its Excel letter first (repeated columns), then by its name."""
    from openpyxl.utils import get_column_letter
    meanings = field_meanings(template_name)
    index = column.get("index")
    letter = f"@{get_column_letter(index)}" if isinstance(index, int) and index > 0 else ""
    return meanings.get(letter) or meanings.get(normalize_text(column["attribute"])) or ""


@lru_cache(maxsize=None)
def _knowledge(template_name) -> tuple:
    """((fields, fact), ...) from domain_knowledge.txt: '[Case Material, Case Finish] PVD: a coating'."""
    facts = []
    for line in template_lines(template_name, "domain_knowledge.txt"):
        m = re.match(r"\s*\[([^\]]+)\]\s*(.+)", line)
        if m:
            fields = frozenset(normalize_text(f) for f in m.group(1).split(",") if not _skipped(f))
            if fields:
                facts.append((fields, m.group(2).strip()))
    return tuple(facts)


def knowledge_lines(template_name, field_names) -> list:
    """The facts of domain_knowledge.txt for these fields only, each once, in file order."""
    asked = {normalize_text(name) for name in field_names}
    return [fact for fields, fact in _knowledge(template_name) if fields & asked]
