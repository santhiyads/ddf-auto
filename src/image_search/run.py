"""A run of the image search (python src\main.py ...): command line, logging, the run lock (one run
at a time), which products to do (select_rows, --sample / --per-category), the retry passes, the
report and the templates at the end."""
import argparse
import atexit
import logging
import os
import sys
import json
import time
from collections import Counter
from datetime import datetime
from pathlib import Path
import config
from search_queries import brand_site_learning
from image_search.brand_sites import BrandSiteResting
from storage.cache import Cache
from storage.read_input import read_products
from storage.report import empty_record, write_report
from image_search.download_image import product_name
from search_queries.item_shorthand import category_of
from search_queries import ddf_classify
from search_queries.item_description import brand_of, model_codes, product_desc
from image_search.product_search import App
from image_search.results import COMPLETE, TEMPLATES_ONLY_REPLACES, StopRun, settle_result, skip_product

log = logging.getLogger("main")


def setup_logging():
    """Terminal + daily log (logs/run_YYYYMMDD.log, appended) + one complete log per run
    (logs/runs/run_YYYYMMDD_HHMMSS.log) holding everything the terminal shows, including
    crashes outside the per-product error handling."""
    config.LOG_DIR.mkdir(parents=True, exist_ok=True)
    run_dir = config.RUN_LOG_DIR
    run_dir.mkdir(parents=True, exist_ok=True)
    run_log = run_dir / f"run_{datetime.now():%Y%m%d_%H%M%S}.log"
    fmt = "%(asctime)s %(levelname)-7s %(name)s: %(message)s"
    logging.basicConfig(level=logging.INFO, format=fmt, handlers=[
        logging.FileHandler(config.LOG_DIR / f"run_{datetime.now():%Y%m%d}.log", encoding="utf-8"),
        logging.FileHandler(run_log, encoding="utf-8"),
        logging.StreamHandler()])

    def log_uncaught(exc_type, exc, tb):
        if issubclass(exc_type, KeyboardInterrupt):
            return sys.__excepthook__(exc_type, exc, tb)
        log.critical("Uncaught error - run stopped", exc_info=(exc_type, exc, tb))
    sys.excepthook = log_uncaught
    log.info("Run started: %s | full log of this run: %s", " ".join(sys.argv), run_log)


def _pid_alive(pid: int) -> bool:
    """Is process `pid` running? (Windows: OpenProcess + exit code; never signals the process -
    os.kill(pid, 0) would TERMINATE it on Windows.)"""
    if pid <= 0:
        return False
    if os.name == "nt":
        import ctypes
        k32 = ctypes.windll.kernel32
        h = k32.OpenProcess(0x1000, False, pid)          # PROCESS_QUERY_LIMITED_INFORMATION
        if not h:
            return False
        code = ctypes.c_ulong()
        ok = k32.GetExitCodeProcess(h, ctypes.byref(code))
        # Windows reuses process numbers: a lock left by a stopped run once pointed at an Edge window
        # (2026-12-04) - only a running PYTHON process holds the lock
        name = ctypes.create_unicode_buffer(1024)
        size = ctypes.c_ulong(1024)
        got = k32.QueryFullProcessImageNameW(h, 0, name, ctypes.byref(size))
        k32.CloseHandle(h)
        if got and "python" not in name.value.lower():
            return False
        return bool(ok) and code.value == 259            # STILL_ACTIVE
    try:
        os.kill(pid, 0)
        return True
    except OSError:
        return False


