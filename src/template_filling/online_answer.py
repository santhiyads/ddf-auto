"""Step 5 - online answers WITH EVIDENCE for the fields the cache could not fill (user 2026-12-08).

Order of a product's template: rules -> Ollama (all cached pages, chunk by chunk) -> Groq (all cached
pages) -> template search on Ecosia / Google (Ollama + Groq read the new pages) -> HERE: the fields
still empty are asked on the web, and the brand's headquarters country when it is not known yet.

The provider is chosen at the start of every run (config.ONLINE_ANSWER_PROVIDER, --online):
    "groq"    Groq's browser_search tool (ONLINE_GROQ_MODEL): ONE request per product (free keys)
    "gemini"  Gemini + Google Search grounding: ONE request per ONLINE_BATCH_SIZE products (needs a
              paid key; when every key refuses the search, the run switches to Groq)
    "off"     no online step

An answer is NEVER taken on the model's word. Each one must give the page URL and the exact sentence,
and is used only when:
    1. the page opens (plain HTTP) - or, when the site blocks us (fossil.com 403), the text the search
       TOOL itself fetched from that page (Groq returns it; never the model's own words),
    2. the page is THIS product (page_facts.why_page_is_not_this_product; on tool text: the barcode or
       model code is in the URL or the text) - not for the headquarters,
    3. the sentence is on that page,
    4. answer_checks.accept_answer agrees the sentence states the value (and codes are valid).
A brand's headquarters (sentence names the brand + the country + 'headquarters' / 'based in' ...) is
written to data/brand_headquarters.json once, so the next products of that brand need no question.

    fill_online(results, cache, provider=None, ask=None) -> stats
"""
import hashlib
import json
import logging
import re
import time
from datetime import datetime
from pathlib import Path
from urllib.parse import urlparse

import requests

import config
import fuzzy
import temporary_rules as rules
from search_queries import item_description, item_shorthand
from template_filling import llm_profiles, model_providers, prompt_log, usage_ledger
from template_filling import client_values
from template_filling.answer_checks import accept_answer
from template_filling.answer_models import OnlineHQ, OnlineItem, valid
from template_filling.template_file import allowed_labels, normalize_text, read_template, required_columns
from template_filling.value_matching import SKIPPED_COLUMN_KINDS, is_written_column

log = logging.getLogger(__name__)

PROVIDERS = ("groq", "gemini", "off")
ANSWER_FORMAT = "1"                  # part of the saved-answer key: a new answer shape asks again
HQ_WORDS = re.compile(r"headquarter|head office|head-office|based in|based out of|seat|hq\b|"
                      r"registered office|corporate office|founded in", re.I)
_number = {"n": 0}
_gemini_refused = {"why": "", "free": False}   # every key refused Google Search this run -> Groq; a free key refused


class SearchNotAllowed(RuntimeError):
    """The key may not use the search tool (free Gemini key: quota 0)."""


# ---------------------------------------------------------------- 0. the provider of this run
def choose_provider(given=None, llm=None) -> str:
    """The online provider of this run, set in config.ONLINE_ANSWER_PROVIDER: --online when given;
    else ASKED in the terminal (user 2026-12-08: ask every run); with no terminal (the UI starts
    main.py as a child process, tests) the config default - input() there would wait forever."""
    import sys
    llm = config.TEMPLATE_LLM if llm is None else llm
    if "online" not in [x.strip() for x in str(llm or "").split(",")]:
        return config.ONLINE_ANSWER_PROVIDER
    if given:
        config.ONLINE_ANSWER_PROVIDER = given
    elif sys.stdin is not None and sys.stdin.isatty():
        default = config.ONLINE_ANSWER_PROVIDER
        print("\nOnline answers for the fields the cache could not fill (every value needs a page URL + sentence):\n"
              "  1) Groq web search (free keys)\n"
              "  2) Gemini + Google Search (needs a paid Gemini key)\n"
              "  3) off\n")
        choice = input(f"Choose 1, 2 or 3 [Enter = {default}]: ").strip()
        config.ONLINE_ANSWER_PROVIDER = {"1": "groq", "2": "gemini", "3": "off"}.get(choice, default)
    log.info("online answers this run: %s", config.ONLINE_ANSWER_PROVIDER)
    return config.ONLINE_ANSWER_PROVIDER


