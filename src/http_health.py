"""Tracks consecutive refusals (401/403/429) per site, so a site that starts refusing us is
rested instead of being hit with hundreds more requests (see BrandSites)."""
from urllib.parse import urlparse

_refusals = {}          # host -> consecutive refusal count


def note(url: str, status: int):
    host = urlparse(url).netloc.lower()
    if status in (401, 403, 429):
        _refusals[host] = _refusals.get(host, 0) + 1
    elif 200 <= status < 400:
        _refusals[host] = 0


def refusals(domains) -> int:
    """Highest consecutive-refusal count among hosts ending with any of `domains`."""
    return max((n for h, n in _refusals.items()
                if any(h == d or h.endswith("." + d) for d in domains)), default=0)


def reset(domains):
    for h in list(_refusals):
        if any(h == d or h.endswith("." + d) for d in domains):
            _refusals[h] = 0
