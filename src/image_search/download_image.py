"""Download + validate images. Saved per config.IMAGE_SAVE_FORMAT: "editable" (an editable format
kept byte-for-byte, any other turned into a lossless PNG), "png" or "original" (byte-for-byte). Hashes (dedupe, ALSO_USED_BY) are always of the downloaded bytes."""
import hashlib
import io
import logging
import random
import re
import shutil
import time
from pathlib import Path
from urllib.parse import parse_qsl, urlencode, urlparse, urlunparse

import requests
from PIL import Image, ImageOps

import config
from storage import http_health

log = logging.getLogger(__name__)
EXT = {"JPEG": ".jpg", "PNG": ".png", "WEBP": ".webp", "AVIF": ".avif",
       "TIFF": ".tif", "BMP": ".bmp", "GIF": ".gif"}


class DownloadError(Exception):
    pass


def download_candidate(url, referer=None) -> dict:
    headers = dict(config.IMAGE_HEADERS, **{"User-Agent": config.USER_AGENT})
    if referer:
        headers["Referer"] = referer
    last = None
    for attempt in range(config.HTTP_RETRIES + 1):
        try:
            time.sleep(random.uniform(*config.IMAGE_FETCH_DELAY))
            # 'with': the streamed connection is released on every way out
            with requests.get(url, headers=headers, timeout=config.HTTP_TIMEOUT, stream=True) as r:
                http_health.note(url, r.status_code)
                if r.status_code in (401, 403, 429):
                    raise DownloadError(f"HTTP {r.status_code} (access restricted)")
                r.raise_for_status()
                buf = bytearray()                # extend in place: no copy of the whole image per chunk
                for chunk in r.iter_content(65536):
                    buf.extend(chunk)
                    if len(buf) > config.MAX_IMAGE_BYTES:
                        raise DownloadError("image too large")
                data = bytes(buf)
            break
        except DownloadError:
            raise
        except requests.RequestException as e:
            last = e
            if attempt < config.HTTP_RETRIES:    # exponential backoff with jitter: a struggling site
                time.sleep(min(8.0, 1.0 * 2 ** attempt) + random.uniform(0, 0.5))   # is not hammered
    else:
        raise DownloadError(f"download failed: {last}")
    return validate_image(data, url)


_SIZE_PARAMS = {"w", "h", "width", "height", "imwidth", "imheight", "impolicy", "wid", "hei", "size", "sw", "sh",
                "resize", "fit", "crop", "quality", "q", "dpr", "sm", "fmt", "auto"}


