"""Make / refresh / check the per-template prompt files data/template_prompts/<Template>.py (one per DDF template).

Each file gets, for EVERY column of that template: meaning, where a true value comes from, format, that
template's OWN codes (never another template's), up to 3 sample values from data/DDF_Templates_Sample, the
fill mode (auto | rules | model | never) and the short instruction sent to the model ('ask').
It also gets TITLE: the order of the clean product title, learned from the template's sample titles.

Hand edits are kept: set  "hand": True  in a column entry (or in TITLE) and the generator will refresh
only the generated keys (col, required, kind, values, units, samples, sample_fill) of it.
Old files are copied to data/template_prompts/_backup/<date_time>/ before they are rewritten.

Run:  python tools\\make_template_prompts.py                     (show what would change, writes nothing)
      python tools\\make_template_prompts.py --write             (write all 92 files)
      python tools\\make_template_prompts.py --template Watches --write
      python tools\\make_template_prompts.py --check             (validate every file against its template)"""
import argparse
import logging
import pprint
import re
import shutil
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "src")]
logging.disable(logging.INFO)

import config  # noqa: E402
import temporary_rules as rules  # noqa: E402
from template_filling import product_title as TT  # noqa: E402
from template_filling import prompt_files as TP  # noqa: E402
from template_filling import template_file as T  # noqa: E402

SAMPLES_DIR = ROOT / "data" / "DDF_Templates_Sample"
AUTO_ATTRS = {"gtin", "status", "brand name", "description", "target markets", "barcode type", "category"}
NEVER_ATTRS = {"product id", "front face image"}           # user decision 2026-12-03: empty like the samples
GENERATED = ("col", "required", "colour", "kind", "values", "units", "unit_col", "fixed", "samples", "sample_fill")
HAND = ("meaning", "where", "format", "ask", "fill", "check", "model_labels", "todo")
INLINE_MAX = 60                                            # longer code lists go to CODES at the end of the file


def col_letter(i: int) -> str:
    s = ""
    while i:
        i, r = divmod(i - 1, 26)
        s = chr(65 + r) + s
    return s


def clean(v) -> str:
    return " ".join(str(v).replace("�", "").replace(" ", " ").split())


def sample_rows(name: str, tpl: dict) -> list:
    """[{header: label-or-text}] of the template's sample file (codes turned back into labels)."""
    path = SAMPLES_DIR / f"{name}.xlsx"
    if not path.exists():
        return []
    import openpyxl
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    try:
        ws = wb.worksheets[0]
        rows = [r for r in ws.iter_rows(min_row=tpl["first_data_row"], values_only=True)
                if r and any(v not in (None, "") for v in r)]
    finally:
        wb.close()
    out = []
    for r in rows:
        row = {}
        for c in tpl["columns"]:
            v = r[c["index"] - 1] if c["index"] - 1 < len(r) else None
            if v in (None, ""):
                continue
            v = clean(v)
            if c["codes"]:
                inv = {code: lab for lab, code in c["codes"].items()}
                v = ", ".join(inv.get(x.strip(), x.strip()) for x in v.split(",")) if c.get("multi") else inv.get(v, v)
            row[c["header"]] = v
        out.append(row)
    return out


def fill_modes(tpl: dict) -> dict:
    """header -> fill mode, from TODAY's logic, so switching to the files changes nothing that is asked
    (the saved model answers keep matching - no paid re-asking)."""
    from template_filling.fill_by_model import columns_to_ask
    from template_filling.value_matching import columns_to_fill
    old = config.TEMPLATE_PROMPTS_ENABLED
    config.TEMPLATE_PROMPTS_ENABLED = False                # the built-in logic, not an older file
    TP.load_prompt_file.cache_clear()
    try:
        asked = {c["header"] for c in columns_to_ask(tpl, "groq")} | {c["header"] for c in columns_to_ask(tpl, "local")}
        by_rules = {c["header"] for c in columns_to_fill(tpl)}
    finally:
        config.TEMPLATE_PROMPTS_ENABLED = old
        TP.load_prompt_file.cache_clear()
    modes = {}
    for c in tpl["columns"]:
        a = T.normalize_text(c["attribute"])
        if a in NEVER_ATTRS or c["kind"] == "image":
            m = "never"
        elif c["kind"] == "fixed" or a in AUTO_ATTRS:
            m = "auto"
        elif c["header"] in asked:                          # 'auto'-written columns such as Manufacturer SKU
            m = "model"                                     # stay 'model': the model may still be asked
        elif c["kind"] == "unit" or c["header"] in by_rules:
            m = "rules"
        else:
            m = "never"
        modes[c["header"]] = m
    return modes


