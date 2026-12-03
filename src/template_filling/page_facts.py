"""A saved product page -> is it THIS product? -> its facts.

    why_page_is_not_this_product()  '' when the page is our product, else why not: a listing page,
                                    another barcode / model / vintage / size / variant / second wine
    read_page_facts()               {'facts': [(label, value)], 'description', 'title', 'url'} from
                                    JSON-LD product data, spec tables, 'Key: Value' lines
    product_page_records()          the fact records of the pages that pass the check

Only facts of pages that are this exact product are ever used to fill a template."""
import hashlib
import re
from urllib.parse import unquote, urlparse

from bs4 import BeautifulSoup

import fuzzy
import query_builder
import temporary_rules as rules
from template_filling.template_file import normalize_text
from template_filling.text_checks import clean_spaces

JSON_LD_FIELDS = ("brand", "color", "material", "size", "weight", "gtin13", "gtin", "sku", "mpn", "model",
                  "countryOfOrigin", "gender", "category", "pattern")
KEY_VALUE_LINE = re.compile(r"^([A-Za-z][A-Za-z /&()\-]{1,40}?)\s*[:：]\s*(.{1,200})$")
KEY_VALUE_PIECE = re.compile(r"^([A-Za-z][A-Za-z /&()\-]{1,40}?)\s*[:：]\s*(.{1,120})$")


def read_page_facts(html, url="") -> dict:
    """{'facts': [(label, value)], 'description': str, 'title': str, 'url': str} from one product page:
    JSON-LD Product fields + additionalProperty, spec tables (th/td, dt/dd), 'Key: Value' lines."""
    from image_extractor import _product_cards, parse_html
    soup = parse_html(html)                  # shared with the page checks (read-only)
    facts, descriptions = [], []
    for card in _product_cards(soup):
        for field in JSON_LD_FIELDS:
            value = card.get(field)
            if isinstance(value, dict):
                value = value.get("name") or value.get("value")
            if isinstance(value, (str, int, float)) and str(value).strip():
                facts.append((field, clean_spaces(value)))
        for prop in card.get("additionalProperty") or []:
            if isinstance(prop, dict) and prop.get("name") and prop.get("value") not in (None, ""):
                facts.append((clean_spaces(prop["name"], 80), clean_spaces(prop["value"])))
        if isinstance(card.get("description"), str):
            descriptions.append(card["description"])
    facts += _table_facts(soup)
    for element in soup.find_all(["li", "p", "span", "div"]):
        if element.find(["li", "p", "div", "table"]):
            continue
        m = KEY_VALUE_LINE.match(element.get_text(" ", strip=True))
        if m:
            facts.append((m.group(1).strip(), m.group(2).strip()))
    for meta in (soup.find_all("meta", attrs={"property": "og:description"})
                 + soup.find_all("meta", attrs={"name": "description"})):
        if meta.get("content"):
            descriptions.append(meta["content"])
    title = soup.title.get_text(" ", strip=True) if soup.title else ""
    # descriptions that are really fact lists: 'Movement: Quartz • Swiss Made • Water Resistant: 30M'
    for description in descriptions:
        text = BeautifulSoup(str(description), "html.parser").get_text(" ")
        for piece in re.split(r"\s*[•·|;]\s*|\s+-\s+", text):
            m = KEY_VALUE_PIECE.match(piece.strip())
            if m:
                facts.append((m.group(1).strip(), m.group(2).strip()))
    best_description = max((clean_spaces(d, 2000) for d in descriptions), key=len, default="")
    return {"facts": _unique_facts(facts), "description": best_description, "title": title, "url": url}


def _table_facts(soup) -> list:
    """Two-cell table rows (th/td) and definition lists (dt/dd)."""
    facts = []
    for row in soup.find_all("tr"):
        cells = row.find_all(["th", "td"])
        if len(cells) == 2:
            label, value = cells[0].get_text(" ", strip=True), cells[1].get_text(" ", strip=True)
            if 1 < len(label) <= 60 and value and len(value) <= 300:
                facts.append((label, value))
    for definitions in soup.find_all("dl"):
        for term in definitions.find_all("dt"):
            definition = term.find_next_sibling("dd")
            if definition:
                label, value = term.get_text(" ", strip=True), definition.get_text(" ", strip=True)
                if 1 < len(label) <= 60 and value and len(value) <= 300:
                    facts.append((label, value))
    return facts


def _unique_facts(facts) -> list:
    seen, unique = set(), []
    for label, value in facts:
        key = (normalize_text(label), value.lower())
        if key not in seen:
            seen.add(key)
            unique.append((label, value))
    return unique


