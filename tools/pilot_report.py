"""Side-by-side report of one run (default: the latest log in logs/runs/):
per category - status mix, time per product, which check decided (rule / image text / LLM judge /
vision) - and per product its queries, main image, gallery and reason.

Run:  python tools\\pilot_report.py [--log logs\\runs\\run_....log]   ->  output\\pilot_report.html
Reads only (log, timing.csv, cache.sqlite, images/). Changes nothing."""
import argparse
import base64
import csv
import html
import io
import re
import statistics as st
import sys
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "src")]

import config  # noqa: E402
from storage.cache import Cache  # noqa: E402
from image_search.download_image import photo_number  # noqa: E402
from search_queries.item_shorthand import category_of  # noqa: E402
from storage.read_input import read_products  # noqa: E402
from PIL import Image  # noqa: E402

CAT_ORDER = ["watch", "jewellery", "apparel", "cosmetics", "electronics", "accessory", "battery",
             "health", "game", "food", "pen", "other"]


def thumb(path, side=150):
    try:
        im = Image.open(path).convert("RGB")
        im.thumbnail((side, side))
        b = io.BytesIO()
        im.save(b, "JPEG", quality=75)
        return "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()
    except Exception:
        return ""


def decided_by(reason):
    r = reason or ""
    if r.startswith("no vision") or "no vision:" in r[:40]:
        return "image text" if ("alt text" in r or "image text" in r) else "rule"
    if "LLM judge" in r:
        return "LLM judge"
    if "vision:" in r:
        return "vision"
    if "VISION_MODE=off" in r:
        return "undecided"
    return "-"


def run_products(log_path):
    """Barcodes processed in this run (in order) + per-product seconds from the log."""
    keys, secs, t_start = [], {}, None
    for line in open(log_path, encoding="utf-8", errors="ignore"):
        m = re.match(r"(\d{4}-\d\d-\d\d \d\d:\d\d:\d\d)", line)
        if m and t_start is None:
            t_start = datetime.strptime(m.group(1), "%Y-%m-%d %H:%M:%S")
        m = re.search(r"=== BARCODE (\S+) \|", line)
        if m and m.group(1) not in keys:
            keys.append(m.group(1))
        m = re.search(r"BARCODE (\S+) -> \S+ / \S+ in ([\d.]+)s", line)
        if m:
            secs[m.group(1)] = float(m.group(2))
    return keys, secs, t_start


