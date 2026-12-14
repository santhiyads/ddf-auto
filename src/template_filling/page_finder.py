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

PROMPT_VERSION = 3           # part of the saved-answer key: a new prompt asks again


def question(product) -> str:
    """The request: a search, the addresses of the results only (no page opened: page text costs tokens;
    we download and check every address ourselves)."""
    desc = product.get("ITEM_DESC", "")
    brand = item_shorthand.search_brand(desc) or item_description.brand_of(desc)
    name = item_description.clean_description(desc)
    if brand and not name.lower().startswith(brand.lower()):
        name = f"{brand} {name}"
    codes = item_description.model_codes(desc)[:1]
    if codes and codes[0].lower() not in name.lower():
        name = f"{name} {codes[0]}"                 # the model code finds the brand's own page
    return (f"Search the web for: {product.get('BARCODE', '')} {name}\n"
            "Do NOT open any page: use only the search results list. Reply with JSON text only, not a tool call: "
            f'{{"urls": [up to {config.INFO_PAGE_FINDER_URLS} addresses of product pages of this exact product, '
            "the brand's own site first, no search / category / news / video pages]}")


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
                answer = (ask(question(product)) if ask else
                          online_answer.ask_groq_online(question(product), profile_name="finder_groq"))
        except Exception as e:                       # no key left, rate limits: the run goes on without
            log.warning("    page finder (groq) failed: %s", str(e)[:200])
            return []
        if cache is not None:
            cache.put_llm(key, answer)
    clean = [url for url in ranked_urls(product, answer) if usable(url)]
    log.info("    page finder (groq): %d address(es) for %s", len(clean), product.get("_KEY", ""))
    return clean[:config.INFO_PAGE_FINDER_URLS]


_NOT_A_PRODUCT_PAGE = re.compile(r"/search\b|[?&](?:q|query|search|k)=|google\.|bing\.|ecosia\.|exa\.ai|youtube\.|"
                                 r"facebook\.|instagram\.|/collections?/|/category/|/group/", re.I)


def usable(url) -> bool:
    return bool(re.match(r"https?://", url or "")) and not _NOT_A_PRODUCT_PAGE.search(url)


def ranked_urls(product, answer) -> list:
    """The addresses to try, best first, from the search tool's REAL results (answer['_results']); the model's
    own list only orders them (an address it names that no search returned is not used: the small model
    makes some up). Order: our barcode in the address, the brand's site, named by the model, then the
    addresses most searches returned."""
    from collections import Counter
    from search_queries import brand_websites
    answer = answer or {}
    results = [u.strip() for u in answer.get("_results") or [] if isinstance(u, str)]
    named = [u.strip() for u in answer.get("urls") or [] if isinstance(u, str)]
    if not results:                                 # an old saved answer / a tool without results
        results = named + list(answer.get("_pages") or {})
    seen = Counter(results)
    barcode, desc = product.get("BARCODE", ""), product.get("ITEM_DESC", "")

    def rank(url):
        brand = brand_websites.is_brand_host(url, desc) if desc else False
        return (0 if barcode and barcode in url else 1, 0 if brand else 1, 0 if url in named else 1, -seen[url])
    return sorted(dict.fromkeys(results), key=rank)