def acquire_run_lock() -> bool:
    """Only one pipeline run at a time: two runs share one Chrome profile (each kills the
    other's Chrome) and one Ollama (timeouts). Lock file = PID; a stale lock is taken over."""
    lock = config.RUN_LOCK_FILE
    lock.parent.mkdir(parents=True, exist_ok=True)
    for _ in range(2):          # second try only after removing a stale lock
        try:                    # atomic: exactly one process can create the file (O_EXCL)
            fd = os.open(str(lock), os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        except FileExistsError:
            try:
                other = int(lock.read_text(encoding="utf-8").split()[0])
            except (ValueError, IndexError, OSError):
                other = 0       # empty / half-written: the other run is still creating it
                time.sleep(0.5)
                try:
                    other = int(lock.read_text(encoding="utf-8").split()[0])
                except (ValueError, IndexError, OSError):
                    other = 0
            if other == os.getpid():
                break
            if _pid_alive(other):
                log.error("Another run is already active (process %d, lock %s). Stop it first, or wait "
                          "for it to finish - two runs at once break each other.", other, lock)
                return False
            log.info("stale run lock of process %d removed", other)
            try:
                lock.unlink()
            except FileNotFoundError:
                pass
            continue
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(f"{os.getpid()} {datetime.now().isoformat(timespec='seconds')}")
        break
    else:
        log.error("Could not take the run lock %s (another run took it at the same moment).", lock)
        return False

    def release():
        try:
            if lock.exists() and lock.read_text(encoding="utf-8").split()[0] == str(os.getpid()):
                lock.unlink()
        except OSError:
            pass
    atexit.register(release)
    return True


def redo_pass_start(fresh=False):
    """Start time of the one-time --redo-unverified pass (created on first use, kept until
    deleted), so restarting the same command continues the pass instead of starting over."""
    f = config.REDO_PASS_FILE
    if f.exists() and not fresh:
        try:
            return float(json.loads(f.read_text(encoding="utf-8"))["started"])
        except Exception:
            pass
    started = time.time()
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps({"started": started,
                             "started_at": datetime.fromtimestamp(started).isoformat(timespec="seconds")}),
                 encoding="utf-8")
    return started


def select_rows(df, args):
    rows = df[df["_VALID"] & ~df["_DUP"]]
    if (config.ONLY_WITH_TEMPLATE and not getattr(args, "all", False)
            and not getattr(args, "item", None)            # --item: the product asked for, template or not
            and "DDF_TEMPLATE" in rows.columns):            # also inputs without a Template column
        rows = rows[rows["DDF_TEMPLATE"] != ""]   # no DDF template file: NO_TEMPLATE in the report
    if getattr(args, "brand_sites_only", False):
        rows = rows[[brand_of(d) in config.BRAND_SITEMAPS for d in rows["ITEM_DESC"]]]
    if args.item:
        rows = rows[(rows["ITEM"] == args.item) | (rows["BARCODE"] == args.item)]
    if getattr(args, "brand", None):
        brands = {b.strip().upper() for b in args.brand.split(",")}
        rows = rows[[brand_of(d) in brands for d in rows["ITEM_DESC"]]]
    if getattr(args, "items_file", None):          # an exact list (the front end's test sample)
        keys = {ln.strip() for ln in Path(args.items_file).read_text(encoding="utf-8").splitlines() if ln.strip()}
        rows = rows[rows["_KEY"].isin(keys) | rows["BARCODE"].isin(keys)]
    if getattr(args, "template", None) and "DDF_TEMPLATE" in rows.columns:
        wanted = {x.strip().lower() for x in args.template.split(";") if x.strip()}
        rows = rows[rows["DDF_TEMPLATE"].str.lower().isin(wanted)]
    if getattr(args, "category", None):
        wanted = {c.strip().lower() for c in args.category.split(";" if ";" in args.category else ",")}
        ddf = rows["DDF_CATEGORY"].str.lower() if "DDF_CATEGORY" in rows.columns else None
        rows = rows[[category_of(d) in wanted or (ddf is not None and ddf.loc[i] in wanted)
                     for i, d in zip(rows.index, rows["ITEM_DESC"])]]
    return rows          # --limit is applied after skipping finished products (main loop)


def _ident(p, group):
    codes = model_codes(p["ITEM_DESC"])
    return group, codes[0] if codes else " ".join(product_desc(p["ITEM_DESC"]).split()[:5])