def text_for(col: dict, common: dict) -> dict:
    """meaning / where / format / ask for a column: glossary, config guidance, name patterns, default."""
    a = T.normalize_text(col["attribute"])
    gl = common.get("GLOSSARY", {})
    guide = rules.TEMPLATE_FIELD_GUIDANCE.get(a, "")
    if a in gl:
        t = dict(gl[a])
    elif col["kind"] == "unit":
        t = dict(common.get("UNIT_TEXT", {}))
    elif col["codes"] and {T.normalize_text(k) for k in col["codes"]} == {"yes", "no"}:
        t = dict(common.get("YES_NO_TEXT", {}))
    else:
        t = None
        for end, pat in common.get("PATTERNS", []):
            if f" {a}".endswith(end) and len(a) > len(end.strip()) + 1:
                part = a[: -len(end.strip())].strip()
                t = {k: (v.format(part=part, Name=col["attribute"]) if isinstance(v, str) else v)
                     for k, v in pat.items()}
                break
        if t is None:
            t = {k: (v.format(Name=col["attribute"]) if isinstance(v, str) else v)
                 for k, v in common.get("DEFAULT_TEXT", {}).items()}
    if guide:                                              # the notes the prompt already uses today
        t["ask"] = guide
    if col["codes"] and col["kind"] == "code" and not t.get("format", "").startswith("one label"):
        t["format"] = "one label of this column's list (Python writes the code)"
    t.pop("fill", None)
    return t


def build(name: str, old: dict, common: dict) -> dict:
    tpl = T.read_template(name)
    rows = sample_rows(name, tpl)
    modes = fill_modes(tpl)
    old_cols = old.get("COLUMNS") or {}
    cols, codes = {}, {}
    for c in tpl["columns"]:
        h = c["header"]
        e = {"col": col_letter(c["index"]), "required": c["required"], "colour": c["colour"] or "optional",
             "kind": c["kind"]}
        if c["kind"] == "fixed":
            e["fixed"] = c["fixed"]
        if c["codes"]:
            if len(c["codes"]) > INLINE_MAX:
                codes[h] = dict(c["codes"])
                e["values"] = f"CODES[{h!r}] ({len(c['codes'])} labels)"
            else:
                e["values"] = dict(c["codes"])
        if c["kind"] == "number":
            pair = next((x for x in tpl["columns"] if x["kind"] == "unit"
                         and T.normalize_text(x["attribute"]).replace(" unit", "") == T.normalize_text(c["attribute"]).replace(" value", "")), None)
            if pair:
                e["unit_col"] = pair["header"]
                e["units"] = list(pair["codes"])
        vals = [r[h] for r in rows if h in r]
        e["samples"] = list(dict.fromkeys(v[:80] for v in vals))[:3]
        e["sample_fill"] = f"{len(vals)}/{len(rows)}"
        prev = old_cols.get(h) or {}
        if prev.get("hand"):
            e.update({k: prev[k] for k in HAND if k in prev})
            e["hand"] = True
        else:
            e.update(text_for(c, common))
            e["fill"] = modes[h]
            if e["fill"] in ("auto", "never"):
                e.pop("todo", None)
        cols[h] = e
    title_pairs = []
    for r in rows:
        desc = next((v for h, v in r.items() if T.normalize_text(T.column_name_from_header(h)) == "description"), "")
        if desc:
            title_pairs.append((desc, {T.normalize_text(T.column_name_from_header(h)): v for h, v in r.items()}))
    old_title = old.get("TITLE") or {}
    title = old_title if old_title.get("hand") else {**TT.derive_order(title_pairs, name), "hand": False}
    return {"TEMPLATE": name,
            "SOURCE": {"template_version": tpl.get("version", ""), "category": tpl.get("category_id", ""),
                       "columns": len(tpl["columns"]), "stamp": tpl.get("_stamp", ""), "samples": len(rows)},
            "PROMPT_VERSION": int(old.get("PROMPT_VERSION") or 1),
            "TITLE": title, "COLUMNS": cols, "CODES": codes}


HEADER = '''"""Prompt instructions for DDF template '{name}' (data/DDF_Templates/{name}.xlsx).

Plain data, read with ast.literal_eval - never run. Made by tools/make_template_prompts.py, then tuned by hand.
Every column of the template has one entry (keyed by its exact header):
  col, required, colour, kind, values (THIS template's own codes), units, samples, sample_fill  - generated
  meaning, where, format   - what the column is and where a TRUE value comes from (for people)
  ask                      - the short instruction sent to the model (keep <= 160 characters; "" = none)
  fill                     - auto (Python) | rules (only when stated, never asked) | model (rules, then the one
                             model call) | never (left empty)
  check                    - extra rules that can only REJECT a model answer: max_len, regex, not_words
  model_labels             - only these labels may be offered to the model (a subset of 'values')
Set "hand": True in an entry (or in TITLE) to keep your edits when the generator runs again; bump
PROMPT_VERSION to have this template's products asked again (costs model tokens).
Codes are still written by template_reader from the .xlsx - this file only explains them.
TODO entries ("todo": True) still have a generic text: write their meaning / ask by hand."""

'''


