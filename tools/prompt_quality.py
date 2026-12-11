"""How well the prompts work, measured on real answers (no model call, no cost).

    python tools\\prompt_quality.py                       the latest run in output\\logs\\prompts
    python tools\\prompt_quality.py <run folder>          a given run (also an archived one)
    python tools\\prompt_quality.py <run> --replay        re-check the SAVED answers with today's checks + rules
    python tools\\prompt_quality.py <run> --replay --delivered <client.xlsx>
                                                         ... and compare every used value with the client's file

Per template and field: USED (the answer passed the checks), REJECTED (with the most common reasons) and
EMPTY (the model found nothing). With --replay the counts are today's, so a rule or check change can be
judged before any paid run; --delivered adds AGREE / DIFFER with the client's delivered records (by GTIN).
Reads the per-product prompt logs (<ITEM>_<BARCODE>__<Template>__<model>.txt): their SOURCES, ANSWER and
CHECKED sections."""
import argparse
import collections
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "src")]

import config  # noqa: E402
from template_filling import answer_checks  # noqa: E402
from template_filling.answer_models import field_answer  # noqa: E402
from template_filling.template_file import normalize_text, read_template  # noqa: E402

CHECKED_LINE = re.compile(r"^  (.+?) = '(.*?)' \(line .*?\) -> (.*)$", re.M)


def latest_run() -> Path:
    base = Path(config.TEMPLATE_PROMPT_LOG_DIR or Path(config.LOG_DIR) / "prompts")   # as prompt_log.py
    runs = sorted(p for p in base.iterdir() if p.is_dir()) if base.is_dir() else []
    if not runs:
        sys.exit(f"No prompt logs in {base}. Run some products first, or give a run folder.")
    return runs[-1]


def section(text, name) -> str:
    """The text of one '===== NAME' section of a prompt log."""
    m = re.search(rf"^===== {name}(?!\w| FILE)[^\n]*\n(.*?)(?=^===== |\Z)", text, re.M | re.S)   # not PROMPT FILE
    return m.group(1) if m else ""


def read_log(path) -> dict:
    """{'barcode', 'template', 'sources', 'answers': {field: answer}, 'checked': [(field, value, verdict)]}."""
    text = path.read_text(encoding="utf-8", errors="replace")
    head = re.match(r"===== PRODUCT\s+(\S*) \| (\S*) \| .*? \| template (.+)$", text, re.M)
    if not head:
        return {}
    prompt = section(text, "PROMPT")
    sources = prompt.partition("SOURCES:\n")[2].rpartition("\nJSON:")[0] or prompt.partition("SOURCES:\n")[2]
    answers = {}
    try:
        data = json.loads(section(text, "ANSWER").strip() or "{}")
        data = data.get("fields", data) if isinstance(data, dict) else {}
        answers = {k: field_answer(v) for k, v in data.items() if isinstance(v, dict)}
    except ValueError:
        pass
    checked = [m.groups() for m in CHECKED_LINE.finditer(section(text, "CHECKED"))]
    return {"barcode": head.group(2), "template": head.group(3).strip(), "sources": sources,
            "answers": answers, "checked": checked}


def verdict_kind(verdict) -> str:
    return "USED" if verdict.startswith("USED") else "EMPTY" if verdict.startswith("empty") else "REJECTED"


def replay(log, templates) -> list:
    """[(field, value, verdict)] of the saved answers, checked again with today's code."""
    template = templates.setdefault(log["template"], read_template(log["template"]))
    by_name = {}
    for column in template["columns"]:
        by_name.setdefault(normalize_text(column["attribute"]), column)
    out = []
    for field, answer in log["answers"].items():
        column = by_name.get(normalize_text(re.sub(r"\s*\(yes/no\)$", "", field, flags=re.I)))   # 'Water Proof (Yes/No)'
        value = str(answer.get("value") or "").strip()
        if column is None or not value:
            out.append((field, value, "empty"))
            continue
        values = {}
        why = answer_checks.accept_answer(column, template, answer, log["sources"], "replay", values)
        cell = values.get(column["index"]) or {}
        out.append((field, cell.get("value", value), "USED" if not why else f"NOT USED: {why}",
                    cell.get("code", "")))
    return out