def sample_pick(rows, total):
    """A test sample of `total` products spread over ALL templates: round-robin, biggest template
    first, so every template gets one product before any template gets a second; different
    products only (not 5 sizes of the same item)."""
    from collections import OrderedDict
    groups = OrderedDict()
    for p in rows:
        groups.setdefault(p.get("DDF_TEMPLATE") or category_of(p["ITEM_DESC"]), []).append(p)
    order = sorted(groups, key=lambda g: -len(groups[g]))
    queues = {g: iter(groups[g]) for g in order}
    out, seen = [], set()
    while len(out) < total and queues:
        for g in list(order):
            if len(out) >= total:
                break
            q = queues.get(g)
            if q is None:
                continue
            for p in q:
                ident = _ident(p, g)
                if ident not in seen:
                    seen.add(ident)
                    out.append(p)
                    break
            else:
                queues.pop(g)
                order.remove(g)
    return out


def per_category_pick(todo_rows, n, by_brand=False):
    """--per-category N: N unfinished products of every DDF template (old rule category when the
    input has no Template column; every brand with --brand), different products (not 5 sizes of
    the same Lacoste polo): one per model code / name."""
    out, count, seen = [], Counter(), set()
    for p in todo_rows:
        cat = (brand_of(p["ITEM_DESC"]) if by_brand
               else p.get("DDF_TEMPLATE") or category_of(p["ITEM_DESC"]))
        codes = model_codes(p["ITEM_DESC"])
        ident = (cat, codes[0] if codes else " ".join(product_desc(p["ITEM_DESC"]).split()[:5]))
        if count[cat] >= n or ident in seen:
            continue
        seen.add(ident)
        count[cat] += 1
        out.append(p)
    log.info("per-category selection: %s", dict(count))
    return out


_queue = {"queue": None}            # the run's Gemini batch queue (TEMPLATE_LLM '...,gemini-batch')