# ---------------------------------------------------------------- 1. what one product needs
def brand_of(result) -> str:
    template, values = result["_template"], result["values"]
    column = next((c for c in template["columns"] if normalize_text(c["header"]) == "brand name"), None)
    return ((values.get(column["index"]) or {}).get("value") if column else "") \
        or item_shorthand.search_brand(result["product"].get("ITEM_DESC", "")) or ""


def country_column(template):
    return next((c for c in template["columns"] if normalize_text(c["attribute"]) == "country of origin"), None)


def question_of(result):
    """{'fields': [columns], 'brand', 'hq': bool} of one product, or None when nothing is missing."""
    template = result.setdefault("_template", read_template(result["product"]["DDF_TEMPLATE"]))
    values = result["values"]
    fields = [c for c in required_columns(template) if c["index"] not in values
              and c["kind"] not in SKIPPED_COLUMN_KINDS and not is_written_column(c)
              and normalize_text(c["attribute"]) not in rules.COLUMNS_NEVER_ASKED
              and normalize_text(c["attribute"]) != "country of origin"]
    brand = brand_of(result)
    column = country_column(template)
    hq = bool(brand and column is not None and column["index"] not in values
              and rules.country_from_brand(template.get("name")) and not rules.brand_country(brand))
    if not fields and not hq:
        return None
    return {"result": result, "product": result["product"], "template": template, "fields": fields,
            "brand": brand, "hq": hq}


# ---------------------------------------------------------------- 2. the prompt
def field_line(column, template=None) -> str:
    """'- Dial Finish: one of Sunray | Brushed | ...' (options only when the list is short)."""
    labels = allowed_labels(column) if column["kind"] == "code" else (
        client_values.choices(template.get("name", ""), column) if template else [])
    hint = rules.ONLINE_FIELD_HINTS.get(normalize_text(column["attribute"]), "") \
        + rules.FIELD_HINTS.get(normalize_text(column["attribute"]), "") \
        + rules.TEMPLATE_FIELD_HINTS.get(((template or {}).get("name", ""), normalize_text(column["attribute"])), "")
    if labels and len(labels) <= config.ONLINE_MAX_OPTIONS:
        return f"- {column['attribute']}: one of {' | '.join(labels)}{hint}"
    return f"- {column['attribute']}{hint}"


def product_block(number, q) -> str:
    p = q["product"]
    codes = item_description.model_codes(p.get("ITEM_DESC", ""))
    lines = [f"PRODUCT {number}: {p.get('ITEM_DESC', '')}",
             f"  brand: {q['brand'] or '?'} | barcode (EAN/GTIN): {p.get('BARCODE', '')}"
             + (f" | model code: {', '.join(codes[:2])}" if codes else ""),
             "  FIND:"]
    lines += ["  " + field_line(c, q["template"]) for c in q["fields"]]
    if q["hq"]:
        lines.append(f"  - BRAND HEADQUARTERS: the country of {q['brand']}'s head office")
    return "\n".join(lines)


def build_prompt(group) -> str:
    """The user prompt for one request (one product for Groq, a group for Gemini).
    NOTE: part of the saved-answer key - changing it asks again."""
    many = len(group) > 1
    shape = ('{"p":[{"n":1,"a":[{"f":"<field>","v":"<value>","u":"<page url>","q":"<exact sentence>"}],'
             '"hq":{"c":"<country>","u":"<page url>","q":"<exact sentence>"}}]}' if many else
             '{"a":[{"f":"<field>","v":"<value>","u":"<page url>","q":"<exact sentence>"}],'
             '"hq":{"c":"<country>","u":"<page url>","q":"<exact sentence>"}}')
    return ("\n\n".join(product_block(i, q) for i, q in enumerate(group, 1)) +
            "\n\nSearch the web for each product above (barcode or model code + brand). For every field "
            "you can find, give the value, the URL of the page that states it and the sentence copied "
            "exactly from that page. Leave out what you cannot find on a page. 'hq' only when asked."
            + (f" Open at most {config.ONLINE_MAX_PAGES} pages per product: the brand's own page first, then "
               "one shop page that names the model code." if config.ONLINE_MAX_PAGES else "")
            + f"\nJSON only: {shape}")


