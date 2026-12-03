"""Product image retrieval. Run from the project root:  python src\\main.py --help"""
import argparse
import atexit
import csv
import logging
import os
import random
import re
import sys
import json
import time
from collections import Counter
from datetime import datetime
from pathlib import Path
from urllib.parse import urlparse

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import config  # noqa: E402
from nopecha_client import NoPechaClient  # noqa: E402
from brand_sites import BrandSiteResting, BrandSites  # noqa: E402
from cache_manager import Cache  # noqa: E402
from excel_reader import read_products  # noqa: E402
from excel_writer import empty_record, write_report  # noqa: E402
from image_downloader import (DownloadError, download_best, product_name,  # noqa: E402
                              remove_product_images, same_picture, save_final,
                              saved_form)
from image_extractor import (extract_candidates, extract_gallery, fetch_page,  # noqa: E402
                             image_base, image_rank, page_evidence, product_link_on_listing)
from image_verifier import (STATUS_RANK, OllamaVerifier, VerificationResult,  # noqa: E402
                            size_guard, variant_guard)
from local_llm import OllamaVision  # noqa: E402
from search_queries.item_shorthand import category_of  # noqa: E402
from search_queries import category_search, ddf_classify  # noqa: E402
from search_queries.barcode_numbers import search_barcode
from search_queries.item_description import brand_of, model_codes, product_desc, size_info, size_label, variant_info
from search_queries.query_list import build_queries, site_queries
from result_extractor import is_listing_url, is_sufficient, merge_dedupe, normalize_url, rank_results  # noqa: E402
from search_base import SearchBlocked  # noqa: E402
from page_reader import read_page  # noqa: E402
from url_validator import UrlValidator  # noqa: E402

log = logging.getLogger("main")
COMPLETE = {"DONE", "NO_SEARCH_RESULTS", "NO_IMAGE_CANDIDATES", "NO_MATCH", "SKIPPED_MISSING_DATA"}


class StopRun(Exception):
    pass


def setup_logging():
    """Terminal + daily log (logs/run_YYYYMMDD.log, appended) + one complete log per run
    (logs/runs/run_YYYYMMDD_HHMMSS.log) holding everything the terminal shows, including
    crashes outside the per-product error handling."""
    config.LOG_DIR.mkdir(parents=True, exist_ok=True)
    run_dir = getattr(config, "RUN_LOG_DIR", config.LOG_DIR / "runs")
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


