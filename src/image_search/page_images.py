"""Fetch product pages (plain HTTP, cached) and pull image candidates + text evidence."""
import json
import logging
import random
import re
import time
from urllib.parse import urljoin, urlparse

import requests
from bs4 import BeautifulSoup

import config
from storage import http_health
from search_queries.barcode_numbers import barcode_variants
from search_queries.item_description import brand_forms, brand_of, compact, desc_tokens, foreign_codes, image_ids, model_codes, size_check, size_info, url_has_id, variant_check, variant_info

log = logging.getLogger(__name__)
BAD_HINTS = ("logo", "icon", "sprite", "banner", "favicon", "avatar", "flag", "pixel",
             "tracking", "placeholder", "loading", "spinner", "badge", "payment", "social")
# whole words in an image FILE NAME that mark site graphics, not product photos
# ('size_lg_color_dark_Language_EN.png', 'hp-usp-authorized-retailer.png', 'Artboard_1_copy.png')
BAD_NAME = re.compile(
    r"(?:^|[_\-\s.])(size|language|lang|usp|authori[sz]ed|retailer|artboard|instagram|newsletter|"
    r"footer|header|promo|delivery|warranty|shipping|returns?|guarantee|award|certificate|"
    r"store-?locator|gift-?card|coupon|whatsapp|facebook|twitter|youtube|tiktok|pinterest|visa|"
    r"mastercard|qr-?code|app-?store|google-?play|menu|mega-?menu|popup|cookie|blog|new[_-]?arrivals?)"
    r"(?=$|[_\-\s.\d])", re.I)
_IMAGE_PATH = re.compile(r"\.(jpe?g|png|webp|avif|bmp|tiff?)$|image|img|photo|media|/cdn/|upload|/files/|"
                         r"/assets?/|/storage/|/product_images?/", re.I)


def looks_like_image_url(url: str) -> bool:
    """'https://shop/products/true' (from data-zoom="true") is not an image."""
    p = urlparse(url)
    return bool(_IMAGE_PATH.search(p.path)) or bool(re.search(r"(^|&)(format|fm|ext)=", p.query))


# folders that hold social / lifestyle / editorial pictures, not product photos
# ('cdn.patchi.com/.../instagram_500_500/6916f3e90b763.webp' was chocolate nuts in a mood shot)
BAD_FOLDER = re.compile(
    r"/(?:[^/]*[_\-])?(instagram|insta|lifestyle|editorial|campaigns?|social|ugc|inspiration|"
    r"lookbook|moodboard|blogs?|press|stories)(?:[_\-][^/]*)?/", re.I)


def bad_image_name(url: str, desc: str = "") -> str:
    """Why an image URL's file name / folder looks like a site graphic or a lifestyle picture,
    or '' (keep it)."""
    from urllib.parse import unquote
    folder = unquote(urlparse(url).path.rsplit("/", 1)[0]) + "/"
    m = BAD_FOLDER.search(folder)
    if m and not re.search(rf"\b{re.escape(m.group(1).upper())}\b", (desc or "").upper()):
        return f"lifestyle / social picture ('{m.group(1)}' folder)"
    name = unquote(urlparse(url).path.rsplit("/", 1)[-1])
    stem = name.rsplit(".", 1)[0] if "." in name else name
    m = BAD_NAME.search(stem)
    if m and not re.search(rf"\b{re.escape(m.group(1).upper())}\b", (desc or "").upper()):
        return f"site graphic ('{m.group(1)}' in file name)"
    words = [w for w in re.split(r"[^a-z0-9]+", stem.lower()) if w and not w.isdigit()]
    brand_words = set(re.split(r"[^a-z0-9]+", " ".join(brand_forms(desc)).lower())) - {""} if desc else set()
    if words and brand_words and set(words) & brand_words \
            and set(words) <= brand_words | {"logo", "brand", "img", "image", "photo"}:
        return "brand-only file name (brand picture, not this product)"
    return ""


# ---- parsed-page reuse: one page goes through page_evidence, extract_candidates and
# extract_gallery (and page_ok in the info/template pipeline). The HTML is parsed once and the
# soup shared - none of these functions changes the soup. Small LRU: only the last few pages.
_SOUPS: "dict[tuple, BeautifulSoup]" = {}
_EVIDENCE: "dict[tuple, dict]" = {}
_PARSE_KEEP = 4


def _remember(store, key, value, keep):
    store.pop(key, None)
    store[key] = value
    while len(store) > keep:
        store.pop(next(iter(store)))
    return value


def parse_html(html) -> BeautifulSoup:
    """BeautifulSoup of this HTML, parsed once for the last few pages (read-only use only)."""
    key = (len(html or ""), hash(html or ""))
    soup = _SOUPS.get(key)
    if soup is None:
        return _remember(_SOUPS, key, BeautifulSoup(html or "", "html.parser"), _PARSE_KEEP)
    _remember(_SOUPS, key, soup, _PARSE_KEEP)
    return soup


