"""The search of one product (App.process_product): barcode first, Ecosia then Google, the
brand's own sitemap, category queries; a VERIFIED page stops the search. The engines are paced
and rested on robot checks (never solved). The pages themselves: page_scan.PageScan."""
import logging
import random
import time
import config
from image_search.brand_sites import BrandSiteResting, BrandSites
from storage.cache import Cache
from storage.report import empty_record
from image_search.verify_image import STATUS_RANK, OllamaVerifier
from image_search.ollama import OllamaVision
from search_queries.item_shorthand import category_of
from search_queries import brand_site_learning, category_search, ddf_classify
from search_queries.barcode_numbers import search_barcode
from search_queries.item_description import size_info, size_label, variant_info
from search_queries.query_list import build_queries, short_plan_queries, site_queries
from image_search.rank_links import is_sufficient, merge_dedupe, normalize_url, rank_results
from search_engines.search_base import SearchBlocked
from image_search.url_validator import UrlValidator
from image_search.page_scan import PageScan
from image_search.results import StopRun, log_timing

log = logging.getLogger("main")



def good_enough(rec) -> bool:
    """The answer stops the search: a saved photo (DONE) with a GOOD_ENOUGH_STATUSES verdict. Links
    only (LINK_ONLY: proven, but no HD photo) keep searching for an HD one."""
    return bool(rec) and rec["PROCESSING_STATUS"] == "DONE" and rec["VERIFICATION_STATUS"] in config.GOOD_ENOUGH_STATUSES


def _answer_rank(rec) -> int:
    return {"DONE": 2, "LINK_ONLY": 1}.get(rec.get("PROCESSING_STATUS"), 0)