def log_timing(item, engine, seconds, state):
    new = not config.TIMING_CSV.exists()
    with open(config.TIMING_CSV, "a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if new:
            w.writerow(["timestamp", "item", "step", "seconds", "state"])
        w.writerow([datetime.now().isoformat(timespec="seconds"), item, engine, round(seconds, 2), state])


class App:
    def __init__(self, need_browser=True, need_llm=True):
        self.nopecha = NoPechaClient()
        self.cache = Cache()
        self.session = self.ecosia = self.google = None
        
        if need_browser:
            from browser_session import BrowserSession
            from ecosia_search import EcosiaSearch
            from google_search import GoogleSearch
            self.session = BrowserSession()
            self.session.start()
            self.ecosia, self.google = EcosiaSearch(self.session), GoogleSearch(self.session)
        llm = OllamaVision() if need_llm else None
        self.verifier = OllamaVerifier(llm, self.cache) if need_llm else None
        llm_ok = bool(self.verifier and self.verifier.available())
        if self.verifier and not llm_ok:
            log.error("Local vision model unavailable. Candidates will be REVIEW_REQUIRED at best, "
                      "never VERIFIED. Start Ollama and run: ollama pull %s", config.OLLAMA_MODEL)
        self.llm = llm if llm_ok else None          # text call: DDF category of unplaced products
        self.url_validator = UrlValidator(llm if llm_ok else None, self.cache)
        self.brand_sites = BrandSites()

    def close(self):
        if self.session:
            self.session.close()

    # ---------- search with cache, timing and safe failure
    def search(self, engine_name, query, item):
        engine = self.ecosia if engine_name == "ecosia" else self.google
        cached = self.cache.get_search(engine_name, query)
        if cached:                      # empty results are never trusted from the cache
            log_timing(item, engine_name, 0, "cache")
            log.info("  [%s] search %r: %d results from cache (no live search)", engine_name,
                     query, len(cached))
            return cached, "cache"
        if engine.blocked:
            log.info("  [%s] search %r skipped: engine resting after a robot check until %s",
                     engine_name, query, time.strftime("%H:%M", time.localtime(engine.cooldown_until)))
            return [], "blocked"
        log.info("  [%s] search %r: starting live search", engine_name, query)
        t0 = time.time()
        try:
            self.pace()
            results = engine.search(query)
            if results:
                self.cache.put_search(engine_name, query, results)
                engine.note_success()
                state = "ok"
            elif getattr(engine, "last_none", False):
                state = "none"          # the engine said 'no results': a real answer, not a failure
            else:
                state = "empty"         # not cached: may be a page we could not read; retried later
        except SearchBlocked:
            results, state = [], "blocked"
        except Exception as e:
            log.error("[%s] search failed for %s: %s", engine_name, item, e)
            results, state = [], "error"
        dt = time.time() - t0
        log_timing(item, engine_name, dt, state)
        log.info("[%s] %s: %d results in %.1fs (%s)", engine_name, item, len(results), dt, state)
        return results, state

    def pace(self):
        """Random pause before every live search, plus a longer break every LONG_BREAK_EVERY."""
        self.live_searches = getattr(self, "live_searches", 0) + 1
        if self.live_searches % config.LONG_BREAK_EVERY == 0:
            secs = random.uniform(*config.LONG_BREAK_SECONDS)
            log.info("  taking a longer break: %.0f s after %d live searches", secs, self.live_searches)
            time.sleep(secs)
        secs = random.uniform(*config.SEARCH_DELAY)
        log.info("  waiting %.1f s before the search (SEARCH_DELAY)", secs)
        self.session.pause((secs, secs))

    def engines_all_resting(self):
        return self.ecosia.blocked and self.google.blocked

    def wait_for_engine(self):
        """Both engines are resting after robot checks: sleep until the first one may be tried
        again (unattended mode). Ctrl+C is safe - progress is saved."""
        until = min(self.ecosia.cooldown_until, self.google.cooldown_until)
        log.warning("Both engines resting - sleeping until %s, then continuing automatically.",
                    time.strftime("%Y-%m-%d %H:%M", time.localtime(until)))
        while time.time() < until:
            time.sleep(min(60, max(1, until - time.time())))

    def get_ranked(self, p, engine="ecosia", queries=None, max_queries=None):
        """One engine: queries in order (barcode, brand+model, site:<trusted>) until the results
        are sufficient. Returns (queries used, ranked, states). Google is not called here: it is
        only used by process_product when Ecosia's final answer is not good enough."""
        key = p["_KEY"]
        queries = list(queries or build_queries(p["BARCODE"], p["ITEM_DESC"]))[:max_queries]
        found, states, used, ranked = [], {}, [], []
        for q in queries:          # a resting engine still answers from the search cache
            res, st = self.search(engine, q, key)
            states[f"{engine}:{q}"] = st
            used.append(q if engine == "ecosia" else f"{engine}:{q}")
            found = merge_dedupe(found, res)
            ranked = self.rank(p, found)     # kept: the last one is the final ranking
            if is_sufficient(ranked):
                if len(used) < len(queries):
                    log.info("  [%s] results good enough - skipping %d remaining search(es)",
                             engine, len(queries) - len(used))
                break
        log.info("  [%s] %d unique link(s) collected; top ranked:", engine, len(ranked))
        for i, r in enumerate(ranked[:10], 1):
            log.info("    %2d. %.2f %s%s %s", i, r["relevance"], "TRUSTED " if r.get("is_trusted") else "",
                     r.get("engine", ""), r["url"][:110])
        return used or queries, ranked, states

    @staticmethod
    def rank(p, found):
        """rank_results + the category's section-7 rules (data/CATEGORY_SEARCH_RULES.py):
        results that break them are pushed to the bottom."""
        return category_search.apply_exclusions(rank_results(found, p["BARCODE"], p["ITEM_DESC"]), p)

    @staticmethod
    def rec_rank(rec):
        """Same ordering scan_pages uses to pick the best image; None if no image was saved."""
        if not rec or rec.get("PROCESSING_STATUS") != "DONE":
            return None
        return (STATUS_RANK.get(rec["VERIFICATION_STATUS"], 0), bool(rec.get("_VARIANT_OK", True)),
                bool(rec.get("_SIZE_OK", True)), rec.get("LOW_RES") != "YES",
                float(rec.get("MATCH_SCORE") or 0), int(rec.get("WIDTH") or 0) * int(rec.get("HEIGHT") or 0))

    @staticmethod
    def join_links(*lists):
        out = []
        for lst in lists:
            for lk in lst or []:
                out.append({**lk, "RANK": len(out) + 1})
        return out

    # ---------- DDF category + category-prompt search queries (Ollama, cached)
    def ddf_category(self, p):
        """The product's DDF category; Ollama is asked only when the rules found none."""
        if p.get("CATEGORY_SOURCE") in (None, "", "other") and getattr(self, "llm", None):
            cat, src = ddf_classify.classify(p.get("Template", ""), p["ITEM_DESC"], self.llm, self.cache)
            p["DDF_CATEGORY"], p["CATEGORY_SOURCE"] = cat, src
        p.setdefault("DDF_CATEGORY", ddf_classify.OTHER)
        return p["DDF_CATEGORY"]

    def ddf_queries(self, p, existing):
        """Queries the program writes from the product's DDF category, minus those planned."""
        if getattr(config, "CATEGORY_QUERIES_MODE", "primary") == "off":
            return []
        self.ddf_category(p)
        out = category_search.category_queries(p, existing)
        log.info("  category queries (%s): %s", p["DDF_CATEGORY"], out or "none")
        return out

    # ---------- full product pipeline
    def process_product(self, p, brand_only=False):
        """1) brand website by model code (no search engine);  2) Ecosia/Google if that gives
        no image. With brand_only, step 2 is skipped and None is returned when the brand site
        gives nothing - the product stays unprocessed for a later normal run."""
        t0 = time.time()
        brand_links = []
        try:
            hits = self.brand_sites.lookup(p) if getattr(self, "brand_sites", None) else []
        except BrandSiteResting as e:
            if brand_only:
                raise
            log.info("  %s - using search engines instead", e)
            hits = []
        if hits:
            ranked = [{**h, "rank": i} for i, h in enumerate(hits, 1)]
            queries = [f'brandsite ({h["match"]} match): {h["url"]}' for h in hits]
            rec = self.scan_pages(p, t0, queries, ranked, {"brandsite": "ok"}, url_check=False)
            if rec["PROCESSING_STATUS"] == "DONE":
                return rec
            brand_links = rec.get("LINKS", [])
            if brand_only:
                log.info("  brand site gave no usable image - left for the search-engine run")
                return None
            log.info("  brand site gave no usable image - falling back to search engines")
        elif brand_only:
            return None

        # ---- 2) Ecosia: full pass (search -> pages -> images -> verification)
        all_queries = build_queries(p["BARCODE"], p["ITEM_DESC"])
        mode = getattr(config, "CATEGORY_QUERIES_MODE", "primary")
        if mode == "primary":
            # 1. barcode  2. the category's rule-based queries  3. older queries not yet planned
            bc = search_barcode(p["BARCODE"])
            first = [bc] if bc else []
            cat_qs = self.ddf_queries(p, first)
            # older queries that add nothing (all their words already planned) are dropped
            older = [category_search.expand_shorthand(p.get("DDF_CATEGORY") or ddf_classify.OTHER, q) for q in all_queries]
            all_queries = category_search.drop_redundant(first + cat_qs + older)
        elif mode == "always":
            all_queries = all_queries + self.ddf_queries(p, all_queries)
        si = size_info(p["ITEM_DESC"])
        vi = variant_info(p["ITEM_DESC"])
        log.info("=== BARCODE %s | %s | DDF category: %s (%s) | rules: %s | size: %s | variant: %s | "
                 "searches planned: %s",
                 p["_KEY"], p["ITEM_DESC"], self.ddf_category(p), p.get("CATEGORY_SOURCE", "-"),
                 category_of(p["ITEM_DESC"]),
                 (f'{si["count"]} x ' if si and si.get("count") else "") + size_label(si) if si else "-",
                 "/".join(vi["required"]) if vi else "-", all_queries)
        q1, ranked1, states1, rec = self.ecosia_step_by_step(p, t0, all_queries)
        if rec and rec["VERIFICATION_STATUS"] in config.GOOD_ENOUGH_STATUSES:
            rec["LINKS"] = self.join_links(brand_links, rec.get("LINKS"))
            return rec

        # ---- 2b) Ecosia again with the category queries (exact / variant / official / image /
        # fallback, written by the program from the DDF category; only now: the barcode and
        # model-code queries were not good enough). New pages only; an image is kept only if it
        # beats Ecosia's first answer.
        llm_qs = self.ddf_queries(p, all_queries) if mode == "fallback" else []
        if llm_qs:
            all_queries = all_queries + llm_qs
            qL, rankedL, statesL = self.get_ranked(p, "ecosia", llm_qs)
            seen1 = {normalize_url(r["url"]) for r in ranked1}
            newL = [r for r in rankedL if normalize_url(r["url"]) not in seen1]
            recL = (self.scan_pages(p, t0, q1 + qL, newL, {**states1, **statesL}, url_check=True,
                                    must_beat=self.rec_rank(rec)) if newL else None)
            q1, ranked1, states1 = q1 + qL, ranked1 + newL, {**states1, **statesL}
            if recL and (rec is None or recL["PROCESSING_STATUS"] == "DONE"):
                recL["LINKS"] = self.join_links((rec or {}).get("LINKS"), recL.get("LINKS"))
                rec = recL
            elif recL and rec:
                rec["LINKS"] = self.join_links(rec.get("LINKS"), recL.get("LINKS"))
            if rec and rec["VERIFICATION_STATUS"] in config.GOOD_ENOUGH_STATUSES:
                rec["LINKS"] = self.join_links(brand_links, rec.get("LINKS"))
                return rec

        # ---- 3) Google, only because Ecosia's answer is not good enough
        why = (f'{rec["PROCESSING_STATUS"]}/{rec["VERIFICATION_STATUS"]}' if rec else "no results")
        log.info("  Ecosia answer not good enough (%s) - trying Google", why)
        q2, ranked2, states2 = self.get_ranked(p, "google", all_queries, config.GOOGLE_MAX_QUERIES)
        seen = {normalize_url(r["url"]) for r in ranked1}
        new = [r for r in ranked2 if normalize_url(r["url"]) not in seen]   # pages not opened yet
        states = {**states1, **states2}
        rec2 = (self.scan_pages(p, t0, q1 + q2, new, states, url_check=True,
                                must_beat=self.rec_rank(rec)) if new else None)

        # ---- 4) second chance for a REVIEW / LIKELY / missing image: the searches that were
        # skipped (Ecosia stopped early, Google got only GOOGLE_MAX_QUERIES), new pages only,
        # kept only if better than what is already saved
        best = rec2 if rec2 and rec2["PROCESSING_STATUS"] == "DONE" else (
            rec if rec and rec["PROCESSING_STATUS"] == "DONE" else None)
        if getattr(config, "REVIEW_RESCUE", True) and (best is None or best["VERIFICATION_STATUS"] != "VERIFIED"):
            opened = seen | {normalize_url(r["url"]) for r in ranked2}
            rec3 = self.rescue(p, t0, all_queries, q1 + q2, opened, best, states)
            if rec3 and rec3["PROCESSING_STATUS"] == "DONE":
                rec3["LINKS"] = self.join_links(brand_links, (rec or {}).get("LINKS"),
                                                (rec2 or {}).get("LINKS"), rec3.get("LINKS"))
                return rec3

        if rec2 and rec2["PROCESSING_STATUS"] == "DONE":            # Google gave a better image
            rec2["LINKS"] = self.join_links(brand_links, (rec or {}).get("LINKS"), rec2.get("LINKS"))
            return rec2
        google_links = (rec2 or {}).get("LINKS")

        if rec and rec["PROCESSING_STATUS"] == "DONE":              # keep Ecosia's image
            if not new:
                rec["MATCH_REASON"] = (rec["MATCH_REASON"] + " | Google: " + (
                    "no new pages" if ranked2 else f"no results ({', '.join(sorted(set(states2.values())))})"))[:900]
            rec["LINKS"] = self.join_links(brand_links, rec.get("LINKS"), google_links)
            return rec

        # ---- no image from either engine
        if not ranked1 and not ranked2 and self.engines_all_resting():
            raise StopRun("Both Ecosia and Google show CAPTCHA/access restrictions.")
        search_incomplete = any(s in ("blocked", "error", "empty") for s in states.values())
        if search_incomplete:
            out = empty_record("SEARCH_FAILED", reason=f"no good image yet; search states: {states}")
        elif rec:
            out = rec                                  # NO_MATCH / NO_IMAGE_CANDIDATES from Ecosia
        elif rec2 and rec2["PROCESSING_STATUS"] != "NOT_BETTER":
            out = rec2
        else:
            out = empty_record("NO_SEARCH_RESULTS", reason="no results from Ecosia/Google")
        out["LINKS"] = self.join_links(brand_links, (rec or {}).get("LINKS"), google_links)
        return out

    def ecosia_step_by_step(self, p, t0, queries):
        """Ecosia one query at a time, in plan order (barcode first): search -> open the new
        pages -> check the images. Stops as soon as the answer is good enough (VERIFIED); only
        then is the next query searched. A blocked / failing Ecosia ends the loop (Google next).
        Queries not run here stay for the second-chance pass. Page, vision and judge budgets are
        shared by all steps, so one product never gets more checks than a single pass.
        Returns (queries run, ranked links, search states, best record or None)."""
        limit = getattr(config, "ECOSIA_MAX_QUERIES", 6)
        used, found, ranked, states, links = [], [], [], {}, {}
        total = getattr(config, "ECOSIA_MAX_PAGES", 12)
        rec, opened = None, set()
        # free_after_vision: when the vision budget is used up, later pages still get the free
        # checks (barcode / code in the image name) - a later query may bring the proven page
        budget = {"total_pages": total, "step_pages": getattr(config, "ECOSIA_PAGES_PER_QUERY", 3),
                  "free_after_vision": True}
        for n, q in enumerate(queries[:limit], 1):
            qx, rk, sx = self.get_ranked(p, "ecosia", [q])
            used += qx
            states.update(sx)
            found = merge_dedupe(found, rk)
            ranked = self.rank(p, found)
            st = next(iter(sx.values()), "")
            new = [r for r in ranked if normalize_url(r["url"]) not in opened]
            if new and budget.get("pages", 0) < total:
                r = self.scan_pages(p, t0, list(used), new, dict(states), url_check=True,
                                    must_beat=self.rec_rank(rec), budget=budget)
                for lk in r.get("LINKS") or []:       # newest outcome of each link wins
                    links[lk["URL"]] = lk
                    if not str(lk.get("OUTCOME", "")).startswith("not opened"):
                        opened.add(normalize_url(lk["URL"]))
                if r["PROCESSING_STATUS"] == "DONE" or rec is None or rec["PROCESSING_STATUS"] != "DONE":
                    if r["PROCESSING_STATUS"] != "NOT_BETTER":
                        rec = r
            if rec and rec["VERIFICATION_STATUS"] in config.GOOD_ENOUGH_STATUSES:
                left = len(queries) - n
                if left:
                    log.info("  [ecosia] %s after query %d - skipping %d remaining search(es)",
                             rec["VERIFICATION_STATUS"], n, left)
                break
            if st in ("blocked", "error"):
                log.info("  [ecosia] search %s - moving on to Google", st)
                break
            if budget.get("pages", 0) >= total:
                log.info("  [ecosia] page budget used (ECOSIA_MAX_PAGES) - no more Ecosia searches")
                break
            log.info("  [ecosia] query %d gave no %s answer - next query", n,
                     "/".join(config.GOOD_ENOUGH_STATUSES))
        if rec is not None:
            rec["LINKS"] = sorted(links.values(), key=lambda x: x["RANK"])
            rec["LINKS"] = self.join_links(rec["LINKS"])
        return used, ranked, states, rec

    def rescue(self, p, t0, all_queries, used, opened, best, states):
        """Extra searches for a product that is only REVIEW / LIKELY / not found: the queries
        each engine has not run yet (at most RESCUE_MAX_SEARCHES live or cached searches), then
        only pages not opened before. Returns a record (DONE only when better than `best`)."""
        budget = getattr(config, "RESCUE_MAX_SEARCHES", 3)
        # trusted shops of this brand (site: search) - only here, only for a product still
        # without a good image; the normal flow keeps MAX_SITE_QUERIES (0 = off)
        sites = site_queries(p["BARCODE"], p["ITEM_DESC"], getattr(config, "RESCUE_SITE_QUERIES", 1))
        cand = list(all_queries) + [q for q in sites if q not in all_queries]
        left = {"ecosia": [q for q in cand if q not in used],
                "google": [q for q in cand if f"google:{q}" not in used]}
        for engine in left:                     # trusted-shop searches first: most likely to help
            left[engine].sort(key=lambda q: 0 if " site:" in q else 1)
        if budget <= 0 or not (left["ecosia"] or left["google"]):
            return None
        log.info("  second chance (%s): %d more search(es) not run yet",
                 best["VERIFICATION_STATUS"] if best else "no image",
                 min(budget, len(left["ecosia"]) + len(left["google"])))
        found, qs, st = [], [], {}
        for engine in ("ecosia", "google"):
            take = left[engine][:budget]
            if not take:
                continue
            qx, rk, sx = self.get_ranked(p, engine, take)
            budget -= len(sx)
            qs += qx
            st.update(sx)
            found = merge_dedupe(found, rk)
            if budget <= 0:
                break
        new = [r for r in self.rank(p, found)
               if normalize_url(r["url"]) not in opened]
        if not new:
            log.info("  second chance: no new pages")
            return None
        return self.scan_pages(p, t0, list(used) + qs, new, {**states, **st}, url_check=True,
                               must_beat=self.rec_rank(best))

    def scan_pages(self, p, t0, queries, ranked, states, url_check=True, must_beat=None, budget=None):
        """Open the ranked pages, pick the best image, save it + the gallery. Returns a record.
        must_beat: rank of an image already saved for this product; if the best image here is
        not better, nothing is saved and the record has PROCESSING_STATUS 'NOT_BETTER'.
        budget: dict shared by several calls (Ecosia step by step) - pages opened, vision checks
        ('tried'), judge calls and extra pages count across all of them. None = this call only."""
        budget = {} if budget is None else budget
        key = p["_KEY"]
        search_incomplete = any(s in ("blocked", "error", "empty") for s in states.values())

        # every collected link + what happened to it (report sheet "Links")
        links = {r["url"]: {"RANK": i, "URL": r["url"], "TITLE": r.get("title", "")[:200],
                            "ENGINE": r.get("engine", ""), "SCORE": r["relevance"],
                            "TRUSTED": "YES" if r.get("is_trusted") else "",
                            "LLM_VERDICT": "", "OUTCOME": "not opened (lower rank)", "DETAIL": ""}
                 for i, r in enumerate(ranked, 1)}
        for r in ranked:
            if r["relevance"] <= 0:
                links[r["url"]]["OUTCOME"] = "dropped: junk site / no relevance"
        if url_check:
            ranked = self.url_validator.check(p, ranked)
        else:                                   # found by exact code in the brand's sitemap
            self.url_validator.last_rejected = []
        for r in ranked + self.url_validator.last_rejected:
            uc = r.get("url_check")
            if uc and r["url"] in links:
                links[r["url"]]["LLM_VERDICT"] = (
                    f'{"OK" if uc["is_product_page"] and uc["same_product"] else "NO"} '
                    f'{uc["confidence"]}: {uc["reason"]}')
        for r in self.url_validator.last_rejected:
            links[r["url"]]["OUTCOME"] = "dropped: rejected by Ollama URL check"

        def finish(rec, winner_url=None):
            budget.update(tried=tried, judged=judged, extra=extra_pages)
            if winner_url in links:
                links[winner_url]["OUTCOME"] = "WINNER (images taken from this page)"
            rec["LINKS"] = sorted(links.values(), key=lambda x: x["RANK"])
            return rec

        best, any_candidate, best_html = None, False, None
        tried, judged, extra_pages = budget.get("tried", 0), budget.get("judged", 0), budget.get("extra", 0)
        min_rel = getattr(config, "OPEN_MIN_RELEVANCE", 0.0)
        openable = []
        for r in ranked:
            if r["relevance"] <= 0 or r["relevance"] < min_rel:
                continue
            host = urlparse(r["url"]).netloc.lower().removeprefix("www.")
            if self.cache.get_page(r["url"]) is None and self.cache.host_skipped(host):
                # site kept refusing / timing out: skip it without using a page slot
                if r["url"] in links:
                    links[r["url"]]["OUTCOME"] = "skipped: site keeps refusing / timing out"
                continue
            openable.append(r)
        total = budget.get("total_pages", config.MAX_PAGES_PER_PRODUCT)
        pages = openable[:max(0, min(budget.get("step_pages", total), total - budget.get("pages", 0)))]
        budget["pages"] = budget.get("pages", 0) + len(pages)
        for r in ranked:
            if 0 < r["relevance"] < min_rel and r["url"] in links:
                links[r["url"]]["OUTCOME"] = f"not opened (score below {min_rel})"
        log.info("  %d result(s) ranked, opening %d page(s) with score >= %.2f", len(ranked),
                 len(pages), min_rel)
        for n, res in enumerate(pages, 1):
            lk = links.get(res["url"], {})
            log.info("  page %d/%d (score %.2f, %s): %s", n, len(pages), res["relevance"],
                     res.get("engine", ""), res["url"][:120])
            html = fetch_page(res["url"], self.cache)
            if not html:
                why = getattr(fetch_page, "last_reason", "") or "blocked / not HTML / error"
                lk["OUTCOME"] = f"page could not be fetched ({why})"
                log.info("    page could not be fetched (%s) - next page", why)
                continue
            evidence = page_evidence(html, p["BARCODE"], p["ITEM_DESC"], res["url"])
            lk["OUTCOME"] = "opened"
            lk["DETAIL"] = (f'barcode on page: {"yes" if evidence["barcode_match"] else "no"}; '
                            f'model code: {"yes" if evidence["model_match"] else "no"}; '
                            f'brand: {"yes" if evidence["brand_match"] else "no"}'
                            + (f'; size: {"yes" if evidence["size_match"] else "OTHER " + str(evidence["sizes_seen"]) if evidence["size_conflict"] else "not shown"}'
                               if size_info(p["ITEM_DESC"]) else "")
                            + (f'; variant: {"yes" if evidence["variant_match"] else ("OTHER " + "/".join(evidence["variant_conflict"]) + ", ") if evidence["variant_conflict"] else ""}'
                               f'{"" if evidence["variant_match"] else "MISSING " + "/".join(evidence["variant_missing"])}'
                               if variant_info(p["ITEM_DESC"]) else ""))
            log.info("    page evidence: %s; product cards: %d%s", lk["DETAIL"], evidence["product_cards"],
                     f' (rule "{evidence["card_rule"]}": {len(evidence["card_images"])} image(s) tied to this product)'
                     if evidence["card_rule"] else "")
            if evidence["model_match"] is False and not evidence["barcode_match"] \
                    and res.get("engine") != "brandsite":
                # the product has a model code, but this page shows neither it nor the barcode:
                # not the exact product - no downloads, no vision calls on it
                lk["OUTCOME"] = "opened: not this product (no barcode / model code on page)"
                log.info("    skipped: page shows neither the barcode nor the model code - not this product")
                continue
            page_best = None
            if res.get("engine") == "brandsite":
                # brand pages carry menus/banners/editorial images: only product-tied images
                # (structured product images, zoom, or the product code in the file name)
                cands = extract_gallery(html, res["url"], p["BARCODE"], p["ITEM_DESC"],
                                        strict=res.get("match") == "style")
            else:
                cands = extract_candidates(html, res["url"], p["BARCODE"], p["ITEM_DESC"])
            log.info("    %d image candidate(s) on this page", len(cands))
            lk["IMAGES_FOUND"] = len(cands)          # report: images the page offered
            # ---- page ceiling (free): can an AI call still change the result on this page?
            # another variant / only another size / the shop's barcode is not ours / a listing
            # page -> nothing here can be better than REVIEW: no page reader, no judge, no vision
            other_variant = bool(evidence.get("variant_conflict")) and not evidence["barcode_match"]
            other_size = bool(evidence.get("size_conflict")) and not evidence["barcode_match"]
            other_year = bool(evidence.get("year_conflict")) and not evidence["barcode_match"]
            ceiling_review = (other_variant or other_size or other_year or bool(evidence.get("foreign_gtin"))
                              or bool(res.get("is_listing")))
            if ceiling_review:
                why = ("another variant" if other_variant else "another size" if other_size else
                       f"another vintage ({'/'.join(evidence['year_conflict'])})" if other_year else
                       "another barcode" if evidence.get("foreign_gtin") else "listing page")
                # only hard proof (barcode / model code on the page AND in the image) can still
                # VERIFY here; everything else is capped at REVIEW
                log.info("    %s: no AI on this page - only code-proven images can be VERIFIED, others at most REVIEW", why)
            # ---- regex rank of every image (free): pack shots of our product first, badges last
            for c in cands:
                c["rank"] = image_rank(c, p["BARCODE"], p["ITEM_DESC"])
            if res.get("engine") != "brandsite":     # brand galleries keep their own order
                cands = sorted(cands, key=lambda c: -c["rank"])
            # Ollama page reader: the page shows no barcode / model code, so the free checks can't
            # prove it - the text model reads the page summary + numbered image list once
            reader, min_rc = None, getattr(config, "PAGE_READER_MIN_CONF", 70)
            if (cands and not ceiling_review and not evidence["barcode_match"]
                    and not evidence["model_match"]
                    and p.get("_reads", 0) < getattr(config, "PAGE_READER_MAX_PER_PRODUCT", 2)):
                p["_reads"] = p.get("_reads", 0) + 1
                reader = read_page(getattr(self.verifier, "llm", None), self.cache, p, html, res["url"], cands)
                if reader:
                    lk["DETAIL"] += (f'; page reader: {"same" if reader["same"] else "OTHER"} product '
                                     f'(conf {reader["conf"]:.0f}, size {reader["size_ok"]})')
                    if not reader["same"] and reader["conf"] >= min_rc:
                        lk["OUTCOME"] = f'opened: page reader says another product ({reader["reason"]})'
                        log.info("    skipped: page reader says this page is another product")
                        continue
                    if reader["same"] and reader["conf"] >= min_rc and reader["images"]:
                        # cross-check with regex: a pick must look like the product by its own
                        # name/alt (rank >= 1, structured shop images count) - '0692-crop-square'
                        # (a gift box) is not taken on the reader's word alone
                        picked = [cands[n - 1] for n in reader["images"] if cands[n - 1]["rank"] >= 1]
                        cands = picked + [c for c in cands if c not in picked]
                        reader["picked"] = {c["url"] for c in picked}
                        if not picked:
                            reader["images"] = []
            rejected = self.cache.rejected_bases(key)
            vision_mode = getattr(config, "VISION_MODE", "fallback")
            free_only = budget.get("free_after_vision", False)
            for cand in cands:
                if tried >= config.MAX_CANDIDATES_TO_VERIFY and not free_only:
                    break
                if image_base(cand["url"]) in rejected:
                    log.info("    skipped: image marked wrong for this product earlier: %s", cand["url"][:100])
                    continue
                # free skips first, before the download: the checks below that need no image
                # bytes would drop this candidate anyway when its URL / text proves nothing
                if not (self.verifier.rule_verify(p, evidence, cand["url"])
                        or self.verifier.context_verify(p, evidence, cand["url"], cand.get("ctx", ""))):
                    why = ("not proven by its name/text on a REVIEW-only page (no AI)" if ceiling_review else
                           "page reader says this image is not the product"
                           if reader and reader.get("picked") and cand["url"] not in reader["picked"] else
                           "listing page image not proven by its name/text (no AI check)"
                           if res.get("is_listing") and getattr(config, "NO_AI_ON_LISTING_PAGES", True)
                           and not (reader and reader.get("picked")) else
                           f'name/text does not look like this product (rank {cand.get("rank", 0)}, no AI)'
                           if cand.get("rank", 1) < 1 and not (reader and reader.get("picked")) else
                           "a VERIFIED image is already found (no extra model check)"
                           if best is not None and best[2].status == "VERIFIED"
                           and not (reader and reader.get("picked")) and min(best[1]["width"], best[1]["height"]) >= config.HQ_MIN_SIDE else "")
                    if why:
                        any_candidate = True
                        log.info("    skipped before download: %s", why)
                        continue
                try:
                    img = download_best(cand["url"], referer=res["url"])
                except DownloadError as e:
                    log.info("    image rejected (%s): %s", e, cand["url"][:100])
                    continue
                any_candidate = True
                log.info("    image downloaded %dx%d (%s): %s", img["width"], img["height"],
                         cand.get("kind", ""), img["url"][:100])
                ctx = cand.get("ctx", "")
                t_v = time.time()
                v = self.verifier.rule_verify(p, evidence, img["url"], cand["url"])
                if v:
                    log.info("    rule check -> VERIFIED without vision model (%s)",
                             v.reason.split(";")[0].removeprefix("no vision: "))
                else:
                    v = self.verifier.context_verify(p, evidence, cand["url"], ctx)
                    if v:
                        log.info("    image text check -> %s (%s)", v.status, v.reason[:140])
                if not v and ceiling_review:
                    # REVIEW-only page and the image's own name/text proves nothing: no AI call
                    log.info("    skipped: not proven by its name/text on a REVIEW-only page (no AI)")
                    continue
                if not v and reader and reader.get("picked"):
                    if cand["url"] in reader["picked"]:      # the page reader chose this image
                        t_s, _ = self.verifier._text_score(evidence)
                        ok = (reader["variant_ok"] != "no" and reader["size_ok"] != "no"
                              and not evidence.get("foreign_gtin"))
                        v = VerificationResult(
                            "LIKELY_MATCH" if ok else "REVIEW_REQUIRED",
                            round(0.5 * t_s + 0.5 * reader["conf"], 1),
                            (f'page barcode {"/".join(evidence.get("page_gtins", []))} is not ours; '
                             if evidence.get("foreign_gtin") else "") +
                            f'page reader (text, no vision): {reader["reason"]} (conf {reader["conf"]:.0f}, '
                            f'variant {reader["variant_ok"]}, size {reader["size_ok"]})',
                            {"page_reader": {k: reader[k] for k in ("same", "conf", "images", "variant_ok", "size_ok")},
                             "text_score": t_s})
                        log.info("    page reader -> %s (image %s chosen by the reader)", v.status,
                                 cand["url"].rsplit("/", 1)[-1][:60])
                    else:
                        log.info("    skipped: page reader says this image is not the product")
                        continue
                if not v and res.get("is_listing") and getattr(config, "NO_AI_ON_LISTING_PAGES", True):
                    # search / category page: an unproven image here can be at most REVIEW, and the
                    # AI often calls a logo or another product a 'match' - not worth 30-120 s
                    log.info("    skipped: listing page image not proven by its name/text (no AI check)")
                    continue
                if not v and cand.get("rank", 1) < 1:
                    # its name/alt shows no product word (or a badge/promo word): not worth 30-150 s
                    log.info("    skipped: name/text does not look like this product (rank %d, no AI)",
                             cand.get("rank", 0))
                    continue
                if not v and best is not None and best[2].status == "VERIFIED":
                    # already have a VERIFIED image: a no-model check may replace it; the text
                    # judge only for a LARGER photo when ours is small - never vision again
                    small = min(best[1]["width"], best[1]["height"]) < config.HQ_MIN_SIDE
                    bigger = min(img["width"], img["height"]) >= config.HQ_MIN_SIDE
                    if not (small and bigger and judged < getattr(config, "LLM_JUDGE_MAX_PER_PRODUCT", 2)):
                        log.info("    skipped: a VERIFIED image is already found (no extra model check)")
                        continue
                    judged += 1
                    v = self.verifier.llm_judge(p, evidence, cand["url"], ctx)
                    if not v or v.status != "VERIFIED":
                        log.info("    larger photo not confirmed - keeping the VERIFIED one")
                        continue
                if not v and vision_mode != "always" and reader is None \
                        and judged < getattr(config, "LLM_JUDGE_MAX_PER_PRODUCT", 2):
                    # (the page reader already gave the text model's view of this page)
                    judged += 1
                    v = self.verifier.llm_judge(p, evidence, cand["url"], ctx)
                    if v:
                        log_timing(key, "llm_judge", time.time() - t_v, v.status)
                if not v:
                    if tried >= config.MAX_CANDIDATES_TO_VERIFY:
                        log.info("    skipped: vision budget used (MAX_CANDIDATES_TO_VERIFY) - free checks only")
                        continue
                    if vision_mode == "off":
                        t, _ = self.verifier._text_score(evidence)
                        v = VerificationResult("REVIEW_REQUIRED", round(t * 0.5, 1),
                                               "not decided without the vision model (VISION_MODE=off)")
                    else:
                        tried += 1
                        t_vis = time.time()
                        v = self.verifier.verify(p, img["bytes"], evidence, sha=img["sha256"])
                        log_timing(key, "vision", time.time() - t_vis, v.status)
                if str(v.details.get("rule", "")).startswith("context-") and v.details.get("reject"):
                    self.verifier.learn(p, evidence, cand["url"], ctx, "no", "rule")
                    if page_best is None:
                        lk["OUTCOME"] = "opened: image rejected (its text names another variant/size)"
                    continue                         # proven wrong variant: never the chosen image
                v = variant_guard(v, evidence)       # page is another variant (MILK, wanted DARK)
                v = size_guard(v, evidence, p["ITEM_DESC"])   # right variant, other size -> review
                if evidence.get("foreign_gtin") and not v.details.get("rule") \
                        and STATUS_RANK.get(v.status, 0) > STATUS_RANK["REVIEW_REQUIRED"]:
                    # the shop states another barcode for this page: another item of the brand
                    v = VerificationResult("REVIEW_REQUIRED", v.score, "page barcode "
                                           f'{"/".join(evidence.get("page_gtins", []))} is not ours; '
                                           + v.reason, v.details)
                if res.get("is_listing") and not v.details.get("rule") \
                        and STATUS_RANK.get(v.status, 0) > STATUS_RANK["REVIEW_REQUIRED"]:
                    # category / search page: its photos are often other products; only an
                    # image proven by our code (rule) may count as more than "review"
                    v = VerificationResult("REVIEW_REQUIRED", v.score, "listing page (many products); "
                                           + v.reason, v.details)
                if res.get("match") == "exact-no-colour" and v.status == "VERIFIED":
                    v = VerificationResult("LIKELY_MATCH", v.score, "colour not given in "
                                           "description - check colour; " + v.reason, v.details)
                if v.status == "VERIFIED" and v.details.get("rule"):
                    # hard evidence (product card / code in file name or alt text), after all
                    # guards: a correct example the text LLM learns from
                    self.verifier.learn(p, evidence, cand["url"], ctx, "yes", "rule")
                log.info("    result: %s score=%.1f", v.status, v.score)
                hq = min(img["width"], img["height"]) >= config.HQ_MIN_SIDE
                # right variant and right size come before the score: a REVIEW photo of the right
                # (dark) chocolate always beats a REVIEW photo of another variant (white, 59.5)
                variant_ok = not other_variant and "another variant" not in v.reason
                size_ok = (not other_size and not v.details.get("other_size")
                           and "another size" not in v.reason and "size differs" not in v.reason)
                rank = (STATUS_RANK[v.status], variant_ok, size_ok, hq, v.score, img["width"] * img["height"])
                if page_best is None or rank > page_best:
                    page_best = rank
                    lk["OUTCOME"] = f"opened: best image {v.status} (score {v.score})"
                if best is None or rank > best[0]:
                    best = (rank, img, v, res, cand)
                    best_html = html                 # reused by collect_gallery
                if v.status == "VERIFIED" and hq:
                    break
            if page_best is None and lk.get("OUTCOME") == "opened":
                lk["OUTCOME"] = "opened: no usable image (too small / broken / none found)"
            if best and best[2].status == "VERIFIED":
                small = min(best[1]["width"], best[1]["height"]) < config.HQ_MIN_SIDE
                if small and extra_pages < getattr(config, "HQ_EXTRA_PAGES", 2):
                    extra_pages += 1
                    log.info("  VERIFIED image is small (%dx%d) - trying the next page for a larger photo",
                             best[1]["width"], best[1]["height"])
                    continue
                log.info("  VERIFIED image found - not opening more pages")
                break
            if tried >= config.MAX_CANDIDATES_TO_VERIFY and not free_only:
                log.info("  %d vision checks done (MAX_CANDIDATES_TO_VERIFY) - not opening more pages", tried)
                break

        # a VERIFIED result is never "weak": rule-verified scores are only the text score
        weak = (best is not None and best[2].status != "VERIFIED"
                and best[2].score < config.REVIEW_MIN_SCORE)
        if weak:
            log.info("  best image too weak to keep (score %.1f < %d): %s", best[2].score,
                     config.REVIEW_MIN_SCORE, best[1]["url"][:100])
        if not best or weak:
            if search_incomplete:        # searching was cut short by a robot check: retry later
                return finish(empty_record("SEARCH_FAILED",
                                           reason=f"no good image yet; search states: {states}"))
            if weak:
                return finish(empty_record("NO_MATCH", reason=f"best candidate scored only "
                                           f"{best[2].score}: {best[2].reason[:600]}"))
            return finish(empty_record("NO_IMAGE_CANDIDATES" if not any_candidate else "NO_MATCH",
                                       reason="no downloadable valid image found on candidate pages"))
        if must_beat is not None and best[0] <= must_beat:
            log.info("  best image here (%s %.1f) is not better than the one already saved",
                     best[2].status, best[2].score)
            return finish(empty_record("NOT_BETTER", reason="not better than the saved image"))
        best_rank, img, v, res, cand = best
        # the winner is a listing page (one card of many): the product's own page has its full
        # photo gallery - followed only when that page proves the same product
        gal_url, gal_html = res["url"], best_html
        if config.GALLERY_ENABLED and res.get("is_listing") and getattr(config, "GALLERY_FOLLOW_LISTING", True):
            got = self.product_page_of_listing(p, res["url"], best_html, links)
            if got:
                gal_url, gal_html = got
        # main image not VERIFIED: extra photos only when the page itself ties them to this product
        gallery =(self.collect_gallery(p, gal_url, img, strict=res.get("match") == "style",
                                        same_prefix=res.get("match") == "exact-no-colour",
                                        require_match=v.status != "VERIFIED", html=gal_html)
                   if config.GALLERY_ENABLED else [])
        source_page = res["url"]
        if gal_url != res["url"] and any(g["sha256"] == img["sha256"] for g in gallery):
            source_page = gal_url                # the main photo is on the product's own page too
        path = save_final(key, img, review=(v.status == "REVIEW_REQUIRED"), gallery=gallery,
                          name=product_name(p))
        self.cache.register_hash(img["sha256"], key)
        log.info("  SAVED %s: %d image(s) in %s (main: %s, %dx%d, from %s)", v.status,
                 len({g["sha256"] for g in gallery} | {img["sha256"]}), path.parent, path.name,
                 img["width"], img["height"], urlparse(res["url"]).netloc)

        uc = res.get("url_check")
        verdict = ""
        if uc:
            ok = "OK" if uc["is_product_page"] and uc["same_product"] else "DOUBT"
            verdict = f'{ok} {uc["confidence"]}: {uc["reason"]}'
        rec = {"IMAGE_PATH": str(path), "IMAGE_URL": img["url"],
               "SOURCE_NAME": urlparse(res["url"]).netloc.removeprefix("www."),
               "SOURCE_PAGE": source_page, "MATCH_SCORE": v.score,
               "VERIFICATION_STATUS": v.status, "MATCH_REASON": v.reason[:900],
               "SEARCH_ENGINE": res.get("engine", ""), "PROCESSING_STATUS": "DONE",
               "WIDTH": img["width"], "HEIGHT": img["height"],
               "LOW_RES": "YES" if min(img["width"], img["height"]) < config.HQ_MIN_SIDE else "",
               "TRUSTED_SOURCE": "YES" if res.get("is_trusted") else "",
               "QUERY_USED": " | ".join(queries), "URL_LLM_VERDICT": verdict,
               "VISION_CONF": (v.details.get("vision") or {}).get("confidence", ""),
               "IMAGE_FOLDER": str(path.parent),
               "IMAGE_COUNT": len({g["sha256"] for g in gallery} | {img["sha256"]}),
               "GALLERY_FILES": gallery_files(path, img, gallery),
               "PRODUCT_ID": p.get("ITEM", ""),
               "IMAGES_FOUND_ON_PAGE": links.get(res["url"], {}).get("IMAGES_FOUND", ""),
               "_VARIANT_OK": bool(best_rank[1]), "_SIZE_OK": bool(best_rank[2])}
        log_timing(key, "total", time.time() - t0, v.status)
        return finish(rec, winner_url=res["url"])

    def product_page_of_listing(self, p, page_url, html, links):
        """(url, html) of the product's own page linked from the listing page that won, or None.
        Used for the gallery only, and only when that page shows our barcode / model code and no
        other variant, size, vintage or barcode (never another model's photos)."""
        url = product_link_on_listing(html or "", page_url, p["BARCODE"], p["ITEM_DESC"])
        if not url or is_listing_url(url):
            return None
        log.info("  listing page won: opening the product's own page for its full gallery: %s", url[:120])
        lk = links.setdefault(url, {"RANK": len(links) + 1, "URL": url, "TITLE": "", "ENGINE": "listing link",
                                    "SCORE": "", "TRUSTED": "", "LLM_VERDICT": "", "OUTCOME": "", "DETAIL": ""})
        page = fetch_page(url, self.cache)
        if not page:
            why = getattr(fetch_page, "last_reason", "") or "blocked / not HTML / error"
            lk["OUTCOME"] = f"page could not be fetched ({why})"
            log.info("    product page could not be fetched (%s) - gallery from the listing only", why)
            return None
        ev = page_evidence(page, p["BARCODE"], p["ITEM_DESC"], url)
        lk["DETAIL"] = (f'barcode on page: {"yes" if ev["barcode_match"] else "no"}; '
                        f'model code: {"yes" if ev["model_match"] else "no"}')
        bad = [w for w, x in (("another variant", ev.get("variant_conflict")), ("another size", ev.get("size_conflict")),
                              ("another vintage", ev.get("year_conflict")), ("another barcode", ev.get("foreign_gtin")))
               if x]
        if not (ev["barcode_match"] or ev["model_match"]) or bad:
            lk["OUTCOME"] = "opened: product page of the listing - not proven as this product (not used)"
            log.info("    product page not used (%s) - gallery from the listing only",
                     ", ".join(bad) or "no barcode / model code on it")
            return None
        lk["OUTCOME"] = "opened: product page of the listing winner (gallery taken from it)"
        return url, page

    def collect_gallery(self, p, page_url, main_img, strict=False, same_prefix=False, require_match=False,
                        html=None):
        """Every other product photo (back/side/detail...) from the page the main image came
        from. Same rules as the main image (size/type), no vision call per image (CPU-friendly).
        same_prefix: keep only files sharing the main image's 'STYLE_COLOUR_' name prefix
        (a page showing several colours -> one colour per folder).
        html: the page as scan_pages already read it (no second cache read / unzip)."""
        html = html or fetch_page(page_url, self.cache)
        if not html:
            return []
        main_base = image_base(main_img["url"])
        prefix = None
        if same_prefix:
            m = re.match(r"([A-Za-z0-9]+_[A-Za-z0-9]{2,4})_", urlparse(main_img["url"]).path.rsplit("/", 1)[-1])
            prefix = m.group(1).upper() if m else None
        out, seen = [], set()
        t_gal = time.time()
        for g in extract_gallery(html, page_url, p["BARCODE"], p["ITEM_DESC"], main_img["url"],
                                 strict=strict, require_match=require_match):
            if prefix and not urlparse(g["url"]).path.rsplit("/", 1)[-1].upper().startswith(prefix + "_"):
                continue
            if time.time() - t_gal > getattr(config, "GALLERY_MAX_SECONDS", 90):
                # a slow site: keep what we have (the main photo is always saved) and move on
                log.info("  gallery time limit reached (%ds) - %d photo(s) kept, the rest skipped",
                         getattr(config, "GALLERY_MAX_SECONDS", 90), len(out))
                if main_img["sha256"] not in seen:
                    seen.add(main_img["sha256"])
                    out.insert(0, main_img)
                break
            if image_base(g["url"]) == main_base:
                if main_img["sha256"] not in seen:
                    seen.add(main_img["sha256"])
                    out.append(main_img)
                continue
            try:
                im = download_best(g["url"], referer=page_url)
            except DownloadError as e:
                log.info("  gallery skip %s: %s", g["url"][:100], e)
                continue
            if im["sha256"] in seen:
                continue
            w, h = im["width"], im["height"]
            if max(w, h) > getattr(config, "GALLERY_MAX_ASPECT", 2.2) * min(w, h):
                log.info("  gallery skip %s: wide banner (%dx%d)", g["url"][:100], w, h)
                continue
            if min(w, h) < getattr(config, "GALLERY_MIN_SIDE", 500):
                log.info("  gallery skip %s: small (%dx%d)", g["url"][:100], w, h)
                continue
            # the same photo under another file name / size: keep only the larger copy
            if same_picture(im.get("dhash", -1), main_img.get("dhash", -1)):
                if w * h > main_img["width"] * main_img["height"]:
                    log.info("  main image replaced by a larger copy of the same photo: %dx%d -> %dx%d (%s)",
                             main_img["width"], main_img["height"], w, h, im["url"][:90])
                    old_sha = main_img["sha256"]
                    main_img.update({k: im[k] for k in ("bytes", "sha256", "ext", "width", "height", "url", "dhash")})
                    out = [main_img if o["sha256"] == old_sha else o for o in out]
                    seen.add(im["sha256"])
                else:
                    log.info("  gallery skip %s: duplicate of the main image", g["url"][:90])
                continue
            dup = next((o for o in out if same_picture(im.get("dhash", -1), o.get("dhash", -1))), None)
            if dup is not None:
                if w * h > dup["width"] * dup["height"] and dup is not main_img:
                    out[out.index(dup)] = im           # keep the larger copy, same position
                    seen.add(im["sha256"])
                log.info("  gallery skip duplicate photo %s", g["url"][:90])
                continue
            seen.add(im["sha256"])
            out.append(im)
        log.info("  gallery: %d image(s) from %s", len(out), page_url[:100])
        return out


def gallery_files(main_path, img, gallery):
    """[{'file': '<KEY>_02.jpg', 'url': source}] in the order save_final numbered them, so a
    later audit (tools/audit_galleries.py) knows where every saved file came from."""
    ordered = list(gallery or [])
    if not any(g["sha256"] == img["sha256"] for g in ordered):
        ordered.insert(0, img)
    out, seen = [], set()
    stem = main_path.name.rsplit("_", 1)[0]
    for g in ordered:
        if g["sha256"] in seen:
            continue
        seen.add(g["sha256"])
        data, ext = saved_form(g) if g.get("bytes") else (b"", g.get("ext", ""))   # as save_final wrote it
        out.append({"file": f"{stem}_{len(out) + 1:02d}{ext}", "url": g["url"],
                    "main": g["sha256"] == img["sha256"], "width": g.get("width", ""),
                    "height": g.get("height", ""), "kb": len(data) // 1024})
    return out


TEMPORARY = {"SEARCH_FAILED", "ERROR"}                   # may succeed on a later try
DEFINITE_NONE = {"NO_MATCH", "NO_IMAGE_CANDIDATES", "NO_SEARCH_RESULTS"}


def settle_result(key, rec, prior, name=None):
    """Keep the saved result, the report and the image folders consistent after a re-run:
    - temporary failure (robot check, error) but an image was saved before -> keep the earlier
      result and its photos (the product is tried again later);
    - definite 'nothing found' -> remove old photo folders of this product, so no stale (maybe
      wrong) photos stay next to a report that says NO_MATCH;
    - new image saved -> as is (save_final already replaced the old photos)."""
    status = rec.get("PROCESSING_STATUS")
    if status in TEMPORARY and prior and prior.get("PROCESSING_STATUS") == "DONE":
        log.info("  this attempt: %s - keeping the earlier %s result and its photos",
                 status, prior.get("VERIFICATION_STATUS"))
        return {**prior, "_KEPT": True}
    if status in DEFINITE_NONE:
        for d in remove_product_images(key, name):
            log.info("  old photos removed (this run found no good image): %s", d)
    return rec


def skip_product(st, st_time=None, redo_since=None) -> bool:
    """Should a product with saved state `st` be skipped at the start of a run?

    Normal run: skip every finished status (COMPLETE) - products already tried are not tried
    again; SEARCH_FAILED / ERROR / new ones are processed, in file order.
    One-time --redo-unverified pass (redo_since = when that pass started): skip only VERIFIED
    products, missing-data rows, and products already finished during this pass (so an
    interrupted pass resumes where it stopped). Everything else runs again in full."""
    if not st:
        return False
    status = st.get("PROCESSING_STATUS")
    if redo_since is None:
        return status in COMPLETE
    if (status == "DONE" and st.get("VERIFICATION_STATUS") == "VERIFIED") \
            or status == "SKIPPED_MISSING_DATA":
        return True
    return bool(st_time and st_time >= redo_since and status in COMPLETE)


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
        k32.CloseHandle(h)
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
    if (getattr(config, "ONLY_WITH_TEMPLATE", False) and not getattr(args, "all", False)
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
    args = ap.parse_args()
    setup_logging()
    nopecha = NoPechaClient()
    nopecha.check_configuration()

    df = read_products(args.input)
    cache = Cache()
    ddf_classify.annotate(df, None, cache)        # rules + cached Ollama answers; new LLM calls per product
    log.info("DDF categories: %s", dict(Counter(df["CATEGORY_SOURCE"])))
    log.info("DDF templates: %d of %d products have a template file%s", int((df["DDF_TEMPLATE"] != "").sum()),
             len(df), "" if not getattr(config, "ONLY_WITH_TEMPLATE", False) or args.all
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
    app = App(need_browser=not args.brand_sites_only, need_llm=not args.search_only)
    done = 0
    run_t0, summary, interrupted = time.time(), Counter(), False
    filled = {}                           # product key -> template result filled during this run
    try:
        for _, row in df[~df["_VALID"]].iterrows():
            if row["_KEY"] and not cache.get_product(row["_KEY"]):
                cache.put_product(row["_KEY"], empty_record("SKIPPED_MISSING_DATA", reason="missing data"))
        passes = 1 if (args.search_only or args.brand_sites_only) else 1 + config.RETRY_PASSES
        this_run = set()                  # products processed in pass 0 (retry passes use only these)
        for pass_no in range(passes):     # later passes retry SEARCH_FAILED / ERROR
            todo = []
            for _, row in select_rows(df, args).iterrows():
                st = cache.get_product(row["_KEY"])
                if pass_no == 0:
                    if not args.redo and skip_product(st, cache.product_time(row["_KEY"]), redo_since):
                        continue
                elif row["_KEY"] not in this_run or (st and st["PROCESSING_STATUS"] in COMPLETE):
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
                if (getattr(config, "INFO_COLLECT", False) and p.get("DDF_TEMPLATE") and rec.get("LINKS")
                        and not args.search_only):
                    try:                          # best information pages of this product (plain HTTP)
                        from template_filling.info_pages import collect_information_pages
                        collect_information_pages(p, {**(prior or {}), **rec}, app.cache)
                    except Exception as e:
                        log.warning("  info collection failed: %s", e)
                if p.get("CATEGORY_SOURCE") == "llm":   # Ollama placed it: show it in the report
                    m = df["_KEY"] == p["_KEY"]
                    df.loc[m, "DDF_CATEGORY"], df.loc[m, "CATEGORY_SOURCE"] = p["DDF_CATEGORY"], "llm"
                if not rec.get("_KEPT"):          # kept earlier result: unchanged, so it is retried later
                    app.cache.put_product(p["_KEY"], rec)
                if (getattr(config, "TEMPLATE_FILL_AFTER_RUN", True) and not args.search_only
                        and rec.get("PROCESSING_STATUS") == "DONE" and p.get("DDF_TEMPLATE")):
                    try:                          # template values now (model answers cached), so the
                        from template_filling import fill_product   # files written at the end are quick
                        llm = getattr(config, "TEMPLATE_LLM", "local,groq")
                        filled[p["_KEY"]] = fill_product.fill_product_template(
                            p, app.cache, [x.strip() for x in llm.split(",") if x.strip()], rec)
                        if getattr(config, "TEMPLATE_WRITE_EACH_PRODUCT", True):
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
    if getattr(config, "TEMPLATE_FILL_AFTER_RUN", True) and not args.search_only and not args.brand_sites_only:
        later = r"python src\fill_templates.py --searched-only"
        try:
            from template_filling.fill_product import fill_all_templates
            log.info("=== writing the DDF templates of the searched products%s ...",
                     " (Ctrl+C again to skip)" if interrupted else "")
            # products filled during this run are reused as they are (no second fill / model call)
            fill_all_templates(args.input, searched_only=True, cache=cache, prefilled=filled)
            log.info("    templates: %s", config.TEMPLATE_OUTPUT_DIR)
        except KeyboardInterrupt:
            log.warning("Templates skipped - write them later with: %s", later)
        except Exception as e:
            log.exception("template filling failed (images and report are saved): %s - run later: %s", e, later)


if __name__ == "__main__":
    main()
