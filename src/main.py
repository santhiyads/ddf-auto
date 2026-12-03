"""Product image retrieval. Run from the project root:  python src\main.py --help

The run itself is in src/image_search/ (run.py: command line and passes, product_search.py: one
product's search, page_scan.py: its pages and photos, results.py: statuses)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from image_search.run import main  # noqa: E402

if __name__ == "__main__":
    main()
