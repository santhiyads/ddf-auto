"""Ranks/filters search results and decides whether they are 'sufficient'."""
import re
from urllib.parse import urlparse, urlunparse, parse_qsl, urlencode

import config
from search_queries.barcode_numbers import barcode_variants
from search_queries.brand_websites import is_brand_host, trusted_domains
from search_queries.item_description import brand_forms, compact, desc_tokens, model_codes, size_check, size_info, variant_check, variant_info

JUNK_DOMAINS = ("facebook.", "instagram.", "twitter.", "x.com", "youtube.", "youtu.be",
                "tiktok.", "reddit.", "pinterest.", "linkedin.", "quora.", "wikipedia.",
                "ecosia.org", "google.", "bing.com", "duckduckgo.")
RETAILER_HINTS = ("amazon.", "ebay.", "chrono24.", "jomashop.", "watchbox.", "shop", "store",
                  "buy", "mall", "market", "boutique", "walmart.", "target.", "bestbuy.",
                  "sephora.", "zalando.", "farfetch.", "mytheresa.", "harrods.", "selfridges.",
                  "lazada.", "shopee.", "noon.", "ubuy.")
PRODUCT_PATH = re.compile(r"/(product|products|p|dp|item|itm|pd|shop|watches?|catalog)/", re.I)
TRACKING = {"utm_source", "utm_medium", "utm_campaign", "utm_term", "utm_content",
            "gclid", "fbclid", "ref", "ved", "srsltid"}   # srsltid: Google's per-search tag
# listing / category / search pages: many products, so their images are usually other items
# (Patchi '/products/all' showed 160/305/745/985 g boxes for a 145 g bar)
_LISTING = re.compile(
    r"/products/?(all)?/?$|/products\?|/category/|/categories/|/search\b|/s$|/b$|/brand/|/brands/"
    r"|/stores/|/shop/?$|/shop-all|/all-products|/collections/[^/]+/?$"
    # shop information / content pages, not one product ('barandcocoa.com/pages/country/united-
    # arab-emirates' gave a gift-box picture for a Samha bar), blog articles
    r"|/pages/|/blogs?/|/news/|/about|/contact"
    r"|-category/|/page/\d+/?$", re.I)            # 'shop.com/product-category/men/page/6/' (2026-12-09)
_LISTING_QS = re.compile(r"(^|&)(k|q|query|search|node|cat|category)=", re.I)


def is_listing_url(url: str) -> bool:
    """A page that lists many products rather than showing one (category, collection, search)."""
    p = urlparse(url)
    path = p.path or "/"
    if _LISTING.search(path):
        return True
    if re.fullmatch(r"(/[a-z]{2}(-[a-z]{2})?){0,2}/?", path, re.I):
        return True                          # home page ('patchi.com/', '/en', '/us/en')
    return path.rstrip("/") in ("", "/s", "/b", "/search") and bool(_LISTING_QS.search(p.query))


def normalize_url(url: str) -> str:
    p = urlparse(url)
    q = urlencode([(k, v) for k, v in parse_qsl(p.query) if k.lower() not in TRACKING])
    path = p.path.replace("/index.php//", "/")      # 'ghassan-dubai.com/index.php//product/...'
    return urlunparse((p.scheme.lower(), p.netloc.lower().removeprefix("www."),
                       path.rstrip("/"), "", q, ""))


def merge_dedupe(*lists) -> list:
    seen, out = set(), []
    for lst in lists:
        for r in lst:
            key = normalize_url(r["url"])
            if key not in seen:
                seen.add(key)
                out.append(r)
    return out


def _host_in(host, domains):
    host = host.removeprefix("www.")
    return any(host == d.lower().removeprefix("www.") or host.endswith("." + d.lower().removeprefix("www."))
               for d in domains)


