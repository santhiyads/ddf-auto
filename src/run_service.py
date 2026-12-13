r"""One run of the app (image search -> information pages -> template filling), shared by the front ends:
the web app (src/web_api.py) and the Streamlit page (src/frontend_app.py).

    read_product_file(path)      the input rows with their DDF template
    file_summary(df)             products / with a template / per template counts
    save_upload(name, data)      an uploaded file -> input/uploads/<safe name>
    pick_products(...)           the exact products of a run, in order
    search_command(...)          the main.py command of the image search (--online always given)
    write_outputs(results)       output/templates/<T>.xlsx + template_review.xlsx
    result_card(result, cache)   one product's result as plain data (for the web page)
    RunJob                       one run in a background thread: start / stop / snapshot"""
import re
import subprocess
import sys
import threading
import time
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT / "src") not in sys.path:
    sys.path[:0] = [str(ROOT), str(ROOT / "src")]

import config  # noqa: E402
from search_queries import ddf_classify  # noqa: E402
from storage.read_input import read_products  # noqa: E402
from template_filling import fill_product, write_files  # noqa: E402
from template_filling.template_file import read_template, required_columns  # noqa: E402

UPLOAD_DIR = ROOT / "input" / "uploads"
MODEL_OPTIONS = ["local", "gemini", "groq", "gemini-batch", "online"]
ONLINE_OPTIONS = ["groq", "gemini", "off"]
# main.py prints one line per finished product: '[3/10] BARCODE 4064092408409 -> FOUND / VERIFIED in 41.2s'
SEARCH_DONE = re.compile(r"\[(\d+)/(\d+)\] BARCODE (\S+) -> (\S+) / (\S+)")
LOG_LINES_KEPT = 300


# ---------------------------------------------------------------- the product file
def read_product_file(path):
    df = read_products(str(path))
    ddf_classify.annotate(df)
    return df


def file_summary(df) -> dict:
    valid = df[df["_VALID"] & ~df["_DUP"]]
    with_template = valid[valid["DDF_TEMPLATE"] != ""]
    counts = with_template.groupby("DDF_TEMPLATE").size().sort_values(ascending=False)
    return {"products": int(len(valid)), "with_template": int(len(with_template)),
            "no_template": int(len(valid) - len(with_template)),
            "templates": [{"name": str(name), "count": int(n)} for name, n in counts.items()]}


def save_upload(name, data: bytes) -> Path:
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    safe = re.sub(r"[^A-Za-z0-9_.-]", "_", Path(str(name or "upload.xlsx")).name) or "upload.xlsx"
    path = UPLOAD_DIR / safe
    path.write_bytes(data)
    return path


def pick_products(df, cache, templates, mode="sample", total=100, per=2, new_first=True) -> list:
    """The exact products of this run, in order. mode 'sample': `total` products spread over the
    templates (each template one before any gets a second); 'per_template': `per` from each."""
    from image_search import run as image_search_run
    valid = df[df["_VALID"] & ~df["_DUP"] & (df["DDF_TEMPLATE"] != "")]
    rows = [r.to_dict() for _, r in valid[valid["DDF_TEMPLATE"].isin(list(templates))].iterrows()]
    if new_first:
        done = {r["_KEY"] for r in rows if (cache.get_product(r["_KEY"]) or {}).get("PROCESSING_STATUS")}
        rows = [r for r in rows if r["_KEY"] not in done] + [r for r in rows if r["_KEY"] in done]
    if mode == "per_template":
        return image_search_run.per_category_pick(rows, int(per))
    return image_search_run.sample_pick(rows, int(total))


def search_command(input_path, items_path, providers, online, local_model, ollama_url, redo=False,
                   run_id="") -> list:
    """main.py searches AND fills each product (with the template search, which needs its browser, and the
    group steps); --run-id keeps every filled result in the cache, so the server never fills it again."""
    cmd = [sys.executable, str(ROOT / "src" / "main.py"), "--input", str(input_path), "--items-file", str(items_path),
           "--all", "--online", online,                    # never asked in the child process (no terminal)
           "--llm", ",".join(providers), "--local-model", local_model or "", "--ollama-url", ollama_url or "",
           "--run-id", run_id]
    return cmd + (["--redo"] if redo else [])


def write_outputs(results) -> list:
    by_template = defaultdict(list)
    for r in results:
        by_template[r["template"]].append(r)
    files = [write_files.write_template(name, rows) for name, rows in by_template.items()]
    files.append(write_files.write_review(results))
    return [str(f) for f in files]


