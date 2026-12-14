"""A saved product page -> is it THIS product? -> its facts.

    why_page_is_not_this_product()  '' when the page is our product, else why not: a listing page,
                                    another barcode / model / vintage / size / variant / second wine
    read_page_facts()               {'facts': [(label, value)], 'description', 'title', 'url'} from
                                    JSON-LD product data, spec tables, 'Key: Value' lines
    product_page_records()          the fact records of the pages that pass the check

Only facts of pages that are this exact product are ever used to fill a template."""
import hashlib
import html as html_text
import re
from functools import lru_cache
from urllib.parse import unquote, urlparse

from bs4 import BeautifulSoup

import config
import fuzzy
from search_queries import item_description
import temporary_rules as rules
from template_filling.template_file import normalize_text
from template_filling.text_checks import clean_spaces

JSON_LD_FIELDS = ("brand", "color", "material", "size", "weight", "gtin13", "gtin", "sku", "mpn", "model",
                  "countryOfOrigin", "gender", "category", "pattern")
KEY_VALUE_LINE = re.compile(r"^([A-Za-z][A-Za-z /&()\-]{1,40}?)\s*[:：]\s*(.{1,200})$")
KEY_VALUE_PIECE = re.compile(r"^([A-Za-z][A-Za-z /&()\-]{1,40}?)\s*[:：]\s*(.{1,120})$")
FACTS_KEY_PREFIX = "facts2|"    # saved fact records; raise the number when read_page_facts reads more
SPEC_LIST_PARENTS = ("ul", "ol", "div", "section", "tbody")
PAGE_CHROME_TAGS = ("nav", "header", "footer", "aside", "form")
PAGE_CHROME_NAMES = re.compile(r"nav|menu|header|footer|related|recommend|carousel|slider|cart|breadcrumb|similar"
                               r"|upsell|review", re.I)
SHOP_BUTTON_OR_PRICE = re.compile(r"add to (cart|bag|basket)|buy now|\bprice\b|[$€£]\s?\d|\b(aed|usd|sar|kwd|qar|eur|gbp)\b", re.I)


def read_page_facts(html, url="") -> dict:
    """{'facts': [(label, value)], 'description': str, 'title': str, 'url': str} from one product page:
    JSON-LD Product fields + additionalProperty, spec tables (th/td, dt/dd), 'Key: Value' lines."""
    from image_search.page_images import _product_cards, parse_html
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
    facts += _spec_list_facts(soup)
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
        text = html_text.unescape(BeautifulSoup(str(description), "html.parser").get_text(" "))
        for piece in re.split(r"\s*[•·|;]\s*|\s+-\s+", text):
            m = KEY_VALUE_PIECE.match(piece.strip())
            if m:
                facts.append((m.group(1).strip(), m.group(2).strip()))
    best_description = max((clean_spaces(html_text.unescape(str(d)), 2000) for d in descriptions), key=len, default="")
    return clean_record({"facts": _unique_facts(facts), "description": best_description, "title": title,
                         "url": url})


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


