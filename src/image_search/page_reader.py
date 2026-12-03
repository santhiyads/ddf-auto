"""Ollama 'page reader': the local text model reads a SUMMARY of a cached product page plus a
numbered list of its images and says whether the page is our product and which images show it.

One call per page (~26 s on this PC) instead of one vision call per image (~2 min). Used only
when the free checks cannot decide (no barcode / model code on the page) and never on listing
pages. Its 'yes' can give at most LIKELY_MATCH - VERIFIED still needs the barcode or model code
(rule). A confident 'no' skips the page. Answers are cached per (page URL, product identity)."""
import hashlib
import json
import logging
import re

from bs4 import BeautifulSoup

from search_queries import item_shorthand
import config
from search_queries.item_description import size_info, size_label, variant_info

log = logging.getLogger(__name__)

READ_PROMPT = """You read a summary of a shop's web page for a product catalogue. Be strict.
Our product: "{desc}"
Brand: {brand} | Category: {cat} | Must match: {variant} | Unit size: {size}

PAGE SUMMARY:
{summary}

IMAGES ON THE PAGE (number: file name | text near the image):
{images}

Decide:
- same_product: true only if the page sells the same brand AND the same product line AND the
  same variant (e.g. DARK vs MILK chocolate, colour, shade). A different flavour/colour/model is false.
- size_ok: "yes" if the page shows our unit size, "no" if it shows only a different size, "unknown".
- images: the numbers of the images that show THIS product itself (pack shots, front/back);
  NOT logos, banners, other products, lifestyle/serving photos. [] if none.
Answer ONLY with JSON: {{"same_product": true, "variant_ok": "yes", "size_ok": "unknown",
"images": [1, 2], "confidence": 0-100, "reason": "a few words"}}"""


def _jsonld_product(soup):
    out = []
    for s in soup.find_all("script", type="application/ld+json"):
        try:
            data = json.loads(s.string or s.get_text() or "")
        except Exception:
            continue
        stack = data if isinstance(data, list) else [data]
        while stack:
            o = stack.pop()
            if isinstance(o, list):
                stack.extend(o)
            elif isinstance(o, dict):
                t = o.get("@type")
                if any(isinstance(x, str) and "product" in x.lower() for x in (t if isinstance(t, list) else [t])):
                    brand = o.get("brand")
                    brand = brand.get("name") if isinstance(brand, dict) else brand
                    for k, v in (("name", o.get("name")), ("brand", brand), ("sku", o.get("sku")),
                                 ("gtin", o.get("gtin13") or o.get("gtin") or o.get("gtin12")),
                                 ("weight", o.get("weight")), ("description", o.get("description"))):
                        if v and isinstance(v, (str, int, float)):
                            out.append(f"{k}: {str(v)[:200]}")
                stack.extend(v for v in o.values() if isinstance(v, (list, dict)))
    return out


_SIZE_LINE = re.compile(r"\b\d+(?:[.,]\d+)?\s?(?:g|gm|gms|gr|grams?|kg|ml|l|ltr|oz)\b", re.I)


