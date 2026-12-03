"""Collect the best information pages of a product (up to INFO_PAGES, default 3) and save ONE clean
record per product - the input of template filling.

  1 candidates  the product's search links (rec['LINKS']) without junk / 'not this product' /
                refused sites, in this order: the image winner page, pages that showed the product,
                then links not opened yet by search score
  2 fetch       up to INFO_MAX_FETCH pages: from the page cache when saved, else a plain HTTP request
                (image_extractor.fetch_page: sites that refuse are rested, never forced). No browser,
                no new search.
  3 validate    template_fill.page_ok - the same identity gate as the images: our barcode, model code or
                name on the page; no other barcode, vintage, size, variant or sibling model; not a listing
  4 score       how much the page tells about THIS product's template: compulsory columns its facts can
                fill, + product data (JSON-LD), + a clean English description, + our barcode on the page,
                + the brand's official site
  5 keep        the best INFO_PAGES with score >= INFO_MIN_SCORE, different sites first
  6 save        cache.put_info(_KEY, record): facts, cleaned description, title per page - a few KB
                (the key is the barcode, or ITEM_<id> when the input has none)
"""
import logging
import time
from urllib.parse import urlparse

import config
import template_fill as F
import template_reader as T

log = logging.getLogger(__name__)

_SKIP_OUTCOMES = ("dropped", "rejected", "not this product", "skipped: site keeps")


def candidates(rec) -> list:
    """Search links worth opening for information, best first."""
    links = [lk for lk in (rec or {}).get("LINKS") or [] if lk.get("URL")]

    def bucket(lk):
        o = str(lk.get("OUTCOME", ""))
        if o.startswith("WINNER"):
            return 0
        if o.startswith("opened: best image") or o.startswith("opened") and "not this product" not in o:
            return 1
        if o.startswith(("not opened", "page could not be fetched")):
            return 2
        return 3

    out, seen = [], set()
    if rec and rec.get("SOURCE_PAGE"):
        out.append(rec["SOURCE_PAGE"])
        seen.add(rec["SOURCE_PAGE"])
    for lk in sorted(links, key=lambda lk: (bucket(lk), -float(lk.get("SCORE") or 0), lk.get("RANK", 0))):
        o = str(lk.get("OUTCOME", "")).lower()
        if any(s in o for s in _SKIP_OUTCOMES) or lk["URL"] in seen:
            continue
        seen.add(lk["URL"])
        out.append(lk["URL"])
    return out


def score(p, tpl, pf, evidence, url) -> int:
    """How much a page (already checked to be this product) tells for the product's template."""
    import query_builder as Q
    s = 0
    for col in T.required_columns(tpl):
        if col["kind"] in ("image", "fixed", "unit"):
            continue
        attr = T.norm(col["attribute"])
        if attr in ("gtin", "description", "brand name", "status", "barcode type", "target markets", "category"):
            continue
        if attr == "product marketing":
            s += bool(F.marketing_text(pf["description"]))
        elif attr == "country of origin":
            s += bool(F.origin_from_page(pf)[0])
        elif F._fact_for(col, pf["facts"]):
            s += 1
        elif attr == "gender" and F.gender_from_text(pf["title"]):
            s += 1
    s += bool(evidence.get("product_cards"))
    s += bool(evidence.get("barcode_match"))
    host = urlparse(url).netloc.lower().removeprefix("www.")
    if any(host == d or host.endswith("." + d) for d in Q.official_domains(p.get("ITEM_DESC", ""))):
        s += 1
    return s


def collect(p, rec, cache, fetch=True) -> dict:
    """Find, check, score and save the best information pages of one product. Returns the record."""
    from image_extractor import fetch_page, page_evidence
    tpl = T.read(p["DDF_TEMPLATE"]) if p.get("DDF_TEMPLATE") else None
    tried, kept, notes = 0, [], []
    for url in candidates(rec):
        if tried >= getattr(config, "INFO_MAX_FETCH", 6):
            break
        html = cache.get_page(url)
        if html is None:
            if not fetch:
                continue
            html = fetch_page(url, cache)
        tried += 1
        if not html:
            notes.append(f"not fetched: {url[:90]}")
            continue
        why = F.page_ok(p, html, url)
        if why:
            notes.append(f"not this product ({why}): {url[:90]}")
            continue
        pf = F.page_facts(html, url)
        ev = page_evidence(html, p.get("BARCODE", ""), p.get("ITEM_DESC", ""), url)
        sc = score(p, tpl, pf, ev, url) if tpl else 0
        identity = "barcode" if ev.get("barcode_match") else "model" if ev.get("model_match") else "name"
        site = urlparse(url).netloc.lower().removeprefix("www.")
        kept.append({"url": url, "site": site, "identity": identity, "info_score": sc,
                     "title": pf["title"][:200], "facts": pf["facts"][:80],
                     "description": F.marketing_text(pf["description"]) or pf["description"][:1500],
                     "gtins": ev.get("page_gtins", [])})
        good = [k for k in kept if k["info_score"] >= getattr(config, "INFO_MIN_SCORE", 2)]
        if len({k["site"] for k in good}) >= getattr(config, "INFO_PAGES", 3):
            break
    # best pages, one per site first (a second page of the same shop only fills a free place)
    kept.sort(key=lambda k: -k["info_score"])
    chosen, sites = [], set()
    for k in kept:
        if k["site"] not in sites:
            chosen.append(k)
            sites.add(k["site"])
    chosen += [k for k in kept if k not in chosen]
    chosen = chosen[:getattr(config, "INFO_PAGES", 3)]
    record = {"key": p.get("_KEY", ""), "barcode": p.get("BARCODE", ""), "item": p.get("ITEM", ""),
              "desc": p.get("ITEM_DESC", ""), "template": p.get("DDF_TEMPLATE", ""),
              "collected_at": time.strftime("%Y-%m-%d %H:%M"), "pages_tried": tried,
              "pages": chosen, "notes": notes[:20]}
    if p.get("_KEY"):
        cache.put_info(p["_KEY"], record)
    log.info("  info pages: %d kept of %d tried (%s)", len(chosen), tried,
             ", ".join(f"{k['site']} {k['info_score']}" for k in chosen) or "none")
    return record