# ---------------------------------------------------------------- 3. the request
def parse_json(text) -> dict:
    """The JSON object in a model's text (search models cannot be forced into a schema)."""
    text = str(text or "")
    start, end = text.find("{"), text.rfind("}")
    if start < 0 or end <= start:
        raise ValueError("no JSON in the answer")
    return json.loads(text[start:end + 1])


def tool_pages(message) -> dict:
    """{url: text} of the pages Groq's search tool OPENED (browser.open): the page text the tool
    fetched, used as evidence when our own download of that page is blocked."""
    pages = {}
    for tool in message.get("executed_tools") or []:
        for x in ((tool or {}).get("search_results") or {}).get("results") or []:
            if x.get("url") and x.get("content"):
                pages[x["url"]] = pages.get(x["url"], "") + "\n" + x["content"]
    return pages


def tool_result_urls(message) -> list:
    """Every address the search tool returned, in order, each once: real addresses (a model's own list may
    make some up - 5-perfume test 2026-12-14)."""
    urls = []
    for tool in message.get("executed_tools") or []:
        for x in ((tool or {}).get("search_results") or {}).get("results") or []:
            if x.get("url"):
                urls.append(x["url"])
    return urls


def ask_groq_online(prompt, profile_name="online_groq") -> dict:
    """Groq gpt-oss + browser_search; the keys of .env in turn (a key at its daily limit is set aside).
    The answer carries '_pages' = tool_pages(). A broken answer (no JSON) is asked once more.
    profile_name: 'finder_groq' for the page finder (small model, addresses only)."""
    settings = llm_profiles.profile(profile_name)
    body = {"model": settings["model"], "temperature": 0, "reasoning_effort": settings.get("reasoning") or "low",
            "max_completion_tokens": settings["max_answer_tokens"], "tools": [{"type": "browser_search"}],
            "messages": [{"role": "system", "content": llm_profiles.system_prompt(profile_name)},
                         {"role": "user", "content": prompt}]}
    broken = False
    for _ in range(len(model_providers.groq_keys()) + 4):
        key = next((k for k in model_providers.groq_keys() if k not in model_providers.dead_groq_keys), "")
        if not key:
            raise RuntimeError("no Groq key left today")
        r = requests.post(model_providers.GROQ_URL, json=body, headers={"Authorization": f"Bearer {key}"},
                          timeout=settings["timeout"])
        if r.status_code == 429:
            if re.search(r"per day|TPD|RPD|daily", r.text, re.I):
                model_providers.dead_groq_keys[key] = "daily limit"
                continue
            wait = min(float(r.headers.get("retry-after", 15) or 15), 60)
            log.info("    online (groq): rate limit - waiting %.0f s", wait)
            time.sleep(wait)
            continue
        if r.status_code in (401, 403):
            model_providers.dead_groq_keys[key] = "invalid"
            continue
        r.raise_for_status()
        data = r.json()
        usage = data.get("usage") or {}
        model_providers.last_usage = {"in": usage.get("prompt_tokens", "?"), "out": usage.get("completion_tokens", "?")}
        usage_ledger.record("groq-finder" if profile_name == "finder_groq" else "groq-online", settings["model"], f"groq {model_providers._groq_key_number(key)}", False,
                            usage.get("prompt_tokens") or 0, model_providers.groq_cached_tokens(usage),
                            usage.get("completion_tokens") or 0,
                            (usage.get("completion_tokens_details") or {}).get("reasoning_tokens") or 0,
                            seconds=model_providers._elapsed(r))
        message = data["choices"][0]["message"]
        try:
            answer = parse_json(message.get("content"))
        except ValueError:
            if broken:
                raise
            broken = True
            log.info("    online (groq): answer without JSON - asked once more")
            continue
        answer["_pages"] = tool_pages(message)
        answer["_results"] = tool_result_urls(message)
        return answer
    raise RuntimeError("Groq: still rate limited")


