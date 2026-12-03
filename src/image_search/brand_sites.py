"""Direct product lookup on brand websites via their public sitemaps - no search engine.

Each configured brand (config.BRAND_SITEMAPS) publishes a product sitemap listing every product
URL. It is downloaded once (cached in cache/sitemaps/, refreshed after SITEMAP_MAX_AGE_DAYS),
turned into an index  model-code -> product URL, and products are matched by the model code
in ITEM_DESC. Only plain HTTP with normal headers is used; robots.txt Crawl-delay is respected
by PAGE_FETCH_DELAY. Sites that refuse (403/429/challenge) are simply not used.

Probe results (2026-11-22): lacoste.com/gb and apple.com/ae answer plain requests (200, no
challenge); maccosmetics.* answer but every page embeds hundreds of shade codes, so code
matching there would give false positives - not configured."""
import logging
import re
import time

import requests

import config
import http_health
from search_queries.item_description import brand_of, compact, model_codes

log = logging.getLogger(__name__)


# ---- key extractors: product URL -> list of index keys (compact upper-case)
def _key_lacoste(url):
    """.../polo-shirts/short-sleeves/L1212-00-F9F.html -> ['L121200F9F']"""
    m = re.search(r"/([^/?#]+)\.html", url)
    return [compact(m.group(1))] if m else []


def _key_apple(url):
    """.../shop/product/mk804zm/a/some-band -> ['MK804']"""
    m = re.search(r"/shop/product/([a-z0-9]{5})[a-z0-9]{0,3}/a/", url, re.I)
    return [m.group(1).upper()] if m else []


KEY_FUNCS = {"lacoste": _key_lacoste, "apple": _key_apple}


# ---- lookup keys for a product, best (most specific) first: (key, match-level)
def _lookups_lacoste(code):
    parts = [x for x in code.split("-") if x]
    out = [(compact(code), "exact")]
    if len(parts) >= 3:
        out.append((compact("-".join(parts[:2])), "style"))
    if len(parts) >= 2:
        out.append((compact(parts[0]), "style"))
    return out


def _lookups_apple(code):
    m = re.match(r"^([A-Z0-9]{5})[A-Z]{1,3}/A$", code)
    return [(m.group(1), "exact")] if m else []


LOOKUP_FUNCS = {"lacoste": _lookups_lacoste, "apple": _lookups_apple}


class BrandSiteResting(Exception):
    """A brand's website refused several requests in a row; it is rested until `until`."""
    def __init__(self, brand, until):
        super().__init__(f"{brand} website resting until {time.strftime('%H:%M', time.localtime(until))}")
        self.brand, self.until = brand, until


class BrandSites:
    def __init__(self):
        self.indexes = {}          # brand -> {key: url}
        self.failed = set()        # brands whose sitemap could not be loaded this run
        self.rest_until = {}       # brand -> time the brand may be used again

    def check_health(self, brand):
        """Raise BrandSiteResting if the brand's site keeps refusing us (403/429...)."""
        domains = config.BRAND_SITEMAPS[brand].get("domains", [])
        if http_health.refusals(domains) >= config.BRAND_REFUSAL_LIMIT:
            self.rest_until[brand] = time.time() + config.BRAND_REST_MINUTES * 60
            http_health.reset(domains)
            log.warning("[brandsite] %s refused %d requests in a row - resting it for %d min "
                        "(not pushing through)", brand, config.BRAND_REFUSAL_LIMIT,
                        config.BRAND_REST_MINUTES)
        if time.time() < self.rest_until.get(brand, 0):
            raise BrandSiteResting(brand, self.rest_until[brand])

    # ---- sitemap download + index
    def _get(self, url):
        headers = dict(config.PAGE_HEADERS, **{"User-Agent": config.USER_AGENT})
        r = requests.get(url, headers=headers, timeout=60)
        if r.status_code in (401, 403, 429) or re.search(r"captcha|just a moment", r.text[:3000], re.I):
            raise RuntimeError(f"sitemap refused ({r.status_code}): {url}")
        r.raise_for_status()
        return r.text

    def _sitemap_text(self, brand, i, url):
        config.SITEMAP_DIR.mkdir(parents=True, exist_ok=True)
        path = config.SITEMAP_DIR / f"{re.sub(r'[^a-z0-9]+', '_', brand.lower())}_{i}.xml"
        fresh = path.exists() and time.time() - path.stat().st_mtime < config.SITEMAP_MAX_AGE_DAYS * 86400
        if fresh:
            return path.read_text(encoding="utf-8", errors="ignore")
        text = self._get(url)
        path.write_text(text, encoding="utf-8")
        time.sleep(1.0)
        return text

    def _index(self, brand):
        if brand in self.indexes or brand in self.failed:
            return self.indexes.get(brand)
        cfg = config.BRAND_SITEMAPS[brand]
        keyf = KEY_FUNCS[cfg["key"]]
        idx, failed = {}, 0
        for i, url in enumerate(cfg["sitemaps"]):  # each sitemap on its own: one failing part
            try:                                   # keeps what the others gave
                text = self._sitemap_text(brand, i, url)
            except Exception as e:
                failed += 1
                log.warning("[brandsite] %s sitemap %d unavailable (%s)", brand, i + 1, e)
                continue
            for loc in re.findall(r"<loc>\s*(.*?)\s*</loc>", text):
                loc = loc.replace("&amp;", "&")
                for k in keyf(loc):
                    idx.setdefault(k, loc)
        if failed == len(cfg["sitemaps"]):
            log.error("[brandsite] %s: no sitemap available - using search engines instead", brand)
            self.failed.add(brand)
            return None
        log.info("[brandsite] %s: %d product URLs indexed%s", brand, len(idx),
                 f" ({failed} of {len(cfg['sitemaps'])} sitemap(s) unavailable)" if failed else "")
        self.indexes[brand] = idx
        return idx

    # ---- product lookup
    def lookup(self, product) -> list:
        """Ranked-result dicts (engine 'brandsite') for this product, best first; [] if the
        brand is not configured or the model code is not in the brand's sitemap."""
        if not getattr(config, "BRAND_SITES_ENABLED", False):
            return []
        desc = product.get("ITEM_DESC", "")
        brand = brand_of(desc)
        if brand not in config.BRAND_SITEMAPS:
            return []
        self.check_health(brand)
        idx = self._index(brand)
        codes = model_codes(desc)
        if not idx or not codes:
            return []
        kind = config.BRAND_SITEMAPS[brand]["key"]
        code = codes[0]
        out = []
        for key, level in LOOKUP_FUNCS[kind](code):
            url = idx.get(key)
            if not url or any(r["url"] == url for r in out):
                continue
            if level == "style" and kind == "lacoste" and "-" in code:
                # the colour page usually exists even when only the style is in the sitemap
                guess = url.rsplit("/", 1)[0] + f"/{code}.html"
                if guess != url:
                    out.append(self._result(guess, brand, code, "colour-guess", 0.92))
            if level == "exact" and kind == "lacoste" and "-" not in code:
                level = "exact-no-colour"    # e.g. NF2991AA: page shows several colours
            out.append(self._result(url, brand, code, level, 0.85 if level == "style" else 0.95))
            break
        return out

    @staticmethod
    def _result(url, brand, code, level, relevance):
        return {"url": url, "title": f"{brand} {code} ({level} match in brand sitemap)",
                "snippet": "", "engine": "brandsite", "relevance": relevance,
                "is_trusted": True, "is_official": True, "match": level}
