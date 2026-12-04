r"""Write output\status_summary.xlsx: per searched product, is the image found (and its link), is the
template filled (compulsory cells), and both. Offline - reads the cache and output\template_review.xlsx.
Written automatically after every run; this rebuilds it by hand.
    python tools\status_summary.py --input input\watch.xlsx"""
import argparse
import logging
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "src")]
import config  # noqa: E402
from search_queries import ddf_classify  # noqa: E402
from storage.cache import Cache  # noqa: E402
from storage.read_input import read_products  # noqa: E402
from storage.status_summary import write_status_summary  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", default=str(config.INPUT_FILE))
    ap.add_argument("--out", default=str(config.STATUS_SUMMARY_FILE))
    args = ap.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    df = read_products(args.input)
    ddf_classify.annotate(df)
    print(write_status_summary(df, Cache(), path=Path(args.out)))


if __name__ == "__main__":
    main()