def ask_gemini_online(prompt) -> dict:
    """Gemini + Google Search grounding; each key in turn. SearchNotAllowed when every key refuses it."""
    model_providers.refuse_if_groq_only()
    settings = llm_profiles.profile("online_gemini")
    body = {"systemInstruction": {"parts": [{"text": llm_profiles.system_prompt("online_gemini")}]},
            "contents": [{"role": "user", "parts": [{"text": prompt}]}],
            "tools": [{"google_search": {}}],
            "generationConfig": {"temperature": 0, "maxOutputTokens": settings["max_answer_tokens"]}}
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{settings['model']}:generateContent"
    refused, keys = 0, model_providers.gemini_keys()
    paid_keys = model_providers.paid_gemini_keys()
    for key in keys:
        if key not in paid_keys and _gemini_refused.get("free"):
            continue                      # a free key refused the search once: all free keys have quota 0
        r = None
        for attempt in range(2):          # the paid key: one wait on a per-minute 429
            if key in paid_keys:          # the hard limit, before the request (search results count as input)
                try:
                    usage_ledger.check_budget(settings["model"],
                                              len(json.dumps(body)) + 4 * config.ONLINE_TOOL_TOKENS_WORST,
                                              settings["max_answer_tokens"], searches=config.ONLINE_MAX_SEARCHES_COUNTED)
                except usage_ledger.BudgetReached as e:
                    usage_ledger.warn_once(str(e))
                    r = None
                    break
            r = requests.post(url, json=body, headers={"x-goog-api-key": key}, timeout=settings["timeout"])
            if r.status_code == 429 and key in paid_keys and attempt == 0 and not re.search(r"per ?day|daily", r.text, re.I):
                time.sleep(min(float(r.headers.get("retry-after", 20) or 20), 60))
                continue
            break
        if r is None:
            continue
        if r.status_code in (400, 401, 403, 429):    # refused (no search quota / not allowed): the next key
            refused += 1
            if key not in paid_keys:
                _gemini_refused["free"] = True
            log.info("    online (gemini): key %s refused the search (HTTP %d) - next key",
                     model_providers.gemini_key_label(key, keys), r.status_code)
            continue
        r.raise_for_status()
        data = r.json()
        usage = data.get("usageMetadata") or {}
        model_providers.last_usage = {"in": usage.get("promptTokenCount", "?"),
                                      "out": usage.get("candidatesTokenCount", "?")}
        candidate = (data.get("candidates") or [{}])[0]
        searches = len((candidate.get("groundingMetadata") or {}).get("webSearchQueries") or [])
        model_providers.record_gemini(settings["model"], key, keys, usage, model_providers._elapsed(r),
                                      candidate.get("finishReason", ""), searches, provider="gemini-online")
        parts = (candidate.get("content") or {}).get("parts") or []
        return parse_json("".join(x.get("text", "") for x in parts))
    if refused:
        raise SearchNotAllowed(f"all {refused} Gemini key(s) refused Google Search (free keys: quota 0 - "
                               "turn on billing for a key)")
    raise RuntimeError("no Gemini key to use (none in .env, or the paid key at its limit)")


# ---------------------------------------------------------------- 4. the evidence check
def real_url(url) -> str:
    """A Google grounding redirect ('vertexaisearch.cloud.google.com/grounding-api-redirect/...')
    resolved to the page it points at; other URLs as they are."""
    if "grounding-api-redirect" not in url:
        return url
    try:
        return requests.head(url, allow_redirects=True, timeout=20).url
    except requests.RequestException:
        return url


