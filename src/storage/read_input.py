import logging
import re
from decimal import Decimal

import pandas as pd

log = logging.getLogger(__name__)
REQUIRED = ["INPUT DATE", "ITEM", "BARCODE", "ITEM_DESC"]


def _clean(v) -> str:
    s = "" if v is None else str(v).strip()
    return "" if s.lower() in ("nan", "none", "nat") else s


def _clean_barcode(v) -> str:
    s = _clean(v)
    if re.fullmatch(r"\d+\.0+", s):
        s = s.split(".")[0]
    elif re.fullmatch(r"\d(\.\d+)?[eE]\+?\d+", s):
        s = format(Decimal(s), "f").split(".")[0]
    return s


def read_products(path) -> pd.DataFrame:
    """Read all columns as strings (keeps leading zeros). Adds _KEY, _DUP and _VALID.

    The product key is the BARCODE (images are saved as <BARCODE>.<ext>); rows without a
    barcode fall back to ITEM. Rows with no ITEM are still processed."""
    df = pd.read_excel(path, dtype=str, engine="openpyxl", keep_default_na=False)
    df.columns = [str(c).strip() for c in df.columns]
    missing = [c for c in REQUIRED if c not in df.columns]
    if missing:
        raise ValueError(f"Input Excel is missing columns: {missing}. Found: {list(df.columns)}")
    for c in df.columns:
        df[c] = df[c].map(_clean_barcode if c == "BARCODE" else _clean)
    df["INPUT DATE"] = df["INPUT DATE"].str.replace(r"\s+00:00:00$", "", regex=True)
    df["_KEY"] = [b if b else (f"ITEM_{i}" if i else "") for b, i in zip(df["BARCODE"], df["ITEM"])]
    df["_DUP"] = df["_KEY"].duplicated(keep="first") & (df["_KEY"] != "")
    df["_VALID"] = (df["_KEY"] != "") & ((df["BARCODE"] != "") | (df["ITEM_DESC"] != ""))
    import perfume_rules
    perfume_rules.remember_input(df["ITEM_DESC"])           # a page naming another input perfume is not ours
    log.info("Read %d rows: %d valid, %d duplicate barcodes, %d invalid",
             len(df), int(df["_VALID"].sum()), int(df["_DUP"].sum()), int((~df["_VALID"]).sum()))
    return df