class PageBlocked(Exception):
    pass


class PageSlow(Exception):
    pass


def retry_after_seconds(header) -> int:
    """Seconds to wait after a 429: the site's Retry-After (seconds) when given, else RETRY_429_WAIT;
    never more than RETRY_429_MAX_WAIT (a site asking for longer is left for this run)."""
    try:
        wait = int(float(header))
    except (TypeError, ValueError):
        wait = config.RETRY_429_WAIT
    return max(1, min(wait, config.RETRY_429_MAX_WAIT))


HOSTS_429 = {}         # site -> time it answered 429 (too many requests): rested RETRY_429_REST_MINUTES, no wait


def fetch_page(url, cache):
    """Returns HTML or None. 403/429/CAPTCHA pages are logged and skipped (never bypassed)."""
    fetch_page.last_reason = ""
    cached = cache.get_page(url)
    if cached is not None:
        return cached
    host = urlparse(url).netloc.lower().removeprefix("www.")
    if time.time() - HOSTS_429.get(host, 0) < config.RETRY_429_REST_MINUTES * 60:
        # like every refusal: no page, the caller goes on (v0.31 raised here and stopped 60 products)
        fetch_page.last_reason = f"skipped: site answered 429 (too many requests) in the last {config.RETRY_429_REST_MINUTES} min"
        log.info("    %s - %s", host, fetch_page.last_reason)
        return None
    remember = hasattr(cache, "note_host")
    if remember and cache.host_skipped(host):
        fetch_page.last_reason = "skipped: site keeps refusing / timing out (remembered from earlier)"
        log.info("    %s - %s", host, fetch_page.last_reason)
        return None
    headers = dict(config.PAGE_HEADERS, **{"User-Agent": config.USER_AGENT})
    max_s = config.PAGE_MAX_SECONDS
    for attempt in range(2):                     # one retry, and only for a broken connection
        t0 = time.time()
        try:
            time.sleep(random.uniform(*config.PAGE_FETCH_DELAY))
            # 'with': the streamed connection is released on every way out (404, not HTML, slow ...)
            with requests.get(url, headers=headers, timeout=(10, config.HTTP_TIMEOUT), stream=True) as r:
                http_health.note(url, r.status_code)
                if r.status_code == 429 and attempt == 0 and config.RETRY_429_WAIT > 0:
                    # 'too many requests': wait (Retry-After when given) and ask once more, slower
                    wait = retry_after_seconds(r.headers.get("Retry-After"))
                    log.info("    %s: too many requests (429) - waiting %d s, then one more try", host, wait)
                    time.sleep(wait)
                    continue
                if r.status_code == 429:
                    HOSTS_429[host] = time.time()
                if r.status_code in (401, 403, 429):
                    log.warning("Product page blocked (%s): %s", r.status_code, url)
                    if remember:
                        cache.note_host(host, "refusal")
                    fetch_page.last_reason = f"site refused ({r.status_code})"
                    raise PageBlocked(str(r.status_code))
                if r.status_code in (404, 410):
                    log.info("Product page not found (%s): %s", r.status_code, url)
                    return None
                r.raise_for_status()
                if "html" not in r.headers.get("Content-Type", "").lower():
                    return None
                body = bytearray()                   # extend in place: no copy of the whole page per chunk
                for chunk in r.iter_content(65536):  # whole page must arrive within PAGE_MAX_SECONDS
                    body.extend(chunk)
                    if time.time() - t0 > max_s:
                        raise PageSlow(f"page still loading after {max_s} s")
                html = bytes(body).decode(r.encoding or "utf-8", errors="replace")
            if re.search(r"captcha|verify you are human", html[:5000], re.I):
                log.warning("CAPTCHA on product page, skipping: %s", url)
                http_health.note(url, 403)
                if remember:
                    cache.note_host(host, "captcha")
                fetch_page.last_reason = "site showed a CAPTCHA (not solved)"
                raise PageBlocked("captcha")
            cache.put_page(url, html)
            if remember:
                cache.note_host(host, "ok")            # success forgives earlier strikes
            return html
        except PageBlocked:
            return None
        except (PageSlow, requests.Timeout) as e:  # slow site: give up at once, no retry
            log.warning("Product page too slow (%s, %.0f s) - skipped: %s", e, time.time() - t0, url)
            if remember:
                cache.note_host(host, "timeout")
            fetch_page.last_reason = "site too slow (timed out)"
            return None
        except requests.RequestException as e:
            log.warning("Fetch attempt %d failed for %s: %s", attempt + 1, url, e)
            if attempt == 0:                     # backoff with jitter before the one retry
                time.sleep(min(8.0, 1.5 * 2 ** attempt) + random.uniform(0, 0.5))
    return None


