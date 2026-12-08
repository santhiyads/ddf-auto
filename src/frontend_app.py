r"""Simple front end: upload a product file, pick templates, run N products per template one by one
(image search -> information pages -> template filling) and see each product's result as it finishes.

Run from the project root:   .venv\Scripts\streamlit run src\frontend_app.py
Ollama must be running for the local model; Chrome opens for the image search (as with main.py)."""
import re
import subprocess
import sys
import time
from collections import defaultdict
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "src")]

import config  # noqa: E402
from search_queries import ddf_classify  # noqa: E402
from template_filling.template_file import read_template, required_columns  # noqa: E402
from template_filling import write_files  # noqa: E402
from storage.cache import Cache  # noqa: E402
from storage.read_input import read_products  # noqa: E402
from template_filling import fill_product  # noqa: E402
from template_filling.fill_product import fill_product_template  # noqa: E402

st.set_page_config(page_title="DDF template filler", page_icon=":material/inventory_2:", layout="wide")

if "results" not in st.session_state:
    st.session_state.results = []          # one dict per filled product, in run order
    st.session_state.outputs = []          # files written by the last run


@st.cache_data(show_spinner="Reading the product file ...")
def load_products(path: str, mtime: float) -> pd.DataFrame:
    df = read_products(path)
    ddf_classify.annotate(df)
    return df


def save_upload(upload) -> Path:
    folder = ROOT / "input" / "uploads"
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / re.sub(r"[^A-Za-z0-9_.-]", "_", upload.name)
    path.write_bytes(upload.getvalue())
    return path


def product_rows(df, key):
    rows = df[df["_KEY"] == key]
    return rows.iloc[0].to_dict() if len(rows) else None


def show_result(res, cache):
    """One product card: image, filled share, every compulsory cell with its source."""
    p, tpl = res["product"], read_template(res["template"])
    req = required_columns(tpl)
    filled = len(req) - len(res["missing"])
    rec = cache.get_product(p["_KEY"]) or {}
    with st.container(border=True):
        st.subheader(p["ITEM_DESC"], anchor=False)
        st.caption(f"Barcode {p.get('BARCODE') or '-'} · item {p.get('ITEM') or '-'} · template {res['template']}")
        left, right = st.columns([1, 3])
        with left:
            img = rec.get("IMAGE_PATH")
            if img and Path(img).exists():
                st.image(img, alt=f"Product photo of {p['ITEM_DESC']}", width="stretch")
            else:
                st.info("No image saved", icon=":material/hide_image:")
            st.metric("Compulsory cells filled", f"{filled} / {len(req)}",
                      help="Red / yellow / green columns of the template")
            st.caption(f"Image: {rec.get('VERIFICATION_STATUS', 'not searched')} · "
                       f"{res.get('pages', 0)} information page(s) · {res.get('seconds', 0)} s")
        with right:
            rows = []
            for col in req:
                v = res["values"].get(col["index"]) or {}
                rows.append({"Column": col["attribute"], "Value": v.get("value", ""),
                             "Written": v.get("code", ""), "From": v.get("method", "") or "EMPTY",
                             "Source": v.get("source", ""), "Page text": v.get("note", "")})
            st.dataframe(pd.DataFrame(rows), hide_index=True, alt=f"Template cells of {p['ITEM_DESC']}",
                         column_config={"Source": st.column_config.LinkColumn("Source", width="medium")})
        if res.get("notes"):
            with st.expander("Notes (pages not used, answers not kept)"):
                for n in res["notes"]:
                    st.text(n)


def say(msg):
    """Also write to the START.bat window, so the run can be followed there."""
    print(msg, flush=True)


def write_outputs(results):
    by_template = defaultdict(list)
    for r in results:
        by_template[r["template"]].append(r)
    files = [write_files.write_template(name, rows) for name, rows in by_template.items()]
    files.append(write_files.write_review(results))
    return [str(f) for f in files]


# ---------------------------------------------------------------- page
st.title("DDF template filler", anchor=False)
st.caption("Upload a product list, pick templates, and fill each product's template one by one: "
           "image search, then the best information pages, then the compulsory columns.")

with st.container(border=True):
    st.markdown("**1. Product file**")
    source = st.segmented_control("Product file", ["Upload a file", "Use input\\ddf_input.xlsx"],
                                  default="Upload a file", label_visibility="collapsed", key="source")
    path = None
    if source == "Upload a file":
        up = st.file_uploader("Excel file (INPUT DATE, ITEM, BARCODE, ITEM_DESC, Template)", type=["xlsx"], key="upload")
        if up is not None:
            path = save_upload(up)
    else:
        path = Path(config.INPUT_FILE)

if path is None:
    st.info("Upload a product file to start.", icon=":material/upload_file:")
    st.stop()

