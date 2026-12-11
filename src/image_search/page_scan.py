"""Open the ranked pages of one product and pick its photo (App.scan_pages), step by step:
    1 link table        every collected link + what happened to it (report sheet "Links")
    2 pages to open     relevance >= OPEN_MIN_RELEVANCE, resting sites skipped, page budget
    3 per page          fetch -> page evidence (barcode / model code / size / variant on the page)
                        -> page ceiling (another variant / size / barcode / listing = REVIEW at most)
                        -> image candidates ranked by name -> page reader (text model) when the page
                        proves nothing by itself
    4 per image         free skips -> download -> rules -> image text -> text judge -> vision
                        (cheapest first, verify_image) -> guards -> best so far
    5 result            no image / too weak / not better -> a status record; else save the photo +
                        gallery (download_image.save_final) and return the record"""
import logging
import re
import time
from urllib.parse import urlparse
import config
from storage.report import empty_record
from image_search.download_image import DownloadError, download_best, product_name, same_picture, save_final
from image_search.page_images import extract_candidates, extract_gallery, fetch_page, image_base, image_rank, page_evidence, product_link_on_listing
from image_search.verify_image import STATUS_RANK, VerificationResult, size_guard, variant_guard
from search_queries.item_description import size_info, variant_info
from image_search.rank_links import is_listing_url
from image_search.page_reader import read_page
from image_search.results import gallery_files, log_timing
from image_search import watermark
import temporary_rules as rules


def stamps_photos(url) -> bool:
    """The page's shop puts a watermark on its photos (temporary_rules.WATERMARK_PHOTO_HOSTS)."""
    host = urlparse(url).netloc.lower().removeprefix("www.")
    return any(host == h or host.endswith("." + h) for h in rules.WATERMARK_PHOTO_HOSTS)

log = logging.getLogger("main")


def photo_search_queries(barcode, desc, planned, used) -> list:
    """The queries of the extra photo search, best first (user 2026-12-11; before, '99350243998
    site:adidas.com' found nothing and the product kept one photo):
      1. the product name + barcode ('ADIDAS VIBES GET COMFY BODY MIST 3616307080712'): real shops;
      2. the planned queries not run yet, minus brand-site ones ('site:', 'official site': a brand that
         does not sell the item online gives nothing) and with DDF's own article number taken out (no shop shows it);
         a query left with one word (only the brand) is dropped."""
    def clean(q):
        q = re.sub(r'"\s*"', " ", rules.DDF_ARTICLE_NUMBER.sub(" ", str(q or "")))   # '"99350243998"' -> ''
        return " ".join(q.split())
    name, bc = clean(desc), str(barcode or "").strip()
    first = [f"{name} {bc}"] if name and bc and bc not in name else []
    done = {clean(q).lower() for q in used}
    out = []
    for q in first + [q for q in planned if "site:" not in q and "official site" not in q.lower()]:
        q = clean(q)
        if len(q.split()) > 1 and q.lower() not in done and q.lower() not in {o.lower() for o in out}:
            out.append(q)
    return out


def is_hd(img) -> bool:
    """HD photo: the LONGER side >= HD_MIN_LONG_SIDE (a watch photo is tall and narrow: 439x1000 is
    a sharp photo; the shorter side alone rejected it)."""
    return max(img.get("width") or 0, img.get("height") or 0) >= config.HD_MIN_LONG_SIDE