_CARD_ID_KEYS = ("gtin", "gtin8", "gtin12", "gtin13", "gtin14", "sku", "mpn", "productID")


def _product_cards(soup):
    """JSON-LD Product objects ('product cards' shops add for search engines)."""
    cards = []

    def walk(o):
        if isinstance(o, list):
            for x in o:
                walk(x)
        elif isinstance(o, dict):
            t = o.get("@type")
            ts = t if isinstance(t, list) else [t]
            if any(isinstance(x, str) and "product" in x.lower() for x in ts):
                cards.append(o)
            for v in o.values():
                if isinstance(v, (list, dict)):
                    walk(v)

    for s in soup.find_all("script", type="application/ld+json"):
        try:
            walk(json.loads(s.string or s.get_text() or ""))
        except Exception:
            continue
    return cards


def _card_images(card):
    im = card.get("image")
    out = []
    for x in (im if isinstance(im, list) else [im]):
        if isinstance(x, str) and x:
            out.append(x)
        elif isinstance(x, dict) and x.get("url"):
            out.append(x["url"])
    return out


def _card_ids(card):
    ids = {compact(str(card.get(k, ""))) for k in _CARD_ID_KEYS}
    for off in (card.get("offers") if isinstance(card.get("offers"), list) else [card.get("offers")]):
        if isinstance(off, dict):
            ids |= {compact(str(off.get(k, ""))) for k in _CARD_ID_KEYS}
    return ids - {""}


def _jsonld_images(soup):
    return [u for c in _product_cards(soup) for u in _card_images(c)]


def _fill_template(url: str) -> str:
    """Shopify-style templated image URLs ('..._{width}x.png') -> a real large width."""
    return url.replace("{width}", "2048").replace("%7Bwidth%7D", "2048") if url else url


def _largest_srcset(srcset):
    best, best_w = None, -1
    for part in srcset.split(","):
        bits = part.strip().split()
        if not bits:
            continue
        w = int(bits[1][:-1]) if len(bits) > 1 and bits[1].endswith("w") and bits[1][:-1].isdigit() else 0
        if w > best_w:
            best, best_w = bits[0], w
    return best


def image_context(soup, page_url):
    """image_base -> text that describes the image on the page: alt / title / aria-label of the
    <img>, the caption of its <figure>, the title of a link around it, and the name of the JSON-LD
    product card that lists it. Used to validate an image without a model."""
    ctx = {}

    def add(u, *texts):
        if not u or u.startswith("data:"):
            return
        key = image_base(urljoin(page_url, _fill_template(u.strip())))
        t = " ".join(x.strip() for x in texts if isinstance(x, str) and x.strip())
        if t:
            ctx[key] = (ctx.get(key, "") + " | " + t).strip(" |")[:400]

    sku_names = {}                       # '99609' -> 'La Tache Grand Cru Monopole - 2015'
    for card in _product_cards(soup):
        name = card.get("name") if isinstance(card.get("name"), str) else ""
        for u in _card_images(card):
            add(u, name)
        for k in ("sku", "productID", "mpn"):
            v = str(card.get(k) or "").strip().lower()
            if len(v) >= 4 and name:
                sku_names[v] = name
    for el in soup.find_all(["img", "source"]):
        for u in _img_urls(el) if sku_names else ():
            stem = urlparse(u).path.lower().rsplit("/", 1)[-1].rsplit(".", 1)[0]
            for sku, name in sku_names.items():
                if re.search(rf"(?<![a-z0-9]){re.escape(sku)}(?![a-z0-9])", stem):
                    add(u, name)             # the shop's own card says which variant this photo is
        texts = [el.get("alt"), el.get("title"), el.get("aria-label"), el.get("data-alt")]
        fig = el.find_parent("figure")
        if fig and fig.find("figcaption"):
            texts.append(fig.find("figcaption").get_text(" ", strip=True))
        a = el.find_parent("a")
        if a is not None:
            texts += [a.get("title"), a.get("aria-label")]
        for u in (el.get("src"), el.get("data-src"), el.get("data-original"),
                  _largest_srcset(el.get("srcset", "") or el.get("data-srcset", "")),
                  el.get("data-zoom-image"), el.get("data-large")):
            add(u, *texts)
    return ctx


# badge / promo / site pictures: words in an image's file name or alt text that mean it is not a
# pack shot ('App_Pic-01.jpg', 'Gluten-Free.jpg', 'sugar-freee.jpg', 'store-banner.png')
_PROMO = re.compile(
    r"(?:^|[^a-z])(apps?|gluten|sugar|freee?|vegan|halal|organic|keto|award|badge|icons?|hero|"
    r"banners?|collections?|about|stores?|logos?|stamp|seal|certified|delivery|offers?|sale|"
    r"discount|promo|newsletter|payment|shipping)(?=[^a-z]|$)", re.I)
