"""Ecosia search: clear ecosia.org cookies -> type the query into the search box like a human
(ECOSIA_HUMAN_TYPING; the direct search URL from the user's DNB script is the fallback) -> wait
until the URL shows THIS query and #search-filters -> save the raw page HTML to
cache/ecosia_html/ -> parse result blocks offline.

CAPTCHA / access-restriction pages still raise SearchBlocked (never bypassed)."""
import hashlib
import html as htmllib
import logging
import re
import time
from urllib.parse import parse_qs, quote, urlparse

from bs4 import BeautifulSoup
from selenium.webdriver.common.by import By

import config
from search_engines.search_base import BaseSearch, SearchFailed

log = logging.getLogger(__name__)

# The user's regexes from cache_read_Ecosia_single_Link.py
_BLOCK_RE = re.compile(r'<div\s*class="result-info__link[^>]*?>([\w\W]*?)</article>', re.I)
_URL_RE = re.compile(r'id="result-link"\s*[^>]*?"\s*href="([^>]*?)"', re.I | re.S)
_TITLE_RE = re.compile(r'<h2\s*data-test-id="result-title"[^>]*?>([^>]*?)</h2>', re.I | re.S)
_DESC_RE = re.compile(r'<div\s*data-test-id="result-description"[\W\w]*?>([^>]*?)</p>', re.I)


def _clean(text):
    text = re.sub(r"<[^>]+>", "", text or "")
    return re.sub(r"\s+", " ", htmllib.unescape(text)).strip()


def _first(rx, text):
    m = rx.findall(text)
    return m[0].strip() if m else ""


def _skip(url):
    host = urlparse(url).netloc.lower()
    return (not url.startswith("http") or "ecosia.org" in host or "bing.com" in host
            or "aclick" in url)


def parse_ecosia_html(page_html: str) -> list:
    """Organic results [{title, url, snippet}] from a saved Ecosia results page."""
    content = (page_html or "").replace("&nbsp;", " ").replace("&quot;", '"')
    out, seen = [], set()

    def add(url, title, snippet):
        url = htmllib.unescape(url or "").strip()
        if not url or _skip(url) or url in seen:
            return
        seen.add(url)
        out.append({"title": _clean(title), "url": url, "snippet": _clean(snippet)[:400]})

    # 1) the user's proven regex patterns
    for block in _BLOCK_RE.findall(content):
        add(_first(_URL_RE, block), _first(_TITLE_RE, block), _first(_DESC_RE, block))

    # 2) DOM fallback (markup variations): each <article> holding a result link
    if not out:
        soup = BeautifulSoup(page_html or "", "html.parser")
        for art in soup.find_all("article"):
            a = (art.find("a", attrs={"data-test-id": "result-link"})
                 or art.find("a", id="result-link") or art.find("a", href=True))
            if not a:
                continue
            t = (art.find(attrs={"data-test-id": "result-title"}) or art.find(["h2", "h3"]))
            d = art.find(attrs={"data-test-id": "result-description"})
            add(a.get("href", ""), t.get_text(" ", strip=True) if t else a.get_text(" ", strip=True),
                d.get_text(" ", strip=True) if d else "")
    return out


def html_path(query: str):
    norm = " ".join((query or "").lower().split())
    slug = re.sub(r"[^a-z0-9]+", "_", norm)[:50].strip("_")
    return config.ECOSIA_HTML_DIR / f"{slug}_{hashlib.sha1(norm.encode()).hexdigest()[:10]}.html"