df = load_products(str(path), Path(path).stat().st_mtime)
valid = df[df["_VALID"] & ~df["_DUP"]]
with_tpl = valid[valid["DDF_TEMPLATE"] != ""]
counts = with_tpl.groupby("DDF_TEMPLATE").size().sort_values(ascending=False)

with st.container(horizontal=True):
    st.metric("Products", len(valid))
    st.metric("With a template", len(with_tpl))
    st.metric("Templates", len(counts))
    st.metric("No template (skipped)", len(valid) - len(with_tpl))

with st.container(border=True):
    st.markdown("**2. What to run**")
    mode = st.segmented_control("How to pick products", ["Test sample", "Per template"], default="Test sample",
                                key="mode", help="Test sample: a total number spread evenly over all chosen "
                                                 "templates. Per template: the same number from each template.")
    mode = mode or "Test sample"
    with st.form("run_form", border=False):
        templates = st.multiselect("Templates", list(counts.index), default=list(counts.index),
                                   format_func=lambda t: f"{t} ({counts[t]})", key="templates")
        with st.container(horizontal=True, vertical_alignment="bottom"):
            total, per = 100, 2
            if mode == "Test sample":
                total = st.number_input("Total products", min_value=1, max_value=2000, value=100, key="total",
                                        help="Spread over all chosen templates: every template gets one "
                                             "product before any template gets a second")
            else:
                per = st.number_input("Products from each template", min_value=1, max_value=10, value=2, key="per",
                                      help="2 = two products of every chosen template")
            model_options = ["local", "groq", "gemini-batch", "online"]
            models = st.pills("Models for empty cells", model_options,
                              default=[x.strip() for x in config.TEMPLATE_LLM.split(",") if x.strip() in model_options],
                              selection_mode="multi", key="models")
            online_choice = st.selectbox("Online answers (with evidence)", ["groq", "gemini", "off"],
                                         index=["groq", "gemini", "off"].index(config.ONLINE_ANSWER_PROVIDER),
                                         help="groq = Groq web search (free keys); gemini = Gemini + Google Search "
                                              "(paid key needed); asked every run", key="online")
        with st.expander("Ollama (local model) - used when 'local' is chosen above"):
            with st.container(horizontal=True):
                local_model = st.text_input("Ollama model", value=config.TEMPLATE_LLM_LOCAL_MODEL or "",
                                            help="e.g. qwen2.5:14b - must be installed on that server", key="local_model")
                ollama_url = st.text_input("Ollama server", value=config.TEMPLATE_LLM_LOCAL_URL or config.OLLAMA_URL,
                                           help="this PC: http://localhost:11434; another server: http://<ip>:11434",
                                           key="ollama_url")
        with st.container(horizontal=True, vertical_alignment="bottom"):
            search = st.toggle("Run image search first", value=True,
                               help="Off: fill only from what earlier runs saved (fast, no browser)", key="search")
            new_first = st.toggle("Products not searched yet first", value=True, key="new_first")
            redo = st.toggle("Search again if already done", value=False, key="redo")
        run = st.form_submit_button("Run", type="primary", icon=":material/play_arrow:", key="run")
    st.caption("With the image search a product takes about 2-6 minutes (local model included): "
               "100 products is a few hours. Without it, seconds to a minute per product.")

results_box = st.container()


def pick_products(cache):
    """The exact products of this run, in order."""
    from image_search import run as image_search_run
    rows = [r.to_dict() for _, r in with_tpl[with_tpl["DDF_TEMPLATE"].isin(templates)].iterrows()]
    if new_first:
        done = {k for k in (r["_KEY"] for r in rows) if (cache.get_product(k) or {}).get("PROCESSING_STATUS")}
        rows = [r for r in rows if r["_KEY"] not in done] + [r for r in rows if r["_KEY"] in done]
    if mode == "Per template":
        return image_search_run.per_category_pick(rows, int(per))
    return image_search_run.sample_pick(rows, int(total))