def read_page_facts_cached(url, html, cache=None) -> dict:
    """read_page_facts of a page, kept as a small record in the cache (a few KB instead of the page's
    hundreds of KB), so the model step never parses the big HTML again."""
    key = "facts|" + hashlib.sha1(url.encode("utf-8", "ignore")).hexdigest()
    facts = cache.get_llm(key) if cache else None
    if facts is None:
        facts = read_page_facts(html, url)
        if cache:
            cache.put_llm(key, facts)
    return facts


def sibling_model_code(product, title, url) -> str:
    """A code of OUR code's family that is not ours, named by the page's own title or URL path
    ('837008-5002' when we are 837008-5001, 'ECB2200RC1A9DF' when we are ECB-2200RC-1A3DF), while our
    own code is not: the page is another model. '' when none."""
    text = f"{title or ''} {unquote(urlparse(url or '').path)}".upper()
    flat = re.sub(r"[^A-Z0-9]", "", text)
    for code in query_builder.model_codes(product.get("ITEM_DESC", "")):
        ours = re.sub(r"[^A-Z0-9]", "", code.upper())
        if len(ours) < 6 or ours in flat:
            continue
        same_start = max(4, len(ours) - 4)          # same start, a different end of about the same length
        for m in re.finditer(re.escape(ours[:same_start]) + r"[A-Z0-9]{%d}" % (len(ours) - same_start), flat):
            if m.group(0) != ours:
                return m.group(0)
    return ""


def why_page_is_not_this_product(product, html, url) -> str:
    """'' when the page is THIS product (its facts may be used), else why not."""
    from image_extractor import page_evidence
    from result_extractor import is_listing_url
    if url and is_listing_url(url):
        return "a listing / category page"
    evidence = page_evidence(html, product.get("BARCODE", ""), product.get("ITEM_DESC", ""), url)
    if evidence.get("foreign_gtin"):
        return "another barcode on the page"
    other = sibling_model_code(product, evidence.get("page_title", ""), url)
    if other:
        return f"the page is another model ({other})"
    if evidence.get("year_conflict"):
        return "another vintage"
    if evidence.get("size_conflict") and not evidence.get("barcode_match"):
        return "another size"
    if evidence.get("variant_conflict") and not evidence.get("barcode_match"):
        return "another variant"
    if fuzzy.judge(evidence.get("page_title", ""), product.get("ITEM_DESC", ""), checks=("year",))[0] == "other":
        return "the page title names another product"
    if rules.is_wine(product) and not evidence.get("barcode_match"):
        why = rules.wine_conflict(product.get("ITEM_DESC", ""), f"{evidence.get('page_title', '')} {url}")
        if why:
            return why
    if not (evidence.get("barcode_match") or evidence.get("model_match") or evidence.get("name_overlap", 0) >= 0.6):
        return "no barcode / model code / name on the page"
    return ""


def why_record_is_not_this_product(product, record) -> str:
    """'' when a saved fact record (no HTML) may be used, else why not: the checks that need only
    its title and URL - another vintage, size, second wine or bottle. Records were checked when they
    were collected; this repeats the checks added since."""
    from image_extractor import _year_conflict
    description = product.get("ITEM_DESC", "")
    head = f"{record.get('title', '')} {str(record.get('url', '')).replace('-', ' ').replace('_', ' ')}"
    if _year_conflict(description, head):
        return "another vintage"
    other = sibling_model_code(product, record.get("title", ""), record.get("url", ""))
    if other:
        return f"the page is another model ({other})"
    if query_builder.size_check(head, query_builder.size_info(description))["conflict"]:
        return "another size"
    if rules.is_wine(product):
        why = rules.wine_conflict(description, head)
        if why:
            return why
    return ""


def product_page_records(product, pages, notes=None) -> list:
    """The fact records of the pages that are THIS product. `pages` holds (url, html) pairs -
    checked and parsed here - or records already checked by the info collector (dicts with 'url',
    'facts', 'description', 'title'), checked again. Pages not used are listed in `notes`."""
    records = []
    for page in pages:
        if isinstance(page, dict):
            why = why_record_is_not_this_product(product, page)
            if why:
                if notes is not None:
                    notes.append(f"page not used ({why}): {str(page.get('url', ''))[:90]}")
                continue
            records.append(page)
            continue
        url, html = page
        why = why_page_is_not_this_product(product, html, url)
        if why:
            if notes is not None:
                notes.append(f"page not used ({why}): {url[:90]}")
            continue
        records.append(read_page_facts(html, url))
    return records