def delivered_codes(path) -> dict:
    """{gtin: {normalized field name: cell}} from a client's delivered template file."""
    import openpyxl
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    out = {}
    for ws in wb.worksheets:
        rows = list(ws.iter_rows(values_only=True))
        head = next((i for i in range(min(8, len(rows))) if any(c and "GTIN" in str(c) for c in rows[i])), None)
        if head is None:
            continue
        names = [normalize_text(re.sub(r"^\[[^\]]*\]\s*|\s*\(.*$", "", str(c or ""))) for c in rows[head]]
        gtin_at = next(i for i, c in enumerate(rows[head]) if c and "GTIN" in str(c))
        for row in rows[head + 1:]:
            gtin = str(row[gtin_at] or "").strip().lstrip("0")
            if gtin.isdigit():
                out[gtin] = {n: row[i] for i, n in enumerate(names) if n}
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("run", nargs="?", help="prompt log folder (default: the latest run)")
    ap.add_argument("--replay", action="store_true", help="re-check the saved answers with today's checks")
    ap.add_argument("--delivered", help="the client's delivered file (with --replay): compare by GTIN")
    ap.add_argument("--reasons", type=int, default=2, help="rejection reasons shown per field")
    args = ap.parse_args(argv)
    run = Path(args.run) if args.run else latest_run()
    delivered = delivered_codes(args.delivered) if args.delivered else {}
    counts = collections.defaultdict(collections.Counter)
    reasons = collections.defaultdict(collections.Counter)
    agree = collections.defaultdict(collections.Counter)
    templates = {}
    logs, seen = 0, set()
    for path in sorted(run.glob("*__*__*.txt")):
        log = read_log(path)
        if not log or not (log["checked"] or log["answers"]):
            continue
        # the same saved answer is logged again on every re-use ('saved answer__2.txt'): count it once
        same = (log["barcode"], log["sources"], json.dumps({k: v for k, v in log["answers"].items()}, sort_keys=True, default=str))
        if same in seen:
            continue
        seen.add(same)
        logs += 1
        rows = replay(log, templates) if args.replay else [(*row, "") for row in log["checked"]]
        client = delivered.get(log["barcode"].lstrip("0"), {})
        for field, value, verdict, *code in rows:
            field = re.sub(r"\s*\(yes/no\)$", "", field, flags=re.I)
            key = (log["template"], field)
            kind = verdict_kind(verdict)
            counts[key][kind] += 1
            if kind == "REJECTED":
                reasons[key][re.sub(r"'[^']*'", "'…'", verdict.replace("NOT USED: ", ""))[:70]] += 1
            if kind == "USED" and client:
                theirs = client.get(normalize_text(field))
                ours = (code[0] if code else "") or value
                same = theirs not in (None, "") and normalize_text(str(theirs)) == normalize_text(str(ours))
                agree[key]["AGREE" if same else "CLIENT EMPTY" if theirs in (None, "") else "DIFFER"] += 1
    print(f"{run}  |  {logs} product logs  |  {'replayed with today' if args.replay else 'as logged'}")
    total = collections.Counter()
    for template in sorted({t for t, _ in counts}):
        print(f"\n== {template}")
        print(f"   {'field':30} {'used':>5} {'rejected':>8} {'empty':>6}" + ("   client: agree/differ/empty" if delivered else ""))
        for (t, field), c in sorted(counts.items()):
            if t != template:
                continue
            total.update(c)
            line = f"   {field[:30]:30} {c['USED']:5} {c['REJECTED']:8} {c['EMPTY']:6}"
            if delivered:
                a = agree[(t, field)]
                line += f"   {a['AGREE']}/{a['DIFFER']}/{a['CLIENT EMPTY']}"
            print(line)
            for why, n in reasons[(t, field)].most_common(args.reasons):
                print(f"   {'':30}   {n} x {why}")
    asked = sum(total.values())
    print(f"\nTOTAL used {total['USED']} of {asked} answers ({total['USED'] / max(asked, 1):.0%}), "
          f"rejected {total['REJECTED']}, empty {total['EMPTY']}")


if __name__ == "__main__":
    main()