def page_text(url, cache):
    """(html, folded visible text) of a page, or (None, '') when it does not open."""
    from bs4 import BeautifulSoup
    from image_search.page_images import fetch_page
    html = fetch_page(url, cache)
    if not html:
        return None, ""
    soup = BeautifulSoup(html, "html.parser")
    for tag in soup(["script", "style", "noscript"]):
        tag.decompose()
    return html, " " + fuzzy.fold(soup.get_text(" ")) + " "


TOOL_LINE_MARK = re.compile(r"(?m)^L\d+: ?")      # the search tool numbers its lines: 'L43: Round'


def tool_text(tool, url) -> str:
    """The search tool's copy of a page, folded like page_text and without its 'L<n>:' line markers
    (2026-12-10: 'Case Shape / L43: / L44: Round' never matched the sentence 'Case Shape Round'); '' if none."""
    raw = (tool or {}).get(url) or ""
    return " " + fuzzy.fold(TOOL_LINE_MARK.sub(" ", raw)) + " " if raw.strip() else ""


def quote_on_page(quote, text) -> bool:
    """The sentence is on the page (folded: case, accents, spaces, punctuation do not matter)."""
    folded = fuzzy.fold(quote)
    return len(folded) >= 8 and folded in text


def why_not_used(q, column, item, cache, pages_seen, tool=None) -> str:
    """'' when the answer is proven and written into the values, else why not."""
    from template_filling.page_facts import why_page_is_not_this_product
    value, url = str(item.get("v") or "").strip(), real_url(str(item.get("u") or "").strip())
    quote = " ".join(str(item.get("q") or "").split())   # 'Case Shape\n\nRound': one line for the check
    if not value or not url.startswith("http") or not quote:
        return "no value, URL or sentence"
    if url not in pages_seen:
        pages_seen[url] = page_text(url, cache)
    html, text = pages_seen[url]
    via = ""
    if html is not None:
        why = why_page_is_not_this_product(q["product"], html, url)
        if why:
            return f"not this product's page ({why})"
        if (rules.is_perfume_product(q["product"]) and is_size_column(column)
                and str(q["product"].get("BARCODE") or "x") not in html):
            return "a size needs our barcode on the page (the page names the perfume, not its size)"
    if html is None or not quote_on_page(quote, text):
        # our copy does not open, or lacks the sentence (a page built by script): the search tool's copy
        seen = tool_text(tool, url)
        if not seen:
            return ("the page does not open (and the search tool did not open it either)" if html is None
                    else "the sentence is not on the page")
        if html is None:
            codes = [p for p in [str(q["product"].get("BARCODE") or "")]
                     + item_description.model_codes(q["product"].get("ITEM_DESC", "")) if len(p) >= 4]
            if not any(fuzzy.fold(c) in seen or fuzzy.fold(c) in fuzzy.fold(url) for c in codes):
                why = perfume_identity(q, url, tool_title(tool, url))     # a perfume: its name, nothing else
                if why:
                    return f"not this product's page ({why})"
                if is_size_column(column):
                    return "a size needs our barcode on the page (the page names the perfume, not its size)"
        text, via = seen, " (page text fetched by the search tool)"
    if not quote_on_page(quote, text):
        return "the sentence is not on the page" + via
    site = urlparse(url).netloc.removeprefix("www.")
    sources = f"[1] {site}\n[2] {quote}"
    values = q["result"]["values"]
    why = accept_answer(column, q["template"], {"value": value, "line": 2}, sources, "online", values)
    if why:
        return why
    values[column["index"]]["source"] = url
    if via:
        values[column["index"]]["note"] = (str(values[column["index"]].get("note") or "") + via).strip()
    return ""


TOOL_TITLE = re.compile(r"L\d+: URL: \S+\s*\n(?:L\d+: *\n)*L\d+: ([^\n]+)")


