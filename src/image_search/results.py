"""What a product's search ends with: the finished statuses, the result kept when a later try is
worse (settle_result), which products a run skips (skip_product), the gallery file list of the
report, and the timing log (output/logs/timing.csv)."""
import csv
import logging
from datetime import datetime
import config
from image_search.download_image import original_format, remove_product_images, saved_form

log = logging.getLogger("main")


COMPLETE = {"DONE", "NO_SEARCH_RESULTS", "NO_IMAGE_CANDIDATES", "NO_MATCH", "SKIPPED_MISSING_DATA"}
# a templates-only run (config.TEMPLATES_ONLY) writes its links-only record over these; any other saved
# result (a photo search) is kept as it is. TEMPLATES_ONLY is not in COMPLETE: a normal run still does the photos
TEMPLATES_ONLY_REPLACES = {None, "", "PENDING", "TEMPLATES_ONLY", "SEARCH_FAILED", "ERROR"}


class StopRun(Exception):
    pass


def log_timing(item, engine, seconds, state):
    new = not config.TIMING_CSV.exists()
    with open(config.TIMING_CSV, "a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if new:
            w.writerow(["timestamp", "item", "step", "seconds", "state"])
        w.writerow([datetime.now().isoformat(timespec="seconds"), item, engine, round(seconds, 2), state])


def gallery_files(main_path, img, gallery):
    """[{'file': '<NAME>_2.jpg', 'url': source}] in the order save_final numbered them, so a
    later audit (tools/audit_galleries.py) knows where every saved file came from."""
    ordered = list(gallery or [])
    if not any(g["sha256"] == img["sha256"] for g in ordered):
        ordered.insert(0, img)
    out, seen = [], set()
    stem = main_path.name.rsplit("_", 1)[0]
    for g in ordered:
        if g["sha256"] in seen:
            continue
        seen.add(g["sha256"])
        data, ext = saved_form(g) if g.get("bytes") else (b"", g.get("ext", ""))   # as save_final wrote it
        out.append({"file": f"{stem}_{len(out) + 1}{ext}", "url": g["url"],
                    "main": g["sha256"] == img["sha256"], "width": g.get("width", ""),
                    "height": g.get("height", ""), "kb": len(data) // 1024,
                    "format": original_format(g) + ("" if ext == g.get("ext") else " -> " + ext[1:].upper())})
    return out


TEMPORARY = {"SEARCH_FAILED", "ERROR", "LINK_ONLY"}      # may succeed on a later try (LINK_ONLY: no HD photo yet)


DEFINITE_NONE = {"NO_MATCH", "NO_IMAGE_CANDIDATES", "NO_SEARCH_RESULTS"}


def settle_result(key, rec, prior, name=None):
    """Keep the saved result, the report and the image folders consistent after a re-run:
    - temporary failure (robot check, error) but an image was saved before -> keep the earlier
      result and its photos (the product is tried again later);
    - definite 'nothing found' -> remove old photo folders of this product, so no stale (maybe
      wrong) photos stay next to a report that says NO_MATCH;
    - new image saved -> as is (save_final already replaced the old photos)."""
    status = rec.get("PROCESSING_STATUS")
    if status in TEMPORARY and prior and prior.get("PROCESSING_STATUS") == "DONE":
        log.info("  this attempt: %s - keeping the earlier %s result and its photos",
                 status, prior.get("VERIFICATION_STATUS"))
        return {**prior, "_KEPT": True}
    if status in DEFINITE_NONE:
        for d in remove_product_images(key, name):
            log.info("  old photos removed (this run found no good image): %s", d)
    return rec


def skip_product(st, st_time=None, redo_since=None, templates_only=False) -> bool:
    """Should a product with saved state `st` be skipped at the start of a run?

    Normal run: skip every finished status (COMPLETE) - products already tried are not tried
    again; SEARCH_FAILED / ERROR / new ones are processed, in file order.
    One-time --redo-unverified pass (redo_since = when that pass started): skip only VERIFIED
    products, missing-data rows, and products already finished during this pass (so an
    interrupted pass resumes where it stopped). Everything else runs again in full.
    Templates-only run: skip every product already searched (photo run or templates-only); a normal
    run never skips TEMPLATES_ONLY (its photos are still to do)."""
    if not st:
        return False
    status = st.get("PROCESSING_STATUS")
    if templates_only:
        return status in COMPLETE | {"TEMPLATES_ONLY", "LINK_ONLY"}
    if redo_since is None:
        return status in COMPLETE
    if (status == "DONE" and st.get("VERIFICATION_STATUS") == "VERIFIED") \
            or status == "SKIPPED_MISSING_DATA":
        return True
    return bool(st_time and st_time >= redo_since and status in COMPLETE)
