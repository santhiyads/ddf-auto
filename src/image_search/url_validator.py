"""Local-LLM check of search results BEFORE fetching pages.

The model sees only the product (brand / description / barcode) and each result's URL, title and
snippet, and says whether it is a product page for the same product. One batched call per product;
verdicts are cached in SQLite. If Ollama is down the check is skipped (rules alone decide)."""
import logging

import config
from search_queries.barcode_numbers import search_barcode
from search_queries.item_description import brand_forms, model_codes, product_desc, size_info, size_label

log = logging.getLogger(__name__)

PROMPT = """You check web search results for a product-image catalogue. Be strict.
Product: "{desc}"
Brand: {brand}
Barcode (EAN/UPC): {barcode}
Model/reference code(s): {codes}

Search results:
{results}

For EVERY result decide:
 "is_product_page": true if the page is a single-product page (shop/brand product detail page),
   false for search/category/listing pages, news, blogs, forums, PDFs, videos, social media,
   barcode-lookup sites without photos, or unrelated pages,
 "same_product": true if the title/snippet/URL indicate exactly this product (same brand AND same
   model/reference or barcode; a different model, colour code, flavour or edition is false),
{size_rule}
 "confidence": integer 0-100 for your answer,
 "reason": a few words.
Answer ONLY with JSON: {{"results": [{{"n": 1, "is_product_page": true, "same_product": true,
"confidence": 80, "reason": "..."}}, ...]}} with one entry per result, using the same n."""


def _size_rule(desc):
    si = size_info(desc)
    if not si:
        return "   (a page selling one single unit or another pack count of the SAME product is fine)"
    return (f'   Required unit size: {size_label(si)}. A page for one unit of {size_label(si)} or for a '
            f'multipack of {size_label(si)} units is the same product; a page for a DIFFERENT unit size '
            f'(another weight/volume) is same_product false.')


def _fmt(results):
    lines = []
    for i, r in enumerate(results, 1):
        lines.append(f'{i}. URL: {r["url"][:200]}\n   Title: {r.get("title", "")[:150]}\n'
                     f'   Snippet: {r.get("snippet", "")[:250]}')
    return "\n".join(lines)


class UrlValidator:
    def __init__(self, llm, cache):
        self.llm, self.cache = llm, cache
        self.enabled = bool(llm) and config.URL_CHECK_ENABLED
        self.last_rejected = []

    def check(self, product: dict, ranked: list) -> list:
        """Adds 'url_check' to the top-N results and drops confident rejections.
        Results below the top-N are kept unchanged (no verdict). Rejected results are kept in
        self.last_rejected (for the report's Links sheet)."""
        self.last_rejected = []
        if not self.enabled or not ranked:
            return ranked
        key = product.get("_KEY") or product.get("BARCODE") or product.get("ITEM", "")
        top = [r for r in ranked if r.get("relevance", 0) > 0][:config.URL_CHECK_TOP_N]
        known = {r["url"]: self.cache.get_url_check(key, r["url"]) for r in top}
        todo = [r for r in top if known[r["url"]] is None]
        if todo:
            try:
                ans = self.llm.ask(PROMPT.format(
                    desc=product_desc(product.get("ITEM_DESC", "")), brand=(brand_forms(product.get("ITEM_DESC", "")) or [""])[-1],
                    barcode=search_barcode(product.get("BARCODE", "")) or "unknown",
                    codes=", ".join(model_codes(product.get("ITEM_DESC", ""))[:3]) or "none",
                    results=_fmt(todo), size_rule=_size_rule(product.get("ITEM_DESC", ""))))
                by_n = {}
                for v in ans.get("results", []) if isinstance(ans, dict) else []:
                    try:
                        by_n[int(v.get("n"))] = v
                    except (TypeError, ValueError):
                        continue
                for i, r in enumerate(todo, 1):
                    v = by_n.get(i)
                    if v is not None:
                        known[r["url"]] = verdict = {
                            "is_product_page": bool(v.get("is_product_page")),
                            "same_product": bool(v.get("same_product")),
                            "confidence": int(float(v.get("confidence") or 0)),
                            "reason": str(v.get("reason", ""))[:120]}
                        self.cache.put_url_check(key, r["url"], verdict)
            except Exception as e:
                log.error("URL check by local model failed (continuing without it): %s", e)
                return ranked

        out = []
        for r in ranked:
            v = known.get(r["url"]) if r in top else None
            if v is not None:
                r = {**r, "url_check": v}
                ok = v["is_product_page"] and v["same_product"]
                if not ok and v["confidence"] >= config.URL_CHECK_MIN_CONF:
                    log.info("  LLM rejected URL (%s, conf %d): %s", v["reason"], v["confidence"],
                             r["url"][:120])
                    self.last_rejected.append(r)
                    continue
                if ok:       # model-approved pages go first among equally relevant results
                    r["relevance"] = round(min(1.0, r["relevance"] + 0.1), 3)
            out.append(r)
        return sorted(out, key=lambda x: (x["relevance"], x.get("is_trusted", False),
                                          x.get("is_official", False)), reverse=True)