class App(PageScan):
    def __init__(self, need_browser=True, need_llm=True):
        self.cache = Cache()
        self.session = self.ecosia = self.google = None
        
        if need_browser:
            from search_engines.browser_session import BrowserSession
            from search_engines.ecosia_search import EcosiaSearch
            from search_engines.google_search import GoogleSearch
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

    def query_plan(self, p) -> list:
        """The searches of a product, in order (config.CATEGORY_QUERIES_MODE): the photo search and the
        templates-only run use the same plan. Watches, perfume: the short plans (config.SHORT_SEARCH_PLANS)."""
        if p.get("DDF_CATEGORY") in config.SHORT_SEARCH_PLANS:
            return short_plan_queries(p["DDF_CATEGORY"], p["BARCODE"], p["ITEM_DESC"])
        all_queries = build_queries(p["BARCODE"], p["ITEM_DESC"])
        mode = config.CATEGORY_QUERIES_MODE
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
        return all_queries

    @staticmethod
    def google_queries(p, queries, ecosia_down=False) -> list:
        """Google's searches: a short-plan product (watches) skips the barcode search - Google found
        almost nothing with it (0.3-1.2 links, review 2026-12-15) - unless Ecosia is down."""
        if ecosia_down or p.get("DDF_CATEGORY") not in config.SHORT_SEARCH_PLANS:
            return list(queries)
        bc = search_barcode(p["BARCODE"])
        rest = [q for q in queries if q != bc]
        return rest or list(queries)

    def links_only(self, p) -> dict:
        """Templates-only run (config.TEMPLATES_ONLY, user 2026-12-15: images frozen): the product's search
        links, nothing else - no page is opened for photos, nothing downloaded or checked. Ecosia; Google
        while Ecosia rests. The record (status TEMPLATES_ONLY) feeds the information pages + template filling;
        a later normal run still searches its photos (results.skip_product)."""
        try:                                       # the brand's own product page (sitemap), first
            hits = self.brand_sites.lookup(p) if getattr(self, "brand_sites", None) else []
        except BrandSiteResting as e:
            log.info("  %s - search engines only", e)
            hits = []
        plan = self.query_plan(p)
        engine = "google" if (self.ecosia is not None and self.ecosia.blocked
                              and self.google is not None and not self.google.blocked) else "ecosia"
        queries, ranked, _ = self.get_ranked(p, engine, plan)
        if not ranked and engine == "ecosia" and self.google is not None and not self.google.blocked:
            engine = "google"                      # Ecosia found nothing: Google once
            queries, ranked, _ = self.get_ranked(p, engine, self.google_queries(p, plan, self.ecosia.blocked),
                                                 config.GOOGLE_MAX_QUERIES)
        if self.engines_all_resting() and not ranked and not hits:
            raise StopRun("both engines blocked")
        seen = {normalize_url(h["url"]) for h in hits}
        ranked = [{**h, "rank": i} for i, h in enumerate(hits, 1)] + \
            [r for r in ranked if normalize_url(r["url"]) not in seen]
        rec = empty_record("TEMPLATES_ONLY", "NOT_RUN", "templates only: photos not searched")
        rec["LINKS"] = sorted(PageScan._link_table(ranked).values(), key=lambda x: x["RANK"])
        rec["QUERY_USED"] = " | ".join(queries)
        rec["SEARCH_ENGINE"] = engine
        return rec

    @staticmethod
    def rank(p, found):
        """rank_results + the category's section-7 rules (data/CATEGORY_SEARCH_RULES.py):
        results that break them are pushed to the bottom."""
        ranked = category_search.apply_exclusions(rank_results(found, p["BARCODE"], p["ITEM_DESC"]), p)
        brand_site_learning.learn_from_results(p, ranked)     # a brand site not in the file yet is added
        return ranked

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
        if config.CATEGORY_QUERIES_MODE == "off":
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
        # for more-photo searches; none in a brand-sites-only run (no search engine there)
        self.planned_queries = [] if brand_only else build_queries(p["BARCODE"], p["ITEM_DESC"])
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
        all_queries = self.query_plan(p)
        mode = config.CATEGORY_QUERIES_MODE
        self.planned_queries = all_queries
        si = size_info(p["ITEM_DESC"])
        vi = variant_info(p["ITEM_DESC"])
        log.info("=== BARCODE %s | %s | DDF category: %s (%s) | rules: %s | size: %s | variant: %s | "
                 "searches planned: %s",
                 p["_KEY"], p["ITEM_DESC"], self.ddf_category(p), p.get("CATEGORY_SOURCE", "-"),
                 category_of(p["ITEM_DESC"]),
                 (f'{si["count"]} x ' if si and si.get("count") else "") + size_label(si) if si else "-",
                 "/".join(vi["required"]) if vi else "-", all_queries)
        q1, ranked1, states1, rec = self.ecosia_step_by_step(p, t0, all_queries)
        if good_enough(rec):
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
            if good_enough(rec):
                rec["LINKS"] = self.join_links(brand_links, rec.get("LINKS"))
                return rec

        # ---- 3) Google, only because Ecosia's answer is not good enough
        why = (f'{rec["PROCESSING_STATUS"]}/{rec["VERIFICATION_STATUS"]}' if rec else "no results")
        log.info("  Ecosia answer not good enough (%s) - trying Google", why)
        # Ecosia blocked / resting after a robot check: Google is the only engine - it gets every query
        ecosia_down = any(s == "blocked" for k, s in states1.items() if k.startswith("ecosia:"))
        q2, ranked2, states2 = self.get_ranked(p, "google", self.google_queries(p, all_queries, ecosia_down),
                                               config.GOOGLE_MAX_QUERIES_ECOSIA_DOWN
                                               if ecosia_down else config.GOOGLE_MAX_QUERIES)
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
        if config.REVIEW_RESCUE and (best is None or best["VERIFICATION_STATUS"] != "VERIFIED"):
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
        link_only = next((r for r in (rec, rec2) if r and r["PROCESSING_STATUS"] == "LINK_ONLY"), None)
        if link_only:                                  # proven photo, but no HD one: its links
            out = link_only
        elif search_incomplete:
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
        limit = config.ECOSIA_MAX_QUERIES
        used, found, ranked, states, links = [], [], [], {}, {}
        total = config.ECOSIA_MAX_PAGES
        rec, opened = None, set()
        # free_after_vision: when the vision budget is used up, later pages still get the free
        # checks (barcode / code in the image name) - a later query may bring the proven page
        budget = {"total_pages": total, "step_pages": config.ECOSIA_PAGES_PER_QUERY,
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
                # an image saved beats links only (LINK_ONLY: no HD photo), which beat nothing found
                if r["PROCESSING_STATUS"] != "NOT_BETTER" and (rec is None or _answer_rank(r) >= _answer_rank(rec)):
                    rec = r
            if good_enough(rec):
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
        budget = config.RESCUE_MAX_SEARCHES
        # trusted shops of this brand (site: search) - only here, only for a product still
        # without a good image; the normal flow keeps MAX_SITE_QUERIES (0 = off)
        sites = site_queries(p["BARCODE"], p["ITEM_DESC"], config.RESCUE_SITE_QUERIES)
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
            if engine == "ecosia" and self.ecosia is not None and self.ecosia.blocked:
                take = [q for q in take if self.cache.get_search("ecosia", q)]   # resting: cached answers only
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
