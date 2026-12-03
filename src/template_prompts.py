"""Per-template prompt files: data/template_prompts/<Template>.py (one per DDF template) + _COMMON.py.

Each file is plain data (read with ast.literal_eval, never run) made by tools/make_template_prompts.py and
then tuned by hand. It holds, for EVERY column of that template: what it means, where a true value comes
from, its format, that template's own codes, the short instruction sent to the model ('ask'), and the
fill mode (auto | rules | model | never). It also holds TITLE: the order of the clean product title.

No file = the old behaviour (everything still works). Codes are never taken from these files at run time:
template_reader.encode() (the template's own code sheets) stays the authority, so a stale file can never
write a wrong code."""
import ast
import logging
from functools import lru_cache
from pathlib import Path

import config

log = logging.getLogger(__name__)
FILL_MODES = ("auto", "rules", "model", "never")
ASK_MAX = 160                      # longest instruction sent per column (characters)


def prompts_dir() -> Path:
    return Path(getattr(config, "TEMPLATE_PROMPTS_DIR", None) or Path(config.BASE_DIR) / "data" / "template_prompts")


def _literals(path: Path) -> dict:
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
def common() -> dict:
    path = prompts_dir() / "_COMMON.py"
    return _literals(path) if path.exists() else {}


@lru_cache(maxsize=None)
def load(name: str) -> dict:
    """The template's prompt file as a dict, or {} when there is none (or it can't be read)."""
    if not getattr(config, "TEMPLATE_PROMPTS_ENABLED", True):
        return {}
    path = prompts_dir() / f"{name}.py"
    if not path.exists():
        return {}
    try:
        data = _literals(path)
    except (SyntaxError, OSError) as e:
        log.warning("template prompt file not readable (%s) - built-in prompt used: %s", e, path)
        return {}
    return data


def entry(tpl: dict, col: dict) -> dict:
    """The column's entry in its template's file ({} when none)."""
    return (load(tpl.get("name", "")).get("COLUMNS") or {}).get(col["header"]) or {}


def fill_mode(tpl: dict, col: dict):
    """'auto' | 'rules' | 'model' | 'never', or None when the template has no file / no entry."""
    m = entry(tpl, col).get("fill")
    return m if m in FILL_MODES else None


def ask_text(tpl: dict, col: dict):
    """The instruction sent to the model for this column, or None (no file -> old config guidance)."""
    e = entry(tpl, col)
    if not e:
        return None
    return str(e.get("ask") or "")[:ASK_MAX]


def model_labels(tpl: dict, col: dict):
    labs = entry(tpl, col).get("model_labels")
    return [x for x in labs if x in (col.get("codes") or {})] if labs else None


def version(tpl: dict) -> int:
    try:
        return int(load(tpl.get("name", "")).get("PROMPT_VERSION") or 1)
    except (TypeError, ValueError):
        return 1


def title_spec(tpl: dict) -> dict:
    return load(tpl.get("name", "")).get("TITLE") or {}


def extra_check(tpl: dict, col: dict, value: str, quote: str) -> str:
    """Extra, stricter checks of a column ('check' in its entry): '' = fine, else why not.
    They can only REJECT an answer accept() already took, never accept one it refused."""
    import re
    chk = entry(tpl, col).get("check") or {}
    v = str(value or "")
    if chk.get("max_len") and len(v) > int(chk["max_len"]):
        return f"longer than {chk['max_len']} characters"
    if chk.get("regex") and not re.search(chk["regex"], v):
        return "does not have the expected form"
    for w in chk.get("not_words") or []:
        if re.search(rf"\b{re.escape(w)}\b", v, re.I):
            return f"'{w}' is not a value of {col['attribute']}"
    return ""