def tool_title(tool, url) -> str:
    """The page title in the search tool's copy ('L1: URL: ...' then 'L2: <title>'); the lines after it are
    often the shop's menu naming OTHER perfumes (hofeurope, 2026-12-13), so only the title is the page's head."""
    m = TOOL_TITLE.search((tool or {}).get(url) or "")
    return m.group(1).strip() if m else ""


def perfume_identity(q, url, title) -> str:
    """'' when the search tool's copy of a page is this perfume by its URL + title (perfume_rules), else why
    not. Not a perfume: the old rule (barcode / model code)."""
    from template_filling.page_facts import perfume_brand
    product = q["product"]
    if not rules.is_perfume_product(product, q["template"]):
        return "no barcode / model code in the tool's page text"
    head = f"{url.replace('-', ' ').replace('_', ' ')} {title}"
    return rules.why_not_this_perfume(product.get("ITEM_DESC", ""), perfume_brand(product), head)


def is_size_column(column) -> bool:
    return normalize_text(column["attribute"]) in ("size value", "size unit", "size")


def use_headquarters(q, hq, cache, pages_seen, tool=None) -> str:
    """The brand's headquarters: proven sentence -> data/brand_headquarters.json + the country cell."""
    country, url = str(hq.get("c") or "").strip(), real_url(str(hq.get("u") or "").strip())
    quote = " ".join(str(hq.get("q") or "").split())
    column = country_column(q["template"])
    if not country or not url.startswith("http") or not quote:
        return "no country, URL or sentence"
    # the search tool's copy first: no download, so no wait on a site answering 429 (Wikipedia, 2026-12-10)
    text, title = tool_text(tool, url), ""
    if not quote_on_page(quote, text):
        if url not in pages_seen:
            pages_seen[url] = page_text(url, cache)
        html, text = pages_seen[url]
        if html is None:
            return "the page does not open (and the search tool did not open it either)"
        m = re.search(r"<title[^>]*>(.*?)</title>", html, re.I | re.S)
        title = fuzzy.fold(m.group(1)) if m else ""
    else:
        title = text[:200]                       # the tool's copy starts with the URL and the page title
    if not quote_on_page(quote, text):
        return "the sentence is not on the page"
    folded = fuzzy.fold(quote)
    label, code = rules.country_label_and_code(column, country)
    if not code:
        return f"'{country}' is not a country of the template"
    # the brand named in the sentence, or the page is about the brand: an infobox line 'Headquarters Geneva,
    # Switzerland' on the brand's own Wikipedia / about page (its title or address names the brand)
    # every word of the brand (not only the first: 'TOM' of Tom Ford, 'LA' of La Prairie name other companies too);
    # the page address may write it without spaces (tomford.com)
    words = [w for w in fuzzy.fold(q["brand"]).split() if len(w) > 2] or fuzzy.fold(q["brand"]).split()
    if not words:
        return "no brand name to check the sentence against"
    address = fuzzy.fold(urlparse(url).path + " " + urlparse(url).netloc)
    about_brand = (all(w in folded for w in words) or all(w in title for w in words)
                   or "".join(words) in address.replace(" ", "") or all(w in address for w in words))
    if not about_brand or not HQ_WORDS.search(quote) or not any(fuzzy.fold(x) in folded for x in {country, label} if x):
        return "the sentence does not say where the brand is headquartered"
    save_headquarters(q["brand"], label, url, quote)
    from template_filling.fill_by_rules import make_value
    q["result"]["values"][column["index"]] = make_value(label, code, url, "online",
                                                        note=f"{q['brand']} headquarters: \"{quote[:150]}\"")
    return ""


def save_headquarters(brand, country, url, quote):
    path = Path(config.BASE_DIR) / rules.BRAND_HEADQUARTERS_FILE
    with usage_ledger.file_lock(path):          # the web server and its main.py may learn one at the same time
        known = rules.learned_headquarters()
        known[rules.brand_key(brand)] = {"country": country, "url": url, "quote": quote[:300],
                                         "found": datetime.now().strftime("%Y-%m-%d")}
        path.write_text(json.dumps(known, ensure_ascii=False, indent=1, sort_keys=True), encoding="utf-8")
    log.info("    brand headquarters learned: %s -> %s (%s)", brand, country, url)


