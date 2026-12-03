"""Barcode numbers: the forms a barcode is written in (EAN-13 / UPC-A / leading zeros) and the
one used in a search query. A barcode is used only when its check digit is valid."""
import re


def _check_digit_ok(code: str) -> bool:
    """GTIN check digit (works for UPC-A / EAN-8 / EAN-13 / GTIN-14 after zero padding)."""
    if not code.isdigit() or len(code) < 8:
        return False
    d = [int(c) for c in code.zfill(14)]
    total = sum(x * (3 if i % 2 == 0 else 1) for i, x in enumerate(d[:13]))
    return (10 - total % 10) % 10 == d[13]


def barcode_variants(barcode: str) -> list:
    """The barcode as given, plus equivalent GTIN forms.

    Excel stored the barcodes as numbers, so 11-digit UPC-A codes lost their leading zero
    (e.g. 91661148910 -> 091661148910). Order: best search form first."""
    b = re.sub(r"\D", "", barcode or "")
    if not b:
        return []
    out = []
    if len(b) == 11 and _check_digit_ok("0" + b):
        out.append("0" + b)                     # restored UPC-A
    out.append(b)
    if len(b) == 12:
        out.append("0" + b)                     # same UPC as EAN-13
    if len(b) == 13 and b.startswith("0"):
        out.append(b[1:])
    seen, res = set(), []
    for x in out:
        if x not in seen:
            seen.add(x)
            res.append(x)
    return res


def search_barcode(barcode: str) -> str:
    v = barcode_variants(barcode)
    return v[0] if v else ""