_STRUCTURED = ("jsonld", "meta", "zoom")


def image_rank(cand: dict, barcode: str, desc: str) -> int:
    """How likely a candidate is a pack shot of THIS product, from its own name/alt text (free):
    +3 our barcode / model code, +2 a product word of the description (not the brand), -3 a
    badge/promo/site word. Structured images (JSON-LD, og:image, zoom) are never below 1 -
    shops often give them hashed names ('698c5609dc4c4.webp'); script-found images rank last.
    Images ranked below 1 are never sent to the text judge or the vision model."""
    from urllib.parse import unquote
    path = unquote(urlparse(cand["url"]).path)
    name = path.rsplit("/", 1)[-1].rsplit(".", 1)[0]
    text = f"{name} {cand.get('ctx', '')}".replace("_", " ").replace("-", " ").lower()
    r = 0
    ids = image_ids(barcode, desc)
    if url_has_id(path, ids) or any(i in compact(cand.get("ctx", "")) for i in ids):
        r += 3
    brand_words = {w.lower() for w in re.findall(r"[A-Za-z0-9]+", " ".join(brand_forms(desc)))}
    words = {w.lower() for w in desc_tokens(desc)} - brand_words
    if words & set(re.findall(r"[a-z0-9]+", text)):
        r += 2
    if _PROMO.search(text):
        r -= 3
    if cand.get("kind") in _STRUCTURED:
        r = max(r, 1)
    if cand.get("kind") == "script":
        r -= 1
    return r


_SCRIPT_IMG = re.compile(
    # one alternation of non-overlapping pieces (a plain char, an escaped '\/', or '/') and a
    # length cap: the old nested '[^..]*(?:\\?/[^..]*)*?' backtracked exponentially on long
    # script URLs without an image extension and froze the run (jbhifi.com.au, 2026-11-30)
    r"https?:(?:\\?/|\\u002[Ff]){2}(?:[^\s\"'<>()\\]|\\/|\\u002[Ff]){1,600}?"
    r"\.(?:jpe?g|png|webp|avif)(?:\?[^\s\"'<>()\\]{0,300})?", re.I)


# the same, written without the scheme ('"//shop.com/cdn/shop/files/x_2.jpg"', '\/\/shop.com\/...'):
# JS galleries (slider pages 2, 3 ... of the product photos) often store them like this
_SCRIPT_IMG_REL = re.compile(
    r"(?<![A-Za-z0-9:/\\])(?:\\?/){2}[A-Za-z0-9][A-Za-z0-9.-]{1,80}\.[A-Za-z]{2,12}"
    r"(?:\\?/)(?:[^\s\"'<>()\\]|\\/){1,600}?"
    r"\.(?:jpe?g|png|webp|avif)(?:\?[^\s\"'<>()\\]{0,300})?", re.I)


def regex_image_urls(html: str, limit: int = 60) -> list:
    """Image URLs written inside scripts / JSON (galleries that are not <img> tags, e.g.
    '"https:\\/\\/shop.com\\/files\\/bar-front.webp"' or '"//shop.com/files/bar-back.webp"').
    Escapes are undone; page order kept."""
    out, seen = [], set()
    hits = sorted([(m.start(), m.group(0)) for m in _SCRIPT_IMG.finditer(html or "")]
                  + [(m.start(), "https:" + m.group(0)) for m in _SCRIPT_IMG_REL.finditer(html or "")])
    for _, u in hits:
        u = u.replace("\\/", "/").replace("\\u002F", "/").replace("\\u002f", "/")
        u = u.replace("&amp;", "&")
        if u not in seen:
            seen.add(u)
            out.append(u)
            if len(out) >= limit:
                break
    return out


