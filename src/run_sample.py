r"""Test run on a sample spread over all templates, with every result in ONE folder.

    python src\run_sample.py --total 100            (image search + info pages + template filling)
    python src\run_sample.py --total 100 --no-search  (fill only from what earlier runs saved)

Output: output\sample_<date_time>\
    OVERVIEW.xlsx          one row per product: photo, template, barcode, description, image status,
                           cells filled, then every compulsory cell (value + where it came from)
    templates\<T>.xlsx     the filled DDF templates
    template_review.xlsx   coverage per template + every value with its source
    images\<Template>\     each product's main photo (original bytes, renamed <barcode>_<description>)
"""
import argparse
import io
import re
import shutil
import subprocess
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "src")]

import config  # noqa: E402
from search_queries import ddf_classify  # noqa: E402
from image_search import run as image_search_run  # noqa: E402
from template_filling.template_file import read_template, required_columns  # noqa: E402
from template_filling import write_files  # noqa: E402
from storage.cache import Cache  # noqa: E402
from storage.read_input import read_products  # noqa: E402
from template_filling.fill_product import fill_product_template  # noqa: E402


def say(msg):
    print(msg, flush=True)


def pick(df, cache, total, new_first=True, searched_only=False):
    rows = [r.to_dict() for _, r in df[df["_VALID"] & ~df["_DUP"] & (df["DDF_TEMPLATE"] != "")].iterrows()]
    if searched_only:            # --no-search: only products whose pages earlier runs saved
        rows = [r for r in rows if (cache.get_product(r["_KEY"]) or {}).get("PROCESSING_STATUS") == "DONE"]
    elif new_first:
        done = {r["_KEY"] for r in rows if (cache.get_product(r["_KEY"]) or {}).get("PROCESSING_STATUS")}
        rows = [r for r in rows if r["_KEY"] not in done] + [r for r in rows if r["_KEY"] in done]
    return image_search_run.sample_pick(rows, total)


DONE_RX = re.compile(r"\[(\d+)/(\d+)\] BARCODE (\S+) -> ")


def run_search(input_file, keys, out, on_done=None):
    """main.py for exactly these products; on_done(key) right after each product's search."""
    items = out / "products.txt"
    items.write_text("\n".join(keys), encoding="utf-8")
    cmd = [sys.executable, str(ROOT / "src" / "main.py"), "--input", str(input_file),
           "--items-file", str(items), "--all"]
    say(f"Starting the image search for {len(keys)} products - Chrome opens in a few seconds ...")
    proc = subprocess.Popen(cmd, cwd=str(ROOT), stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                            text=True, encoding="utf-8", errors="replace")
    try:
        for line in proc.stdout:
            print(line, end="", flush=True)
            m = DONE_RX.search(line)
            if m and on_done:
                on_done(m.group(3))
        proc.wait()
    finally:
        if proc.poll() is None:
            proc.terminate()
    return proc.returncode


def safe(s, n=50):
    return re.sub(r"[^A-Za-z0-9]+", "_", s).strip("_")[:n]


