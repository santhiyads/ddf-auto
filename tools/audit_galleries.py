"""Find (and optionally remove) wrong gallery images in images/<BARCODE>/ that earlier runs saved:
other models from a related-products strip ('AH7DD6X1.PNG' in the folder of ALBA AH7DD4X1),
site graphics ('size_lg_color_dark_Language_EN.png', 'New_Arrivals.jpg', megamenu banners),
wide banners, and - when the shop names its files by product code - files without our code.
The main image (the verified one) is never touched.

Run:  python tools\\audit_galleries.py            dry run: lists suspect files, changes nothing
      python tools\\audit_galleries.py --apply    moves them to images\\_rejected\\<BARCODE>\\,
                                                 renumbers the rest, updates the saved records
Then: python src\\main.py --report-only           (Excel report with the new image counts)"""
import argparse
import glob
import re
import shutil
import sys
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "src")]

import config  # noqa: E402
from storage.cache import Cache  # noqa: E402
from storage.read_input import read_products  # noqa: E402
from image_search.download_image import dhash, photo_number, same_picture  # noqa: E402
from image_search.page_images import bad_image_name, image_base, looks_like_image_url  # noqa: E402
from PIL import Image  # noqa: E402
from search_queries.item_description import foreign_codes, image_ids, url_has_id  # noqa: E402

UNCERTAIN = "uncertain: shop names its main file by code, this one lacks ours"
SAVED = re.compile(r"file saved: (.+?[\\/](\w+)_(\d\d)\.\w+) \(.*? from (\S+)")


def sources_from_logs():
    """{key: {file name: source url}} from the LAST run that saved each product (log lines;
    URLs there are cut at 100 characters, so file-name checks may see part of the name)."""
    out = {}
    for f in sorted(glob.glob(str(config.LOG_DIR / "runs" / "run_*.log"))):
        cur = {}
        for line in open(f, encoding="utf-8", errors="ignore"):
            m = SAVED.search(line)
            if not m:
                continue
            path, key, num, url = m.groups()
            if num == "01":                      # a new save of this product starts
                cur[key] = {}
            cur.setdefault(key, {})[Path(path).name] = url
        out.update(cur)
    return out


def why_bad(url, key, desc, main_url, path):
    reasons = []
    if len(url) < 100 and not looks_like_image_url(url):   # log lines cut URLs at 100 characters
        reasons.append("not an image URL")
    fc = foreign_codes(url, key, desc)
    if fc:
        reasons.append(f"other product's code {fc[0]}")
    bn = bad_image_name(url, desc)
    if bn:
        reasons.append(bn)
    ids = image_ids(key, desc)
    if main_url and url_has_id(urlparse(main_url).path.rsplit("/", 1)[-1], ids) \
            and not url_has_id(urlparse(url).path, ids):
        reasons.append(UNCERTAIN)
    try:
        with Image.open(path) as im:
            w, h = im.size
        if max(w, h) > config.GALLERY_MAX_ASPECT * min(w, h):
            reasons.append(f"wide banner {w}x{h}")
    except Exception:
        pass
    return reasons


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true", help="move suspect files and update records")
    ap.add_argument("--include-uncertain", action="store_true",
                    help="also move files whose only problem is a missing product code in the name")
    a = ap.parse_args()
    cache = Cache()
    desc = dict(zip(*(lambda d: (d["_KEY"], d["ITEM_DESC"]))(read_products(config.INPUT_FILE))))
    logged = sources_from_logs()
    total_bad, products = 0, 0
    for key, rec in sorted(cache.all_products().items()):
        if rec.get("PROCESSING_STATUS") != "DONE" or not rec.get("IMAGE_FOLDER"):
            continue
        folder = Path(rec["IMAGE_FOLDER"])
        if not folder.is_dir():
            continue
        files = sorted((f for f in folder.iterdir() if f.is_file()), key=photo_number)
        src = {g["file"]: g["url"] for g in rec.get("GALLERY_FILES", [])} or logged.get(key, {})
        main_name = Path(rec.get("IMAGE_PATH", "")).name
        bad = []
        for f in files:
            if f.name == main_name or f.name not in src:
                continue
            reasons = why_bad(src[f.name], key, desc.get(key, ""), rec.get("IMAGE_URL", ""), f)
            if reasons:
                bad.append((f, src[f.name], reasons))
        # the same photo saved twice (other file name / size): the smaller copy goes
        prints = []
        for f in files:
            try:
                data = f.read_bytes()
                with Image.open(f) as im:
                    area = im.size[0] * im.size[1]
                prints.append((f, dhash(data), area))
            except Exception:
                continue
        flagged = {b[0] for b in bad}
        for i, (f, h, area) in enumerate(prints):
            if f.name == main_name or f in flagged:
                continue
            for g, h2, area2 in prints:
                if g == f or g in flagged or not same_picture(h, h2):
                    continue
                if g.name == main_name or area2 > area or (area2 == area and g.name < f.name):
                    bad.append((f, src.get(f.name, ""), [f"duplicate photo of {g.name}"]))
                    flagged.add(f)
                    break
        if not bad:
            continue
        products += 1
        print(f"\n{key}  {desc.get(key, '')[:60]}  ({len(files)} files)")
        for f, url, reasons in bad:
            sure = any(r != UNCERTAIN for r in reasons)
            print(f"   {'WRONG    ' if sure else 'CHECK    '}{f.name:22} {'; '.join(reasons)}  <- {url[-70:]}")
        bad = [b for b in bad if a.include_uncertain or any(r != UNCERTAIN for r in b[2])]
        total_bad += len(bad)
        if a.apply and bad:
            rej = config.IMAGES_DIR / "_rejected" / key
            rej.mkdir(parents=True, exist_ok=True)
            for f, url, _ in bad:
                shutil.move(str(f), str(rej / f.name))
                cache.reject_image(key, image_base(url), "audit_galleries")
            # renumber what is left: main first, then the rest in their old order
            left = sorted((f for f in folder.iterdir() if f.is_file()), key=lambda p: (p.name != main_name, photo_number(p)))
            tmp = [p.rename(p.with_name("tmp_" + p.name)) for p in left]
            new_files = []
            for i, p in enumerate(tmp, 1):
                ext = p.suffix
                dst = p.with_name(f"{folder.name}_{i}{ext}")
                p.rename(dst)
                new_files.append((p.name[4:], dst.name))
            rename = dict(new_files)
            rec["IMAGE_PATH"] = str(folder / rename.get(main_name, main_name))
            rec["IMAGE_COUNT"] = len(new_files)
            if rec.get("GALLERY_FILES"):
                rec["GALLERY_FILES"] = [{**g, "file": rename[g["file"]]} for g in rec["GALLERY_FILES"]
                                        if g["file"] in rename]
            cache.put_product(key, rec)
            print(f"   -> moved to {rej}, {len(new_files)} image(s) left")
    print(f"\n{total_bad} suspect file(s) in {products} product folder(s)"
          + ("" if a.apply else " - dry run, nothing changed (use --apply)"))


if __name__ == "__main__":
    main()