def page_summary(html: str, url: str, desc: str = "", max_chars: int = 5000) -> str:
    """The useful text of a product page, short enough for a small model: title, headings,
    product data (JSON-LD), breadcrumb, and body lines mentioning a size or the variant."""
    soup = BeautifulSoup(html or "", "html.parser")
    for t in soup(["script", "style", "noscript", "svg"]):
        if t.name == "script" and t.get("type") == "application/ld+json":
            continue
        t.decompose()
    parts = [f"URL: {url}"]
    if soup.title:
        parts.append("Title: " + soup.title.get_text(" ", strip=True)[:200])
    for m in soup.find_all("meta", attrs={"property": "og:title"})[:1]:
        parts.append("og:title: " + m.get("content", "")[:200])
    for h in soup.find_all(["h1", "h2"])[:3]:
        txt = h.get_text(" ", strip=True)
        if txt:
            parts.append("Heading: " + txt[:150])
    crumb = soup.select_one('[aria-label*="breadcrumb" i], .breadcrumb, .breadcrumbs, nav.woocommerce-breadcrumb')
    if crumb:
        parts.append("Breadcrumb: " + " > ".join(crumb.get_text(" | ", strip=True).split(" | "))[:200])
    parts += ["Product data " + x for x in _jsonld_product(soup)[:8]]
    vi = variant_info(desc)
    words = [w.lower() for w in (vi["required"] + vi.get("siblings", []))] if vi else []
    for t in soup(["script"]):
        t.decompose()
    lines, seen = [], set()
    for line in soup.get_text("\n", strip=True).split("\n"):
        low = line.lower()
        if 8 <= len(line) <= 220 and (_SIZE_LINE.search(line) or any(w in low for w in words)) \
                and line not in seen:
            seen.add(line)
            lines.append(line)
        if len(lines) >= 10:
            break
    parts += ["Text: " + x for x in lines]
    return "\n".join(parts)[:max_chars]


def _image_list(cands):
    from image_search.verify_image import file_words
    rows = []
    for i, c in enumerate(cands, 1):
        rows.append(f"{i}: {file_words(c['url'])[:90] or '?'} | {(c.get('ctx') or '')[:110] or '-'}")
    return "\n".join(rows) or "(none)"


def read_page(llm, cache, product: dict, html: str, url: str, cands: list):
    """The model's verdict on this page, or None (off / no model / failed). Cached."""
    if not getattr(config, "PAGE_READER_ENABLED", True) or not llm or not hasattr(llm, "read_page"):
        return None
    desc = product.get("ITEM_DESC", "")
    from image_search.verify_image import vision_identity
    # key on the exact ORDERED image list: the answer refers to image numbers, so a cached answer
    # must never be reused for a list in another order / with other images
    order = "|".join(c["url"] for c in cands)
    key = "page|" + hashlib.sha1(f"{url}|{vision_identity(desc)}|{order}".encode("utf-8", "ignore")).hexdigest()
    ans = cache.get_llm(key) if cache else None
    if ans is not None:
        log.info("    page reader: page already read - reusing answer (0 s)")
    else:
        cat = item_shorthand.category_of(desc)
        vi, si = variant_info(desc), size_info(desc)
        prompt = READ_PROMPT.format(
            desc=desc, brand=item_shorthand.search_brand(desc, cat), cat=cat,
            variant=", ".join(vi["required"]) if vi and vi.get("required") else "nothing special",
            size=size_label(si) if si else "not given",
            summary=page_summary(html, url, desc), images=_image_list(cands))
        import time
        t0 = time.time()
        try:
            ans = llm.read_page(prompt)
        except Exception as e:
            log.warning("    page reader failed after %.0f s: %s", time.time() - t0, e)
            return None
        log.info("    page reader: done in %.0f s - same %s, variant %s, size %s, images %s, conf %s, %s",
                 time.time() - t0, ans.get("same_product"), ans.get("variant_ok"), ans.get("size_ok"),
                 ans.get("images"), ans.get("confidence"), str(ans.get("reason", ""))[:90])
        if cache:
            cache.put_llm(key, ans)
    # normalise
    try:
        conf = float(ans.get("confidence") or 0)
    except (TypeError, ValueError):
        conf = 0.0
    nums = []
    for n in ans.get("images") or []:
        try:
            n = int(n)
        except (TypeError, ValueError):
            continue
        if 1 <= n <= len(cands):
            nums.append(n)
    same = ans.get("same_product") is True or str(ans.get("same_product")).lower() == "true"
    return {"same": same, "conf": conf, "images": nums,
            "picked_urls": [cands[n - 1]["url"] for n in nums],
            "variant_ok": str(ans.get("variant_ok", "unknown")).lower(),
            "size_ok": str(ans.get("size_ok", "unknown")).lower(),
            "reason": str(ans.get("reason", ""))[:160]}
