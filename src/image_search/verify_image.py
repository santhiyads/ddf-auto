"""Image validation, cheapest first. Replaceable via BaseVerifier.

1. rule_verify      - shop's product card / product code in the image file name (+ code on page)
2. context_verify   - the image's own words from the cached HTML (file name, alt, caption):
                      our code there -> VERIFIED; another variant/size there -> rejected
3. llm_judge        - text-only local LLM with few-shot examples of our own earlier decisions
4. verify (vision)  - the slow vision model, only when 1-3 can't decide (config.VISION_MODE)"""
import hashlib
import logging
import re
import time
from dataclasses import dataclass, field
from urllib.parse import unquote, urlparse

from search_queries import item_shorthand
import config
from image_search.ollama import OllamaVision
from search_queries.item_description import (
    brand_forms, desc_tokens, image_ids, model_codes, product_desc, size_check, size_info,
    size_label, url_has_id, variant_check, variant_info)

log = logging.getLogger(__name__)
STATUS_RANK = {"VERIFIED": 3, "LIKELY_MATCH": 2, "REVIEW_REQUIRED": 1, "NOT_FOUND": 0}


@dataclass
class VerificationResult:
    status: str
    score: float
    reason: str
    details: dict = field(default_factory=dict)


class BaseVerifier:
    def verify(self, product: dict, image_bytes: bytes, evidence: dict) -> VerificationResult:
        raise NotImplementedError


PROMPT = """You verify product photos for a catalogue. Be strict and conservative.
Requested product: "{desc}" (brand: {brand}, barcode: {barcode}).
Look at the image and answer ONLY with JSON using these keys:
 "is_product_photo": true if it shows a real photo/render of a single product, false if it is a logo, banner, lifestyle/promo graphic, icon, size chart or unrelated picture,
 "is_logo_or_promo": true if it is mainly a logo, text banner or promotional graphic,
 "brand_visible": brand text/logo visible on the product or null,
 "matches_description": true only if the product plausibly is the requested item (type, brand, model, colour/variant),
 "variant_matches": "yes" | "no" | "unknown" (colour/flavour/edition/model variant),
 "confidence": integer 0-100 that this image shows exactly the requested product,
 "reason": one short sentence.
{size_rule}
A different flavour, colour, edition or model is NOT a match.
If unsure, say matches_description false and give a low confidence."""


def size_rule(desc: str) -> str:
    """The size sentence of the vision prompt: unit size matters, pack count does not."""
    si, vi = size_info(desc), variant_info(desc)
    var = ""
    if vi:
        others = [w for w in vi["siblings"] if w not in vi["required"]][:6]
        var = (f'\nRequired variant: {" ".join(vi["required"])}.'
               + (f' A {"/".join(others)} version is NOT a match (variant_matches "no").' if others else ""))
    if not si:
        return ("Pack quantity and carton count do not matter: a photo of one single unit of this "
                "product is a full match." + var)
    pack = f' (catalogue pack {si["count"]} x {size_label(si)})' if si.get("count") else ""
    return (f'Required size: {size_label(si)} per unit{pack}. A photo of one single unit of this size '
            f'or of the multipack both match. Only if the package visibly shows a DIFFERENT weight or '
            f'volume, answer variant_matches "no"; if the size cannot be read, do not penalise.' + var)


def size_guard(v, evidence, desc=""):
    """The page names another size of the same unit (120 g when 220 g is wanted) and the barcode is
    not on the page -> at most REVIEW_REQUIRED. A barcode match proves the exact size.
    User rule: the right variant with another size is kept, but flagged for review."""
    if evidence.get("size_conflict") and not evidence.get("barcode_match") \
            and STATUS_RANK.get(v.status, 0) > STATUS_RANK["REVIEW_REQUIRED"]:
        si = size_info(desc)
        seen = ", ".join(f"{x:g} {si['unit']}" for x in evidence.get("sizes_seen", [])) if si else ""
        want = f"{si['size']} {si['unit']}" if si else "?"
        return VerificationResult("REVIEW_REQUIRED", v.score,
                                  f"size differs: page {seen or '?'}, list {want}; " + v.reason, v.details)
    return v