def batch_queue(cache, filled):
    """The products waiting for their group call; after each call the template files are written."""
    if _queue["queue"] is None:
        from template_filling import batch_fill, fill_product

        def write_files(results):
            for result in results:                # after the group steps: the web app shows these values
                fill_product.save_result(cache, result, config.RESULT_RUN_ID)
            if config.TEMPLATE_WRITE_EACH_PRODUCT:
                fill_product.write_templates_so_far(filled)
        _queue["queue"] = batch_fill.BatchQueue(cache, on_done=write_files)
    return _queue["queue"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", default=str(config.INPUT_FILE))
    ap.add_argument("--item", help="process only this ITEM or BARCODE")
    ap.add_argument("--limit", type=int, help="process only the first N unprocessed products")
    ap.add_argument("--template", help='only these DDF templates, separated by ";", e.g. "Watches;Wine"')
    ap.add_argument("--items-file", help="only the products listed in this text file (one barcode / ITEM key per line)")
    ap.add_argument("--category", help='only these categories: rule categories, e.g. cosmetics,game '
                    '(src/search_queries/item_shorthand.py), or DDF categories separated by ";", e.g. '
                    '"Wine;Jewellery" (data/search_quries.py)')
    ap.add_argument("--brand", help='only these brands as written in ITEM_DESC, e.g. "E LAUDER,CLINIQUE"')
    ap.add_argument("--per-category", type=int,
                    help="test run: N unfinished, different products of every category")
    ap.add_argument("--search-only", action="store_true",
                    help="only run Ecosia/Google searches and save to cache (no images/LLM)")
    ap.add_argument("--report-only", action="store_true", help="just rebuild the Excel report")
    ap.add_argument("--templates-only", action="store_true",
                    help="search links + information pages + templates only; no photo is opened or saved")
    ap.add_argument("--redo", action="store_true", help="ignore saved state for selected items")
    ap.add_argument("--redo-unverified", action="store_true",
                    help="one-time pass: run again every product that is not VERIFIED; restarting "
                         "the same command resumes the pass (delete cache\\redo_unverified_pass.json "
                         "to begin a new pass)")
    ap.add_argument("--all", action="store_true",
                    help="also products without a DDF template file (config.ONLY_WITH_TEMPLATE skips them)")
    ap.add_argument("--brand-sites-only", action="store_true",
                    help="only brands in BRAND_SITEMAPS, only via their websites: no Chrome, no "
                         "Ecosia/Google; products not found there stay open for a normal run")
    ap.add_argument("--online", choices=("groq", "gemini", "off"),
                    help="online answers with evidence for the template cells still empty (asked when not given)")
    ap.add_argument("--llm", help='template models of this run, e.g. "groq,online" or "local,groq,online" '
                                  "(default config.TEMPLATE_LLM)")
    ap.add_argument("--local-model", help="Ollama model for template filling, e.g. qwen2.5:14b")
    ap.add_argument("--ollama-url", help="Ollama server for template filling, e.g. http://192.168.1.20:11434")
    ap.add_argument("--run-id", default="", help="the web app's run: filled results are kept for it in the cache")
    args = ap.parse_args()
    setup_logging()
    if args.llm is not None:
        config.TEMPLATE_LLM = args.llm
    if args.local_model:
        config.TEMPLATE_LLM_LOCAL_MODEL = args.local_model
    if args.ollama_url:
        config.TEMPLATE_LLM_LOCAL_URL = args.ollama_url
    config.RESULT_RUN_ID = args.run_id
    if args.templates_only:
        config.TEMPLATES_ONLY = True
    if config.TEMPLATES_ONLY:
        log.info("TEMPLATES ONLY: search links, information pages and templates - no photos this run")
    from template_filling import online_answer
    online_answer.choose_provider(args.online)

    df = read_products(args.input)
    cache = Cache()
    ddf_classify.annotate(df, None, cache)        # rules + cached Ollama answers; new LLM calls per product
    log.info("DDF categories: %s", dict(Counter(df["CATEGORY_SOURCE"])))
    log.info("DDF templates: %d of %d products have a template file%s", int((df["DDF_TEMPLATE"] != "").sum()),
             len(df), "" if not config.ONLY_WITH_TEMPLATE or args.all
             else " - the others are skipped (NO_TEMPLATE; --all runs them)")
    if args.report_only:
        write_report(df, cache)
        return
    if not acquire_run_lock():
        return

    redo_since = redo_pass_start() if args.redo_unverified else None
    if redo_since:
        log.info("One-time redo pass (started %s): every product that is not VERIFIED runs again; "
                 "products finished during this pass are skipped",
                 datetime.fromtimestamp(redo_since).strftime("%Y-%m-%d %H:%M"))
    app = App(need_browser=not args.brand_sites_only,
              need_llm=not (args.search_only or config.TEMPLATES_ONLY))   # no photo check: no vision model
    done = 0
    run_t0, summary, interrupted = time.time(), Counter(), False
    filled = {}                           # product key -> template result filled during this run
    try:
        for _, row in df[~df["_VALID"]].iterrows():
            if row["_KEY"] and not cache.get_product(row["_KEY"]):
                cache.put_product(row["_KEY"], empty_record("SKIPPED_MISSING_DATA", reason="missing data"))
        passes = 1 if (args.search_only or args.brand_sites_only or config.TEMPLATES_ONLY) else 1 + config.RETRY_PASSES
        this_run = set()                  # products processed in pass 0 (retry passes use only these)
        for pass_no in range(passes):     # later passes retry SEARCH_FAILED / ERROR
            todo = []
            for _, row in select_rows(df, args).iterrows():
                st = cache.get_product(row["_KEY"])
                if pass_no == 0:
                    if not args.redo and skip_product(st, cache.product_time(row["_KEY"]), redo_since,
                                                      templates_only=config.TEMPLATES_ONLY):
                        continue
                elif row["_KEY"] not in this_run or (st and st["PROCESSING_STATUS"] in COMPLETE | {"LINK_ONLY"}):
                    continue
                todo.append(row.to_dict())
                if args.limit and len(todo) >= args.limit and not args.per_category:
                    break
            if args.per_category:
                todo = per_category_pick(todo, args.per_category, by_brand=bool(args.brand)) if pass_no == 0 else \
                    [t for t in todo if t["_KEY"] in picked]
                if pass_no == 0:
                    picked = {t["_KEY"] for t in todo}
            if pass_no == 0:
                this_run = {t["_KEY"] for t in todo}
            if pass_no and not todo:
                break
            if pass_no and app.engines_all_resting():
                if not config.UNATTENDED:
                    raise StopRun("both engines resting before retry pass")
                app.wait_for_engine()          # a retry pass is useless while both rest
            log.info("%s%d products to process",
                     f"Retry pass {pass_no}: " if pass_no else "", len(todo))
            for i, p in enumerate(todo, 1):
                t0 = time.time()
                # progress: which product of how many, how long so far, about how long is left
                spent = (t0 - run_t0) / 60
                left = (spent / done * (len(todo) - i + 1)) if done else 0
                log.info("########## [%d/%d] RUNNING  %s | %s | %.0f%% done | %.1f min so far%s",
                         i, len(todo), p["_KEY"], str(p.get("ITEM_DESC", ""))[:60],
                         (i - 1) * 100 / len(todo), spent,
                         f" | about {left / 60:.1f} h left" if left >= 90 else
                         (f" | about {left:.0f} min left" if done else ""))
                prior = cache.get_product(p["_KEY"])      # earlier result (kept on a temporary failure)
                try:
                    while True:
                        try:
                            if args.search_only:
                                q, ranked, states = app.get_ranked(p)
                                if app.engines_all_resting() and not ranked:
                                    raise StopRun("both engines blocked")
                                log.info("BARCODE %s queries=%r states=%s", p["_KEY"], q, states)
                                for r in ranked[:10]:
                                    log.info("  %.2f %s %s", r["relevance"], r["engine"], r["url"])
                                rec = None
                            elif config.TEMPLATES_ONLY:
                                rec = app.links_only(p)
                                if prior and prior.get("PROCESSING_STATUS") not in TEMPLATES_ONLY_REPLACES:
                                    rec = {**prior, "_KEPT": True}   # an earlier photo result stays as it is
                            else:
                                rec = app.process_product(p, brand_only=args.brand_sites_only)
                                if rec is None:
                                    log.info("[%d/%d] BARCODE %s -> not on brand site; left for "
                                             "the normal run", i, len(todo), p["_KEY"])
                            break
                        except StopRun:
                            if not config.UNATTENDED:
                                raise
                            app.wait_for_engine()          # then retry this same product
                        except BrandSiteResting as e:      # --brand-sites-only: wait, then retry
                            if not config.UNATTENDED:
                                raise StopRun(str(e))
                            log.warning("%s - sleeping, then continuing automatically.", e)
                            while time.time() < e.until:
                                time.sleep(min(60, max(1, e.until - time.time())))
                    if rec is None:
                        continue
                except StopRun:
                    raise
                except Exception as e:
                    log.exception("BARCODE %s failed", p["_KEY"])
                    rec = empty_record("ERROR", reason=f"{type(e).__name__}: {e}"[:500])
                rec = settle_result(p["_KEY"], rec, prior, product_name(p))
                if (config.INFO_COLLECT and p.get("DDF_TEMPLATE") and not args.search_only
                        and (rec.get("LINKS") or config.INFO_PAGE_FINDER != "off")):
                    # no link (search blocked / nothing found): the page finder still looks (user 2026-12-14)
                    try:                          # best information pages of this product (plain HTTP)
                        from template_filling.info_pages import collect_information_pages
                        collect_information_pages(p, {**(prior or {}), **rec}, app.cache, app=app)
                    except Exception as e:
                        log.warning("  info collection failed: %s", e)
                if p.get("CATEGORY_SOURCE") == "llm":   # Ollama placed it: show it in the report
                    m = df["_KEY"] == p["_KEY"]
                    df.loc[m, "DDF_CATEGORY"], df.loc[m, "CATEGORY_SOURCE"] = p["DDF_CATEGORY"], "llm"
                if not rec.get("_KEPT"):          # kept earlier result: unchanged, so it is retried later
                    app.cache.put_product(p["_KEY"], rec)
                if (config.TEMPLATE_FILL_AFTER_RUN and not args.search_only
                        and rec.get("PROCESSING_STATUS") in config.TEMPLATE_FILL_STATUSES and p.get("DDF_TEMPLATE")):
                    try:                          # template values now (model answers cached), so the
                        from template_filling import fill_product   # files written at the end are quick
                        from template_filling import gap_search
                        providers = [x.strip() for x in config.TEMPLATE_LLM.split(",") if x.strip()]
                        filled[p["_KEY"]] = fill_product.fill_product_template(p, app.cache, providers, rec)
                        # compulsory cells still empty: search again for them (brand site first)
                        filled[p["_KEY"]] = gap_search.fill_gaps_by_search(p, app, rec, filled[p["_KEY"]], providers)
                        fill_product.save_result(app.cache, filled[p["_KEY"]], config.RESULT_RUN_ID)
                        if fill_product.uses_batch(providers):
                            # what is still empty waits for the group call (one Gemini call per
                            # TEMPLATE_BATCH_SIZE products); the files are written after each call
                            batch_queue(app.cache, filled).add(filled[p["_KEY"]])
                        elif config.TEMPLATE_WRITE_EACH_PRODUCT:
                            # the template file grows product by product (a stopped run keeps them)
                            fill_product.write_templates_so_far(filled, p["DDF_TEMPLATE"])
                    except Exception as e:
                        log.warning("  template filling failed for this product: %s", e)
                done += 1
                summary[f'{rec["PROCESSING_STATUS"]} / {rec["VERIFICATION_STATUS"]}'] += 1
                log.info("[%d/%d] BARCODE %s -> %s / %s in %.1fs  (finished %d of %d, %.0f%%)", i, len(todo),
                         p["_KEY"], rec["PROCESSING_STATUS"], rec["VERIFICATION_STATUS"], time.time() - t0,
                         i, len(todo), i * 100 / len(todo))
                if done % config.REPORT_EVERY == 0:
                    write_report(df, cache)
    except StopRun as e:
        log.error("STOPPED: %s Nothing is solved automatically - rerun later to resume.", e)
    except KeyboardInterrupt:
        log.warning("Interrupted - progress is saved; rerun to resume.")
        interrupted = True
    finally:
        if not args.search_only:
            write_report(df, cache)
        brand_site_learning.flush_pending()       # brand sites that waited for the Excel file
        app.close()
        mins = (time.time() - run_t0) / 60
        log.info("=== RUN SUMMARY: %d product(s) finished in %.1f min (%.1f min per product)",
                 done, mins, mins / done if done else 0)
        for k, n in summary.most_common():
            log.info("    %-40s %d", k, n)
        log.info("    report: %s | images: %s", config.OUTPUT_FILE, config.IMAGES_DIR)
    # templates of every searched product, next to the images (output\templates). The model
    # answers are cached, so products filled in an earlier run cost nothing again.
    # Also after Ctrl+C (the usual way a long run ends): values were filled per product above,
    # so this mostly reuses cached answers. A second Ctrl+C skips it.
    if config.TEMPLATE_FILL_AFTER_RUN and not args.search_only and not args.brand_sites_only:
        later = r"python src\fill_templates.py --searched-only"
        try:
            from template_filling.fill_product import fill_all_templates
            if _queue["queue"] is not None:      # the last products waiting for their Gemini call
                _queue["queue"].flush()
            log.info("=== writing the DDF templates of the searched products%s ...",
                     " (Ctrl+C again to skip)" if interrupted else "")
            # products filled during this run are reused as they are (no second fill / model call)
            fill_all_templates(args.input, searched_only=True, cache=cache, prefilled=filled)
            log.info("    templates: %s", config.TEMPLATE_OUTPUT_DIR)
        except KeyboardInterrupt:
            log.warning("Templates skipped - write them later with: %s", later)
        except Exception as e:
            log.exception("template filling failed (images and report are saved): %s - run later: %s", e, later)