def extract_candidates(html, page_url, barcode="", desc=""):
    """Image candidates in priority order. With barcode/desc, images whose file name carries
    another product's code (related products) or looks like a site graphic are dropped.
    Every candidate gets 'ctx': the alt/title/caption text describing it on the page."""
    import fuzzy
    soup = parse_html(html)
    ctx = image_context(soup, page_url)
    blocked = other_product_blocks(soup, page_url) if desc else set()
    found = [(u, "jsonld") for u in (_own_jsonld_images(soup, barcode, desc) if desc else _jsonld_images(soup))]
    for key in ("og:image", "og:image:secure_url", "twitter:image"):
        for m in soup.find_all("meta", attrs={"property": key}) + soup.find_all("meta", attrs={"name": key}):
            if m.get("content"):
                found.append((m["content"], "meta"))
    for l in soup.find_all("link", rel="image_src"):
        if l.get("href"):
            found.append((l["href"], "meta"))
    # zoom / full-size attributes used by product galleries (highest quality first)
    for el in soup.find_all(attrs={"data-zoom-image": True}):
        found.append((el["data-zoom-image"], "zoom"))
    for attr in ("data-zoom", "data-large", "data-large-image", "data-full", "data-fullsize",
                 "data-hires", "data-image-large"):
        for el in soup.find_all(attrs={attr: True}):
            v = el.get(attr)
            if isinstance(v, str) and v.strip() and not v.strip().startswith(("{", "[")):
                found.append((v, "zoom"))
    for img in soup.find_all("img"):
        src = (_largest_srcset(img.get("srcset", "") or img.get("data-srcset", ""))
               or img.get("data-src") or img.get("data-original") or img.get("src"))
        if not src or src.startswith("data:"):
            continue
        w = str(img.get("width", "")).strip()
        if w.isdigit() and int(w) < 150:
            continue
        found.append((src, "img"))
    if config.REGEX_IMAGES_ENABLED:
        # images only written inside scripts / JSON (JS galleries); same filters below apply
        found += [(u, "script") for u in regex_image_urls(html)]
    out, seen = [], set()
    for u, kind in found:
        full = urljoin(page_url, _fill_template(u.strip()))
        low = full.lower()
        base = image_base(full)          # same picture at another size = one candidate
        if not full.startswith("http") or full in seen or base in seen:
            continue
        path = urlparse(low).path
        if path.endswith((".svg", ".gif", ".ico")) or any(b in low for b in BAD_HINTS):
            continue
        seen.update((full, base))
        if not looks_like_image_url(full):
            continue
        if desc and (foreign_codes(full, barcode, desc) or bad_image_name(full, desc)):
            continue
        if desc and not url_has_id(urlparse(full).path, image_ids(barcode, desc)) and fuzzy.conflict(
                ctx.get(base, "") or fuzzy.file_words(full), desc, checks=("year",)):
            continue                 # any image (also JSON-LD / og:image) of another vintage
        if desc and kind in ("img", "script") and not url_has_id(urlparse(full).path, image_ids(barcode, desc)):
            if base in blocked and fuzzy.judge_image(ctx.get(base, ""), full, desc, checks=("year",))[0] != "match":
                continue             # image of a related / recommended product
            # alt text / file name names another product or vintage: dropped before any download.
            # Variants and sizes are left to verify_image.context_verify (it keeps another size
            # for review and saves wrong variants as learning examples).
            if fuzzy.judge_image(ctx.get(base, ""), full, desc, checks=("year",))[0] == "other":
                continue
        out.append({"url": full, "kind": kind, "page_url": page_url,
                    "ctx": ctx.get(image_base(full), "")})
        if len(out) >= config.MAX_IMAGES_PER_PAGE:
            break
    return out


def _year_conflict(desc, page_text) -> list:
    """Years (wine vintages) the page names when it names none of ours: ['2009', '2015', '2016']
    for a 2011 product. Empty when the product has no year or the page names ours."""
    want = set(re.findall(r"(?<!\d)(?:19|20)\d{2}(?!\d)", desc or ""))
    got = set(re.findall(r"(?<!\d)(?:19|20)\d{2}(?!\d)", page_text or ""))
    return sorted(got) if want and got and not (want & got) else []


def page_evidence(html, barcode, desc, url=""):
    """Text-level evidence from the product page (rule-based, no LLM).
    Size (220 g / 50 ml) is checked only in title, h1, og:title, meta description and URL - the
    body lists every size of a variant selector and would give false hits both ways.
    The same page checked again (info collection, template filling) reuses the first answer."""
    key = (len(html or ""), hash(html or ""), barcode, desc, url)
    got = _EVIDENCE.get(key)
    if got is None:
        got = _remember(_EVIDENCE, key, _page_evidence(html, barcode, desc, url), 16)
    return got