def step_counts(t_start):
    """vision / llm_judge calls per product after the run started (timing.csv)."""
    out = defaultdict(Counter)
    if not config.TIMING_CSV.exists():
        return out
    for r in csv.DictReader(open(config.TIMING_CSV, encoding="utf-8")):
        try:
            ts = datetime.fromisoformat(r["timestamp"])
        except ValueError:
            continue
        if t_start and ts >= t_start and r["step"] in ("vision", "llm_judge"):
            out[r["item"]][r["step"]] += 1
            out[r["item"]][r["step"] + "_s"] += float(r["seconds"] or 0)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--log", help="run log (default: latest in logs/runs)")
    ap.add_argument("--out", default=str(config.BASE_DIR / "output" / "pilot_report.html"))
    a = ap.parse_args()
    logs = sorted((config.LOG_DIR / "runs").glob("run_*.log"))
    log_path = Path(a.log) if a.log else logs[-1]
    keys, secs, t_start = run_products(log_path)
    steps = step_counts(t_start)
    cache = Cache()
    df = read_products(config.INPUT_FILE)
    desc = dict(zip(df["_KEY"], df["ITEM_DESC"]))

    rows = []
    for k in keys:
        rec = cache.get_product(k) or {}
        d = desc.get(k, "")
        folder = Path(rec.get("IMAGE_FOLDER") or "")
        files = (sorted((f for f in folder.iterdir() if f.is_file()), key=photo_number)
                 if rec.get("IMAGE_FOLDER") and folder.is_dir() else [])
        rows.append({"key": k, "desc": d, "cat": category_of(d), "rec": rec, "files": files,
                     "secs": secs.get(k), "steps": steps.get(k, Counter()),
                     "by": decided_by(rec.get("MATCH_REASON", ""))})

    by_cat = defaultdict(list)
    for r in rows:
        by_cat[r["cat"]].append(r)

    # ---------- summary table
    summ = []
    for cat in CAT_ORDER + sorted(set(by_cat) - set(CAT_ORDER)):
        rs = by_cat.get(cat)
        if not rs:
            continue
        stc = Counter(r["rec"].get("VERIFICATION_STATUS") or r["rec"].get("PROCESSING_STATUS") or "?" for r in rs)
        t = [r["secs"] for r in rs if r["secs"]]
        summ.append({
            "cat": cat, "n": len(rs),
            "verified": stc.get("VERIFIED", 0), "likely": stc.get("LIKELY_MATCH", 0),
            "review": stc.get("REVIEW_REQUIRED", 0),
            "none": len(rs) - stc.get("VERIFIED", 0) - stc.get("LIKELY_MATCH", 0) - stc.get("REVIEW_REQUIRED", 0),
            "med": st.median(t) if t else 0, "mean": st.mean(t) if t else 0,
            "vision": sum(r["steps"]["vision"] for r in rs), "judge": sum(r["steps"]["llm_judge"] for r in rs),
            "by": Counter(r["by"] for r in rs if r["by"] != "-"),
            "imgs": sum(len(r["files"]) for r in rs)})

    e = html.escape
    css = """
:root{--bg:#f7f7f5;--card:#fff;--ink:#1d1d1b;--mute:#6b6b66;--line:#e3e2dc;--ok:#1f7a4d;--lk:#2f6db5;--rv:#b26b00;--no:#b3261e}
@media (prefers-color-scheme:dark){:root{--bg:#161615;--card:#1f1f1d;--ink:#ecebe6;--mute:#a3a29b;--line:#34332f}}
body{margin:0;background:var(--bg);color:var(--ink);font:14px/1.45 system-ui,Segoe UI,sans-serif}
main{max-width:1200px;margin:0 auto;padding:16px}
h1{font-size:22px;margin:8px 0}h2{font-size:17px;margin:28px 0 8px;border-bottom:1px solid var(--line);padding-bottom:4px}
.muted{color:var(--mute)}table{border-collapse:collapse;width:100%;background:var(--card)}
th,td{border:1px solid var(--line);padding:6px 8px;text-align:left;vertical-align:top}th{font-weight:600}
.wrap{overflow-x:auto}.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(270px,1fr));gap:12px}
.card{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:10px}
.card img.main{width:150px;height:150px;object-fit:contain;background:#fff;border:1px solid var(--line);border-radius:4px}
.gal img{width:44px;height:44px;object-fit:contain;background:#fff;border:1px solid var(--line);margin:2px}
.b{display:inline-block;padding:1px 7px;border-radius:10px;color:#fff;font-size:12px;font-weight:600}
.VERIFIED{background:var(--ok)}.LIKELY_MATCH{background:var(--lk)}.REVIEW_REQUIRED{background:var(--rv)}.NOT_FOUND{background:var(--no)}
.small{font-size:12px}.q{font-family:ui-monospace,Consolas,monospace;font-size:11.5px;word-break:break-word}
"""
    out = [f"<!doctype html><html><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'>"
           f"<title>Pilot Run Report</title><style>{css}</style></head><body><main>"
           f"<h1>Pilot run: {len(rows)} products, {len(by_cat)} categories</h1>"
           f"<p class='muted'>Log: {e(log_path.name)} · built {datetime.now():%Y-%m-%d %H:%M}. "
           f"Baseline before the changes (watches, 89 products): median 62 s, mean 214 s per product, "
           f"vision call 121 s on average.</p>"
           "<h2>Summary by category</h2><div class='wrap'><table><tr><th>Category</th><th>Products</th>"
           "<th>Verified</th><th>Likely</th><th>Review</th><th>No image</th><th>Median s</th><th>Mean s</th>"
           "<th>Vision calls</th><th>LLM judge calls</th><th>Decided by</th><th>Images saved</th></tr>"]
    for s in summ:
        out.append(f"<tr><td><b>{e(s['cat'])}</b></td><td>{s['n']}</td><td>{s['verified']}</td><td>{s['likely']}</td>"
                   f"<td>{s['review']}</td><td>{s['none']}</td><td>{s['med']:.0f}</td><td>{s['mean']:.0f}</td>"
                   f"<td>{s['vision']}</td><td>{s['judge']}</td>"
                   f"<td class='small'>{e(', '.join(f'{k} {v}' for k, v in s['by'].most_common()))}</td><td>{s['imgs']}</td></tr>")
    out.append("</table></div>")

    for s in summ:
        out.append(f"<h2>{e(s['cat'])} ({s['n']})</h2><div class='grid'>")
        for r in by_cat[s["cat"]]:
            rec = r["rec"]
            stt = rec.get("VERIFICATION_STATUS") or "NOT_FOUND"
            main_img = next((f for f in r["files"] if photo_number(f) == 1), None)
            src = thumb(main_img) if main_img else ""
            gal = "".join(f"<img src='{thumb(f, 60)}' title='{e(f.name)}'>" for f in r["files"][1:12])
            stp = r["steps"]
            out.append(
                "<div class='card'>"
                f"<div><span class='b {e(stt)}'>{e(stt)}</span> <span class='small muted'>{e(rec.get('PROCESSING_STATUS', ''))}"
                f" · {r['secs'] or 0:.0f} s · decided by {e(r['by'])}"
                f"{' · vision ' + str(stp['vision']) if stp['vision'] else ''}"
                f"{' · LLM ' + str(stp['llm_judge']) if stp['llm_judge'] else ''}</span></div>"
                f"<div style='margin:6px 0'><b>{e(r['desc'])}</b><br><span class='small muted'>{e(r['key'])}</span></div>"
                + (f"<img class='main' src='{src}'>" if src else "<div class='muted small'>no image saved</div>")
                + (f"<div class='gal'>{gal}</div>" if gal else "")
                + f"<div class='small'>source: {e(rec.get('SOURCE_NAME', '') or '-')} · {e(str(rec.get('WIDTH', '')))}x{e(str(rec.get('HEIGHT', '')))}"
                f" · images {len(r['files'])}</div>"
                f"<div class='q'>queries: {e(rec.get('QUERY_USED', ''))}</div>"
                f"<div class='small muted'>{e(str(rec.get('MATCH_REASON', ''))[:260])}</div></div>")
        out.append("</div>")
    out.append("</main></body></html>")
    Path(a.out).write_text("".join(out), encoding="utf-8")
    print(f"report: {a.out}")
    for s in summ:
        print(f"{s['cat']:12} n={s['n']:2} V={s['verified']} L={s['likely']} R={s['review']} none={s['none']} "
              f"median={s['med']:.0f}s mean={s['mean']:.0f}s vision={s['vision']} judge={s['judge']} by={dict(s['by'])}")


if __name__ == "__main__":
    main()