class PageScan:
    """The pages of one product's ranked search results: open them, prove the product, pick and
    save the best photo + its gallery (App inherits this)."""

    def scan_pages(self, p, t0, queries, ranked, states, url_check=True, must_beat=None, budget=None):
        """Open the ranked pages, pick the best image, save it + the gallery. Returns a record.
        must_beat: rank of an image already saved for this product; if the best image here is
        not better, nothing is saved and the record has PROCESSING_STATUS 'NOT_BETTER'.
        budget: dict shared by several calls (Ecosia step by step) - pages opened, vision checks
        ('tried'), judge calls and extra pages count across all of them. None = this call only."""
        budget = {} if budget is None else budget
        key = p["_KEY"]
        search_incomplete = any(s in ("blocked", "error", "empty") for s in states.values())
        links = self._link_table(ranked)                      # step 1
        ranked = self._check_urls(p, ranked, links, url_check)

        def finish(rec, winner_url=None):
            budget.update(tried=tried, judged=judged, extra=extra_pages)
            if winner_url in links:
                links[winner_url]["OUTCOME"] = "WINNER (images taken from this page)"
            rec["LINKS"] = sorted(links.values(), key=lambda x: x["RANK"])
            return rec

        best, any_candidate, best_html = None, False, None
        tried, judged, extra_pages = budget.get("tried", 0), budget.get("judged", 0), budget.get("extra", 0)
        pages = self._pages_to_open(ranked, links, budget)    # step 2
        for n, res in enumerate(pages, 1):                    # step 3: one page at a time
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
            lk["DETAIL"] = self._evidence_summary(p, evidence)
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
            if stamps_photos(res["url"]):
                lk["OUTCOME"] = "opened: no photos taken (the shop stamps a watermark on its photos)"
                log.info("    skipped for photos: this shop stamps a watermark (temporary_rules.WATERMARK_PHOTO_HOSTS)")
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
            ceiling_review, other_variant, other_size = self._page_ceiling(evidence, res)
            # ---- regex rank of every image (free): pack shots of our product first, badges last
            for c in cands:
                c["rank"] = image_rank(c, p["BARCODE"], p["ITEM_DESC"])
            if res.get("engine") != "brandsite":     # brand galleries keep their own order
                cands = sorted(cands, key=lambda c: -c["rank"])
            # Ollama page reader: the page shows no barcode / model code, so the free checks can't
            # prove it - the text model reads the page summary + numbered image list once
            reader, min_rc = None, config.PAGE_READER_MIN_CONF
            if (cands and not ceiling_review and not evidence["barcode_match"]
                    and not evidence["model_match"]
                    and p.get("_reads", 0) < config.PAGE_READER_MAX_PER_PRODUCT):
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
            vision_mode = config.VISION_MODE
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
                    why = self._reason_to_skip_unproven(cand, res, reader, best, ceiling_review)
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
                if not v and config.HD_ONLY and config.NO_AI_ON_SMALL_IMAGES and not is_hd(img):
                    # a small photo is never saved (HD_ONLY): not worth a 30-120 s AI check
                    # (2026-12-09: 110 s of vision on a 500x500 photo)
                    log.info("    skipped: small image %dx%d (below HD %d px) - no AI check", img["width"],
                             img["height"], config.HD_MIN_LONG_SIDE)
                    continue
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
                if not v and res.get("is_listing") and config.NO_AI_ON_LISTING_PAGES:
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
                    if not (small and bigger and judged < config.LLM_JUDGE_MAX_PER_PRODUCT):
                        log.info("    skipped: a VERIFIED image is already found (no extra model check)")
                        continue
                    judged += 1
                    v = self.verifier.llm_judge(p, evidence, cand["url"], ctx)
                    if not v or v.status != "VERIFIED":
                        log.info("    larger photo not confirmed - keeping the VERIFIED one")
                        continue
                if not v and vision_mode != "always" and reader is None \
                        and judged < config.LLM_JUDGE_MAX_PER_PRODUCT:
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
                v = self._apply_guards(p, evidence, res, v)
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
                if small and extra_pages < config.HQ_EXTRA_PAGES:
                    extra_pages += 1
                    log.info("  VERIFIED image is small (%dx%d) - trying the next page for a larger photo",
                             best[1]["width"], best[1]["height"])
                    continue
                log.info("  VERIFIED image found - not opening more pages")
                break
            if tried >= config.MAX_CANDIDATES_TO_VERIFY and not free_only:
                log.info("  %d vision checks done (MAX_CANDIDATES_TO_VERIFY) - not opening more pages", tried)
                break

        # step 5: the result
        no_image = self._no_image_record(best, any_candidate, search_incomplete, states)
        if no_image:
            return finish(no_image)
        if must_beat is not None and best[0] <= must_beat:
            log.info("  best image here (%s %.1f) is not better than the one already saved",
                     best[2].status, best[2].score)
            return finish(empty_record("NOT_BETTER", reason="not better than the saved image"))
        best_rank, img, v, res, cand = best
        # the winner is a listing page (one card of many): the product's own page has its full
        # photo gallery - followed only when that page proves the same product
        gal_url, gal_html = res["url"], best_html
        if config.GALLERY_ENABLED and res.get("is_listing") and config.GALLERY_FOLLOW_LISTING:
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
        # more photos of this product from other pages that prove it (EXTRA_PHOTO_PAGES), then
        # HD only: smaller photos are not saved, their links go into the report (LOW_RES_LINKS)
        opened = {r["url"] for r in pages} | {gal_url}
        gallery = self._photos_from_more_pages(p, ranked, links, img, gallery, opened)
        gallery = self._photos_from_more_searches(p, queries, links, img, gallery, opened,
                                                  verified=v.status == "VERIFIED")
        img, gallery, low = self._hd_photos(img, gallery)
        if img is None:
            return finish(self._link_only_record(p, queries, best[2], res, low), winner_url=res["url"])
        img, gallery, marked = watermark.clean_main_photo(getattr(self.verifier, "llm", None), img, gallery,
                                                          self.cache)
        watermark.save_watermarked(product_name(p), marked)
        path = save_final(key, img, review=(v.status == "REVIEW_REQUIRED"), gallery=gallery,
                          name=product_name(p))
        self.cache.register_hash(img["sha256"], key)
        log.info("  SAVED %s: %d image(s) in %s (main: %s, %dx%d, from %s)", v.status,
                 len({g["sha256"] for g in gallery} | {img["sha256"]}), path.parent, path.name,
                 img["width"], img["height"], urlparse(res["url"]).netloc)

        rec = self._saved_record(p, queries, links, best_rank, img, v, res, path, gallery, source_page)
        rec["LOW_RES_LINKS"] = [g["url"] for g in low]
        if any(m["sha256"] == img["sha256"] for m in marked):
            rec["MATCH_REASON"] = ("main photo has a watermark (no clean photo found) | " + rec["MATCH_REASON"])[:900]
        log_timing(key, "total", time.time() - t0, v.status)
        return finish(rec, winner_url=res["url"])

    # ---------- the steps of scan_pages
    def _photos_from_more_pages(self, p, ranked, links, img, gallery, opened) -> list:
        """More photos after the winning page: up to EXTRA_PHOTO_PAGES other result pages that show our
        model code / barcode in their link (brand site first - the ranking puts it there), each
        proven again on the page itself (our barcode or model code; no other variant, size, vintage
        or barcode; not a listing). Only photos the page ties to the product are taken (no AI call),
        duplicates dropped, until PHOTO_TARGET different HD photos. Returns the photo list."""
        photos = list(gallery or [])
        if not any(g["sha256"] == img["sha256"] for g in photos):
            photos.insert(0, img)

        def hd_count():
            return sum(is_hd(g) for g in photos)

        if not config.GALLERY_ENABLED or config.EXTRA_PHOTO_PAGES <= 0 or hd_count() >= config.PHOTO_TARGET:
            return photos
        tried = 0
        for r in ranked:
            if tried >= config.EXTRA_PHOTO_PAGES or hd_count() >= config.PHOTO_TARGET:
                break
            if (r["url"] in opened or r["relevance"] <= 0 or r.get("is_listing") or not r.get("shows_code")
                    or stamps_photos(r["url"])
                    or (self.cache.get_page(r["url"]) is None
                        and self.cache.host_skipped(urlparse(r["url"]).netloc.lower().removeprefix("www.")))):
                continue
            tried += 1
            opened.add(r["url"])
            lk = links.get(r["url"], {})
            html = fetch_page(r["url"], self.cache)
            if not html:
                lk["OUTCOME"] = "extra photos: page could not be fetched"
                continue
            ev = page_evidence(html, p["BARCODE"], p["ITEM_DESC"], r["url"])
            if not (ev["barcode_match"] or ev["model_match"]) or ev.get("variant_conflict") \
                    or ev.get("size_conflict") or ev.get("year_conflict") or ev.get("foreign_gtin"):
                lk["OUTCOME"] = "extra photos: page does not prove this product"
                log.info("  extra photos: %s does not prove this product - skipped", r["url"][:100])
                continue
            added = 0
            for im in self.collect_gallery(p, r["url"], img, require_match=True, html=html):
                if any(im["sha256"] == g["sha256"] or same_picture(im.get("dhash", -1), g.get("dhash", -1))
                       for g in photos):
                    continue
                photos.append(im)
                added += 1
            lk["OUTCOME"] = f"extra photos: {added} new photo(s) taken"
            log.info("  extra photos: %d new from %s (%d HD photo(s) now)", added, r["url"][:100], hd_count())
        return photos

    def _photos_from_more_searches(self, p, used, links, img, photos, opened, verified=True) -> list:
        """Fewer than MIN_HD_PHOTOS HD photos after the result pages: up to MORE_PHOTO_SEARCHES queries
        (Ecosia, Google while Ecosia rests), their pages proven exactly like _photos_from_more_pages (no AI).
        (user 2026-12-09: one photo found -> search again)
        VERIFIED (the search ends here): photo_search_queries (name + barcode first). Not VERIFIED: the
        next planned queries, which the main search runs next anyway (from the cache then, no extra search)."""
        planned = getattr(self, "planned_queries", None) or []
        if not (config.GALLERY_ENABLED and config.MORE_PHOTO_SEARCHES > 0 and hasattr(self, "get_ranked")
                and planned):                       # none planned: a brand-sites-only run, no search engine
            return photos
        left = (photo_search_queries(p.get("BARCODE"), p.get("ITEM_DESC"), planned, used) if verified
                else [q for q in planned if q not in used])
        for q in left[:config.MORE_PHOTO_SEARCHES]:
            have = sum(is_hd(g) for g in photos) + (0 if any(g["sha256"] == img["sha256"] for g in photos)
                                                     else int(is_hd(img)))
            if have >= config.MIN_HD_PHOTOS:
                break
            engine = self._photo_search_engine()
            log.info("  only %d HD photo(s): one more search for photos (%s): %s", have, engine, q)
            _, ranked, _ = self.get_ranked(p, engine, [q])
            photos = self._photos_from_more_pages(p, ranked, links, img, photos, opened)
        return photos

    def _photo_search_engine(self) -> str:
        """Ecosia; Google while Ecosia rests after a robot check (as the main search does). Before this
        (2026-12-11 run) a resting Ecosia skipped the photo search and the product kept one photo."""
        ecosia, google = getattr(self, "ecosia", None), getattr(self, "google", None)
        if ecosia is not None and ecosia.blocked and google is not None and not google.blocked:
            return "google"
        return "ecosia"

    @staticmethod
    def _hd_photos(img, photos):
        """HD only (min side >= HQ_MIN_SIDE): (main photo, HD photos, smaller photos). The main photo is
        the chosen one when it is HD, else the first HD photo of the gallery; None when none is HD."""
        hd = [g for g in photos if is_hd(g)]
        low = [g for g in photos if not is_hd(g)]
        if not config.HD_ONLY:
            return img, photos, []
        if not hd:
            log.info("  no HD photo (all below %dpx on the long side): %d link(s) kept, no file saved",
                     config.HD_MIN_LONG_SIDE, len(low))
            return None, [], low
        main = img if any(g["sha256"] == img["sha256"] for g in hd) else hd[0]
        if main is not img:
            log.info("  the chosen photo is small (%dx%d): the first HD photo of the product is the main one",
                     img["width"], img["height"])
        if low:
            log.info("  %d small photo(s) not saved (links in the report): %s", len(low),
                     ", ".join(g["url"][:60] for g in low[:3]))
        return main, hd, low

    @staticmethod
    def _link_only_record(p, queries, v, res, low) -> dict:
        """No HD photo: nothing saved, the photo links are kept (LINK_ONLY - tried again next run)."""
        main = low[0] if low else {}
        rec = empty_record("LINK_ONLY", v.status, f"no HD photo (all below {config.HD_MIN_LONG_SIDE}px) - links only; "
                           + v.reason[:700])
        rec.update({"IMAGE_URL": main.get("url", ""), "SOURCE_PAGE": res["url"],
                    "SOURCE_NAME": urlparse(res["url"]).netloc.removeprefix("www."), "MATCH_SCORE": v.score,
                    "SEARCH_ENGINE": res.get("engine", ""), "WIDTH": main.get("width", ""),
                    "HEIGHT": main.get("height", ""), "LOW_RES": "YES", "QUERY_USED": " | ".join(queries),
                    "PRODUCT_ID": p.get("ITEM", ""), "LOW_RES_LINKS": [g["url"] for g in low]})
        return rec

    @staticmethod
    def _link_table(ranked) -> dict:
        """Step 1: every collected link + what happened to it (report sheet "Links")."""
        links = {r["url"]: {"RANK": i, "URL": r["url"], "TITLE": r.get("title", "")[:200],
                            "ENGINE": r.get("engine", ""), "SCORE": r["relevance"],
                            "TRUSTED": "BRAND SITE" if r.get("is_brand_page") else "YES" if r.get("is_trusted") else "",
                            "LLM_VERDICT": "", "OUTCOME": "not opened (lower rank)", "DETAIL": ""}
                 for i, r in enumerate(ranked, 1)}
        for r in ranked:
            if r["relevance"] <= 0:
                links[r["url"]]["OUTCOME"] = "dropped: junk site / no relevance"
        return links

    def _check_urls(self, p, ranked, links, url_check) -> list:
        """The URL check (url_validator) of the ranked links; its verdicts go into the link table."""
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
        return ranked

    def _pages_to_open(self, ranked, links, budget) -> list:
        """Step 2: the pages to open now - score >= OPEN_MIN_RELEVANCE, sites that keep refusing
        skipped, within the page budget (budget['pages'] counts across calls)."""
        min_rel = config.OPEN_MIN_RELEVANCE
        openable = []
        for r in ranked:
            if r["relevance"] <= 0 or (r["relevance"] < min_rel and not r.get("is_brand_page")):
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
            if 0 < r["relevance"] < min_rel and not r.get("is_brand_page") and r["url"] in links:
                links[r["url"]]["OUTCOME"] = f"not opened (score below {min_rel})"
        log.info("  %d result(s) ranked, opening %d page(s) with score >= %.2f", len(ranked),
                 len(pages), min_rel)
        return pages

    @staticmethod
    def _evidence_summary(p, evidence) -> str:
        """'barcode on page: yes; model code: no; brand: yes; size: ...; variant: ...' (report DETAIL)."""
        return (f'barcode on page: {"yes" if evidence["barcode_match"] else "no"}; '
                f'model code: {"yes" if evidence["model_match"] else "no"}; '
                f'brand: {"yes" if evidence["brand_match"] else "no"}'
                + (f'; size: {"yes" if evidence["size_match"] else "OTHER " + str(evidence["sizes_seen"]) if evidence["size_conflict"] else "not shown"}'
                   if size_info(p["ITEM_DESC"]) else "")
                + (f'; variant: {"yes" if evidence["variant_match"] else ("OTHER " + "/".join(evidence["variant_conflict"]) + ", ") if evidence["variant_conflict"] else ""}'
                   f'{"" if evidence["variant_match"] else "MISSING " + "/".join(evidence["variant_missing"])}'
                   if variant_info(p["ITEM_DESC"]) else ""))

    @staticmethod
    def _page_ceiling(evidence, res):
        """Page ceiling (free): can an AI call still change the result on this page? Another variant /
        only another size / vintage / the shop's barcode is not ours / a listing page -> nothing here
        can be better than REVIEW: no page reader, no judge, no vision.
        Returns (ceiling_review, other_variant, other_size)."""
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
        return ceiling_review, other_variant, other_size

    @staticmethod
    def _reason_to_skip_unproven(cand, res, reader, best, ceiling_review) -> str:
        """Why an image its URL / text does not prove is skipped before the download ('' = download it):
        the checks after the download would drop it anyway."""
        reader_picked = bool(reader and reader.get("picked"))
        return ("not proven by its name/text on a REVIEW-only page (no AI)" if ceiling_review else
                "page reader says this image is not the product"
                if reader_picked and cand["url"] not in reader["picked"] else
                "listing page image not proven by its name/text (no AI check)"
                if res.get("is_listing") and config.NO_AI_ON_LISTING_PAGES
                and not reader_picked else
                f'name/text does not look like this product (rank {cand.get("rank", 0)}, no AI)'
                if cand.get("rank", 1) < 1 and not reader_picked else
                "a VERIFIED image is already found (no extra model check)"
                if best is not None and best[2].status == "VERIFIED"
                and not reader_picked and min(best[1]["width"], best[1]["height"]) >= config.HQ_MIN_SIDE else "")

    @staticmethod
    def _apply_guards(p, evidence, res, v):
        """The verdict after the page's limits: another variant / size, a foreign barcode or a listing
        page cap it at REVIEW (unless proven by our code); no colour in the description -> LIKELY."""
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
        return v

    @staticmethod
    def _no_image_record(best, any_candidate, search_incomplete, states):
        """The record when nothing is saved (no image, or the best is too weak); None = save the best."""
        # a VERIFIED result is never "weak": rule-verified scores are only the text score
        weak = (best is not None and best[2].status != "VERIFIED"
                and best[2].score < config.REVIEW_MIN_SCORE)
        if weak:
            log.info("  best image too weak to keep (score %.1f < %d): %s", best[2].score,
                     config.REVIEW_MIN_SCORE, best[1]["url"][:100])
        if best and not weak:
            return None
        if search_incomplete:        # searching was cut short by a robot check: retry later
            return empty_record("SEARCH_FAILED", reason=f"no good image yet; search states: {states}")
        if weak:
            return empty_record("NO_MATCH", reason=f"best candidate scored only "
                                f"{best[2].score}: {best[2].reason[:600]}")
        return empty_record("NO_IMAGE_CANDIDATES" if not any_candidate else "NO_MATCH",
                            reason="no downloadable valid image found on candidate pages")

    @staticmethod
    def _saved_record(p, queries, links, best_rank, img, v, res, path, gallery, source_page) -> dict:
        """The product's record (report row) after its photo was saved."""
        uc = res.get("url_check")
        verdict = ""
        if uc:
            ok = "OK" if uc["is_product_page"] and uc["same_product"] else "DOUBT"
            verdict = f'{ok} {uc["confidence"]}: {uc["reason"]}'
        return {"IMAGE_PATH": str(path), "IMAGE_URL": img["url"],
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
            if time.time() - t_gal > config.GALLERY_MAX_SECONDS:
                # a slow site: keep what we have (the main photo is always saved) and move on
                log.info("  gallery time limit reached (%ds) - %d photo(s) kept, the rest skipped",
                         config.GALLERY_MAX_SECONDS, len(out))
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
            if max(w, h) > config.GALLERY_MAX_ASPECT * min(w, h):
                log.info("  gallery skip %s: wide banner (%dx%d)", g["url"][:100], w, h)
                continue
            if min(w, h) < config.GALLERY_MIN_SIDE:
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