def _score(r, barcodes, brand, toks, codes, trusted, si=None, vi=None):
    host = urlparse(r["url"]).netloc.lower()
    if any(j in host for j in JUNK_DOMAINS):
        return 0.0, False, False
    text = f'{r.get("title","")} {r.get("snippet","")} {r["url"]}'.upper()
    s = 0.0
    if any(b in text for b in barcodes if len(b) >= 8):
        s += 0.5
    if codes and any(compact(c) in compact(text) for c in codes):
        s += 0.3
    if toks:
        s += 0.3 * sum(t in text for t in toks) / len(toks)
    r["_evidence"] = round(s, 3)            # product evidence only (barcode, code, words) - no domain bonus
    is_trusted = _host_in(host, trusted)
    keys = [compact(b).lower() for b in (brand if isinstance(brand, (list, tuple)) else [brand])]
    official = any(len(k) >= 3 and k in host.replace("-", "") for k in keys)   # elizabetharden.com for E ARDEN
    if is_trusted:
        s += 0.3
    elif official:
        s += 0.2
    elif any(h in host for h in RETAILER_HINTS):
        s += 0.08
    if is_listing_url(r["url"]):
        s -= 0.15                            # category / search page, not one product
    elif PRODUCT_PATH.search(urlparse(r["url"]).path):
        s += 0.07
    code_hit = (bool(codes) and any(compact(c) in compact(text) for c in codes)) \
        or any(b in text for b in barcodes if len(b) >= 8)
    if vi and not code_hit:                  # variant word (DARK vs MILK); barcode/code proves it
        vc = variant_check(text, vi)
        # another variant named (MILK for DARK, PS4 for PS5) is strong; a snippet that simply
        # doesn't mention the colour/platform is weak evidence
        s += 0.15 if vc["match"] else (-0.3 if vc["conflict"] else -0.1)
    if si:                                   # wanted unit size (220 g / 50 ml) in title/snippet/URL
        sc = size_check(text.replace("-", " "), si)
        s += 0.1 if sc["match"] else (-0.15 if sc["conflict"] else 0)
        s += 0.05 if sc["pack"] else 0
    if urlparse(r["url"]).path.lower().endswith((".pdf", ".doc", ".xls")):
        s -= 0.3
    return min(max(s, 0.0), 1.0), official or is_trusted, is_trusted


def rank_results(results, barcode, desc) -> list:
    brand, toks, codes = brand_forms(desc), desc_tokens(desc), model_codes(desc)
    barcodes, trusted = barcode_variants(barcode), trusted_domains(desc)
    si, vi = size_info(desc), variant_info(desc)
    out = []
    for r in results:
        r = dict(r)
        sc, off, tr = _score(r, barcodes, brand, toks, codes, trusted, si, vi)
        ev = r.pop("_evidence", 0.0)
        listing = is_listing_url(r["url"])
        # the brand's own page of THIS product (our model code / barcode in its title, snippet or URL):
        # the first trusted source - ranked and opened before every shop (BRAND_SITE_FIRST)
        text = f'{r.get("title", "")} {r.get("snippet", "")} {r["url"]}'.upper()
        proof = (bool(codes) and any(compact(c) in compact(text) for c in codes)) \
            or any(b in text for b in barcodes if len(b) >= 8)
        brand_page = bool(config.BRAND_SITE_FIRST and sc > 0 and proof and not listing
                          and is_brand_host(r["url"], desc))
        out.append({**r, "relevance": round(sc, 3), "evidence": ev, "is_official": off,
                    "is_trusted": tr, "is_listing": listing, "is_brand_page": brand_page,
                    "shows_code": proof})
    return sorted(out, key=lambda x: (x["is_brand_page"], x["relevance"], x["is_trusted"], x["is_official"]),
                  reverse=True)


def is_sufficient(ranked) -> bool:
    """Enough to stop searching: MIN_RELEVANT_RESULTS decent results, or STRONG_HITS_ENOUGH
    results that match the barcode/model code strongly (saves searches -> fewer robot checks)."""
    # only links that show THIS product count: a trusted / official domain alone ('patchi.com/'
    # home page, gift-box pages) or a listing page must not stop the description searches
    min_ev = config.MIN_RESULT_EVIDENCE
    real = [r for r in ranked if r.get("evidence", 1.0) >= min_ev and not r.get("is_listing")]
    good = [r for r in real if r["relevance"] >= config.RELEVANCE_THRESHOLD]
    strong = [r for r in real if r["relevance"] >= config.STRONG_RESULT_SCORE]
    return len(good) >= config.MIN_RELEVANT_RESULTS or len(strong) >= config.STRONG_HITS_ENOUGH