def _page_evidence(html, barcode, desc, url=""):
    soup = parse_html(html)
    title = (soup.title.get_text(" ", strip=True) if soup.title else "")
    h1 = " ".join(h.get_text(" ", strip=True) for h in soup.find_all("h1")[:2])
    meta = " ".join(m.get("content", "") for m in soup.find_all("meta", attrs={"name": "description"}))
    og = " ".join(m.get("content", "") for m in soup.find_all("meta", attrs={"property": "og:title"}))
    head_url = f"{title} {h1} {og} {meta} {url.replace('-', ' ').replace('_', ' ')}"
    size = size_check(head_url, size_info(desc))
    var = variant_check(head_url, variant_info(desc))
    head = f"{title} {h1} {meta}".upper()
    body = soup.get_text(" ", strip=True).upper()
    digits = re.sub(r"[^0-9]", " ", html)
    barcode_match = any(len(b) >= 8 and re.search(rf"(?<!\d){b}(?!\d)", digits)
                        for b in barcode_variants(barcode))
    codes = model_codes(desc)
    if codes:
        flat = compact(body) + " " + compact(html[:300000])
        model_match = any(compact(c) in flat for c in codes)
        model_in_head = any(compact(c) in compact(f"{head_url} {og}") for c in codes)   # not a related product
    else:
        model_match = model_in_head = None
    brand = brand_of(desc)
    toks = desc_tokens(desc)
    import fuzzy
    # exact words, or the fuzzy way: accents ('TACHE' on a 'La Tâche' page), small typos, glued words
    overlap = max((sum(t in head for t in toks) / len(toks)) if toks else 0.0, fuzzy.word_share(toks, head))

    # product cards (JSON-LD Product): images that are tied to THIS product by the shop itself
    cards = _product_cards(soup)
    want = {compact(b) for b in barcode_variants(barcode) if len(b) >= 8} | {compact(c) for c in codes}
    id_cards = [c for c in cards if _card_ids(c) & want]
    if id_cards:
        card_rule, card_imgs = "id", [u for c in id_cards for u in _card_images(c)]
    elif barcode_match and len(cards) == 1:
        card_rule, card_imgs = "single", _card_images(cards[0])
    else:
        card_rule, card_imgs = "", []
    card_bases = sorted({image_base(urljoin(url or "", u)) for u in card_imgs})
    # barcodes the shop gives for the product(s) on this page; if there are some and none is ours,
    # the page sells another item of the brand (Samha BAR 6294007302340 vs our BON BON ...548)
    ours = {b.lstrip("0") for b in barcode_variants(barcode) if len(b) >= 8}
    page_gtins = set()
    for c in cards:
        for k in ("gtin", "gtin8", "gtin12", "gtin13", "gtin14"):
            v = re.sub(r"\D", "", str(c.get(k) or ""))
            if 8 <= len(v) <= 14:
                page_gtins.add(v.lstrip("0"))
    foreign_gtin = bool(page_gtins) and bool(ours) and not (page_gtins & ours) and not barcode_match
    return {"barcode_match": bool(barcode_match), "model_match": model_match, "model_in_head": bool(model_in_head),
            "foreign_gtin": foreign_gtin, "page_gtins": sorted(page_gtins)[:5],
            "brand_match": any(b in (head + " " + body[:4000]) for b in brand_forms(desc)),
            "name_overlap": round(overlap, 3), "page_title": title[:200], "page_head": head_url[:800],
            "size_match": size["match"], "pack_match": size["pack"], "size_conflict": size["conflict"],
            "sizes_seen": size["seen"],
            "variant_match": var["match"], "variant_missing": var["missing"],
            "variant_conflict": var["conflict"],
            "year_conflict": _year_conflict(desc, head_url + " " + " ".join(
                str(c.get("name") or "") for c in cards)),
            "card_rule": card_rule, "card_images": card_bases, "product_cards": len(cards)}


_SIZE_Q = re.compile(r"[?&](w|h|width|height|imwidth|impolicy|wid|hei|sw|sh|size|q|quality|fit|crop|auto|fmt|format|dpr)=[^&]*", re.I)
_SIZE_SUFFIX = re.compile(r"(_\d{2,4}x\d{0,4}|-\d{2,4}x\d{2,4}|_(small|medium|large|grande|compact|thumb))(?=\.\w{3,4}$)", re.I)


_CDN_TRANSFORM = re.compile(r"(?:(?:q|f|w|h|c|e|ar|g|dpr|b|fl|t|x|y|z|r|o|a|bo)_[a-z0-9:._-]+)"
                            r"(?:,(?:q|f|w|h|c|e|ar|g|dpr|b|fl|t|x|y|z|r|o|a|bo)_[a-z0-9:._-]+)*")


def image_base(url):
    """Same picture in different sizes -> same base (used to de-duplicate a gallery)."""
    p = urlparse(url)
    q = _SIZE_Q.sub("", "?" + p.query).lstrip("?&")
    # size folders ('.../files/499485698/65x75x2/name.jpg', '/650x750x2/') are the same picture
    path = re.sub(r"/\d{2,4}x\d{2,4}(?:x\d)?(?=/)", "", p.path.lower())
    # thumbnail folders ('/images/thumbnails/65/65/detailed/24/x.jpg' = '/images/detailed/24/x.jpg')
    path = re.sub(r"/thumbnails?/\d{2,4}/\d{2,4}(?=/)", "", path)
    # image-CDN transformation folders ('/q_auto,f_auto/c_pad,ar_1:1,w_1440/', '/w_420,c_lpad/'):
    # the same picture resized / padded - dropped, and '//' closed
    path = "/".join(seg for seg in path.split("/") if not _CDN_TRANSFORM.fullmatch(seg))
    path = re.sub(r"/{2,}", "/", path)
    return p.netloc.lower() + _SIZE_SUFFIX.sub("", path) + (f"?{q}" if q else "")