def check(q, answer, cache, provider):
    """Use every proven answer of one product; log what was not used and why."""
    result = q["result"]
    notes = result.setdefault("notes", [])
    by_name = {normalize_text(c["attribute"]): c for c in q["fields"]}
    pages_seen, used = {}, 0
    tool = (answer or {}).get("_pages") or {}             # pages the search tool opened (Groq)
    items = (answer or {}).get("a") if isinstance(answer, dict) else None
    for raw in items if isinstance(items, list) else []:
        model_item = valid(OnlineItem, raw)                     # the shape (answer_models): broken -> dropped
        if model_item is None:
            continue
        item = model_item.model_dump()
        column = by_name.get(normalize_text(item["f"]))
        if column is None or column["index"] in result["values"]:
            continue
        why = why_not_used(q, column, item, cache, pages_seen, tool)
        used += not why
        notes.append(f"online ({provider}) {column['attribute']} = '{item.get('v')}': "
                     + ("USED " + str(item.get("u")) if not why else "NOT USED: " + why)[:250])
    hq = valid(OnlineHQ, (answer or {}).get("hq") if isinstance(answer, dict) else None)
    hq = hq.model_dump() if hq is not None else None
    if q["hq"] and hq and hq.get("c"):
        why = use_headquarters(q, hq, cache, pages_seen, tool)
        used += not why
        notes.append(f"online ({provider}) headquarters = '{hq.get('c')}': " + ("USED" if not why else "NOT USED: " + why))
    result["missing"] = [c for c in required_columns(q["template"]) if c["index"] not in result["values"]]
    return used


# ---------------------------------------------------------------- 5. the whole step
def saved_key(q, provider, prompt) -> str:
    return "online-" + provider + "-" + ANSWER_FORMAT + "-" + hashlib.sha1(prompt.encode("utf-8")).hexdigest()


def fill_online(results, cache, provider=None, ask=None) -> dict:
    """Ask the web for what the products still miss; results are updated in place.
    ask = {'groq': fn(prompt), 'gemini': fn(prompt)} replaces the real requests (tests)."""
    provider = provider or config.ONLINE_ANSWER_PROVIDER
    stats = {"provider": provider, "products": 0, "requests": 0, "saved": 0, "used": 0}
    if provider not in ("groq", "gemini"):
        return stats
    ask = ask or {"groq": ask_groq_online, "gemini": ask_gemini_online}
    questions = []
    for result in results:
        if result.get("_online_done"):
            continue
        result["_online_done"] = True
        q = question_of(result)
        if q is not None:
            questions.append(q)
    stats["products"] = len(questions)
    if provider == "gemini" and (_gemini_refused["why"] or config.GROQ_ONLY):
        provider = "groq"
    size = config.ONLINE_BATCH_SIZE if provider == "gemini" else 1      # Groq search: one product a request
    for i in range(0, len(questions), size):
        group = [q for q in questions[i:i + size] if still_asked(q)]
        if group:
            provider = _ask_and_check(group, cache, ask, provider, stats)
    for q in questions:
        known_headquarters(q)                 # a brand proven by a LATER product of this run
    for q in questions:                       # what the web could not prove: named, so a person can fill it
        left = [c["attribute"] for c in q["result"]["missing"] if c["index"] not in q["result"]["values"]
                and not is_written_column(c)]
        if left:
            q["result"].setdefault("notes", []).append("still empty after the online search (no page proves it): "
                                                       + ", ".join(left))
    return stats


def known_headquarters(q) -> bool:
    """Country of origin from a brand headquarters proven earlier in this run (data/brand_headquarters.json):
    one proof serves every product of the brand. True when the country cell is filled now."""
    from template_filling.fill_by_rules import fill_brand_rules
    values = q["result"]["values"]
    column = country_column(q["template"])
    if column is None or column["index"] in values:
        return False
    fill_brand_rules(q["product"], q["template"], values, "country")
    if column["index"] not in values:
        return False
    q["result"]["missing"] = [c for c in q["result"]["missing"] if c["index"] != column["index"]]
    return True