def variant_guard(v, evidence):
    """The page title/URL lacks the variant word (DARK) or names a sibling (MILK), and neither the
    barcode nor the model code is on the page -> at most REVIEW_REQUIRED."""
    missing, conflict = evidence.get("variant_missing"), evidence.get("variant_conflict")
    if (missing or conflict) and not evidence.get("barcode_match") and not evidence.get("model_match") \
            and STATUS_RANK.get(v.status, 0) > STATUS_RANK["REVIEW_REQUIRED"]:
        what = (f"page is {'/'.join(conflict)}, wanted {'/'.join(missing)}" if conflict
                else f"page does not say {'/'.join(missing)}")
        return VerificationResult("REVIEW_REQUIRED", v.score, f"variant: {what}; " + v.reason, v.details)
    return v


def file_words(url: str) -> str:
    """'https://x/cdn/samha-dubai-chocolate-milk-edition-front.jpg?v=1' ->
    'samha dubai chocolate milk edition front'"""
    name = unquote(urlparse(url or "").path.rsplit("/", 1)[-1])
    stem = name.rsplit(".", 1)[0] if "." in name else name
    return " ".join(re.split(r"[_\-+.\s]+", stem)).strip()


def image_text(cand_url: str, ctx: str = "") -> str:
    """Everything the page says about one image: its file name words + alt/title/caption."""
    return f"{file_words(cand_url)} | {ctx or ''}".strip(" |")


PROVEN_VARIANT_CATS = ("food", "cosmetics", "game", "battery", "health")

JUDGE_PROMPT = """You check whether a shop's image belongs to a product in our catalogue.
You do NOT see the picture, only text about it from the shop's page.
Catalogue product: "{desc}"
Category: {cat}. Brand: {brand}. Product codes: {codes}. Must match: {variant}.
{examples}
Decide for this image:
 page title: {title}
 image file name: {file}
 image alt text / caption: {ctx}
 the page shows our barcode: {bc}; the page shows our product code: {mc}
Answer ONLY with JSON: {{"same_product": true or false, "variant_ok": "yes" or "no" or "unknown",
 "is_product_photo": true or false, "confidence": 0-100, "reason": "one short sentence"}}
Rules: another colour, shade, size, pack count, platform or edition is NOT the same product.
A logo, banner, size chart or other site graphic is not a product photo.
If the text is not enough to decide, give confidence below 50."""


