"""Per-template prompt files: data/template_prompts/<Template>.py (one per DDF template) + _COMMON.py.

Each file is plain data (read with ast.literal_eval, never run) made by tools/make_template_prompts.py and
then tuned by hand. It holds, for EVERY column of that template: what it means, where a true value comes
from, its format, that template's own codes, the short instruction sent to the model ('ask'), and the
fill mode (auto | rules | model | never). It also holds TITLE: the order of the clean product title.

No file = the built-in behaviour (everything still works). Codes are never taken from these files at
run time: template_file.encode_value() (the template's own code sheets) stays the authority, so a stale
file can never write a wrong code."""
import ast
import logging
import re
from functools import lru_cache
from pathlib import Path

import config

log = logging.getLogger(__name__)
FILL_MODES = ("auto", "rules", "model", "never")
INSTRUCTION_MAX_CHARS = 160                 # longest instruction sent per column


def prompts_folder() -> Path:
    return Path(config.TEMPLATE_PROMPTS_DIR or Path(config.BASE_DIR) / "data" / "template_prompts")


def _read_literals(path: Path) -> dict:
    """Top-level NAME = <literal> assignments of a data file (never executed)."""
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    out = {}
    for node in tree.body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            try:
                out[node.targets[0].id] = ast.literal_eval(node.value)
            except ValueError:
                pass
    return out


@lru_cache(maxsize=None)
def common_settings() -> dict:
    """_COMMON.py: settings shared by every template (title words ...)."""
    path = prompts_folder() / "_COMMON.py"
    return _read_literals(path) if path.exists() else {}


@lru_cache(maxsize=None)
def load_prompt_file(template_name: str) -> dict:
    """The template's prompt file as a dict, or {} when there is none (or it can't be read)."""
    if not config.TEMPLATE_PROMPTS_ENABLED:
        return {}
    path = prompts_folder() / f"{template_name}.py"
    if not path.exists():
        return {}
    try:
        return _read_literals(path)
    except (SyntaxError, OSError) as e:
        log.warning("template prompt file not readable (%s) - built-in prompt used: %s", e, path)
        return {}


def column_entry(template: dict, column: dict) -> dict:
    """The column's entry in its template's prompt file ({} when none)."""
    return (load_prompt_file(template.get("name", "")).get("COLUMNS") or {}).get(column["header"]) or {}


def fill_mode(template: dict, column: dict):
    """'auto' | 'rules' | 'model' | 'never', or None when the template has no file / no entry."""
    mode = column_entry(template, column).get("fill")
    return mode if mode in FILL_MODES else None


def model_instruction(template: dict, column: dict):
    """The instruction sent to the model for this column, or None (no file -> the built-in guidance)."""
    entry = column_entry(template, column)
    if not entry:
        return None
    return str(entry.get("ask") or "")[:INSTRUCTION_MAX_CHARS]


def model_labels(template: dict, column: dict):
    """The labels the model is offered for this column (a subset of the template's codes), or None."""
    labels = column_entry(template, column).get("model_labels")
    return [x for x in labels if x in (column.get("codes") or {})] if labels else None


def prompt_version(template: dict) -> int:
    """PROMPT_VERSION of the template's file (1 = default). Raising it asks the models again."""
    try:
        return int(load_prompt_file(template.get("name", "")).get("PROMPT_VERSION") or 1)
    except (TypeError, ValueError):
        return 1


def title_spec(template: dict) -> dict:
    """TITLE of the template's file: the order of the clean product title."""
    return load_prompt_file(template.get("name", "")).get("TITLE") or {}


def extra_check(template: dict, column: dict, value: str, quote: str) -> str:
    """Extra, stricter checks of a column ('check' in its entry): '' = fine, else why not.
    They can only REJECT an answer the normal checks took, never accept one they refused."""
    check = column_entry(template, column).get("check") or {}
    v = str(value or "")
    if check.get("max_len") and len(v) > int(check["max_len"]):
        return f"longer than {check['max_len']} characters"
    if check.get("regex") and not re.search(check["regex"], v):
        return "does not have the expected form"
    for word in check.get("not_words") or []:
        if re.search(rf"\b{re.escape(word)}\b", v, re.I):
            return f"'{word}' is not a value of {column['attribute']}"
    return ""
