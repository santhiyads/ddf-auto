"""One reusable, visible Chrome session shared by all searches."""
import logging
import random
import time
from pathlib import Path

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service

import config

log = logging.getLogger(__name__)

_CONSENT_JS = """
const texts = arguments[0];
const els = [...document.querySelectorAll('button,[role=button],input[type=submit]')];
for (const t of texts) {
  const el = els.find(e => ((e.innerText || e.value || '').trim().toLowerCase() === t)
                           && e.offsetParent !== null);
  if (el) { el.click(); return t; }
}
return null;
"""


class BrowserSession:
    def __init__(self):
        self.driver = None

    # language of Chrome and of every website it opens: config.SEARCH_LANGUAGE (Indian English)
    _ARGS = ("--start-maximized", f"--lang={config.SEARCH_LANGUAGE}",
             f"--accept-lang={config.SEARCH_LANGUAGE},en", "--no-first-run", "--no-default-browser-check")

    def start(self):
        """Visible Chrome with the persistent profile. undetected-chromedriver hides Selenium's
        automation markers (navigator.webdriver, cdc_ strings); it never solves or clicks
        challenges - robot checks are still detected and rested by BaseSearch."""
        config.CHROME_PROFILE_DIR.mkdir(parents=True, exist_ok=True)
        self._close_leftovers()
        if getattr(config, "USE_UNDETECTED_CHROME", False):
            try:
                self._start_uc()
                kind = "undetected-chromedriver"
            except Exception as e:
                log.warning("undetected-chromedriver failed (%s) - using plain Selenium Chrome",
                            str(e).splitlines()[0][:200] if str(e) else type(e).__name__)
                if "4551" in str(e) or "Application Control" in str(e):
                    log.warning("Windows Smart App Control blocks the patched driver %s (it is unsigned). "
                                "Plain Selenium uses the original, signed chromedriver. To skip this attempt "
                                "on every start, set USE_UNDETECTED_CHROME = False in config.py.",
                                config.UC_DRIVER_PATH)
                self.close()
                # uc starts Chrome BEFORE its driver: that Chrome is still open and holds the profile,
                # so plain Selenium would crash ('DevToolsActivePort file doesn't exist')
                self._close_leftovers()
                self._start_selenium()
                kind = "selenium"
        else:
            self._start_selenium()
            kind = "selenium"
        self.driver.set_page_load_timeout(config.PAGE_LOAD_TIMEOUT)
        log.info("Chrome started (%s, profile: %s)", kind, config.CHROME_PROFILE_DIR)

    @staticmethod
    def _close_leftovers():
        """A crashed/stopped run can leave its Chrome open; it keeps the profile locked and the next
        start fails ('session not created'). Close only Chrome processes that use OUR profile
        folder (cache/chrome_profile) - the user's own Chrome is never touched."""
        import subprocess
        prof = str(config.CHROME_PROFILE_DIR).replace("'", "''")
        ps = ("$p = Get-CimInstance Win32_Process -Filter \"Name='chrome.exe'\" | Where-Object "
              f"{{ $_.CommandLine -like '*{prof}*' }}; $p | ForEach-Object "
              "{ Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }; ($p | Measure-Object).Count")
        try:
            out = subprocess.run(["powershell", "-NoProfile", "-Command", ps], capture_output=True,
                                 text=True, timeout=60).stdout.strip()
            if out and out != "0":
                log.warning("Closed %s leftover Chrome process(es) still using %s (from an earlier "
                            "run that stopped)", out, config.CHROME_PROFILE_DIR)
                time.sleep(2)
        except Exception as e:
            log.info("Could not check for leftover Chrome processes: %s", e)

    def _start_uc(self):
        import shutil
        import undetected_chromedriver as uc

        opts = uc.ChromeOptions()
        opts.page_load_strategy = "eager"     # as the DNB script: don't wait for every image/ad
        for a in self._ARGS:
            opts.add_argument(a)
        driver_path = None
        if config.CHROMEDRIVER_PATH:
            # uc patches the driver file it is given: work on a copy, keep the original clean
            src, dst = Path(config.CHROMEDRIVER_PATH), Path(config.UC_DRIVER_PATH)
            if not dst.exists() or dst.stat().st_mtime < src.stat().st_mtime:
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(src, dst)
            driver_path = str(dst)
        self.driver = uc.Chrome(
            options=opts, user_data_dir=str(config.CHROME_PROFILE_DIR),
            driver_executable_path=driver_path,
            browser_executable_path=getattr(config, "CHROME_BINARY_PATH", None),
            version_main=getattr(config, "CHROME_VERSION_MAIN", None),
            headless=False, use_subprocess=True)

    def _start_selenium(self):
        opts = Options()
        opts.page_load_strategy = "eager"
        opts.add_argument(f"--user-data-dir={config.CHROME_PROFILE_DIR}")
        for a in self._ARGS:
            opts.add_argument(a)
        # Tell Selenium where Chrome is, so it does not call the blocked selenium-manager.exe
        if getattr(config, "CHROME_BINARY_PATH", None):
            opts.binary_location = str(config.CHROME_BINARY_PATH)
        service = Service(str(config.CHROMEDRIVER_PATH)) if config.CHROMEDRIVER_PATH else Service()
        self.driver = webdriver.Chrome(service=service, options=opts)  # visible, not headless

    def alive(self) -> bool:
        try:
            _ = self.driver.title
            return True
        except Exception:
            return False

    def ensure(self):
        if self.driver is None or not self.alive():
            log.warning("Chrome session missing/dead - (re)starting")
            self.close()
            self.start()

    def close(self):
        if self.driver is not None:
            try:
                self.driver.quit()
            except Exception:
                pass
            self.driver = None

    @staticmethod
    def pause(rng=None):
        time.sleep(random.uniform(*(rng or config.SEARCH_DELAY)))

    def accept_consent(self) -> bool:
        """Click an ordinary cookie/consent button if one is visible."""
        try:
            hit = self.driver.execute_script(_CONSENT_JS, config.CONSENT_BUTTON_TEXTS)
            if hit:
                log.info("Consent notice handled (clicked '%s')", hit)
                time.sleep(1.0)
                return True
        except Exception:
            pass
        return False