def still_asked(q) -> bool:
    """False when nothing is left to ask: the headquarters became known and no field is missing."""
    if q["hq"] and known_headquarters(q):
        q["hq"] = False
    fields = [c for c in q["fields"] if c["index"] not in q["result"]["values"]]
    return bool(fields or q["hq"])


def _ask_and_check(group, cache, ask, provider, stats) -> str:
    """One request (saved answers first); returns the provider to use for the next requests."""
    prompt = build_prompt(group)
    key = saved_key(group, provider, prompt)
    answer = cache.get_llm(key) if cache else None
    log_path = None                                        # a saved answer has no new log file
    if answer is not None:
        stats["saved"] += 1
    else:
        _number["n"] += 1
        started, error = time.time(), ""
        model_providers.last_usage = {}
        try:
            with usage_ledger.for_products([q["product"] for q in group]):
                answer = ask[provider](prompt)
            stats["requests"] += 1
        except SearchNotAllowed as e:
            _gemini_refused["why"] = str(e)
            log.warning("  online answers: %s - this run uses Groq web search instead", e)
            for q in group:                                # Groq search: one product a request
                _ask_and_check([q], cache, ask, "groq", stats)
            return "groq"
        except Exception as e:
            error = f"{type(e).__name__}: {e}"[:300]
            log.warning("  online answers (%s) failed: %s", provider, error)
        log_path = _log(group, provider, prompt, answer, error, time.time() - started)
        if answer is None:
            return provider
        if cache:
            cache.put_llm(key, answer)
    parts = answer.get("p") if len(group) > 1 else [dict(answer, n=1)]
    checked = []
    for i, q in enumerate(group, 1):
        part = next((x for x in parts or [] if isinstance(x, dict) and x.get("n") == i), None)
        if part is not None:
            notes = q["result"].setdefault("notes", [])
            before = len(notes)
            used = check(q, part, cache, provider)
            stats["used"] += used
            checked.append(f"  product {i} ({q['product'].get('_KEY')}): {used} used")
            checked += ["    " + n for n in notes[before:] if n.startswith("online")]
    _log_checked(log_path, checked)
    return provider


def _log_checked(path, lines):
    """The CHECKED part of an online log (user 2026-12-14): every answer, used or why not."""
    if not path or not lines:
        return
    try:
        with open(path, "a", encoding="utf-8") as f:
            f.write("===== CHECKED\n" + "\n".join(lines) + "\n")
    except OSError as e:
        log.warning("  online log not completed: %s", e)


def _log(group, provider, prompt, answer, error, seconds):
    """output/logs/prompts/<run>/online_<n>__<provider>.txt"""
    usage = model_providers.last_usage or {}
    log.info("  online %d (%s): %d product(s), %.0f s, %s in + %s out tokens%s", _number["n"], provider,
             len(group), seconds, usage.get("in", "?"), usage.get("out", "?"), f" - FAILED {error}" if error else "")
    if not config.TEMPLATE_PROMPT_LOG:
        return None
    try:
        path = prompt_log.prompt_log_folder() / f"online_{_number['n']:03d}__{provider}.txt"
        lines = [f"===== ONLINE {_number['n']} | {provider} | {datetime.now():%Y-%m-%d %H:%M:%S} | "
                 f"{usage.get('in', '?')} in + {usage.get('out', '?')} out tokens" + (f" | FAILED: {error}" if error else ""),
                 f"===== SYSTEM   {llm_profiles.system_prompt('online_' + provider)}",
                 "===== PROMPT", prompt, "===== ANSWER", json.dumps(answer, ensure_ascii=False, indent=1)]
        path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        return path
    except Exception as e:
        log.warning("  online log not written: %s", e)
        return None
