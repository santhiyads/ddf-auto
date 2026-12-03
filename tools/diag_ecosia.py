"""M2 step 1 - Ecosia diagnosis only. Searches nothing; changes nothing in the pipeline.

Run from the project root:  python tools\\diag_ecosia.py
Output: console + logs\\diag\\ (screenshots, HTML, JSON report).
"""
import json
import sys
import time
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "src"))

import config  # noqa: E402
from search_engines.browser_session import BrowserSession  # noqa: E402
from search_engines.ecosia_search import EcosiaSearch  # noqa: E402
from selenium.webdriver.common.by import By  # noqa: E402

OUT = config.LOG_DIR / "diag"

# Lists every input/textarea/contenteditable, including inside open shadow roots.
FIELDS_JS = """
const out = [];
function visit(root, path) {
  root.querySelectorAll('input, textarea, [contenteditable="true"], [role="searchbox"], [role="combobox"]')
    .forEach(e => {
      const r = e.getBoundingClientRect();
      out.push({
        where: path, tag: e.tagName.toLowerCase(), type: e.getAttribute('type'),
        name: e.getAttribute('name'), id: e.id || null,
        placeholder: e.getAttribute('placeholder'),
        aria_label: e.getAttribute('aria-label'),
        data_test_id: e.getAttribute('data-test-id') || e.getAttribute('data-testid'),
        css_class: (e.className && e.className.toString()) || null,
        visible: !!(r.width && r.height) && getComputedStyle(e).visibility !== 'hidden',
        disabled: !!e.disabled, size: [Math.round(r.width), Math.round(r.height)]
      });
    });
  root.querySelectorAll('*').forEach(el => {
    if (el.shadowRoot) visit(el.shadowRoot, path + ' > ' + el.tagName.toLowerCase() + '::shadow');
  });
}
visit(document, 'document');
return out;
"""

SHADOW_HOSTS_JS = """
return [...document.querySelectorAll('*')].filter(e => e.shadowRoot)
  .map(e => e.tagName.toLowerCase());
"""

IFRAMES_JS = """
return [...document.querySelectorAll('iframe')].map(f => ({
  src: f.src, id: f.id || null, name: f.name || null,
  size: [f.offsetWidth, f.offsetHeight]}));
"""


def section(title):
    print("\n" + "=" * 70 + f"\n{title}\n" + "=" * 70)


def snapshot(driver, label, stamp):
    """Print and return the page state; save screenshot + HTML."""
    section(f"STATE: {label}")
    state = {"label": label, "url": driver.current_url, "title": driver.title}
    print(f"URL   : {state['url']}")
    print(f"Title : {state['title']}")
    try:
        state["ready_state"] = driver.execute_script("return document.readyState")
        state["body_text_start"] = driver.execute_script(
            "return document.body ? document.body.innerText.slice(0, 600) : ''")
    except Exception as e:
        state["js_error"] = repr(e)
    print(f"readyState: {state.get('ready_state')}")
    print("Body text (first 600 chars):")
    print("  " + (state.get("body_text_start") or "").replace("\n", " | ")[:600])

    # Fields in main document + shadow roots
    try:
        fields = driver.execute_script(FIELDS_JS) or []
    except Exception as e:
        fields = []
        print(f"FIELDS_JS failed: {e!r}")
    state["fields"] = fields
    state["shadow_hosts"] = driver.execute_script(SHADOW_HOSTS_JS) or []
    print(f"\nInput-like elements found: {len(fields)}")
    for f in fields:
        print(f"  [{f['where']}] <{f['tag']} type={f['type']} name={f['name']} id={f['id']} "
              f"placeholder={f['placeholder']!r} aria={f['aria_label']!r} "
              f"test-id={f['data_test_id']}> visible={f['visible']} disabled={f['disabled']} "
              f"size={f['size']}")
    print(f"Shadow-root hosts: {state['shadow_hosts'] or 'none'}")

    # Iframes (and fields inside each)
    iframes = driver.execute_script(IFRAMES_JS) or []
    state["iframes"] = iframes
    print(f"\nIframes: {len(iframes)}")
    for i, fr in enumerate(iframes):
        print(f"  #{i} src={fr['src'][:120]} size={fr['size']}")
        try:
            driver.switch_to.frame(driver.find_elements(By.TAG_NAME, "iframe")[i])
            inner = driver.execute_script(FIELDS_JS) or []
            fr["fields"] = inner
            for f in inner:
                print(f"      <{f['tag']} type={f['type']} name={f['name']} "
                      f"placeholder={f['placeholder']!r}> visible={f['visible']}")
        except Exception as e:
            print(f"      (could not inspect: {type(e).__name__})")
        finally:
            driver.switch_to.default_content()

    # The pipeline's own selectors, exactly as _find_input uses them
    print("\nPipeline selectors (EcosiaSearch.input_selectors):")
    sel_report = {}
    for sel in EcosiaSearch.input_selectors:
        els = driver.find_elements(By.CSS_SELECTOR, sel)
        usable = [e for e in els if e.is_displayed() and e.is_enabled()]
        sel_report[sel] = {"matched": len(els), "displayed_and_enabled": len(usable)}
        print(f"  {sel:45s} matched={len(els)}  displayed+enabled={len(usable)}")
    state["selectors"] = sel_report

    tag = label.lower().replace(" ", "_")
    driver.save_screenshot(str(OUT / f"{stamp}_{tag}.png"))
    (OUT / f"{stamp}_{tag}.html").write_text(driver.page_source, encoding="utf-8")
    print(f"\nSaved: {OUT / f'{stamp}_{tag}.png'}  and  .html")
    return state


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    session = BrowserSession()
    session.start()
    d = session.driver
    report = {"stamp": stamp, "chrome": d.capabilities.get("browserVersion"),
              "chromedriver": (d.capabilities.get("chrome") or {}).get("chromedriverVersion"),
              "states": []}
    try:
        section("VERSIONS")
        print(f"Chrome       : {report['chrome']}")
        print(f"ChromeDriver : {report['chromedriver']}")

        d.get(EcosiaSearch.home_url)
        time.sleep(4)
        report["states"].append(snapshot(d, "1 before consent", stamp))

        section("CONSENT CLICK (same function the pipeline uses)")
        clicked = session.accept_consent()
        print(f"accept_consent() returned: {clicked}")
        report["consent_clicked"] = clicked
        time.sleep(3)
        report["states"].append(snapshot(d, "2 after consent", stamp))

        time.sleep(5)
        report["states"].append(snapshot(d, "3 after 5s more", stamp))

        section("BROWSER CONSOLE LOG")
        try:
            logs = d.get_log("browser")
            report["console"] = logs
            for entry in logs[-30:]:
                print(f"  {entry.get('level')}: {entry.get('message', '')[:200]}")
            if not logs:
                print("  (empty)")
        except Exception as e:
            print(f"  not available: {type(e).__name__}")
    finally:
        rep = OUT / f"{stamp}_report.json"
        rep.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"\nFull report: {rep}")
        input("\nChrome stays open so you can look at it. Press Enter to close... ")
        session.close()


if __name__ == "__main__":
    main()