def result_card(result, cache) -> dict:
    """A product's result as plain data: identity, image, compulsory cells with their sources, notes."""
    p = result["product"]
    required = required_columns(read_template(result["template"]))
    record = cache.get_product(p["_KEY"]) or {}
    cells = []
    for column in required:
        v = result["values"].get(column["index"]) or {}
        cells.append({"column": column["attribute"], "value": str(v.get("value", "")), "written": str(v.get("code", "")),
                      "method": v.get("method", "") or "EMPTY", "source": str(v.get("source", "")),
                      "note": str(v.get("note", ""))})
    image = record.get("IMAGE_PATH") or ""
    return {"key": str(p["_KEY"]), "item": str(p.get("ITEM") or ""), "barcode": str(p.get("BARCODE") or ""),
            "description": str(p.get("ITEM_DESC") or ""), "template": result["template"],
            "required": len(required), "filled": len(required) - len(result["missing"]),
            "image_status": record.get("VERIFICATION_STATUS") or "not searched",
            "has_image": bool(image and Path(image).exists()), "pages": int(result.get("pages") or 0),
            "seconds": float(result.get("seconds") or 0), "cells": cells,
            "notes": [str(n) for n in result.get("notes") or []]}


def image_path_of(key, cache):
    """The product's saved photo, only when it lies inside the output images folder."""
    path = (cache.get_product(key) or {}).get("IMAGE_PATH")
    if not path:
        return None
    path = Path(path).resolve()
    root = Path(config.IMAGES_DIR).resolve()
    return path if path.is_file() and path.is_relative_to(root) else None


