"""More information pages through the Groq search API (user 2026-12-14: "we collect more cache with good quality").

When a product's information pages (info_pages, from the cache and the photo search) are fewer than
INFO_PAGES_MIN, Groq's browser_search is asked for the web addresses of THIS product's pages - no Ecosia /
Google, so no robot check. We download every address ourselves and keep it only when it passes the same
identity gate as every page, and - the "valid product card" rule - shows our barcode or model code
(identity 'barcode' / 'model'; a page matched by name only is not taken from this source).

One request per product, its answer saved in the cache (a re-run asks nothing). Template pages only,
never photos (memory: API search is for template pages). Settings: config.INFO_PAGE_FINDER*.
"""
import hashlib
import logging
import re

import config
from search_queries import item_description, item_shorthand

log = logging.getLogger(__name__)

PROMPT_VERSION = 1           # part of the saved-answer key: a new prompt asks again


def question(product) -> str:
    """The request: the addresses of this product's pages, the brand's own page first."""
    desc = product.get("ITEM_DESC", "")
    brand = item_shorthand.search_brand(desc) or item_description.brand_of(desc)
    codes = [c for c in item_description.model_codes(desc)][:1]
    name = item_description.clean_description(desc)
    return (f"Find web pages about this exact product.\n"
            f"Barcode (EAN/GTIN): {product.get('BARCODE', '')}\nBrand: {brand}\n"
            + (f"Model code: {codes[0]}\n" if codes else "")
            + f"Name: {name}\n\n"
            f"Search by the barcode, then by the model code or name. List up to {config.INFO_PAGE_FINDER_URLS} "
            "addresses of product pages that show THIS product (same barcode or model code, same size and "
            "variant): the brand's own product page first, then shop pages with a product specification. No "
            "search result pages, category pages, news, blogs, forums or videos. Do not open more than 2 pages.\n"
            'JSON only: {"urls": ["<page address>", ...]}')


def saved_key(product) -> str:
    return "pagefinder-groq-" + str(PROMPT_VERSION) + "-" + hashlib.sha1(
        (product.get("BARCODE", "") + "|" + product.get("ITEM_DESC", "")).encode("utf-8")).hexdigest()


def find_urls(product, cache, ask=None) -> list:
    """The page addresses the search API gives for this product (saved answer first). [] when the finder is
    off, the template is not in INFO_PAGE_FINDER_TEMPLATES, or the request fails."""
    if config.INFO_PAGE_FINDER != "groq":
        return []
    templates = config.INFO_PAGE_FINDER_TEMPLATES
    if templates and product.get("DDF_TEMPLATE") not in templates:
        return []
    key = saved_key(product)
    answer = cache.get_llm(key) if cache is not None else None
    if answer is None:
        from template_filling import online_answer, usage_ledger
        try:
            with usage_ledger.for_products([product]):
                answer = (ask or online_answer.ask_groq_online)(question(product))
        except Exception as e:                       # no key left, rate limits: the run goes on without
            log.warning("    page finder (groq) failed: %s", str(e)[:200])
            return []
        if cache is not None:
            cache.put_llm(key, answer)
    urls = [u for u in (answer or {}).get("urls") or [] if isinstance(u, str)]
    urls += [u for u in ((answer or {}).get("_pages") or {}) if u not in urls]      # pages the tool opened
    clean = []
    for url in urls:
        url = url.strip()
        if re.match(r"https?://", url) and url not in clean and not re.search(
                r"/search\b|[?&](?:q|query|search|k)=|google\.|bing\.|ecosia\.|youtube\.|facebook\.|instagram\.",
                url, re.I):
            clean.append(url)
    log.info("    page finder (groq): %d address(es) for %s", len(clean), product.get("_KEY", ""))
    return clean[:config.INFO_PAGE_FINDER_URLS]
