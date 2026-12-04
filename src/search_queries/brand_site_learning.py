"""Learn brand websites from the search results: a page on a site named after the brand that shows our
model code / barcode is the brand's own page. When its domain is not in the official-sites file
(config.OFFICIAL_SITES_FILE) yet, a row is added - brand, https://<domain>/, and in column C 'Added'
the date and the page it came from, so a person can check the new rows.

    learn_from_results(p, ranked)   called with every ranked result list of a product
    flush_pending()                 rows that waited because the Excel file was open (end of a run)

The file is read on every run (brand_websites.official_sites), so a learned site is used by the next
product already: '<code> site:<brand site>' queries and the brand site ranked first."""
import json
import logging
import time
from pathlib import Path
from urllib.parse import urlparse

import config

from search_queries import brand_websites, item_description

log = logging.getLogger(__name__)

ADDED_HEADER = "Added"


def _candidates(p, ranked) -> list:
    """(brand, domain, page url) of brand-site pages of this product whose domain is not in the file."""
    desc = p.get("ITEM_DESC", "") or ""
    known = brand_websites.official_domains(desc)
    if known:                  # the brand has its site in the file: no regional copies (Citizen got 12)
        return []
    out = []
    for r in ranked:
        if not r.get("is_brand_page"):
            continue
        host = urlparse(r["url"]).netloc.lower().removeprefix("www.")
        domain = brand_websites.registrable_domain(host)
        if any(domain == d or domain.endswith("." + d) or d.endswith("." + domain) for d in known):
            continue
        if not brand_websites.named_after_brand(host, desc):     # in the file already, or not the brand's
            continue
        brand = item_description.brand_of(desc).title()
        if brand and (brand, domain) not in [(b, d) for b, d, _ in out]:
            out.append((brand, domain, r["url"]))
    return out


def _pending() -> list:
    path = Path(config.BRAND_SITES_PENDING_FILE)
    try:
        return json.loads(path.read_text(encoding="utf-8")) if path.exists() else []
    except (OSError, ValueError):
        return []


def _save_pending(rows):
    path = Path(config.BRAND_SITES_PENDING_FILE)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")


def _write_rows(rows) -> bool:
    """Append rows to the official-sites file. False when it is open in Excel (rows stay pending)."""
    import openpyxl
    path = Path(config.OFFICIAL_SITES_FILE)
    try:
        wb = openpyxl.load_workbook(path)
        ws = wb.worksheets[0]
        if ws.cell(1, 3).value != ADDED_HEADER:
            ws.cell(1, 3).value = ADDED_HEADER
        have = {(str(a or "").strip().lower(), urlparse(str(b or "") if "//" in str(b or "") else "https://" + str(b or ""))
                 .netloc.lower().removeprefix("www.")) for a, b, *_ in ws.iter_rows(min_row=2, values_only=True)}
        for row in rows:
            if (row["brand"].lower(), row["domain"]) not in have:
                ws.append([row["brand"], f'https://www.{row["domain"]}/', row["added"]])
        wb.save(path)
        return True
    except PermissionError:
        return False


def learn_from_results(p, ranked) -> list:
    """Add the brand sites found in `ranked` that the file does not list. Returns the rows added."""
    if not (config.BRAND_SITE_LEARN and config.OFFICIAL_SITES_FILE and Path(config.OFFICIAL_SITES_FILE).exists()):
        return []
    found = _candidates(p, ranked)
    if not found:
        return []
    rows = [{"brand": b, "domain": d, "added": f'auto {time.strftime("%Y-%m-%d")} from {u[:200]}'} for b, d, u in found]
    waiting = _pending() + rows
    if _write_rows(waiting):
        _save_pending([])
        for row in rows:
            log.info("  brand site learned: %s -> %s (added to %s)", row["brand"], row["domain"],
                     Path(config.OFFICIAL_SITES_FILE).name)
        brand_websites.official_sites.cache_clear()          # the next query / product uses it already
    else:
        _save_pending(waiting)
        log.warning("  brand site found (%s) - %s is open in Excel: added at the end of the run",
                    ", ".join(f"{r['brand']} {r['domain']}" for r in rows), Path(config.OFFICIAL_SITES_FILE).name)
    return rows


def flush_pending():
    """Write the rows that waited while the Excel file was open."""
    rows = _pending()
    if rows and config.OFFICIAL_SITES_FILE and _write_rows(rows):
        _save_pending([])
        brand_websites.official_sites.cache_clear()
        log.info("brand sites added to %s: %s", Path(config.OFFICIAL_SITES_FILE).name,
                 ", ".join(f"{r['brand']} {r['domain']}" for r in rows))
    elif rows:
        log.warning("%d learned brand site(s) still waiting in %s - close the Excel file", len(rows),
                    config.BRAND_SITES_PENDING_FILE)
