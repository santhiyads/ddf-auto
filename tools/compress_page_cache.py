r"""Compress the saved product pages (cache\product_pages\*.html -> *.html.gz, about 5-8x smaller).
Nothing is lost: the program reads both forms. New pages are saved compressed already
(config.PAGE_CACHE_GZIP). Safe to run while no run is active.

Run:  python tools\compress_page_cache.py"""
import gzip
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "src")]
import config  # noqa: E402


def main():
    folder = Path(config.PAGE_CACHE_DIR)
    before = after = n = 0
    for f in folder.glob("*.html"):
        data = f.read_bytes()
        gz = f.with_name(f.name + ".gz")
        gz.write_bytes(gzip.compress(data, 6))
        if gzip.decompress(gz.read_bytes()) == data:      # verified before the original is removed
            before += len(data)
            after += gz.stat().st_size
            f.unlink()
            n += 1
    print(f"{n} page(s) compressed: {before / 1e6:.1f} MB -> {after / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
