"""Shared human-style search flow: find box -> type -> Enter -> wait -> read results."""
import logging
import random
import time
from urllib.parse import urlparse

from selenium.common.exceptions import WebDriverException
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys

import config

log = logging.getLogger(__name__)


class SearchBlocked(Exception):
    """CAPTCHA / access restriction detected. We stop; we never bypass."""


class SearchFailed(Exception):
    pass


# Extracts organic-looking results: any link containing a heading element.
EXTRACT_JS = """
const out = [], seen = new Set();
document.querySelectorAll('a[href]').forEach(a => {
  const h = a.querySelector('h1,h2,h3,h4,[role=heading]');
  if (!h) return;
  const url = a.href;
  if (!/^https?:/.test(url) || seen.has(url)) return;
  const title = (h.innerText || '').trim();
  if (!title) return;
  seen.add(url);
  let c = a;
  for (let i = 0; i < 5 && c.parentElement; i++) {
    c = c.parentElement;
    if ((c.innerText || '').length > title.length + 60) break;
  }
  let snip = (c.innerText || '').replace(title, '').replace(/\\s+/g, ' ').trim();
  out.push({title: title, url: url, snippet: snip.slice(0, 400)});
});
return out;
"""


class BaseSearch:
    name = ""
    home_url = ""
    own_hosts = ()
    input_selectors = ()
    blocked_url_markers = ()
    blocked_text_markers = ()
    no_results_markers = ()      # page text meaning 'this search has no results' (lower case)

    def __init__(self, session):
        self.session = session
        self.cooldown_until = 0.0     # engine rests until this time after a robot check
        self.strikes = 0              # consecutive robot checks -> longer rests

    # ---- block / cooldown state (we never solve or click a CAPTCHA; we just wait)
    @property
    def blocked(self) -> bool:
        return time.time() < self.cooldown_until

    @blocked.setter
    def blocked(self, value):
        if value:
            self.start_cooldown()
        else:
            self.cooldown_until = 0.0

    def start_cooldown(self):
        base, cap = config.COOLDOWN_MINUTES
        minutes = min(cap, base * (2 ** self.strikes))
        self.strikes += 1
        self.cooldown_until = time.time() + minutes * 60
        log.warning("[%s] resting for %d min (robot check #%d in a row); will retry at %s",
                    self.name, minutes, self.strikes,
                    time.strftime("%H:%M", time.localtime(self.cooldown_until)))

    def note_success(self):
        if self.strikes:
            self.strikes = max(0, self.strikes - 1)

    # ---- helpers
    @property
    def driver(self):
        return self.session.driver

    def _host(self):
        return urlparse(self.driver.current_url).netloc.lower()

    def _on_engine(self):
        return any(h in self._host() for h in self.own_hosts)

    def check_blocked(self):
        url = self.driver.current_url.lower()
        try:
            text = self.driver.execute_script(
                "return document.body ? document.body.innerText.slice(0,2500) : ''").lower()
        except WebDriverException:
            text = ""
        hit = ([f"url:{m}" for m in self.blocked_url_markers if m in url]
               + [f"text:{m}" for m in self.blocked_text_markers if m in text])
        if hit:
            self.start_cooldown()
            snap = config.LOG_DIR / f"blocked_{self.name}_{time.strftime('%Y%m%d_%H%M%S')}.html"
            try:
                snap.parent.mkdir(parents=True, exist_ok=True)
                snap.write_text(self.driver.page_source, encoding="utf-8")
            except Exception:
                snap = None
            log.error("[%s] CAPTCHA/access restriction (%s) at %s - not bypassing; engine "
                      "paused. Page saved: %s", self.name, ", ".join(hit),
                      self.driver.current_url[:150], snap)
            raise SearchBlocked(self.name)

    def _find_input(self, timeout=10):
        end = time.time() + timeout
        while time.time() < end:
            for sel in self.input_selectors:
                for el in self.driver.find_elements(By.CSS_SELECTOR, sel):
                    if el.is_displayed() and el.is_enabled():
                        return el
            time.sleep(0.3)
        raise SearchFailed(f"{self.name}: search input not found")

    def _type(self, box, text):
        box.click()
        box.send_keys(Keys.CONTROL, "a")
        box.send_keys(Keys.DELETE)
        i = 0
        while i < len(text):
            n = random.randint(2, 4)
            box.send_keys(text[i:i + n])
            i += n
            time.sleep(random.uniform(*config.TYPE_CHUNK_DELAY))
        time.sleep(random.uniform(0.3, 0.8))
        box.send_keys(Keys.ENTER)

    def _collect(self):
        try:
            raw = self.driver.execute_script(EXTRACT_JS) or []
        except WebDriverException:
            return []
        out = []
        for i, r in enumerate(raw):
            host = urlparse(r["url"]).netloc.lower()
            if any(h in host for h in self.own_hosts) or "bing.com/aclick" in r["url"]:
                continue
            out.append({**r, "engine": self.name, "rank": len(out) + 1})
        return out

    # ---- main
    def _attempt(self, query):
        d = self.driver
        if not self._on_engine():
            d.get(self.home_url)
            self.session.pause((1.0, 2.5))
            self.session.accept_consent()
            self.check_blocked()
        old_url, old_title = d.current_url, d.title
        box = self._find_input()
        self._type(box, query)

        deadline = time.time() + config.RESULTS_WAIT_SECONDS
        while time.time() < deadline:
            time.sleep(0.6)
            self.check_blocked()
            if self.session.accept_consent():
                continue
            if d.current_url != old_url or self._on_results(query, old_title):
                time.sleep(1.0)                      # let dynamic results render
                self.check_blocked()
                return self._collect()               # may legitimately be empty
        self._snapshot("nonav")
        raise SearchFailed(f"{self.name}: page did not navigate to results")

    def _on_results(self, query, old_title):
        """Results page reached even if the URL did not change as expected: the tab title is
        '<query> - Google Search' (or shows the query) and differs from before typing."""
        try:
            title = (self.driver.title or "").lower()
        except WebDriverException:
            return False
        q = " ".join(query.lower().replace('"', "").split())[:25]
        return bool(title) and title != (old_title or "").lower() and (
            q in " ".join(title.replace('"', "").split()) or title.endswith("search"))

    def _snapshot(self, kind):
        snap = config.LOG_DIR / f"{kind}_{self.name}_{time.strftime('%Y%m%d_%H%M%S')}.html"
        try:
            snap.parent.mkdir(parents=True, exist_ok=True)
            snap.write_text(self.driver.page_source, encoding="utf-8")
            log.info("[%s] page saved for checking: %s", self.name, snap)
        except Exception:
            pass

    def page_says_no_results(self) -> bool:
        """The engine itself says the search has no results ('did not match any documents')
        - a real answer, unlike an empty page we could not read."""
        if not self.no_results_markers:
            return False
        try:
            text = (self.driver.execute_script(
                "return document.body ? document.body.innerText.slice(0, 6000) : ''") or "").lower()
        except WebDriverException:
            return False
        text = text.replace("’", "'")
        return any(m in text for m in self.no_results_markers)

    def search(self, query) -> list:
        self.last_none = False                   # True: the engine said 'no results' (real answer)
        if self.blocked:
            raise SearchBlocked(self.name)
        last = None
        retries = getattr(config, "SEARCH_RETRIES_BY_ENGINE", {}).get(self.name, config.SEARCH_RETRIES)
        for attempt in range(retries + 1):
            try:
                self.session.ensure()
                results = self._attempt(query)
                self.fail_streak = 0
                if not results and self.page_says_no_results():
                    self.last_none = True
                    log.info("[%s] no results for %r (the engine says so)", self.name, query)
                    return results
                if not results:                  # keep the page so empty results can be diagnosed
                    snap = config.LOG_DIR / f"empty_{self.name}_{time.strftime('%Y%m%d_%H%M%S')}.html"
                    try:
                        snap.parent.mkdir(parents=True, exist_ok=True)
                        snap.write_text(self.driver.page_source, encoding="utf-8")
                        log.warning("[%s] 0 results for %r - page saved: %s", self.name, query, snap)
                    except Exception:
                        pass
                return results
            except SearchBlocked:
                raise
            except (SearchFailed, WebDriverException) as e:
                last = e
                log.warning("[%s] attempt %d failed: %s", self.name, attempt + 1,
                            str(e).splitlines()[0][:200])
                try:
                    self.driver.get(self.home_url)
                except Exception:
                    pass
                time.sleep(2 * (attempt + 1))
        # the page keeps not working: after ENGINE_FAIL_LIMIT failed searches in a row the
        # engine rests (same cooldown as a robot check) instead of costing minutes per product
        self.fail_streak = getattr(self, "fail_streak", 0) + 1
        if self.fail_streak >= getattr(config, "ENGINE_FAIL_LIMIT", 3):
            log.warning("[%s] %d searches in a row failed - resting the engine", self.name,
                        self.fail_streak)
            self.fail_streak = 0
            self.start_cooldown()
        raise SearchFailed(f"{self.name}: failed after retries: {last}")
