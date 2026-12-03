r"""Safety net for the clean-code rewrite: prove the program still gives the SAME results.

It runs the program's offline parts on a COPY of the cache (your real cache\ and output\ are never
written) and records:
  templates      every filled template cell (value, code, source, method, model, note) per product
  template_files every cell of the written output\templates\*.xlsx and template_review.xlsx
  prompts        every prompt sent to a model, and what was done with each answer
  llm_misses     model questions that had NO saved answer (in a real run they would cost new calls)
  queries        the planned search queries of every product of the input
  ranking        the ranked links of every searched product, rebuilt from the saved searches

No model is called and nothing is searched: model answers come from the saved answers only.

Run from the project root:
  python tools\compare_outputs.py --save      record the snapshot  -> tests\golden\snapshot.json
  python tools\compare_outputs.py             run again and compare with the snapshot (0 differences = same)
  python tools\compare_outputs.py --input <file.xlsx>   another input file (default: the 1000-product file)
"""
import argparse
import json
import shutil
import sqlite3
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "src")]

import config  # noqa: E402

DEFAULT_INPUT = ROOT / "input" / "DDF_1000_Product_Input_Text_Barcodes.xlsx"
SNAPSHOT_FILE = ROOT / "tests" / "golden" / "snapshot.json"
MAX_DIFFERENCES_SHOWN = 40


# ---------------------------------------------------------------- sandbox
def make_sandbox() -> Path:
    """Copy cache.sqlite to a temp folder and point every path the program WRITES to there."""
    sandbox = Path(tempfile.mkdtemp(prefix="compare_outputs_"))
    copy_database(Path(config.DB_PATH), sandbox / "cache.sqlite")
    config.DB_PATH = sandbox / "cache.sqlite"
    config.OUTPUT_DIR = sandbox / "output"
    config.TEMPLATE_OUTPUT_DIR = sandbox / "output" / "templates"
    config.LOG_DIR = sandbox / "output" / "logs"
    config.BRAND_SITE_LEARN = False          # never write learned brand sites into the real data file
    config.BRAND_SITES_PENDING_FILE = sandbox / "brand_sites_to_add.json"
    config.RUN_LOG_DIR = sandbox / "output" / "logs" / "runs"
    config.TEMPLATE_PROMPT_LOG_DIR = sandbox / "output" / "logs" / "prompts"
    return sandbox


def copy_database(source: Path, target: Path):
    """A consistent copy even while the database is in WAL mode."""
    with sqlite3.connect(str(source)) as src, sqlite3.connect(str(target)) as dst:
        src.backup(dst)


# ---------------------------------------------------------------- template filling
def snapshot_templates(input_path, cache) -> dict:
    """Fill every searched product's template exactly as a run does, with the models replaced by
    'saved answers only'. Returns templates / prompts / llm_misses / template_files."""
    from template_filling import fill_product, model_providers, prompt_log

    misses, prompts = [], []

    def no_new_call(provider):
        def ask(prompt, cols):
            misses.append({"provider": provider, "columns": [c["attribute"] for c in cols],
                           "prompt_start": prompt[:200]})
            raise RuntimeError(f"{provider}: no saved answer (snapshot never calls a model)")
        return ask

    model_providers.ask_local = no_new_call("local")
    model_providers.ask_groq = no_new_call("groq")
    model_providers.ask_gemini = no_new_call("gemini")

    def record_prompt(p, tpl, provider, by, prompt, answer, checks, usage=None):
        prompts.append({"key": p["_KEY"], "template": tpl.get("name", ""), "provider": provider, "by": by,
                        "prompt": prompt,
                        "checks": [[attr, json.dumps(ans, ensure_ascii=False, sort_keys=True), verdict]
                                   for attr, ans, verdict in checks]})

    prompt_log.log_prompt = record_prompt

    filled = {}
    original_fill = fill_product.fill_product_template

    def fill_and_keep(p, cache, providers=("local", "groq"), saved_record=None):
        result = original_fill(p, cache, providers, saved_record)
        filled[p["_KEY"]] = result
        return result

    fill_product.fill_product_template = fill_and_keep
    fill_product.fill_all_templates(str(input_path), searched_only=True, cache=cache)

    templates = {}
    for key, result in sorted(filled.items()):
        templates[key] = {
            "template": result["template"],
            "pages": result["pages"],
            "rules_filled": result["rules_filled"],
            "values": {str(index): {k: str(v) for k, v in sorted(value.items())}
                       for index, value in sorted(result["values"].items())},
            "missing": [c["attribute"] for c in result["missing"]],
            "notes": [str(n) for n in result.get("notes", [])],
        }
    return {"templates": templates, "prompts": prompts, "llm_misses": misses,
            "template_files": read_written_workbooks(Path(config.TEMPLATE_OUTPUT_DIR))}


def read_written_workbooks(template_dir: Path) -> dict:
    """Every non-empty cell of the written templates (the review sheet repeats the 'templates' values)."""
    from openpyxl import load_workbook
    files = sorted(template_dir.glob("*.xlsx"))
    out = {}
    for path in files:
        workbook = load_workbook(path, read_only=True, data_only=True)
        for sheet in workbook.worksheets:
            cells = {}
            for row in sheet.iter_rows():
                for cell in row:
                    if cell.value not in (None, "") and hasattr(cell, "coordinate"):
                        cells[cell.coordinate] = str(cell.value)
            out[f"{path.name}!{sheet.title}"] = cells
        workbook.close()
    return out