def overview(results, cache, out):
    """OVERVIEW.xlsx: a photo per row, then the product, its status and every compulsory cell."""
    from openpyxl import Workbook
    from openpyxl.drawing.image import Image as XLImage
    from openpyxl.styles import Alignment, Font, PatternFill
    from PIL import Image as PILImage

    wb = Workbook()
    ws = wb.active
    ws.title = "Products"
    head = ["Photo", "Template", "Barcode", "Item", "Description", "Image status", "Photos saved",
            "Cells filled", "Filled %", "Empty cells", "Filled cells (value  [from])"]
    ws.append(head)
    for c in ws[1]:
        c.font = Font(bold=True, color="FFFFFF")
        c.fill = PatternFill("solid", fgColor="305496")
    widths = [16, 22, 15, 11, 45, 16, 8, 9, 8, 35, 90]
    for i, w in enumerate(widths, 1):
        ws.column_dimensions[ws.cell(1, i).column_letter].width = w
    ok_fill = PatternFill("solid", fgColor="E2EFDA")
    mid_fill = PatternFill("solid", fgColor="FFF2CC")
    bad_fill = PatternFill("solid", fgColor="FCE4D6")
    img_dir = out / "images"
    for r, res in enumerate(results, 2):
        p = res["product"]
        rec = cache.get_product(p["_KEY"]) or {}
        req = required_columns(read_template(res["template"]))
        filled = len(req) - len(res["missing"])
        pct = round(100 * filled / len(req)) if req else 0
        empty = [c["attribute"] for c in req if c["index"] in {m["index"] for m in res["missing"]}] \
            if res["missing"] and isinstance(res["missing"][0], dict) else [str(m) for m in res["missing"]]
        cells = []
        for col in read_template(res["template"])["columns"]:
            v = res["values"].get(col["index"]) or {}
            if v.get("value") and col["kind"] != "fixed":
                opt = "" if col["required"] else " (optional)"
                cells.append(f'{col["attribute"]}{opt}: {str(v["value"])[:80]}  '
                             f'[{v.get("method", "")} | {write_files.where_from(v, p)[:70]}]')
        folder = Path(rec.get("IMAGE_FOLDER") or (Path(config.IMAGES_DIR) / str(p["_KEY"])))
        n_photos = len([f for f in folder.glob("*") if f.is_file()]) if folder.exists() else 0
        ws.append(["", res["template"], str(p.get("BARCODE") or ""), str(p.get("ITEM") or ""), p["ITEM_DESC"],
                   rec.get("VERIFICATION_STATUS", "not searched"), n_photos, f"{filled}/{len(req)}", pct,
                   ", ".join(empty), "\n".join(cells)])
        ws.row_dimensions[r].height = 95
        for c in ws[r]:
            c.alignment = Alignment(wrap_text=True, vertical="top")
        ws.cell(r, 9).fill = ok_fill if pct >= 80 else mid_fill if pct >= 60 else bad_fill
        status = rec.get("VERIFICATION_STATUS", "")
        ws.cell(r, 6).fill = ok_fill if status in ("VERIFIED", "LIKELY_MATCH") else \
            mid_fill if status == "REVIEW_REQUIRED" else bad_fill
        img = rec.get("IMAGE_PATH")
        if img and Path(img).exists():
            # copy the original photo untouched; the sheet gets a small PNG preview of it
            dest = img_dir / safe(res["template"], 40)
            dest.mkdir(parents=True, exist_ok=True)
            shutil.copy2(img, dest / f'{p["_KEY"]}_{safe(p["ITEM_DESC"])}{Path(img).suffix}')
            try:
                im = PILImage.open(img)
                im.thumbnail((115, 115))
                if im.mode not in ("RGB", "RGBA"):
                    im = im.convert("RGBA")
                buf = io.BytesIO()
                im.save(buf, "PNG")
                buf.seek(0)
                xi = XLImage(buf)
                ws.add_image(xi, f"A{r}")
            except Exception as e:                       # a photo the preview can't read
                ws.cell(r, 1, f"(preview failed: {e.__class__.__name__})")
    ws.freeze_panes = "B2"
    ws.auto_filter.ref = ws.dimensions

    # one line per template
    s = wb.create_sheet("By template")
    s.append(["Template", "Products", "Image VERIFIED / LIKELY", "Image REVIEW", "No image",
              "Compulsory cells", "Filled", "Filled %"])
    for c in s[1]:
        c.font = Font(bold=True)
    agg = defaultdict(lambda: Counter())
    for res in results:
        rec = cache.get_product(res["product"]["_KEY"]) or {}
        st_ = rec.get("VERIFICATION_STATUS", "")
        n = len(required_columns(read_template(res["template"])))
        a = agg[res["template"]]
        a["products"] += 1
        a["good"] += st_ in ("VERIFIED", "LIKELY_MATCH")
        a["review"] += st_ == "REVIEW_REQUIRED"
        a["none"] += st_ not in ("VERIFIED", "LIKELY_MATCH", "REVIEW_REQUIRED")
        a["cells"] += n
        a["filled"] += n - len(res["missing"])
    tot = Counter()
    for name, a in sorted(agg.items(), key=lambda kv: -kv[1]["filled"] / max(kv[1]["cells"], 1)):
        s.append([name, a["products"], a["good"], a["review"], a["none"], a["cells"], a["filled"],
                  round(100 * a["filled"] / max(a["cells"], 1), 1)])
        tot.update(a)
    s.append(["ALL", tot["products"], tot["good"], tot["review"], tot["none"], tot["cells"], tot["filled"],
              round(100 * tot["filled"] / max(tot["cells"], 1), 1)])
    for c in s[s.max_row]:
        c.font = Font(bold=True)
    s.column_dimensions["A"].width = 32

    # every filled cell with the file / page it came from and the line that proves it
    e = wb.create_sheet("Evidence")
    e.append(["Barcode", "Description", "Template", "Column", "Compulsory", "Value", "Written", "Method",
              "Source (file / page)", "Evidence (quoted line / fact)"])
    for c in e[1]:
        c.font = Font(bold=True, color="FFFFFF")
        c.fill = PatternFill("solid", fgColor="305496")
    for res in results:
        p = res["product"]
        for col in read_template(res["template"])["columns"]:
            v = res["values"].get(col["index"]) or res["values"].get(str(col["index"]))
            if col["kind"] == "fixed" or (not v and not col["required"]):
                continue
            e.append([str(p.get("BARCODE") or ""), p["ITEM_DESC"], res["template"], col["attribute"],
                      "yes" if col["required"] else "optional", (v or {}).get("value", ""),
                      (v or {}).get("code", ""), (v or {}).get("method", "") or "EMPTY",
                      write_files.where_from(v, p) if v else "", write_files.evidence(v, p) if v else ""])
    for letter, w in zip("ABCDEFGHIJ", (15, 40, 18, 26, 10, 40, 14, 10, 50, 70)):
        e.column_dimensions[letter].width = w
    e.freeze_panes = "A2"
    e.auto_filter.ref = e.dimensions
    path = out / "OVERVIEW.xlsx"
    wb.save(path)
    return path, tot


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--total", type=int, default=100, help="products in the sample (default 100)")
    ap.add_argument("--input", default=str(config.INPUT_FILE))
    ap.add_argument("--no-search", action="store_true", help="no image search: fill from saved data only")
    ap.add_argument("--llm", default=config.TEMPLATE_LLM, help='"local,groq", "local", "groq" or "" (rules only)')
    ap.add_argument("--keys", help="rerun exactly the products listed in this file (e.g. an old products.txt)")
    ap.add_argument("--out", help="results folder (default output\\sample_<date_time>)")
    args = ap.parse_args()

    out = Path(args.out) if args.out else ROOT / "output" / f"sample_{time.strftime('%Y%m%d_%H%M')}"
    out.mkdir(parents=True, exist_ok=True)
    cache = Cache()
    df = read_products(args.input)
    ddf_classify.annotate(df)
    if args.keys:
        want = [k.strip() for k in Path(args.keys).read_text(encoding="utf-8").splitlines() if k.strip()]
        by = {r["_KEY"]: r.to_dict() for _, r in df.iterrows()}
        picked = [by[k] for k in want if k in by]
    else:
        picked = pick(df, cache, args.total, searched_only=args.no_search)
    tc = Counter(p["DDF_TEMPLATE"] for p in picked)
    say(f"\n===== SAMPLE: {len(picked)} products over {len(tc)} templates -> {out} =====")
    t0 = time.time()
    providers = [x for x in args.llm.split(",") if x.strip()]
    by_key = {p["_KEY"]: p for p in picked}
    results, done = [], set()

    def save_all():
        """Rewrite every output file, so they are always up to date while the run goes on."""
        by_t = defaultdict(list)
        for r in results:
            by_t[r["template"]].append(r)
        (out / "templates").mkdir(exist_ok=True)
        for name, rows in by_t.items():
            write_files.write_template(name, rows, out_dir=out / "templates")
        rv = write_files.write_review(results, path=out / "template_review.xlsx")
        try:                                   # the file people open: output\template_review.xlsx
            shutil.copy2(rv, ROOT / "output" / "template_review.xlsx")
        except PermissionError:                # open in Excel right now: next product updates it
            pass
        try:
            return overview(results, cache, out)
        except PermissionError:
            say("  (OVERVIEW.xlsx is open in Excel - it is updated after the next product)")
            return out / "OVERVIEW.xlsx", Counter()

    def fill(key):
        p = by_key.get(key)
        if p is None or key in done:
            return
        done.add(key)
        res = fill_product_template(p, cache, providers)
        results.append(res)
        n = len(required_columns(read_template(res["template"])))
        say(f"  >> template filled [{len(done)}/{len(picked)}] {res['template']}: {p['ITEM_DESC'][:55]} - "
            f"{n - len(res['missing'])}/{n} cells")
        save_all()

    for p in picked:                           # already searched in an earlier run: fill them first
        if (cache.get_product(p["_KEY"]) or {}).get("PROCESSING_STATUS") == "DONE":
            fill(p["_KEY"])
    if not args.no_search:
        code = run_search(args.input, list(by_key), out, on_done=fill)
        if code:
            say(f"(image search ended with code {code} - filling what was found)")
    for p in picked:                           # searched earlier (skipped by main.py) or --no-search
        fill(p["_KEY"])
    path, tot = save_all()
    say(f"\n===== DONE in {(time.time() - t0) / 60:.0f} min: {tot['products']} products, "
        f"{tot['good']} good images, {tot['review']} to review, {tot['none']} without image; "
        f"cells filled {tot['filled']}/{tot['cells']} ({100 * tot['filled'] / max(tot['cells'], 1):.0f}%) =====")
    say(f"Open: {path}")


if __name__ == "__main__":
    main()