def upsize_variants(url: str) -> list:
    """Common CDN tricks to get the full-size original instead of a thumbnail.
    Only used when the original download is below HQ_MIN_SIDE; the larger result wins."""
    out = []
    p = urlparse(url)
    q = parse_qsl(p.query, keep_blank_values=True)
    kept = [(k, v) for k, v in q if k.lower() not in _SIZE_PARAMS]
    if len(kept) != len(q):
        out.append(urlunparse(p._replace(query=urlencode(kept))))
    path = p.path
    # Shopify / WordPress style size suffixes: name_800x800.jpg, name-300x300.jpg, name_large.jpg
    new = re.sub(r"(_\d{2,4}x\d{0,4}|_\d{0,4}x\d{2,4})(?=(@\dx)?\.\w{3,4}$)", "", path)
    new = re.sub(r"-\d{2,4}x\d{2,4}(?=\.\w{3,4}$)", "", new)
    new = re.sub(r"_(small|medium|large|grande|compact|thumb|thumbnail)(?=\.\w{3,4}$)", "", new, flags=re.I)
    if new != path:
        out.append(urlunparse(p._replace(path=new, query=urlencode(kept))))
        out.append(urlunparse(p._replace(path=new)))
    # Scene7-style image servers (".../is/image/...", Apple ".../is/<name>?wid=76&hei=76"):
    # ask the server itself for a large rendition
    if "$" in p.query or "/is/" in path:
        out.insert(0, urlunparse(p._replace(query="wid=2000&hei=2000&fmt=jpeg&qlt=90")))
    # Amazon: '31qRToKtLnL._SY300_SX300_QL70_ML2_.jpg' -> '31qRToKtLnL.jpg' (the original)
    m = re.sub(r"\._[A-Z0-9_,]+_(?=\.\w{3,4}$)", "", path)
    if m != path:
        out.insert(0, urlunparse(p._replace(path=m, query="")))
    # Cloudflare image resizing: '/cdn-cgi/image/width=1200,.../https://origin/x.jpg' -> origin
    m = re.search(r"/cdn-cgi/image/[^/]+/(https?:/.+)$", url)
    if m:
        out.insert(0, m.group(1).replace(":/", "://", 1) if "://" not in m.group(1) else m.group(1))
    # Cloudinary-style ',w_480,' / 'h_720,q_90,w_540' -> 3x larger (aspect kept)
    if re.search(r"(?<![A-Za-z])[wh]_\d{2,4}(?=[,/])", path) and not re.search(r"upsca", url, re.I):
        big = re.sub(r"(?<![A-Za-z])([wh])_(\d{2,4})(?=[,/])",
                     lambda k: f"{k.group(1)}_{min(int(k.group(2)) * 3, 3000)}", path)
        out.append(urlunparse(p._replace(path=big)))
    # size folders: '/Image/300/', '/mnresize/620/920/', '/700x900/', '/stencil/1280x1280/'
    new = re.sub(r"/stencil/\d{2,4}x\d{2,4}/", "/stencil/original/", path)
    new = re.sub(r"/mnresize/\d{2,4}/\d{2,4}/", "/", new)
    if not re.search(r"upsca", url, re.I):      # a server that upscales gives a bigger, not a sharper photo
        new = re.sub(r"/(\d{2,4})x(\d{2,4})/", lambda k: f"/{int(k.group(1)) * 3}x{int(k.group(2)) * 3}/", new)
    new = re.sub(r"/(?:Image|image|img|images)/(\d{2,3})/",
                 lambda k: k.group(0).replace(f"/{k.group(1)}/", "/1500/"), new)
    if new != path:
        out.append(urlunparse(p._replace(path=new)))
    seen, res = {url}, []
    for u in out:
        if u not in seen:
            seen.add(u)
            res.append(u)
    return res[:5]


def dhash(data: bytes):
    """Picture fingerprint (gradient hash + a 24x24 colour thumbnail): the same photo at another
    size / format / quality gives (almost) the same fingerprint. Two checks together, because
    product shots on white backgrounds (front vs back of a watch) have similar gradient hashes."""
    try:
        im = Image.open(io.BytesIO(data)).convert("RGB")
    except Exception:
        return -1
    g = im.convert("L").resize((9, 8))
    px = list(g.tobytes())
    bits = 0
    for row in range(8):
        for col in range(8):
            bits = (bits << 1) | (px[row * 9 + col] > px[row * 9 + col + 1])
    if not bits:
        return -1                        # a flat picture has no fingerprint
    return (bits, im.resize((24, 24)).tobytes())


def same_picture(a, b) -> bool:
    """Same photo: gradient hashes within DUPLICATE_MAX_BITS AND average pixel difference of the
    24x24 thumbnails within DUPLICATE_MAX_DIFF (0-255). Calibrated on real galleries: duplicates
    0 bits / 0.1-2.4 diff; different views of one product 5+ bits / 10+ diff."""
    if not (isinstance(a, tuple) and isinstance(b, tuple)):
        return False
    if bin(a[0] ^ b[0]).count("1") > config.DUPLICATE_MAX_BITS:
        return False
    d = [abs(x - y) for x, y in zip(a[1], b[1])]
    if sum(d) / len(d) > config.DUPLICATE_MAX_DIFF:
        return False
    # a small area that changed strongly = another colour (blue vs green dial), not a copy
    changed = sum(1 for v in d if v > 40) / len(d) * 100
    return changed <= config.DUPLICATE_MAX_CHANGED


