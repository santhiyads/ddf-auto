"""A brand's official websites (data/Official_Brand_Worldwide_Websites.xlsx, read on every run) and
the shops trusted for it (config.TRUSTED_DOMAINS + GLOBAL_TRUSTED)."""
import re
import unicodedata
from functools import lru_cache
from pathlib import Path
from urllib.parse import urlparse

import config

from search_queries import item_description, item_shorthand


def _fold(text) -> str:
    """'Château' -> 'Chateau' (the input writes brands without accents)."""
    t = unicodedata.normalize("NFKD", str(text or ""))
    return "".join(c for c in t if not unicodedata.combining(c))


def _brand_key(name) -> str:
    return re.sub(r"[^a-z0-9]", "", _fold(name).lower().replace("&", "and"))


@lru_cache(maxsize=1)
def official_sites() -> dict:
    """{brand key: [official domains]} from config.OFFICIAL_SITES_FILE (brand, URL per row).
    Regional sub-domains of a domain already listed are left out (uk.afnan.com under afnan.com)."""
    path = getattr(config, "OFFICIAL_SITES_FILE", None)
    if not path or not Path(path).exists():
        return {}
    import openpyxl
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    out = {}
    try:
        for row in wb.worksheets[0].iter_rows(min_row=2, values_only=True):
            if not row or len(row) < 2 or not row[0] or not row[1]:
                continue
            url = str(row[1]).strip()
            host = urlparse(url if "//" in url else "https://" + url).netloc.lower().removeprefix("www.")
            key = _brand_key(row[0])
            if not key or not host:
                continue
            hosts = out.setdefault(key, [])
            if host not in hosts and not any(host.endswith("." + h) for h in hosts):
                hosts.append(host)
    finally:
        wb.close()
    return out


def official_domains(desc: str) -> list:
    """The brand's official sites from the file: the longest start of the description that names a
    brand in it ('CHATEAU AUSONE 2000 ...' -> Château Ausone), else the search name / brand."""
    sites = official_sites()
    if not sites or not desc:
        return []
    words = _fold(desc).split()
    keys = [_brand_key(" ".join(words[:n])) for n in range(min(6, len(words)), 0, -1)]
    keys += [_brand_key(item_shorthand.search_brand(desc)), _brand_key(item_description.brand_of(desc))]
    for k in keys:
        if k and k in sites:
            return list(sites[k])
    return []


def trusted_domains(desc: str) -> list:
    """Official sites (OFFICIAL_SITES_FILE) first, then the brand's TRUSTED_DOMAINS, then GLOBAL_TRUSTED."""
    brand = item_description.brand_of(desc)
    td = {k.upper(): v for k, v in getattr(config, "TRUSTED_DOMAINS", {}).items()}
    doms = official_domains(desc)
    doms += [d for d in td.get(brand, []) if d not in doms]
    doms += [d for d in getattr(config, "GLOBAL_TRUSTED", []) if d not in doms]
    return doms