def _folder(url):
    return urlparse(url).path.lower().rsplit("/", 1)[0]


def _img_urls(el):
    return [u for u in (el.get("src"), el.get("data-src"), el.get("data-original"),
                        _largest_srcset(el.get("srcset", "") or el.get("data-srcset", "")),
                        el.get("data-zoom-image"), el.get("data-large")) if u and not u.startswith("data:")]


def other_product_blocks(soup, page_url) -> set:
    """image_base of every image inside a related / recommended block (config.GALLERY_SKIP_BLOCKS).
    The closest marked block decides: an image in the product's own photo area
    (GALLERY_PRODUCT_BLOCKS) is never counted, even if that area sits inside a bigger block."""
    skip = re.compile(config.GALLERY_SKIP_BLOCKS, re.I)
    own = re.compile(config.GALLERY_PRODUCT_BLOCKS, re.I)
    out, mine = set(), set()          # an image shown in the product's own photo area is never 'other',
    for el in soup.find_all(["img", "source"]):   # even when the page repeats it in a related block
        verdict = None
        for anc in el.parents:
            if anc.name in (None, "body", "html", "[document]"):
                break
            label = " ".join([anc.name] + list(anc.get("class") or []) + [anc.get("id") or ""])
            if skip.search(label):          # 'grid-product__image-wrap': a related grid, not ours
                verdict = "other"
                break
            if own.search(label):
                verdict = "own"
                break
        bases = {image_base(urljoin(page_url, _fill_template(u.strip()))) for u in _img_urls(el)}
        if verdict == "other":
            out |= bases
        elif verdict == "own":
            mine |= bases
    return out - mine


def _own_jsonld_images(soup, barcode, desc):
    """JSON-LD product images of THIS product: all of them when the page has one product card,
    else only the cards whose ids or name point at our product (other cards = related products)."""
    import fuzzy
    cards = _product_cards(soup)
    if len(cards) <= 1:
        return [u for c in cards for u in _card_images(c)]
    want = {compact(b) for b in barcode_variants(barcode) if len(b) >= 8} | {compact(c) for c in model_codes(desc)}
    ours, others = [], []
    for c in cards:
        name = c.get("name") if isinstance(c.get("name"), str) else ""
        verdict = "match" if _card_ids(c) & want else fuzzy.judge(name, desc)[0]
        if verdict == "match":
            ours.append(c)
        elif verdict == "other":
            others.append(c)
    if ours:                 # a card is clearly ours: only its images (the others are related products)
        return [u for c in ours for u in _card_images(c)]
    # no card is clearly ours (colour cards, names without our code): drop only the cards that
    # clearly name another product / vintage, keep the rest as before
    return [u for c in cards if c not in others for u in _card_images(c)]