def download_best(url, referer=None) -> dict:
    """Download the candidate; if it is below HQ_MIN_SIDE try full-size variants of the URL - for
    at most IMAGE_MAX_SECONDS in all (a slow site never holds one photo for minutes)."""
    img, first_err, t0 = None, None, time.time()
    try:
        img = download_candidate(url, referer)
        if min(img["width"], img["height"]) >= config.HQ_MIN_SIDE:
            return img
    except DownloadError as e:
        first_err = e
    for alt in upsize_variants(url):
        if time.time() - t0 > config.IMAGE_MAX_SECONDS:
            log.info("  image time limit reached (%ds) - no more larger versions tried", config.IMAGE_MAX_SECONDS)
            break
        try:
            big = download_candidate(alt, referer)
        except DownloadError:
            continue
        if img is None or big["width"] * big["height"] > img["width"] * img["height"]:
            log.info("  upsized image %dx%d via %s", big["width"], big["height"], alt[:100])
            img = big
            if min(img["width"], img["height"]) >= config.HQ_MIN_SIDE:
                break
    if img is None:
        raise first_err
    return img


def validate_image(data: bytes, url: str) -> dict:
    try:
        im = Image.open(io.BytesIO(data))
        im.verify()
        im = Image.open(io.BytesIO(data))
        fmt, (w, h) = im.format, im.size
    except Exception as e:
        raise DownloadError(f"broken image: {e}")
    if fmt not in EXT:
        raise DownloadError(f"unsupported format {fmt}")
    if min(w, h) < config.MIN_IMAGE_SIDE:
        raise DownloadError(f"too small ({w}x{h})")
    if max(w, h) / min(w, h) > 4:
        raise DownloadError(f"extreme aspect ratio ({w}x{h})")
    return {"bytes": data, "sha256": hashlib.sha256(data).hexdigest(), "ext": EXT[fmt], "format": fmt,
            "width": w, "height": h, "url": url, "dhash": dhash(data)}


def original_format(g: dict) -> str:
    """'JPEG', 'WEBP' ... of the downloaded bytes (read from the file itself, not from the link:
    shops often serve a WEBP under a '.jpg' name)."""
    return g.get("format") or {v: k for k, v in EXT.items()}.get(g.get("ext", ""), "")


def kept_as_downloaded(g: dict) -> bool:
    """True when the photo is written byte-for-byte (no conversion) under IMAGE_SAVE_FORMAT."""
    mode = str(config.IMAGE_SAVE_FORMAT or "original").lower()
    if mode == "editable":
        return original_format(g) in config.EDITABLE_FORMATS
    if mode == "png":
        return g["ext"] == ".png"
    return True


def saved_form(g: dict):
    """(bytes, ext) written to disk for a downloaded image. config.IMAGE_SAVE_FORMAT:
    "editable" (default) = an editable format (EDITABLE_FORMATS: JPEG, PNG, TIFF, BMP) is kept
    byte-for-byte, so no quality is lost before editing; any other (WEBP, AVIF, GIF) becomes a
    lossless PNG. "png" = every photo a lossless PNG. "original" = the downloaded bytes untouched.
    The PNG keeps EXIF rotation, colour profile and transparency (CMYK -> RGB). Cached per sha256."""
    got = g.get("_saved")
    if got and got[0] == g["sha256"]:
        return got[1], got[2]
    data, ext = g["bytes"], g["ext"]
    if not kept_as_downloaded(g):
        try:
            im = Image.open(io.BytesIO(g["bytes"]))
            icc = im.info.get("icc_profile")
            cmyk = im.mode == "CMYK"
            im = ImageOps.exif_transpose(im)
            if im.mode == "P":
                im = im.convert("RGBA" if "transparency" in im.info else "RGB")
            elif im.mode not in ("RGB", "RGBA", "L", "LA"):
                im = im.convert("RGBA" if "A" in im.getbands() else "RGB")
            buf = io.BytesIO()
            kw = {"icc_profile": icc} if icc and not cmyk else {}   # a CMYK profile does not fit RGB
            im.save(buf, "PNG", **kw)
            data, ext = buf.getvalue(), ".png"
        except Exception as e:                   # never lose a photo over a conversion problem
            log.warning("    PNG conversion failed (%s) - original kept: %s", e, g.get("url", "")[:100])
    g["_saved"] = (g["sha256"], data, ext)
    return data, ext


def _safe(key: str) -> str:
    return "".join(c if c.isalnum() or c in "-_." else "_" for c in key)


