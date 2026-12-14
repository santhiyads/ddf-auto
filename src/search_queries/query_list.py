"""The search queries of a product, in order: barcode, then brand + model code / description, then
site:<official shop> queries (category queries are added by category_search)."""
import re

import config

from search_queries import barcode_numbers, brand_websites, item_description, item_shorthand


def build_query(barcode: str, desc: str) -> str:
    """Legacy single query = BARCODE + ITEM_DESC."""
    desc = re.sub(r"\s+", " ", desc or "").strip()
    return " ".join(p for p in [(barcode or "").strip(), desc] if p)


def site_queries(barcode: str, desc: str, n: int) -> list:
    """Up to n '<model code or product name> site:<trusted shop>' searches (second chance only).
    The name is not quoted and has no size, so a shop page naming the size or chocolate type
    differently is still found; the page checks decide afterwards."""
    if n <= 0:
        return []
    codes = item_description.model_codes(desc)
    cat = item_shorthand.category_of(desc)
    brand = item_shorthand.search_brand(desc, cat) if desc else ""
    name = " ".join(item_description.clean_description(desc).split())
    si = item_description.size_info(desc)
    if si:
        name = " ".join(item_description.product_desc(name).split())
    key = codes[0] if codes else (name or barcode_numbers.search_barcode(barcode))
    if codes and brand and brand.upper() not in key.upper():
        key = f"{brand} {key}"
    return [f"{key} site:{d}" for d in brand_websites.trusted_domains(desc)[:n]] if key else []


def shade_search_name(desc, brand, cat) -> str:
    """A foundation / concealer (user 2026-12-14): brand + line + type + shade, as shops write it
    ('Make Up For Ever Hd Skin Concealer 1N14'), instead of the shorthand description; '' otherwise."""
    import temporary_rules as rules
    if cat != "cosmetics" or not rules.SHADE_AFTER.search(str(desc or "").upper()):
        return ""
    name = rules.search_name(desc, item_description.brand_of(desc))
    return f"{brand} {name}".strip() if name else ""


def build_queries(barcode: str, desc: str) -> list:
    """Ordered queries for one product (the caller stops once results are sufficient):
    brand + model code -> cleaned description (+ model code) -> site:<trusted domain>.
    The barcode query is placed by config.BARCODE_QUERY ("first" | "last" | "never"); with
    "never" it is still used when the description gives nothing to search with. The barcode
    is always used afterwards to confirm the page (page_evidence), whatever this setting is."""
    bc = barcode_numbers.search_barcode(barcode)
    cat = item_shorthand.category_of(desc)
    brand = item_shorthand.search_brand(desc, cat) if desc else ""
    codes = item_description.model_codes(desc)
    plain = clean = item_description.clean_description(desc)
    si = item_description.size_info(desc)
    if si and clean and clean != brand and not item_description.size_check(clean, si)["match"]:
        clean = f"{clean} {item_description.size_label(si)}"      # '15X220GMS' was dropped: search the unit size
    shade_name = shade_search_name(desc, brand, cat)
    if shade_name:
        clean = plain = shade_name                 # 'MAC Cosmetics Studio Fix 36Hr Smooth Angles Concealer NC35'
    vi = item_description.variant_info(desc)
    if vi and not codes and clean and clean != brand and not shade_name:
        # no model code: force the variant word so the engine returns the exact variant
        # ('... BON BON "DARK" EDITION 220g'); a model code already identifies the variant
        for w in vi["required"]:
            clean = re.sub(rf"(?<![A-Za-z\"]){re.escape(w)}(?![A-Za-z\"])", f'"{w}"', clean,
                           count=1, flags=re.I)
            plain = re.sub(rf"(?<![A-Za-z\"]){re.escape(w)}(?![A-Za-z\"])", f'"{w}"', plain,
                           count=1, flags=re.I)
    mode = config.BARCODE_QUERY
    qs = []
    if codes:
        qs.append(f"{brand} {codes[0]}".strip())
    if clean and clean != brand:
        qs.append(f"{clean} {codes[0]}" if codes and not shade_name else clean)   # shade name: no shop SKU
        # no plain-name fallback (user): it returns many loosely related pages, and every image
        # from them costs a slow vision check
    key = codes[0] if codes else (plain or bc)
    for dom in brand_websites.trusted_domains(desc)[:config.MAX_SITE_QUERIES]:
        qs.append(f"{key} site:{dom}")
    if bc:
        if mode == "first":
            qs.insert(0, bc)
        elif mode == "last" or not qs:
            qs.append(bc)
    if cat == "food" and si and si.get("count") and plain and plain != brand \
            and config.FOOD_NAME_ONLY_QUERY:
        # carton listed ('100X145GMS'), shops often sell another unit size of the same bar:
        # a last query without the size. Other-size pages stay REVIEW_REQUIRED (size_guard).
        qs.append(plain)
    seen, out = set(), []
    for q in (item_description.tidy_query(q) for q in qs):
        k = " ".join(q.lower().split())
        if k and k not in seen:
            seen.add(k)
            out.append(q)
    return out[:config.MAX_QUERIES_PER_PRODUCT]
