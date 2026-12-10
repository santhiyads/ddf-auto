r"""The delivery folder to send (user 2026-12-10): every product of the input sorted by what it has -
image + full template, image + partial template, image only, full template only, partial template only,
no image and no template. A separate tool: run it after a run; it only reads output\, the cache and the input.
    python tools\make_delivery.py --input input\DDF_Watch_Input_09-12-2026.xlsx [--template Watches] [--no-zip]
Writes delivery\<Template>_<date time>\ (and .zip). See src\storage\delivery.py."""
import argparse
import logging
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "src")]
import config  # noqa: E402
from search_queries import ddf_classify  # noqa: E402
from storage.cache import Cache  # noqa: E402
from storage.delivery import make_delivery  # noqa: E402
from storage.read_input import read_products  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description="Build the delivery folder (products sorted by image / template)")
    ap.add_argument("--input", default=str(config.INPUT_FILE), help="the input Excel of the run")
    ap.add_argument("--template", help="only this template's products (e.g. Watches)")
    ap.add_argument("--out", help="parent folder (default: config.DELIVERY_DIR)")
    ap.add_argument("--no-zip", action="store_true", help="no .zip next to the folder")
    args = ap.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    df = read_products(args.input)
    ddf_classify.annotate(df)
    if args.template and "DDF_TEMPLATE" in df.columns:
        df = df[df["DDF_TEMPLATE"].str.lower() == args.template.lower()]
    name = args.template or Path(args.input).stem
    folder = make_delivery(df, Cache(), name=name, out_dir=args.out, zip_it=not args.no_zip)
    print(f"\nDelivery folder: {folder}")


if __name__ == "__main__":
    main()