class EcosiaSearch(BaseSearch):
    name = "ecosia"
    home_url = "https://www.ecosia.org/"
    own_hosts = ("ecosia.org",)
    input_selectors = ('textarea[data-test-id="omnibox-search-form-input"]',   # current (Nov 2026)
                       'textarea[name="q"]', '[data-test-id$="search-form-input"]',
                       'input[type="search"]', 'input[name="q"]')
    blocked_url_markers = ("captcha", "/sorry")
    blocked_text_markers = ("captcha", "verify you are human", "are you a robot",
                            "unusual traffic", "access denied")
    no_results_markers = ("didn't find any results", "did not find any results",
                          "no results found for")

    def _ready(self):
        for sel in config.ECOSIA_READY_SELECTORS:
            if self.driver.find_elements(By.CSS_SELECTOR, sel):
                return True
        return False

    def _challenge_present(self):
        try:
            text = self.driver.execute_script(
                "return document.body ? document.body.innerText.slice(0,1500) : ''").lower()
        except Exception:
            return False
        return any(m in text for m in self.blocked_text_markers + ("just a moment",))

    def _url_has_query(self, query):
        """True once the browser shows the results URL for THIS query (q=... matches), so the
        previous query's results page - which also has #search-filters - is never parsed."""
        try:
            q = parse_qs(urlparse(self.driver.current_url).query).get("q", [""])[0]
        except Exception:
            return False
        return " ".join(q.lower().split()) == " ".join(query.lower().split())

    def _open_results(self, query):
        """Human-like (ECOSIA_HUMAN_TYPING): go to Ecosia if needed, type the query in chunks into
        the search box and press Enter - same flow as Google. If the box cannot be found (and no
        challenge page is showing), open the search URL directly instead."""
        d = self.driver
        if getattr(config, "ECOSIA_HUMAN_TYPING", True):
            try:
                if not self._on_engine():
                    d.get(self.home_url)
                    self.session.pause((1.0, 2.5))
                    if not self._challenge_present():
                        self.session.accept_consent()
                if not self._challenge_present():
                    box = self._find_input()
                    self._type(box, query)
                    log.info("[ecosia] typed query into the search box: %r", query)
                    return "typed"
            except SearchFailed as e:
                log.warning("[ecosia] %s - opening the search URL directly instead", e)
            if self._challenge_present():
                return "challenge"            # handled by the wait loop (grace, then SearchBlocked)
        d.get(config.ECOSIA_SEARCH_URL + quote(query))
        return "url"

    def _clear_cookies(self):
        """Delete Ecosia's cookies before each search (as the DNB script does with
        delete_all_cookies), so searches are not linked to each other. Only ecosia.org cookies
        are removed - Google's stay."""
        d = self.driver
        try:
            got = d.execute_cdp_cmd("Network.getCookies", {"urls": ["https://www.ecosia.org/"]})
            for c in got.get("cookies", []):
                d.execute_cdp_cmd("Network.deleteCookies", {"name": c["name"], "domain": c["domain"],
                                                            "path": c.get("path", "/")})
            return len(got.get("cookies", []))
        except Exception as e:
            log.debug("[ecosia] could not clear cookies: %s", e)
            return 0

    def _set_region(self):
        """Ecosia's region (config.ECOSIA_MARKET, 'en-in' = India, English) in its settings cookie,
        set again after the cookies are cleared - otherwise Ecosia picks a region itself."""
        if not config.ECOSIA_MARKET:
            return
        try:
            self.driver.execute_cdp_cmd("Network.setCookie", {
                "name": "ECFG", "value": f"mc={config.ECOSIA_MARKET}:l=en", "domain": ".ecosia.org",
                "path": "/", "secure": True})
        except Exception as e:
            log.debug("[ecosia] could not set the region cookie: %s", e)

    def _attempt(self, query):
        """Open the results (typed like a human, or the direct search URL) and wait (up to
        ECOSIA_WAIT_SECONDS) for them. An interstitial that clears by itself is waited through
        passively; nothing is clicked on a challenge page. Still challenged after the grace period
        -> SearchBlocked."""
        d = self.driver
        if getattr(config, "ECOSIA_CLEAR_COOKIES", True):
            self._clear_cookies()
        self._set_region()
        mode = self._open_results(query)
        start = time.time()
        deadline = start + config.ECOSIA_WAIT_SECONDS
        while time.time() < deadline:
            if (mode == "typed" and time.time() - start > 12 and not self._url_has_query(query)
                    and not self._challenge_present()):
                # typing did not reach this query's results (seen on results pages): log what
                # Ecosia shows instead, then open the search URL directly
                log.warning("[ecosia] typed search did not open its results (browser at %s) - "
                            "opening the search URL directly", d.current_url[:150])
                d.get(config.ECOSIA_SEARCH_URL + quote(query))
                mode = "url"
            if self._url_has_query(query) and self._ready():
                time.sleep(1.0)                  # let the result list finish rendering
                page = d.page_source
                path = html_path(query)
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(page, encoding="utf-8")
                market = re.search(r'"market":"([a-z]{2}-[a-z]{2})"', page)
                if config.ECOSIA_MARKET and market and market.group(1) != config.ECOSIA_MARKET:
                    log.warning("[ecosia] results are for region %s, not %s (ECOSIA_MARKET)",
                                market.group(1), config.ECOSIA_MARKET)
                results = parse_ecosia_html(page)
                if not results:                  # markup changed? use the generic JS extractor
                    results = [{k: r[k] for k in ("title", "url", "snippet")}
                               for r in self._collect()]
                return [{**r, "engine": self.name, "rank": i + 1} for i, r in enumerate(results)]
            challenged = self._challenge_present()
            if challenged and time.time() - start >= config.ECOSIA_CHALLENGE_GRACE_SECONDS:
                self.check_blocked()             # raises SearchBlocked (page saved to logs)
            if not challenged:
                self.session.accept_consent()    # ordinary cookie banner only
            time.sleep(0.5)
        self.check_blocked()
        raise SearchFailed(f"{self.name}: results page did not load in {config.ECOSIA_WAIT_SECONDS}s")