def render(data: dict) -> str:
    pp = lambda v: pprint.pformat(v, width=115, sort_dicts=False)  # noqa: E731
    out = HEADER.format(name=data["TEMPLATE"])
    for k in ("TEMPLATE", "SOURCE", "PROMPT_VERSION", "TITLE"):
        out += f"{k} = {pp(data[k])}\n\n"
    out += "COLUMNS = {\n"
    for h, e in data["COLUMNS"].items():
        out += f"    {h!r}:\n        " + pp(e).replace("\n", "\n        ") + ",\n"
    out += "}\n\n"
    out += f"CODES = {pp(data['CODES'])}\n"
    return out


def check(name: str) -> list:
    """Problems of one template's file (empty list = fine)."""
    path = TP.prompts_folder() / f"{name}.py"
    if not path.exists():
        return ["file missing"]
    try:
        data = TP._read_literals(path)
    except SyntaxError as e:
        return [f"not readable: {e}"]
    tpl = T.read_template(name)
    probs = []
    cols = data.get("COLUMNS") or {}
    heads = [c["header"] for c in tpl["columns"]]
    if list(cols) != heads:
        probs.append("headers differ from the template (missing / extra / order)")
    codes = data.get("CODES") or {}
    for c in tpl["columns"]:
        e = cols.get(c["header"]) or {}
        v = e.get("values")
        if c["codes"]:
            got = codes.get(c["header"]) if isinstance(v, str) else v
            if got != c["codes"]:
                probs.append(f"{c['attribute']}: codes differ from this template's sheet")
        elif v:
            probs.append(f"{c['attribute']}: has codes but the template column has none")
        if e.get("fill") not in TP.FILL_MODES:
            probs.append(f"{c['attribute']}: fill '{e.get('fill')}' unknown")
        if len(str(e.get("ask") or "")) > TP.INSTRUCTION_MAX_CHARS:
            probs.append(f"{c['attribute']}: ask longer than {TP.INSTRUCTION_MAX_CHARS} characters")
        for lab in e.get("model_labels") or []:
            if lab not in c["codes"]:
                probs.append(f"{c['attribute']}: model label '{lab}' is not in its list")
    if (data.get("SOURCE") or {}).get("stamp") != tpl.get("_stamp"):
        probs.append("template file changed since the prompt file was made (run with --write)")
    for s in (data.get("TITLE") or {}).get("order", []):
        if s not in TT.SLOTS:
            probs.append(f"TITLE: unknown part '{s}'")
    return probs


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--template", help="only this template")
    ap.add_argument("--write", action="store_true", help="write the files (without it: only show)")
    ap.add_argument("--check", action="store_true", help="validate every file against its template, write nothing")
    args = ap.parse_args()
    names = sorted(p.stem for p in Path(config.DDF_TEMPLATES_DIR).glob("*.xlsx") if not p.name.startswith("~$"))
    if args.template:
        names = [n for n in names if n.lower() == args.template.lower()]
        if not names:
            print(f"no template '{args.template}'")
            return 1
    if args.check:
        bad = 0
        for n in names:
            probs = check(n)
            if probs:
                bad += 1
                print(f"{n}: " + "; ".join(probs[:6]) + (" ..." if len(probs) > 6 else ""))
        print(f"\n{len(names) - bad} of {len(names)} file(s) OK")
        return 1 if bad else 0
    folder = TP.prompts_folder()
    folder.mkdir(parents=True, exist_ok=True)
    TP.common_settings.cache_clear()
    common = TP.common_settings()
    backup = folder / "_backup" / datetime.now().strftime("%Y%m%d_%H%M%S")
    total_todo = 0
    for n in names:
        path = folder / f"{n}.py"
        old = TP._read_literals(path) if path.exists() else {}
        data = build(n, old, common)
        text = render(data)
        todo = sum(1 for e in data["COLUMNS"].values() if e.get("todo") and e.get("fill") in ("model", "rules"))
        total_todo += todo
        changed = not path.exists() or path.read_text(encoding="utf-8") != text
        modes = {}
        for e in data["COLUMNS"].values():
            modes[e["fill"]] = modes.get(e["fill"], 0) + 1
        print(f"{'WRITE ' if args.write and changed else ('change' if changed else 'same  ')} {n:34} "
              f"{len(data['COLUMNS']):3} cols | {modes} | todo {todo:3} | title {' > '.join(data['TITLE']['order'])}")
        if args.write and changed:
            if path.exists():
                backup.mkdir(parents=True, exist_ok=True)
                shutil.copy2(path, backup / path.name)
            TP._read_literals  # noqa: B018 - keep the import used
            path.write_text(text, encoding="utf-8")
            try:
                TP._read_literals(path)                         # the written file must read back
            except SyntaxError as e:
                print(f"   !! written file not readable: {e}")
    TP.load_prompt_file.cache_clear()
    print(f"\n{len(names)} template(s); {total_todo} column(s) still with a generic text (todo)"
          + ("" if args.write else "\nNothing written - add --write"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