# ---------------------------------------------------------------- search queries and ranking
def planned_queries(p) -> list:
    """The queries App.process_product plans (CATEGORY_QUERIES_MODE 'primary'), without Ollama."""
    from search_queries import category_search, ddf_classify
    from search_queries.barcode_numbers import search_barcode
    from search_queries.query_list import build_queries
    older_queries = build_queries(p["BARCODE"], p["ITEM_DESC"])
    if config.CATEGORY_QUERIES_MODE != "primary":
        return older_queries
    barcode = search_barcode(p["BARCODE"])
    first = [barcode] if barcode else []
    category_queries = category_search.category_queries(p, first)
    older = [category_search.expand_shorthand(p.get("DDF_CATEGORY") or ddf_classify.OTHER, q) for q in older_queries]
    return category_search.drop_redundant(first + category_queries + older)


def snapshot_search(input_path, cache) -> dict:
    """Queries of every valid product; ranked links of every product with saved searches."""
    from search_queries import ddf_classify
    from storage.read_input import read_products
    from image_search.product_search import App
    from image_search.rank_links import merge_dedupe

    products = read_products(str(input_path))
    ddf_classify.annotate(products, None, cache)
    queries, ranking = {}, {}
    for _, row in products.iterrows():
        p = row.to_dict()
        if not p["_VALID"] or p["_DUP"]:
            continue
        p.setdefault("DDF_CATEGORY", ddf_classify.OTHER)
        product_queries = planned_queries(p)
        queries[p["_KEY"]] = product_queries
        for engine in ("ecosia", "google"):
            found = []
            for query in product_queries:
                found = merge_dedupe(found, cache.get_search(engine, query) or [])
            if found:
                ranking[f'{p["_KEY"]}|{engine}'] = [
                    [r["url"], round(float(r.get("relevance", 0)), 4)] for r in App.rank(p, found)[:20]]
    return {"queries": queries, "ranking": ranking}


# ---------------------------------------------------------------- compare
def take_snapshot(input_path) -> dict:
    from storage.cache import Cache
    sandbox = make_sandbox()
    cache = Cache(Path(config.DB_PATH))
    try:
        snapshot = {"input": Path(input_path).name}
        snapshot.update(snapshot_search(input_path, cache))
        snapshot.update(snapshot_templates(input_path, cache))
        return snapshot
    finally:
        cache.db.close()
        shutil.rmtree(sandbox, ignore_errors=True)


def differences(old, new, path="") -> list:
    """Readable list of every place where the two snapshots differ."""
    if isinstance(old, dict) and isinstance(new, dict):
        out = []
        for key in sorted(set(old) | set(new), key=str):
            where = f"{path}/{key}"
            if key not in new:
                out.append(f"REMOVED  {where}")
            elif key not in old:
                out.append(f"ADDED    {where}: {str(new[key])[:150]}")
            else:
                out += differences(old[key], new[key], where)
        return out
    if isinstance(old, list) and isinstance(new, list) and len(old) == len(new):
        out = []
        for i, (a, b) in enumerate(zip(old, new)):
            out += differences(a, b, f"{path}[{i}]")
        return out
    if old != new:
        return [f"CHANGED  {path}\n           was: {str(old)[:200]}\n           now: {str(new)[:200]}"]
    return []


def summary(snapshot) -> str:
    return (f"{len(snapshot['queries'])} products' queries, {len(snapshot['ranking'])} rankings, "
            f"{len(snapshot['templates'])} filled templates, {len(snapshot['prompts'])} prompts, "
            f"{len(snapshot['llm_misses'])} model questions without a saved answer, "
            f"{len(snapshot['template_files'])} written sheets")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--save", action="store_true", help="record the snapshot (overwrites the old one)")
    parser.add_argument("--input", default=str(DEFAULT_INPUT))
    args = parser.parse_args()
    import logging
    logging.basicConfig(level=logging.WARNING, format="%(levelname)-7s %(message)s")

    snapshot = take_snapshot(args.input)
    print("taken:", summary(snapshot))
    if args.save:
        SNAPSHOT_FILE.parent.mkdir(parents=True, exist_ok=True)
        SNAPSHOT_FILE.write_text(json.dumps(snapshot, ensure_ascii=False, indent=1, sort_keys=True), encoding="utf-8")
        print("saved:", SNAPSHOT_FILE)
        return
    if not SNAPSHOT_FILE.exists():
        sys.exit(f"no snapshot yet - run first:  python tools\\compare_outputs.py --save")
    saved = json.loads(SNAPSHOT_FILE.read_text(encoding="utf-8"))
    found = differences(saved, json.loads(json.dumps(snapshot, ensure_ascii=False, sort_keys=True)))
    for line in found[:MAX_DIFFERENCES_SHOWN]:
        print(line)
    if len(found) > MAX_DIFFERENCES_SHOWN:
        print(f"... and {len(found) - MAX_DIFFERENCES_SHOWN} more")
    print(f"\n{len(found)} difference(s)" + (" - SAME RESULTS" if not found else ""))
    sys.exit(1 if found else 0)


if __name__ == "__main__":
    main()