if run and templates:
    st.session_state.results, st.session_state.outputs = [], []
    cache = Cache()
    providers = list(models or [])
    config.ONLINE_ANSWER_PROVIDER = online_choice
    config.TEMPLATE_LLM_LOCAL_MODEL = local_model.strip() or config.TEMPLATE_LLM_LOCAL_MODEL
    config.TEMPLATE_LLM_LOCAL_URL = ollama_url.strip() or None
    picked = pick_products(cache)
    by_key = {p["_KEY"]: p for p in picked}
    if not picked:
        say("NOTHING TO RUN: no products match the chosen templates")
        st.warning("No products match the chosen templates.", icon=":material/warning:")
        st.stop()
    say(f"\n===== RUN STARTED: {len(picked)} product(s) over {len({p['DDF_TEMPLATE'] for p in picked})} template(s) =====")
    status = st.status(f"Running {len(picked)} product(s) over {len({p['DDF_TEMPLATE'] for p in picked})} "
                       f"template(s) ...", expanded=True)
    log_box = status.empty()
    log_lines, filled_keys = [], set()
    t_start = time.time()

    def fill_and_show(p, label):
        status.update(label=label)
        res = fill_product_template(p, cache, providers)
        st.session_state.results.append(res)
        filled_keys.add(p["_KEY"])
        n_req = len(required_columns(read_template(res["template"])))
        say(f"  >> template filled [{len(filled_keys)}/{len(picked)}] {p['ITEM_DESC'][:60]}: "
            f"{n_req - len(res['missing'])}/{n_req} cells")
        try:                                   # output\templates + template_review.xlsx always up to date
            st.session_state.outputs = write_outputs(st.session_state.results)
        except PermissionError:
            say("  (a result file is open in Excel - it is updated after the next product)")
        with results_box:
            show_result(res, cache)

    if search:
        items = ROOT / "input" / "uploads" / f"run_{time.strftime('%Y%m%d_%H%M%S')}.txt"
        items.parent.mkdir(parents=True, exist_ok=True)
        items.write_text("\n".join(by_key), encoding="utf-8")
        cmd = [sys.executable, str(ROOT / "src" / "main.py"), "--input", str(path), "--items-file", str(items), "--all",
               "--online", online_choice,                  # never asked in the child process (no terminal)
               "--llm", ",".join(providers), "--local-model", config.TEMPLATE_LLM_LOCAL_MODEL or "",
               "--ollama-url", config.TEMPLATE_LLM_LOCAL_URL or config.OLLAMA_URL]
        if redo:
            cmd.append("--redo")
        status.update(label="Starting the image search - Chrome opens in a few seconds ...")
        log_box.code("Starting ... (Chrome and the AI model take 20-40 seconds to start)", language=None)
        say("Starting the image search - Chrome opens in a few seconds ...")
        proc = subprocess.Popen(cmd, cwd=str(ROOT), stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                text=True, encoding="utf-8", errors="replace")
        done_rx = re.compile(r"\[(\d+)/(\d+)\] BARCODE (\S+) -> (\S+) / (\S+)")
        try:
            for line in proc.stdout:
                print(line, end="", flush=True)
                log_lines.append(line.rstrip()[:220])
                log_box.code("\n".join(log_lines[-12:]), language=None)
                m = done_rx.search(line)
                if m and m.group(3) in by_key and m.group(3) not in filled_keys:
                    p = by_key[m.group(3)]
                    fill_and_show(p, f"Searched {m.group(1)} of {m.group(2)} - filling {p['ITEM_DESC'][:50]} ...")
            proc.wait()
        finally:
            if proc.poll() is None:            # the page was stopped: stop the search too
                proc.terminate()
        if "Another run is already active" in "\n".join(log_lines):
            status.update(label="Another run is already active - wait for it, then run again", state="error")
        elif proc.returncode:
            say(f"IMAGE SEARCH STOPPED WITH AN ERROR (code {proc.returncode})")
            st.error("The image search stopped with an error. Last lines of its log:\n\n"
                     + "\n".join(log_lines[-20:]), icon=":material/error:")
    # products the search skipped (already done earlier) or a run without search: fill from what is saved
    rest = [p for p in picked if p["_KEY"] not in filled_keys]
    for i, p in enumerate(rest, 1):
        fill_and_show(p, f"Filling {i} of {len(rest)} from saved data: {p['ITEM_DESC'][:50]} ...")
    if st.session_state.results and fill_product.uses_batch(providers):
        status.update(label="Gemini batch / online answers for the cells still empty ...")
        fill_product.finish_group(st.session_state.results, cache, providers)
    if st.session_state.results:
        st.session_state.outputs = write_outputs(st.session_state.results)
        status.update(label=f"Done: {len(st.session_state.results)} product(s) in {time.time() - t_start:.0f} s",
                      state="complete", expanded=False)
        say(f"===== RUN FINISHED: {len(st.session_state.results)} product(s) in {time.time() - t_start:.0f} s - "
            f"download the ZIP on the web page =====")
elif st.session_state.results:
    cache = Cache()
    with results_box:
        for res in st.session_state.results:
            show_result(res, cache)

if st.session_state.outputs:
    with st.container(border=True):
        st.markdown("**3. Download**")
        import io
        import zipfile
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
            for f in st.session_state.outputs:
                if Path(f).exists():
                    z.write(f, Path(f).name)
        st.download_button("All filled templates + review (ZIP)", buf.getvalue(),
                           f"ddf_templates_{time.strftime('%Y%m%d_%H%M')}.zip", mime="application/zip",
                           type="primary", icon=":material/folder_zip:", key="zip")
        with st.expander("Single files"), st.container(horizontal=True):
            for f in st.session_state.outputs:
                fp = Path(f)
                if fp.exists():
                    st.download_button(fp.name, fp.read_bytes(), fp.name, icon=":material/download:",
                                       mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