# ---------------------------------------------------------------- one run in the background
class RunJob:
    """One run at a time, in a thread: it goes on when the browser is closed, and the page reads
    snapshot() to follow it. stop() ends the image search and the filling."""

    def __init__(self):
        self._lock = threading.Lock()
        self._thread = None
        self._process = None
        self._stop = threading.Event()
        self.state = self._empty_state()

    @staticmethod
    def _empty_state() -> dict:
        return {"status": "idle", "label": "", "picked": 0, "searched": 0, "filled": 0, "log": [],
                "results": [], "outputs": [], "started": None, "finished": None, "error": ""}

    def is_running(self) -> bool:
        return self._thread is not None and self._thread.is_alive()

    def start(self, options: dict):
        """options: input_path, templates, mode, total, per, models, online, local_model, ollama_url,
        search, new_first, redo. Raises RuntimeError when a run is already going."""
        with self._lock:
            if self.is_running():
                raise RuntimeError("A run is already active - wait for it or stop it")
            self.state = self._empty_state()
            self.state.update(status="running", label="Preparing the run ...", started=time.time())
            self._stop.clear()
            self._thread = threading.Thread(target=self._run, args=(dict(options),), daemon=True)
            self._thread.start()

    def stop(self):
        self._stop.set()
        process = self._process
        if process is not None and process.poll() is None:
            process.terminate()
        self._say("Stop requested")

    def snapshot(self) -> dict:
        with self._lock:
            state = dict(self.state)
            state["log"] = list(state["log"][-60:])
            state["results"] = list(state["results"])
            state["outputs"] = list(state["outputs"])
        return state

    # ---- internals
    def _say(self, line):
        print(line, flush=True)                    # the START_WEB.bat window shows the run too
        with self._lock:
            self.state["log"].append(str(line).rstrip()[:240])
            del self.state["log"][:-LOG_LINES_KEPT]

    def _set(self, **kw):
        with self._lock:
            self.state.update(kw)

    def _run(self, options):
        from storage.cache import Cache
        cache = Cache()                            # sqlite: one connection per thread
        results = []
        fill_product.start_run()                   # Groq keys / counters and prompt files start fresh
        run_id = time.strftime("web_%Y%m%d_%H%M%S")
        try:
            providers = [m for m in options.get("models") or [] if m in MODEL_OPTIONS]
            config.ONLINE_ANSWER_PROVIDER = options.get("online") or "off"
            config.TEMPLATE_LLM_LOCAL_MODEL = (options.get("local_model") or "").strip() or config.TEMPLATE_LLM_LOCAL_MODEL
            config.TEMPLATE_LLM_LOCAL_URL = (options.get("ollama_url") or "").strip() or None
            df = read_product_file(options["input_path"])
            picked = pick_products(df, cache, options.get("templates") or [], options.get("mode", "sample"),
                                   options.get("total", 100), options.get("per", 2), options.get("new_first", True))
            if not picked:
                self._set(status="error", error="No products match the chosen templates", finished=time.time())
                return
            by_key = {p["_KEY"]: p for p in picked}
            self._set(picked=len(picked))
            self._say(f"===== RUN STARTED: {len(picked)} product(s) over "
                      f"{len({p['DDF_TEMPLATE'] for p in picked})} template(s) =====")
            filled, filled_here = set(), []        # filled_here: filled by this server (not by main.py)

            def add(p, result, how):
                results.append(result)
                filled.add(p["_KEY"])
                card = result_card(result, cache)
                with self._lock:
                    self.state["results"].append(card)
                    self.state["filled"] = len(filled)
                self._say(f"  >> template {how} [{len(filled)}/{len(picked)}] {p['ITEM_DESC'][:60]}: "
                          f"{card['filled']}/{card['required']} cells")
                if len(results) % config.WEB_WRITE_EVERY == 0:
                    self._write(results)

            def fill(p, label):
                self._set(label=label)
                saved = fill_product.load_result(cache, p, run_id)      # filled by main.py in this run
                if saved is not None:
                    add(p, saved, "filled")
                    return
                result = fill_product.fill_product_template(p, cache, providers)
                filled_here.append(result)
                add(p, result, "filled from saved data")

            if options.get("search", True):
                self._search(options, providers, by_key, filled, fill, run_id)
                # main.py ran the group steps (online answers, marketing): show their values
                results[:] = [fill_product.load_result(cache, r["product"], run_id) or r for r in results]
            for i, p in enumerate([p for p in picked if p["_KEY"] not in filled], 1):
                if self._stop.is_set():
                    break
                fill(p, f"Filling from saved data: {p['ITEM_DESC'][:50]} ...")
            if filled_here and not self._stop.is_set() and fill_product.uses_batch(providers):
                self._set(label="Group steps: Gemini batch / online answers / product marketing ...")
                fill_product.finish_group(filled_here, cache, providers)     # only products main.py did not fill
            for r in results:                      # nothing of the product found: no values shown or written
                write_files.clear_if_nothing_found(r)
            with self._lock:
                self.state["results"] = [result_card(r, cache) for r in results]
            if results:
                self._write(results)
            stopped = self._stop.is_set()
            self._set(status="stopped" if stopped else ("error" if self.state["error"] else "finished"),
                      label=("Stopped" if stopped else f"Done: {len(results)} product(s)"), finished=time.time())
            self._say(f"===== RUN {'STOPPED' if stopped else 'FINISHED'}: {len(results)} product(s) =====")
        except Exception as e:                     # the page shows it; the values so far are kept
            self._say(f"RUN FAILED: {e}")
            self._set(status="error", error=str(e), label="The run failed", finished=time.time())

    def _write(self, results):
        try:
            self._set(outputs=write_outputs(results))
        except PermissionError:
            self._say("  (a result file is open in Excel - it is written again later)")

    def _search(self, options, providers, by_key, filled, fill, run_id):
        """The image search (main.py) as a child process; each product is filled as soon as it is searched."""
        items = UPLOAD_DIR / f"run_{time.strftime('%Y%m%d_%H%M%S')}.txt"
        items.parent.mkdir(parents=True, exist_ok=True)
        items.write_text("\n".join(by_key), encoding="utf-8")
        cmd = search_command(options["input_path"], items, providers, config.ONLINE_ANSWER_PROVIDER,
                             config.TEMPLATE_LLM_LOCAL_MODEL, config.TEMPLATE_LLM_LOCAL_URL or config.OLLAMA_URL,
                             options.get("redo", False), run_id)
        self._set(label="Starting the image search - Chrome opens in a few seconds ...")
        self._process = subprocess.Popen(cmd, cwd=str(ROOT), stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                         text=True, encoding="utf-8", errors="replace")
        lines = []
        try:
            for line in self._process.stdout:
                lines.append(line)
                self._say(line)
                m = SEARCH_DONE.search(line)
                if m:
                    self._set(searched=int(m.group(1)))
                if m and m.group(3) in by_key and m.group(3) not in filled and not self._stop.is_set():
                    p = by_key[m.group(3)]
                    fill(p, f"Searched {m.group(1)} of {m.group(2)} - filling {p['ITEM_DESC'][:50]} ...")
            self._process.wait()
        finally:
            if self._process.poll() is None:
                self._process.terminate()
        text = "".join(lines[-200:])
        if "Another run is already active" in text:
            self._set(error="Another run is already active (a terminal run?) - wait for it, then run again")
        elif self._process.returncode and not self._stop.is_set():
            self._set(error=f"The image search stopped with an error (code {self._process.returncode})")
        self._process = None