def _spec_list_facts(soup) -> list:
    """Spec lists built from label / value elements instead of a table, e.g.
    <li><div><span>Clasp</span></div><div>Fold Over With Double Push Button</div></li>.
    Strict, because rules trust page facts: at least 3 such rows side by side, at least half of
    their labels known column names, no shop buttons or prices, nothing in menus / headers /
    footers / related-product carousels."""
    facts = []
    for parent in soup.find_all(SPEC_LIST_PARENTS):
        rows = []
        for row in parent.find_all(recursive=False):
            pair = _label_and_value(row)
            if pair:
                rows.append(pair)
        known = sum(_is_known_label(label) for label, _ in rows)
        if len(rows) >= 3 and known >= max(2, len(rows) // 2) and not _is_page_chrome(parent):
            facts += rows
    return facts


def _label_and_value(row):
    """(label, value) of a row with exactly two parts, else None."""
    parts = row.find_all(recursive=False)
    if len(parts) != 2 or row.find(["table", "ul", "ol", "dl"]):
        return None
    filled_parts = [x for x in parts[1].find_all(recursive=False) if x.get_text(strip=True)]
    if len(filled_parts) >= 2 and len(parts[1].get_text(" ", strip=True)) > 60:
        return None                         # a group of several facts in one cell ('Case size 39 mm Case material ...')
    label = parts[0].get_text(" ", strip=True).rstrip(":： ").strip()
    value = parts[1].get_text(" ", strip=True)
    if not (2 <= len(label) <= 40 and len(label.split()) <= 5 and label[0].isalpha()):
        return None
    if not value or len(value) > 200 or value == label or SHOP_BUTTON_OR_PRICE.search(f"{label} {value}"):
        return None
    return clean_spaces(label, 80), clean_spaces(value)


@lru_cache(maxsize=1)
def _known_labels() -> frozenset:
    """Every column name and page-label synonym of every DDF template (folded)."""
    from pathlib import Path

    import config
    from template_filling.template_file import read_template
    from template_filling.value_matching import column_synonyms
    labels = set()
    for path in Path(config.DDF_TEMPLATES_DIR).glob("*.xlsx"):
        if not path.name.startswith("~$"):
            for column in read_template(path.stem)["columns"]:
                labels |= {normalize_text(s) for s in column_synonyms(column)}
    return frozenset(x for x in labels if len(x) > 2)


def _is_known_label(label) -> bool:
    folded = normalize_text(label)
    known = _known_labels()
    return folded in known or any(len(k) > 3 and (folded.endswith(" " + k) or folded.startswith(k + " ")) for k in known)


def _is_page_chrome(element) -> bool:
    """Inside a menu, header, footer, form or a related-products / review block."""
    for node in [element] + list(element.parents):
        if node.name in PAGE_CHROME_TAGS:
            return True
        names = " ".join([str(node.get("id") or "")] + list(node.get("class") or [])) if hasattr(node, "get") else ""
        if names and PAGE_CHROME_NAMES.search(names):
            return True
    return False


# ---------------------------------------------------------------- page junk (2026-12-09 log: CSS + phone lines)
CSS_LABEL = re.compile(r"^-{0,2}[a-z]+(?:-[a-z]+)*$")                  # 'margin-inline', 'font-size', '--gap'
CSS_VALUE = re.compile(r"\d(?:px|rem|em|vw|vh|fr)\b|\b(?:clamp|calc|var|repeat|minmax|rgba?)\(|!important"
                       r"|^(?:0|auto|none|inherit|initial|unset)$", re.I)
CSS_ONLY_LABELS = re.compile(r"^(?:font|grid|margin|padding|border|flex|align|justify|line|letter|z|inset|gap"
                             r"|background|overflow|opacity|transform|transition|text-(?:align|transform|decoration))")
CSS_BLOCK = re.compile(r"[^{}.;]{0,200}\{[^{}]*[:;][^{}]*\}")             # '.a:has(.b){width:100%;padding:0}'
CSS_SELECTOR_WORD = re.compile(r"^[.#>*,]|:has\(|[{}]|^[a-z0-9]+[,.][.#]")     # '.strake-model-page', 'figure,.x'
CONTACT_LABEL = re.compile(r"\be-?mail\b|\bphone (?:number|no)\b|\btel\b|telephone|whatsapp|\bfax\b"
                           r"|customer (?:care|service)|concierge|contact (?:us|number|details)|call us|helpline"
                           r"|hotline", re.I)
EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+|\[email\s*protected\]", re.I)
PHONE = re.compile(r"\+\d{1,3}[\s-]?\(?\d[\d\s()-]{6,}\d")


def is_junk_fact(label, value) -> bool:
    """A 'label: value' that is not about the product: a CSS rule ('font-size: 12px', 'margin: 0') or
    shop contact details ('Customer Care Number: +91 ...', 'Email Support: ...')."""
    label, value = str(label or "").strip(), str(value or "").strip()
    if "{" in label + value or ("}" in value and ";" in value):
        return True
    if CSS_LABEL.match(label) and (CSS_VALUE.search(value) or CSS_ONLY_LABELS.match(label)):
        return True
    return bool(CONTACT_LABEL.search(label) or EMAIL.search(value) or PHONE.search(value))


def clean_description(text) -> str:
    """A description without CSS (rule blocks and the selectors left around them), e-mail addresses and
    phone numbers."""
    text = str(text or "")
    if CSS_BLOCK.search(text):
        text = CSS_BLOCK.sub(" ", text)
        text = " ".join(word for word in text.split() if not CSS_SELECTOR_WORD.search(word))
    text = PHONE.sub(" ", EMAIL.sub(" ", text))
    return clean_spaces(text, 2000) if text.strip() else ""


def clean_record(record) -> dict:
    """A page record ({'facts', 'description', ...}) without junk facts and with a clean description.
    Used on every record before its lines are numbered for a model, so a saved record read from the
    cache (made before this check existed) is cleaned too."""
    if not isinstance(record, dict):
        return record
    clean = dict(record)
    clean["facts"] = [(english_label(label), value) for label, value in record.get("facts") or []
                      if not is_junk_fact(label, value)]
    clean["description"] = clean_description(record.get("description", ""))
    return clean


def english_label(label) -> str:
    """A foreign page label as the English one the rules and checks know (temporary_rules.FOREIGN_LABELS):
    'Contenido neto' -> 'net content', 'ULTA Sub Marca' -> 'fragrance line'; other labels as they are."""
    folded = normalize_text(label)
    for foreign, english in rules.FOREIGN_LABELS.items():
        if folded == foreign or folded.endswith(" " + foreign):
            return english
    return label


BARCODE_LIKE = re.compile(r"(?<!\d)\d{8,14}(?!\d)")


def our_codes(product) -> set:
    """Our barcode and model codes, letters and digits only ('3616307080736', 'FS5061')."""
    codes = {re.sub(r"[^A-Z0-9]", "", str(product.get("BARCODE", "")).upper())}
    codes |= {re.sub(r"[^A-Z0-9]", "", c.upper()) for c in item_description.model_codes(product.get("ITEM_DESC", ""))}
    return {c for c in codes if c}


def is_other_product_fact(product, label, value) -> str:
    """Why a page line is NOT about this product ('' when it may be): the shop's prices / delivery / promos,
    a shop or product code that is not ours, another barcode, another brand (user 2026-12-14: 75 of 91
    lines a model read for UEFA 12 EDT were the shop's 'related products' - Valentino, Versace ...)."""
    label, value = str(label or ""), str(value or "")
    folded = normalize_text(label)
    if rules.SHOP_FACT_LABEL.search(folded) and not re.search(r"\b(?:size|diameter|dimension|width)\b", folded):
        return "shop line"                                       # 'In stock available size s: 33' stays
    if product.get("DDF_TEMPLATE") not in config.OTHER_PRODUCT_LINES_TEMPLATES:
        return ""
    ours = our_codes(product)
    flat_value = re.sub(r"[^A-Z0-9]", "", value.upper())
    if rules.CODE_FACT_LABEL.match(normalize_text(label)):
        return "" if any(c and (c in flat_value or flat_value in c and len(flat_value) >= 4) for c in ours) \
            else "a code that is not ours"
    barcode = re.sub(r"\D", "", str(product.get("BARCODE", "")))
    others = [n for n in BARCODE_LIKE.findall(value) if n.lstrip("0") != barcode.lstrip("0")
              and not rules.DDF_ARTICLE_NUMBER.fullmatch(n)]
    if others and len(others[0]) >= 12 and barcode not in re.sub(r"\D", "", value):
        return "another barcode"
    if normalize_text(label) == "brand":
        forms = {normalize_text(b).replace(" ", "") for b in item_description.brand_forms(product.get("ITEM_DESC", ""))}
        said = normalize_text(value).replace(" ", "")
        if forms and said and not any(f and (f in said or said in f) for f in forms):
            return "another brand"
    return ""


def drop_other_product_facts(product, record) -> dict:
    """A page record without the lines that are not about this product (is_other_product_fact)."""
    if not isinstance(record, dict) or not product:
        return record
    clean = dict(record)
    clean["facts"] = [(label, value) for label, value in record.get("facts") or []
                      if not is_other_product_fact(product, label, value)]
    return clean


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
    key = FACTS_KEY_PREFIX + hashlib.sha1(url.encode("utf-8", "ignore")).hexdigest()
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
    for code in item_description.model_codes(product.get("ITEM_DESC", "")):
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
    from image_search.page_images import page_evidence
    from image_search.rank_links import is_listing_url
    if url and is_listing_url(url):
        return "a listing / category page"
    if url and rules.NOT_PRODUCT_PAGE_URL.search(url):
        return "not a product page (video / support / manual / article)"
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
    # our full model code in the page's title / h1 / URL names the exact variant: a sibling colour word there
    # is this watch's own (Chopard 168619-4001 is steel AND yellow gold; 2026-12-10 its page was rejected)
    if evidence.get("variant_conflict") and not (evidence.get("barcode_match") or evidence.get("model_in_head")):
        return "another variant"
    # a perfume has no model code (user 2026-12-13): without our barcode, the page must name nothing else
    # (type / gender / edition) and is this perfume when it names the brand + every word of our name
    if rules.is_perfume_product(product):
        # the title names another perfume of our input (user 2026-12-14): not ours, even with our barcode
        other = rules.other_input_product(product.get("ITEM_DESC", ""), perfume_brand(product),
                                          evidence.get("page_title", ""))
        if other:
            return f"the page title names another product ({other})"
    if rules.is_perfume_product(product) and not evidence.get("barcode_match"):
        # conflicts from the title + URL only: a meta description says 'an intense fragrance' in prose
        title_url = f"{evidence.get('page_title', '')} {str(url or '').replace('-', ' ').replace('_', ' ')}"
        why = rules.perfume_conflict(product.get("ITEM_DESC", ""), title_url)
        if why:
            return why
        # named in the title or the address (user 2026-12-14): a heading / meta text of a shop page may list
        # every variant of the line ('Get Comfy' page kept for 'Chill Zone'); without a title, the heading
        head = title_url if str(evidence.get("page_title", "")).strip() else (evidence.get("page_head") or title_url)
        if rules.perfume_named(product.get("ITEM_DESC", ""), perfume_brand(product), head):
            return ""
    # a foundation / concealer (user 2026-12-14): every shade has its own barcode. Without ours, a page whose
    # title / address names another shade or another product type is not ours; one naming our brand, line
    # and shade is (a page of the whole line, naming no shade, goes on to the usual checks below)
    if rules.is_shade_product(product) and not evidence.get("barcode_match"):
        title_url = f"{evidence.get('page_title', '')} {str(url or '').replace('-', ' ').replace('_', ' ')}"
        why = rules.shade_conflict(product.get("ITEM_DESC", ""), title_url, product.get("DDF_TEMPLATE", ""))
        if why:
            return why
        head = evidence.get("page_head") or title_url
        from search_queries import item_description
        if rules.shade_named(product.get("ITEM_DESC", ""), item_description.brand_forms(product.get("ITEM_DESC", "")),
                             head):
            return ""
    # the title-word check is for pages WITHOUT an exact identity: the client's short description
    # ('GRAND SEIKO MA 10V1 GS BRC TIT 3HD P.RES SBGA211G') shares few words with any shop title, so a
    # page with our barcode, or our model code in its title / heading / URL, is not judged by words
    exact = evidence.get("barcode_match") or evidence.get("model_in_head")
    if not exact and fuzzy.judge(evidence.get("page_title", ""), product.get("ITEM_DESC", ""),
                                 checks=("year",))[0] == "other":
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
    from image_search.page_images import _year_conflict
    description = product.get("ITEM_DESC", "")
    head = f"{record.get('title', '')} {str(record.get('url', '')).replace('-', ' ').replace('_', ' ')}"
    if rules.NOT_PRODUCT_PAGE_URL.search(str(record.get("url", ""))):
        return "not a product page (video / support / manual / article)"
    if _year_conflict(description, head):
        return "another vintage"
    other = sibling_model_code(product, record.get("title", ""), record.get("url", ""))
    if other:
        return f"the page is another model ({other})"
    if item_description.size_check(head, item_description.size_info(description))["conflict"]:
        return "another size"
    if rules.is_wine(product):
        why = rules.wine_conflict(description, head)
        if why:
            return why
    if rules.is_shade_product(product) and record.get("identity") != "barcode":
        why = rules.shade_conflict(description, head, product.get("DDF_TEMPLATE", ""))
        if why:
            return why
    if rules.is_perfume_product(product):
        other = rules.other_input_product(description, perfume_brand(product), record.get("title", ""))
        if other:
            return f"the page title names another product ({other})"
    if rules.is_perfume_product(product) and record.get("identity") != "barcode":
        why = rules.perfume_conflict(description, head)
        if why:
            return why
        if record.get("identity") == "name" and not rules.perfume_named(description, perfume_brand(product), head):
            return "the page title / address does not name this perfume"     # 'open price modal' (2026-12-14)
    return ""


def perfume_brand(product) -> str:
    """The brand a perfume page writes ('ADIDASVIBES' -> 'ADIDAS' is in it either way)."""
    from search_queries import item_shorthand
    return item_shorthand.search_brand(product.get("ITEM_DESC", ""))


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
            records.append(drop_other_product_facts(product, clean_record(page)))
            continue
        url, html = page
        why = why_page_is_not_this_product(product, html, url)
        if why:
            if notes is not None:
                notes.append(f"page not used ({why}): {url[:90]}")
            continue
        records.append(drop_other_product_facts(product, read_page_facts(html, url)))
    return records
