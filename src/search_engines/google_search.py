import logging
import random
import time
from urllib.parse import parse_qs, quote, urljoin, urlparse

import requests
from selenium.common.exceptions import WebDriverException

import config
from search_engines.search_base import EXTRACT_JS, BaseSearch, SearchFailed

log = logging.getLogger(__name__)
MAX_RESOLVE = 10        # resolve at most this many Google redirect links per results page


def resolve_google_link(url: str) -> str:
    """Google result links are redirects ('/goto?url=<token>' since Nov 2026, older '/url?q=...').
    Return the real shop URL: '/url?q=' carries it directly; '/goto' is answered by Google with a
    302 whose Location is the real URL (one small request, nothing is opened in Chrome).
    Returns '' when it cannot be resolved."""
    p = urlparse(url)
    if "google." not in p.netloc:
        return url
    q = parse_qs(p.query)
    for key in ("q", "url"):
        v = (q.get(key) or [""])[0]
        if v.startswith("http"):
            return v
    if p.path not in ("/goto", "/url"):
        return ""
    try:
        time.sleep(random.uniform(0.2, 0.6))
        r = requests.get(url, allow_redirects=False, timeout=config.HTTP_TIMEOUT,
                         headers={"User-Agent": config.USER_AGENT,
                                  "Accept-Language": config.ACCEPT_LANGUAGE})
        loc = r.headers.get("Location", "")
        return loc if loc.startswith("http") and "google." not in urlparse(loc).netloc else ""
    except requests.RequestException as e:
        log.info("[google] could not resolve result link: %s", e)
        return ""


def parse_google_html(page_html: str) -> list:
    """Fallback for Google layouts where result titles are not <h3> inside the link (e.g. the
    AI-answer source cards, Nov 2026): every '/goto?url=' / '/url?' link with the text of its
    card as title. Returns [{title, url, snippet}] with Google redirect URLs (resolve later)."""
    from bs4 import BeautifulSoup
    soup = BeautifulSoup(page_html or "", "html.parser")
    out, seen = [], set()
    for a in soup.select('a[href*="/goto?"], a[href*="/url?"]'):
        href = a.get("href", "")
        if not href or href in seen:
            continue
        seen.add(href)
        own = a.get_text(" ", strip=True)
        block = a
        for _ in range(4):                       # the card around the link carries the title
            if block.parent is None:
                break
            block = block.parent
            if len(block.get_text(" ", strip=True)) > len(own) + 40:
                break
        text = " ".join(block.get_text(" ", strip=True).split())
        title = own if len(own) >= 12 else text[:150]
        if not title:
            continue
        out.append({"title": title[:200], "url": href, "snippet": text[:400]})
    return out


class GoogleSearch(BaseSearch):
    name = "google"
    home_url = f"https://www.google.com/?hl=en&gl={config.SEARCH_COUNTRY}"
    own_hosts = ("google.", "gstatic.com", "googleusercontent.com")
    input_selectors = ('textarea[name="q"]', 'input[name="q"]')
    blocked_url_markers = ("/sorry/", "sorry/index", "captcha")
    blocked_text_markers = ("unusual traffic", "not a robot", "captcha",
                            "verify you are human")
    no_results_markers = ("did not match any documents", "no results found for")

    def _attempt(self, query):
        """Open the results address directly (google.com/search?q=...), like Ecosia. Typing into
        Google's new home page ('What's on your mind?' / AI Mode box) often did not submit the
        search: the run then saw the home page and reported 'page did not navigate'.
        GOOGLE_DIRECT_URL = False goes back to typing. Robot checks are still detected and rested."""
        if not getattr(config, "GOOGLE_DIRECT_URL", True):
            return super()._attempt(query)
        d = self.driver
        d.get(config.GOOGLE_SEARCH_URL + quote(query))
        deadline = time.time() + config.RESULTS_WAIT_SECONDS
        while time.time() < deadline:
            self.check_blocked()
            if self.session.accept_consent():
                continue
            try:
                ready = d.execute_script("return document.readyState") == "complete"
            except WebDriverException:
                ready = False
            if ready and "/search" in urlparse(d.current_url).path:
                time.sleep(1.0)                      # let dynamic results render
                self.check_blocked()
                return self._collect()               # may legitimately be empty
            time.sleep(0.5)
        self._snapshot("nonav")
        raise SearchFailed(f"{self.name}: results page did not load")

    def _collect(self):
        """Like BaseSearch._collect, but Google's redirect links are first turned into the real
        shop URLs (otherwise every result is a google.com link and gets dropped)."""
        try:
            raw = self.driver.execute_script(EXTRACT_JS) or []
        except WebDriverException:
            return []
        if not raw:                                # newer layout: links without <h3> inside
            try:
                raw = parse_google_html(self.driver.page_source)
            except WebDriverException:
                raw = []
            if raw:
                log.info("[google] %d result link(s) read with the fallback parser", len(raw))
        out, seen, resolved = [], set(), 0
        for r in raw:
            url = urljoin("https://www.google.com/", r["url"])
            if "google." in urlparse(url).netloc:
                if resolved >= MAX_RESOLVE:
                    continue
                resolved += 1
                url = resolve_google_link(url)
                if not url:
                    continue
            host = urlparse(url).netloc.lower()
            if any(h in host for h in self.own_hosts) or url in seen:
                continue
            seen.add(url)
            out.append({**r, "url": url, "engine": self.name, "rank": len(out) + 1})
        if resolved:
            log.info("[google] resolved %d redirect link(s) -> %d results", resolved, len(out))
        return out
