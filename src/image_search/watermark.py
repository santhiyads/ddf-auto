"""Watermark check of the final main photo (user 2026-12-09), behind config.WATERMARK_CHECK (off by default).

One vision question per photo ("is there a watermark / shop logo over the product?"), answers saved per
image hash, so a photo is never asked twice. A watermarked main photo is replaced by the next clean HD
photo of the product; when every checked photo is watermarked the first one stays (better than none) and
the record says so. Watermarked photos are also copied to images/watermarked/ for the user to see.
Never removes a watermark."""
import logging

import config
from image_search.download_image import _safe, saved_form

log = logging.getLogger(__name__)

PROMPT = ("Look at this product photo. Is there a WATERMARK on it: a shop name, logo, website address or "
          "copyright text printed OVER the photo (not the brand name printed on the product itself)? "
          'Answer JSON only: {"watermark": true or false, "text": "the watermark text or empty"}')


def has_watermark(llm, img, cache=None) -> bool:
    """True when the vision model sees a watermark on the photo. Off, no model, or an error: False."""
    if not config.WATERMARK_CHECK or llm is None or not hasattr(llm, "inspect"):
        return False
    key = f"watermark|{img['sha256']}"
    ans = cache.get_llm(key) if cache else None
    if ans is None:
        try:
            ans = llm.inspect(img["bytes"], PROMPT)
        except Exception as e:                       # never blocks saving the photos
            log.info("    watermark check failed (%s) - photo kept", e)
            return False
        if cache:
            cache.put_llm(key, ans)
    found = bool((ans or {}).get("watermark"))
    if found:
        log.info("    watermark on %s: %s", img.get("url", "")[:90], str(ans.get("text", ""))[:60])
    return found


def clean_main_photo(llm, main, photos, cache=None):
    """(main photo, photos, watermarked photos). Checks the main photo, then the next HD photos, at most
    WATERMARK_MAX_CHECKS; the first clean one becomes the main photo and the watermarked ones checked
    before it leave the gallery. All checked photos watermarked: nothing changes."""
    if not config.WATERMARK_CHECK:
        return main, photos, []
    order = [main] + [g for g in photos if g["sha256"] != main["sha256"]]
    marked = []
    for g in order[:config.WATERMARK_MAX_CHECKS]:
        if not has_watermark(llm, g, cache):
            if marked:
                log.info("  main photo had a watermark: a clean photo of the product is the main one")
            keep = [x for x in photos if x["sha256"] not in {m["sha256"] for m in marked}]
            return g, keep, marked
        marked.append(g)
    log.info("  every checked photo has a watermark (%d) - kept, as nothing clean was found", len(marked))
    return main, photos, marked


def save_watermarked(name, marked):
    """Copies of the watermarked photos in images/<WATERMARKED_FOLDER>/<name>/ (for the user; not the product
    photos)."""
    if not marked:
        return
    folder = config.IMAGES_DIR / config.WATERMARKED_FOLDER / _safe(name)
    folder.mkdir(parents=True, exist_ok=True)
    for n, g in enumerate(marked, 1):
        data, ext = saved_form(g)
        (folder / f"{_safe(name)}_wm{n:02d}{ext}").write_bytes(data)