def pick_examples(cache, product, cat, n):
    """Few-shot examples from our own decisions: same category, most similar description first;
    about half correct ('yes') and half wrong ('no') when both exist."""
    if not cache or n <= 0:
        return []
    rows = [r for r in cache.get_examples(cat) if r["item"] != product.get("_KEY")]
    if not rows:
        return []
    mine = set(desc_tokens(product.get("ITEM_DESC", "")))

    def sim(r):
        t = set(desc_tokens(r["desc"]))
        return (len(mine & t) / (len(mine | t) or 1), r["source"] == "user")

    yes = sorted([r for r in rows if r["verdict"] == "yes"], key=sim, reverse=True)
    no = sorted([r for r in rows if r["verdict"] == "no"], key=sim, reverse=True)
    k_no = min(len(no), n // 2)
    return yes[:n - k_no] + no[:k_no]


def format_examples(rows):
    if not rows:
        return "No earlier decisions for this category yet."
    lines = ["Earlier decisions for similar products (learn from them):"]
    for r in rows:
        lines.append(f'- product "{r["desc"]}" | image text: {r["context"][:220]} '
                     f'=> {"CORRECT image" if r["verdict"] == "yes" else "WRONG image"}')
    return "\n".join(lines)


def example_context(evidence, cand_url, ctx):
    """How an example is stored: page title + image file name + alt text."""
    return (f'page title: {(evidence or {}).get("page_title", "")[:120]} | file: {file_words(cand_url)[:100]}'
            f' | alt: {(ctx or "")[:120]}')


def vision_identity(desc: str) -> str:
    """What the vision answer depends on: the model code (shared by all sizes of a Lacoste
    style+colour) or the product name without pack size. Not the barcode - it is per size and
    not visible in the photo."""
    codes = model_codes(desc)
    return codes[0] if codes else " ".join(product_desc(desc).upper().split())


class OllamaVerifier(BaseVerifier):
    def __init__(self, llm=None, cache=None):
        self.llm = llm or OllamaVision()
        self.cache = cache

    def available(self):
        return self.llm.available()

    def _text_score(self, ev):
        s = 0.0
        s += 40 if ev.get("barcode_match") else 0
        s += 25 if ev.get("model_match") else 0
        s += 15 if ev.get("brand_match") else 0
        s += 20 * float(ev.get("name_overlap", 0))
        s += 10 if ev.get("size_match") else 0      # wanted unit size in title/h1/meta/URL
        s += 5 if ev.get("pack_match") else 0       # and the exact multipack (15 x 220 g)
        s += 10 if ev.get("variant_match") else 0   # variant word (DARK) in title/h1/meta/URL
        return min(100.0, s), []

    def rule_verify(self, product, evidence, image_url, *other_urls):
        """No-vision rules, fastest first:
        1. product card: the page's JSON-LD Product carries this barcode/model code (gtin/sku/mpn)
           and this is one of that card's images ('id'), or the barcode is on a page with exactly
           one product card ('single');
        2. file name: page shows barcode/model code AND the image file name contains it."""
        if not config.SKIP_VISION_ON_STRONG_EVIDENCE:
            return None
        from image_search.page_images import image_base
        bases = set(evidence.get("card_images") or [])
        if bases and any(image_base(u) in bases for u in (image_url, *other_urls) if u):
            text, _ = self._text_score(evidence)
            how = ("its barcode/model code (gtin/sku)" if evidence.get("card_rule") == "id"
                   else "the barcode on the page and only one product card")
            return VerificationResult(
                "VERIFIED", round(text, 1),
                f"no vision: shop's product card for {how} lists this image; "
                f"brand {'on page' if evidence.get('brand_match') else 'not seen'}; "
                f"name overlap {evidence.get('name_overlap', 0):.2f}",
                {"rule": "card-" + evidence.get("card_rule", ""), "text_score": text})
        return self._filename_rule(product, evidence, image_url)

    def _filename_rule(self, product, evidence, image_url):
        """Conclusive evidence without the vision model, or None (then call verify()).

        VERIFIED only when the page shows the barcode or model code AND the image URL/file name
        contains the barcode, model code or style+colour code (e.g. L1212_F9F_20.jpg). A page
        match alone is not enough: big pages can mention other products' codes, and og:image is
        often a banner - those cases still go to the vision model."""
        from urllib.parse import urlparse
        from search_queries.item_description import image_ids, url_has_id
        page_hit = evidence.get("barcode_match") or evidence.get("model_match")
        ids = image_ids(product.get("BARCODE", ""), product.get("ITEM_DESC", ""))
        if not (page_hit and url_has_id(urlparse(image_url).path, ids)):
            return None
        text, _ = self._text_score(evidence)
        what = "barcode" if evidence.get("barcode_match") else "model code"
        return VerificationResult(
            "VERIFIED", round(text, 1),
            f"no vision: page {what} + product code in image file name; "
            f"brand {'on page' if evidence.get('brand_match') else 'not seen'}; "
            f"name overlap {evidence.get('name_overlap', 0):.2f}",
            {"rule": True, "text_score": text})

    # ---------- 2. the image's own words (file name + alt/caption from the cached HTML)
    def context_verify(self, product, evidence, cand_url, ctx=""):
        """Conclusive answers from the text describing this one image, or None:
        - it names another variant (MILK when DARK is wanted, NW48 for NW47, PS4 for PS5) or
          another size -> REVIEW_REQUIRED (score 20, 'reject'): never the main image
        - it carries our barcode / product code and the page shows it too -> VERIFIED"""
        desc = product.get("ITEM_DESC", "")
        text = image_text(cand_url, ctx)
        vi = variant_info(desc)
        if vi:
            vc = variant_check(text, vi)
            if vc["conflict"]:
                what = (f"image text names another variant ({'/'.join(vc['conflict'])}"
                        f"{', wanted ' + '/'.join(vc['missing']) if vc['missing'] else ''}): {text[:120]}")
                if item_shorthand.category_of(desc) in PROVEN_VARIANT_CATS:
                    # chocolate type, cosmetic shade, game platform/edition, pack count: a file
                    # name / alt text naming another one is proof -> never the chosen image
                    return VerificationResult("REVIEW_REQUIRED", 20.0, "no vision: " + what,
                                              {"rule": "context-conflict", "reject": True})
                # colours: alt texts mention case/strap colours too -> only a cap, kept for review
                return VerificationResult("REVIEW_REQUIRED", 40.0, "no vision: " + what,
                                          {"rule": "context-colour"})
        si = size_info(desc)
        if si and not evidence.get("barcode_match"):
            sc = size_check(text, si)
            if sc["conflict"]:
                # user rule: the right variant in another size is KEPT, flagged for review (a carton
                # '15X220GMS' is often sold online only as 120 g). The variant check above already
                # rejected other variants; an exact-size photo still ranks higher (size_ok).
                return VerificationResult(
                    "REVIEW_REQUIRED", float(getattr(config, "OTHER_SIZE_REVIEW_SCORE", 40)),
                    f"no vision: right product, other size {sc['seen']} (wanted {size_label(si)}) - check size",
                    {"rule": "context-size", "other_size": True})
        page_hit = evidence.get("barcode_match") or evidence.get("model_match")
        ids = image_ids(product.get("BARCODE", ""), desc)
        if page_hit and ctx and url_has_id(ctx, ids):
            t, _ = self._text_score(evidence)
            return VerificationResult(
                "VERIFIED", round(t, 1),
                f"no vision: page {'barcode' if evidence.get('barcode_match') else 'model code'} "
                f"+ product code in the image's alt text ({ctx[:80]})",
                {"rule": "context-id", "text_score": t})
        return None

    # ---------- 3. text LLM judge with few-shot examples of our own decisions
    def llm_judge(self, product, evidence, cand_url, ctx=""):
        """Text-only local LLM. Returns a VerificationResult, or None when it is unsure / off /
        unavailable (then the caller may use the vision model)."""
        if not getattr(config, "LLM_JUDGE_ENABLED", True) or not self.llm or not hasattr(self.llm, "judge"):
            return None
        desc = product.get("ITEM_DESC", "")
        cat = item_shorthand.category_of(desc)
        vi = variant_info(desc)
        variant = ", ".join(vi["required"]) if vi and vi.get("required") else "nothing special"
        mc = ("yes" if evidence.get("model_match") else "no") if evidence.get("model_match") is not None else "no code known"
        key_src = "|".join([vision_identity(desc), cat, evidence.get("page_title", "")[:120],
                            file_words(cand_url), ctx or "", str(evidence.get("barcode_match")), mc])
        key = hashlib.sha1(key_src.encode("utf-8", "ignore")).hexdigest()
        ans = self.cache.get_llm(key) if self.cache else None
        if ans is not None:
            log.info("    LLM judge: same image text already judged - reusing answer (0 s)")
        else:
            ex = pick_examples(self.cache, product, cat, getattr(config, "LLM_EXAMPLES", 4))
            prompt = JUDGE_PROMPT.format(
                desc=product_desc(desc), cat=cat, brand=item_shorthand.search_brand(desc, cat),
                codes=", ".join(model_codes(desc)[:3]) or "none", variant=variant,
                examples=format_examples(ex), title=evidence.get("page_title", "")[:160] or "?",
                file=file_words(cand_url)[:120] or "?", ctx=(ctx or "none")[:240],
                bc="yes" if evidence.get("barcode_match") else "no", mc=mc)
            t0 = time.time()
            try:
                ans = self.llm.judge(prompt)
            except Exception as e:
                log.warning("    LLM judge failed after %.0f s: %s", time.time() - t0, e)
                return None
            log.info("    LLM judge: done in %.0f s (%d example(s)) - same %s, variant %s, conf %s, %s",
                     time.time() - t0, len(ex), ans.get("same_product"), ans.get("variant_ok"),
                     ans.get("confidence"), str(ans.get("reason", ""))[:100])
            if self.cache:
                self.cache.put_llm(key, ans)
        try:
            conf = float(ans.get("confidence") or 0)
        except (TypeError, ValueError):
            conf = 0.0
        same = ans.get("same_product") is True or str(ans.get("same_product")).lower() == "true"
        photo = ans.get("is_product_photo") is not False and str(ans.get("is_product_photo")).lower() != "false"
        variant_ok = str(ans.get("variant_ok", "unknown")).lower()
        text, _ = self._text_score(evidence)
        why = f"LLM judge (text, no vision): {ans.get('reason', '')} (conf {conf:.0f}, variant {variant_ok})"
        details = {"llm": ans, "text_score": text}
        if conf < getattr(config, "LLM_JUDGE_MIN_CONF", 70):
            return None                                        # unsure -> vision may decide
        if not same or not photo or variant_ok == "no":
            return VerificationResult("REVIEW_REQUIRED", round(min(0.5 * text + 0.5 * (100 - conf), 40), 1),
                                      why, {**details, "reject": True})
        score = round(0.5 * text + 0.5 * conf, 1)
        has_hard_id = bool(evidence.get("barcode_match") or evidence.get("model_match"))
        # the judge only saw words: VERIFIED needs words about THIS image (file name / alt text
        # naming the brand or the product), not just a matching page title
        img_words = set(re.findall(r"[A-Z0-9]{3,}", image_text(cand_url, ctx).upper()))
        brand_words = set(re.findall(r"[A-Z0-9]{3,}", " ".join(brand_forms(desc)).upper()))
        about_image = bool(img_words & (set(desc_tokens(desc)) | brand_words))
        if score >= config.VERIFIED_MIN_SCORE and has_hard_id and variant_ok != "no" and about_image:
            return VerificationResult("VERIFIED", score, why, details)
        if score >= config.LIKELY_MIN_SCORE:
            return VerificationResult("LIKELY_MATCH", score, why, details)
        return None                                            # weak yes -> vision may decide

    def learn(self, product, evidence, cand_url, ctx, verdict, source):
        """Store a decision as a few-shot example for later LLM calls (rules and users only:
        never the LLM's own answers, so it cannot teach itself its mistakes)."""
        if not self.cache:
            return
        desc = product.get("ITEM_DESC", "")
        self.cache.add_example(product.get("_KEY", ""), item_shorthand.category_of(desc), desc,
                               example_context(evidence, cand_url, ctx), verdict, source)

    def verify(self, product, image_bytes, evidence, sha=None) -> VerificationResult:
        """Text score (this product's own page evidence) + vision answer. The vision answer is
        cached per (image sha256, product identity), so size variants that show the same photo
        are checked once; the text score is always recomputed."""
        text, _ = self._text_score(evidence)
        notes = []
        if evidence.get("barcode_match"):
            notes.append("barcode found on page")
        if evidence.get("model_match"):
            notes.append("model/ref matches")
        elif evidence.get("model_match") is False:
            notes.append("model/ref NOT found on page")
        if evidence.get("brand_match"):
            notes.append("brand on page")
        if evidence.get("size_match"):
            notes.append("size on page" + (" (exact pack)" if evidence.get("pack_match") else ""))
        notes.append(f"name overlap {evidence.get('name_overlap', 0):.2f}")

        ident = vision_identity(product["ITEM_DESC"])
        v = self.cache.get_vision(sha, ident) if (self.cache and sha) else None
        if v is not None:
            log.info("    vision: same image already checked for %r - reusing answer (0 s): "
                     "conf %s, match %s, variant %s", ident, v.get("confidence"),
                     v.get("matches_description"), v.get("variant_matches"))
        else:
            log.info("    vision model: checking image (product %r) ...", ident)
            t0 = time.time()
            try:
                v = self.llm.inspect(image_bytes, PROMPT.format(
                    desc=product_desc(product["ITEM_DESC"]), brand=product.get("BRAND", "") or product["ITEM_DESC"].split(" ")[0],
                    barcode=product["BARCODE"], size_rule=size_rule(product["ITEM_DESC"])))
            except Exception as e:
                log.error("    vision model failed after %.0f s: %s", time.time() - t0, e)
                return VerificationResult("REVIEW_REQUIRED", round(text * 0.5, 1),
                                          f"vision model unavailable ({e}); " + "; ".join(notes))
            log.info("    vision model: done in %.0f s - conf %s, match %s, variant %s, %s",
                     time.time() - t0, v.get("confidence"), v.get("matches_description"),
                     v.get("variant_matches"), str(v.get("reason", ""))[:120])
            if self.cache and sha:
                self.cache.put_vision(sha, ident, v)      # never the failure path above

        conf = float(v.get("confidence") or 0)
        is_photo = bool(v.get("is_product_photo"))
        logo = bool(v.get("is_logo_or_promo"))
        matches = bool(v.get("matches_description"))
        variant = str(v.get("variant_matches", "unknown")).lower()
        vision = conf if (matches and is_photo and not logo) else min(conf, 30.0)
        if variant == "no":
            vision = min(vision, 40.0)
        score = round(0.5 * text + 0.5 * vision, 1)
        notes.append(f"vision: {v.get('reason', '')} (conf {conf:.0f}, variant {variant})")
        details = {"vision": v, "text_score": text}

        if logo or not is_photo:
            return VerificationResult("REVIEW_REQUIRED", min(score, 40.0),
                                      "logo/promo/non-product image; " + "; ".join(notes), details)
        has_hard_id = bool(evidence.get("barcode_match") or evidence.get("model_match"))
        if (score >= config.VERIFIED_MIN_SCORE and has_hard_id and matches
                and conf >= config.VERIFIED_MIN_VISION_CONF and variant != "no"):
            status = "VERIFIED"
        elif score >= config.LIKELY_MIN_SCORE and matches and variant != "no":
            status = "LIKELY_MATCH"
        else:
            status = "REVIEW_REQUIRED"
        return VerificationResult(status, score, "; ".join(notes), details)