def product_name(p: dict) -> str:
    """Folder / file name of a product's images: the PRODUCT ID only ('122628210'; the input's ITEM).
    No product id (or ITEM repeats the barcode) -> the BARCODE / GTIN ('7612586366222') (user 2026-12-11)."""
    item = str(p.get("ITEM") or "").strip()
    bc = str(p.get("BARCODE") or "").strip()
    if item == bc:                               # many input rows repeat the barcode as ITEM
        item = ""
    return _safe(item or bc) or _safe(str(p.get("_KEY") or ""))


def photo_number(path) -> int:
    """The photo's number in its name ('122628210_2.png' -> 2, older '_02' too); 0 when it has none.
    Sort photos with this, not by name: '_10' sorts before '_2' as text."""
    m = re.search(r"_(\d+)$", Path(str(path)).stem)
    return int(m.group(1)) if m else 0


def _names(key, name=None):
    """Folder names this product may have: the current NAME, the older '<ITEM>_<BARCODE>' (KEY is the
    barcode) and the oldest '<KEY>'."""
    name, key = _safe(name or key), _safe(key)
    older = f"{name}_{key}" if name and key and name != key else ""
    return [n for n in dict.fromkeys((name, older, key)) if n]


def remove_product_images(key: str, name: str = None) -> list:
    """Delete this product's image folders (images/<NAME>/ and images/review/<NAME>/, and the
    older <KEY> layout). Used when a run ends with a definite 'nothing found', so old photos from
    an earlier run do not stay next to a report that says NO_MATCH. Returns the folders removed."""
    gone = []
    for safe in _names(key, name):
        for d in (config.IMAGES_DIR, config.REVIEW_IMAGES_DIR):
            if (d / safe).is_dir():
                shutil.rmtree(d / safe, ignore_errors=True)
                gone.append(d / safe)
    return gone


def save_final(key: str, img: dict, review: bool = False, gallery=None, name: str = None) -> Path:
    """Save all images of one product into images/<NAME>/ (images/review/<NAME>/ when the match
    needs review) as <NAME>_1, _2 ... in gallery order (front view first when the shop numbers
    its photos). NAME = product_name(p): the product id, else the barcode (default: the key).
    `gallery` may include the main image; if it does not, the main image is saved first.
    Written as saved_form(): PNG by default (IMAGE_SAVE_FORMAT). Returns the main image's path."""
    safe = _safe(name or key)
    root = config.REVIEW_IMAGES_DIR if review else config.IMAGES_DIR
    folder = root / safe
    # transactional: every new file is written into a staging folder first; only when ALL are
    # written are the old photos removed and the staging folder renamed into place. A failure
    # (disk full, permission, killed run) leaves the earlier photos untouched.
    stage = root / f".{safe}.saving"
    shutil.rmtree(stage, ignore_errors=True)
    stage.mkdir(parents=True, exist_ok=True)
    ordered = list(gallery or [])
    if not any(g["sha256"] == img["sha256"] for g in ordered):
        ordered.insert(0, img)
    seen, main_name, n, written = set(), None, 0, []
    try:
        for g in ordered:
            if g["sha256"] in seen:
                continue
            seen.add(g["sha256"])
            n += 1
            data, ext = saved_form(g)
            fname = f"{safe}_{n}{ext}"
            (stage / fname).write_bytes(data)
            written.append((fname, g))
            if g["sha256"] == img["sha256"]:
                main_name = fname
    except BaseException:
        shutil.rmtree(stage, ignore_errors=True)
        raise
    # all written: now remove stale output (both roots, older folder names, old single-file layout)
    for old in _names(key, name):
        for d in (config.IMAGES_DIR, config.REVIEW_IMAGES_DIR):
            if (d / old).is_dir():
                log.info("    old images of this product replaced: %s", d / old)
                shutil.rmtree(d / old, ignore_errors=True)
            for ext in EXT.values():
                if (d / f"{old}{ext}").exists():
                    (d / f"{old}{ext}").unlink()
    stage.replace(folder)
    for fname, g in written:
        log.info("    file saved: %s (%dx%d, %d KB%s) from %s", folder / fname, g["width"], g["height"],
                 len(saved_form(g)[0]) // 1024, ", MAIN image" if g["sha256"] == img["sha256"] else "",
                 g["url"][:100])
    return folder / main_name if main_name else None