def extract_gallery(html, page_url, barcode, desc, main_url=None, strict=False, require_match=False):
    """All product images (front/back/side/detail) on a product page, in page order.

    To avoid 'related products' thumbnails an image is kept only if it is a JSON-LD product
    image / zoom image, or its URL contains the barcode or model code, or it sits in the same
    CDN folder as the main (verified) image. strict=True keeps only images whose file name
    contains the product's identity (used on a style page that shows several colours, where
    JSON-LD images may be the default colour). Returns [{url, kind}] without size duplicates.

    Never kept: images in a related / recommended block (other_product_blocks), images whose alt
    text names another product, year, size or variant (fuzzy.judge), and - when the folder is
    shared by many products (Shopify cdn/shop/files) - images whose only reason is 'same folder'.
    require_match=True (main image not VERIFIED): only JSON-LD / zoom images of this product, file
    names with our code, or alt text that names this product."""
    import fuzzy
    soup = parse_html(html)
    ctx = image_context(soup, page_url)
    blocked = other_product_blocks(soup, page_url)
    raw = [(u, "jsonld") for u in _own_jsonld_images(soup, barcode, desc)]
    for el in soup.find_all(attrs={"data-zoom-image": True}):
        raw.append((el["data-zoom-image"], "zoom"))
    for attr in ("data-zoom", "data-large", "data-large-image", "data-full", "data-fullsize",
                 "data-hires", "data-image-large"):
        for el in soup.find_all(attrs={attr: True}):
            v = el.get(attr)
            if isinstance(v, str) and v.strip() and not v.strip().startswith(("{", "[")):
                raw.append((v, "zoom"))
    for a in soup.find_all("a", href=True):          # lightbox links to full-size files
        if re.search(r"\.(jpe?g|png|webp)(\?|$)", a["href"], re.I):
            raw.append((a["href"], "link"))
    for el in soup.find_all(["img", "source"]):
        src = (_largest_srcset(el.get("srcset", "") or el.get("data-srcset", ""))
               or el.get("data-src") or el.get("data-original") or el.get("src"))
        if src and not src.startswith("data:"):
            raw.append((src, "img"))
    m = soup.find("meta", attrs={"property": "og:image"})
    if m and m.get("content"):
        raw.append((m["content"], "meta"))
    if config.REGEX_IMAGES_ENABLED:
        # JS gallery images; kept only if tied to the product like 'img' ones (code in the name /
        # same folder as the main image)
        raw += [(u, "img") for u in regex_image_urls(html)]

    ids = image_ids(barcode, desc)
    main_dir = _folder(urljoin(page_url, main_url)) if main_url else ""
    # the shop names its files by product code (main image 'AH7DD4X1.PNG'): then every gallery
    # image must carry the code too - the same folder also holds the related products
    # ('AH7DD6X1.PNG', 'AH7DD8X1.PNG' ...)
    named_by_code = bool(main_url) and url_has_id(
        urlparse(urljoin(page_url, main_url)).path.rsplit("/", 1)[-1], ids)
    # a folder that holds the photos of many products on this page proves nothing
    in_main_dir = {image_base(urljoin(page_url, _fill_template(u.strip()))) for u, _ in raw
                   if main_dir and _folder(urljoin(page_url, _fill_template(u.strip()))) == main_dir}
    shared_folder = len(in_main_dir) >= config.GALLERY_SHARED_FOLDER_MIN
    out, seen = [], set()
    for u, kind in raw:
        full = urljoin(page_url, _fill_template(u.strip()))
        low = full.lower()
        if not full.startswith("http"):
            continue
        if urlparse(low).path.endswith((".svg", ".gif", ".ico")) or any(b in low for b in BAD_HINTS):
            continue
        if not looks_like_image_url(full) or foreign_codes(full, barcode, desc) or bad_image_name(full, desc):
            continue
        base = image_base(full)
        same_dir = len(main_dir) > 12 and _folder(full) == main_dir and not shared_folder
        has_id = url_has_id(urlparse(full).path, ids)
        alt = fuzzy.judge_image(ctx.get(base, ""), full, desc)[0]
        if not has_id and (alt == "other" or (base in blocked and alt != "match")):
            continue                 # related product / another vintage or hard variant
            # (alt text naming THIS product beats the block rule: some shops wrap their own photos
            # in 'grid-item' / menu-like blocks)
        if strict and not has_id:
            continue
        if named_by_code and not has_id and kind not in ("jsonld", "zoom"):
            continue                 # the shop's product card / zoom images are its own photos
        if require_match and not (kind in ("jsonld", "zoom") or has_id or alt == "match"):
            continue
        if not (kind in ("jsonld", "zoom") or same_dir or has_id or alt == "match"):
            continue
        if base in seen:
            continue
        seen.add(base)
        out.append({"url": full, "kind": kind})
    return _natural_order(out)[:config.GALLERY_MAX_IMAGES]


def product_link_on_listing(html, page_url, barcode, desc):
    """A listing / collection page proved the product by its card: the link to that product's own
    page, for its full photo gallery. Only a link on the same site whose path carries our barcode
    or model code (and no other code of the family) counts. None when there is none, or when two
    different pages both claim the code (careful: never guess which one is ours)."""
    host = urlparse(page_url).netloc.lower().removeprefix("www.")
    ids = image_ids(barcode, desc)
    if not ids:
        return None
    found = {}
    for a in parse_html(html).find_all("a", href=True):
        u = urljoin(page_url, a["href"].strip()).split("#")[0]
        pu = urlparse(u)
        if pu.scheme not in ("http", "https") or pu.netloc.lower().removeprefix("www.") != host:
            continue
        if looks_like_image_url(u) or not url_has_id(pu.path, ids) or foreign_codes(pu.path, barcode, desc):
            continue
        last = pu.path.rstrip("/").rsplit("/", 1)[-1].lower()
        if last and u.split("?")[0] != page_url.split("?")[0]:
            found.setdefault(last, u)
    return next(iter(found.values())) if len(found) == 1 else None


def _natural_order(items):
    """Shops number gallery files (..._1, ..._2, ..._10): order by that number within the same
    file-name prefix, otherwise keep page order. Puts the front view (_1) first."""
    first_seen, keyed = {}, []
    for i, it in enumerate(items):
        name = urlparse(it["url"]).path.rsplit("/", 1)[-1]
        m = re.match(r"(.*?)[_-](\d{1,2})\.\w{3,4}$", name)
        prefix, num = (m.group(1).lower(), int(m.group(2))) if m else (name.lower(), 0)
        first_seen.setdefault(prefix, i)
        keyed.append((first_seen[prefix], num, i, it))
    return [k[3] for k in sorted(keyed, key=lambda k: k[:3])]
