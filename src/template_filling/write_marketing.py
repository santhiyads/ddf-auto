"""Product Marketing WRITTEN from what we know about the product (user 2026-12-09).

Runs last for each product (fill_product.finish_group), when every other cell is filled:
    1. the prompt: the rules of data/prompt/common/marketing_sentences (system prompt) + the product's
       VERIFIED VALUES + the description texts of its pages (the brand's own site first);
    2. Gemini: ONE call writes the texts of up to MARKETING_GROUP_SIZE products (write_group, user 2026-12-10:
       fewer calls); Groq, or a product the group call missed: one call per product. Every answer is saved
       per product - a re-run costs nothing;
    3. the check (check_written_text): every colour, material and number in the text must be in the
       verified values, the description or the page texts given - else the text is not used.
Only the writer fills the column (config.WRITTEN_COLUMNS, user 2026-12-09): no step copies page text into
it, and when no text can be written (no call, refused, not enough information) the cell stays EMPTY and
the product's notes say why."""
import logging
import re

import config
from search_queries.brand_websites import is_brand_host
from template_filling import model_providers, prompt_log, usage_ledger
from template_filling.answer_models import MarketingPart, field_answer, valid
from template_filling.fill_by_model import saved_answer_key
from template_filling.page_facts import clean_description
from template_filling.template_file import normalize_text, read_template
from template_filling.text_checks import is_latin_text, is_shop_text
from template_filling.value_matching import make_value
import temporary_rules as rules

log = logging.getLogger("fill_templates")

MARKETING_COLUMN = "product marketing"
# cells that are not facts about the product's look or function: never given to the writer
NOT_FOR_MARKETING = {"category", "gtin", "status", "brand name", "description", "target markets", "barcode type",
                     "country of origin", "product id"}


def writer_for(providers=None) -> str:
    """The model that writes this run: the first of MARKETING_WRITER that is one of the run's models
    ('gemini,groq' + run 'gemini,online' -> gemini); providers None = the first one. '' = none."""
    writers = [w.strip() for w in str(config.MARKETING_WRITER or "").split(",") if w.strip()]
    if providers is None:
        return writers[0] if writers else ""
    return next((w for w in writers if w in providers), "")


def write_for(results, cache, providers=None):
    """Write the Product Marketing of each product of the group. Returns 'written n of m'."""
    writer = writer_for(providers)
    if not writer or not rules_text():
        return "off"
    if writer == "gemini" and config.MARKETING_GROUP_SIZE > 1:
        try:
            write_group(results, cache, writer)       # saves the answers; write_one below uses them
        except Exception as e:                        # the products are written one by one instead
            log.warning("  marketing group call failed (%s) - one call per product", str(e)[:150])
    written = 0
    for result in results:
        try:
            written += write_one(result, cache, writer)
        except Exception as e:                    # never lose the other values
            log.warning("  marketing not written for %s: %s", result.get("product", {}).get("_KEY"), e)
    return f"written {written} of {len(results)}"


def rules_text() -> str:
    """The writer's system prompt: the user's rules file, notes (#) left out."""
    try:
        text = config.MARKETING_RULES_FILE.read_text(encoding="utf-8")
    except OSError:
        return ""
    return "\n".join(line for line in text.splitlines() if not line.lstrip().startswith("#")).strip()


def ask_writer(writer, prompt, column):
    """(answer, who answered): the writer, or its TEMPLATE_LLM_FALLBACK when it fails (keys used up)."""
    ask = {"groq": lambda: model_providers.ask_groq(prompt, [column], system=rules_text()),
           "gemini": lambda: model_providers.ask_gemini(prompt, [column], system=rules_text())}
    try:
        return ask[writer](), model_providers.last_answered_by or writer
    except Exception as e:
        backup = config.TEMPLATE_LLM_FALLBACK.get(writer)
        if backup not in ask:
            raise
        log.warning("    marketing: %s failed (%s) - %s writes it", writer, str(e)[:120], backup)
        return ask[backup](), model_providers.last_answered_by or backup


def prepare(result, cache, writer):
    """(template, column, facts, texts, prompt, saved-answer key) of one product; None when it has no
    marketing column or too little information (a note says so)."""
    product = result["product"]
    template = read_template(result["template"])
    column = next((c for c in template["columns"] if normalize_text(c["attribute"]) == MARKETING_COLUMN), None)
    if column is None:
        return None
    result["values"].pop(column["index"], None)   # only a written text goes in (nothing copied stays)
    facts = verified_values(template, result["values"])
    texts = page_texts(product, cache)
    if len(facts) < 3 and not texts:
        note = "marketing not written: not enough information"
        if note not in result.setdefault("notes", []):
            result["notes"].append(note)
        return None                               # not enough information for two true sentences
    prompt = build_prompt(product, facts, texts)
    # the rules are in the key: editing data/prompt/common/marketing_sentences writes the texts again
    key = saved_answer_key(f"marketing-{writer}", model_providers.model_name(writer), prompt + "\nRULES:" + rules_text())
    return template, column, facts, texts, prompt, key


GROUP_RULES = ("\n\nSEVERAL PRODUCTS: write one text per product, each ONLY from that product's own verified values "
               "and sources; 'line' = a source number of that product. Leave a product's value empty when it has "
               "too little information.")


def write_group(results, cache, writer="gemini"):
    """ONE call per MARKETING_GROUP_SIZE products whose text is not saved yet; each product's answer is saved
    under its own key (so write_one finds it, and a product missing from the answer is asked alone)."""
    todo, owner = [], {}
    for result in results:
        ready = prepare(result, cache, writer)
        if ready and cache and cache.get_llm(ready[5]) is None:
            todo.append(ready)
            owner[ready[5]] = result["product"]           # the token log: whose call this is
    size = config.MARKETING_GROUP_SIZE
    for start in range(0, len(todo), size):
        group = todo[start:start + size]
        if len(group) < 2:                        # one product: write_one asks it alone, as before
            continue
        prompt = "\n\n".join(f"### PRODUCT {n}\n" + ready[4].rsplit("\nJSON:", 1)[0]
                              for n, ready in enumerate(group, 1))
        prompt += (f"\n\nWrite the description of EACH of the {len(group)} products above.\nJSON: "
                   '{"p":[{"n":<product number>,"value":"<the written description>","line":<source number or 0>}]}')
        with usage_ledger.for_products([owner[g[5]] for g in group],
                                       [len(ready[4]) for ready in group]):
            answer = model_providers.ask_gemini(prompt, [g[1] for g in group], system=rules_text() + GROUP_RULES)
        parts = answer.get("p") if isinstance(answer, dict) else answer
        saved = 0
        for raw in parts if isinstance(parts, list) else []:
            part = valid(MarketingPart, raw)                   # the shape (answer_models): broken -> dropped
            if part is None:
                continue
            if 1 <= part.n <= len(group) and part.value:      # empty: asked alone
                cache.put_llm(group[part.n - 1][5], {"value": part.value, "line": part.line})
                saved += 1
        log.info("  marketing: one %s call wrote %d of %d product(s)", writer, saved, len(group))


def write_one(result, cache, writer="groq") -> bool:
    """Write one product's text into result['values']. True when a checked text was used."""
    ready = prepare(result, cache, writer)
    if ready is None:
        return False
    template, column, facts, texts, prompt, key = ready
    product = result["product"]
    answer = cache.get_llm(key) if cache else None
    answered_by = "saved answer"
    if answer is None:
        with usage_ledger.for_products([product]):
            answer, answered_by = ask_writer(writer, prompt, column)
        if cache:
            cache.put_llm(key, answer)
    if isinstance(answer, list):                  # Gemini may answer [{"value": ...}] instead of {"value": ...}
        answer = next((x for x in answer if isinstance(x, dict)), {})
    answer = field_answer(answer) if isinstance(answer, dict) else None   # the shape (answer_models.FieldAnswer)
    answer = answer if isinstance(answer, dict) else {}
    text = " ".join(str(answer.get("value") or "").split())
    text = re.sub("[‐‑‒]", "-", text).replace(" ", " ")   # Groq's non-breaking hyphens
    why = check_written_text(text, product, facts, texts) if text else "left empty by the model"
    prompt_log.log_prompt(product, template, f"marketing-{writer}", answered_by, prompt, answer,
                          [(column["attribute"], text[:80], "USED" if not why else f"NOT USED: {why}")],
                          None if answered_by == "saved answer" else model_providers.last_usage)
    if why:
        result.setdefault("notes", []).append(f"marketing not written: {why}")
        return False
    line = (answer or {}).get("line")
    source = _source_of(line, texts) or "written from the verified values"
    result["values"][column["index"]] = make_value(text, source=source, method=f"written-{writer}",
                                                   note="written from verified values + page texts")
    return True


def verified_values(template, values) -> list:
    """['Case Material: Stainless Steel', 'Case Size Value: 41 Millimeters', ...] - the product's
    filled cells that describe it (units joined to their numbers)."""
    by_index = {c["index"]: c for c in template["columns"]}
    units = {normalize_text(c["attribute"]).replace(" unit", ""): values[c["index"]]["value"]
             for c in template["columns"] if c["kind"] == "unit" and c["index"] in values}
    facts = []
    for index, cell in sorted(values.items()):
        column = by_index.get(index)
        if column is None or column["kind"] == "unit":
            continue
        name = normalize_text(column["attribute"])
        if name in NOT_FOR_MARKETING or "marketing" in name or "image" in name or not str(cell["value"]).strip():
            continue
        value = str(cell["value"])
        if column["kind"] == "number" and units.get(name.replace(" value", "")):
            value += " " + units[name.replace(" value", "")]
        facts.append(f"{column['attribute']}: {value}")
    return facts


def page_texts(product, cache) -> list:
    """[(site, text)] the description texts of the product's checked pages, the brand's own site first,
    at most config.MARKETING_SOURCE_CHARS characters."""
    info = cache.get_info(product["_KEY"]) if cache else None
    pages = [p for p in (info or {}).get("pages") or [] if str(p.get("description") or "").strip()]
    pages.sort(key=lambda p: not is_brand_host(p.get("url", ""), product.get("ITEM_DESC", "")))
    texts, total = [], 0
    for page in pages:
        text = clean_description(page["description"])
        if is_shop_text(text) or not is_latin_text(text):
            continue
        text = text[:max(0, config.MARKETING_SOURCE_CHARS - total)]
        if len(text) < 60:
            break
        texts.append((page.get("site") or page.get("url", ""), text, page.get("url", "")))
        total += len(text)
    return texts


def build_prompt(product, facts, texts) -> str:
    sources = "\n".join(f"[{n}] {site} | {text}" for n, (site, text, _url) in enumerate(texts, 1))
    return (f"PRODUCT: {product.get('ITEM_DESC', '')}\n"
            "VERIFIED VALUES:\n" + "\n".join(f"- {fact}" for fact in facts) + "\n"
            f"SOURCES:\n{sources or '(none)'}\n"
            'JSON: {"value":"","line":0}')


def check_written_text(text, product, facts, texts) -> str:
    """'' when the text may be used, else why not: too short or long, shop text, or a colour / material /
    number that is not in the information the writer was given (an invented fact)."""
    if not 80 <= len(text) <= config.MARKETING_MAX_CHARS:
        return f"{len(text)} characters (wanted 80-{config.MARKETING_MAX_CHARS})"
    if is_shop_text(text) or re.search(rules.MARKETING_REJECT, text, re.I) or not is_latin_text(text):
        return "shop or promotion text"
    given = " ".join([product.get("ITEM_DESC", "")] + facts + [t for _site, t, _url in texts]).lower()
    given = given.replace("-", " ")
    given_words = set(re.findall(r"[a-z]+", given))
    for word in sorted(set(re.findall(r"[a-z]+", text.lower().replace("-", " ")))):
        if (word in rules.COLOUR_WORDS or word in rules.MATERIAL_WORDS) and word not in given_words:
            return f"'{word}' is not in the product's information"
    given_numbers = set(re.findall(r"\d+(?:[.,]\d+)?", given))
    for number in re.findall(r"\d+(?:[.,]\d+)?", text):
        if number not in given_numbers:
            return f"the number '{number}' is not in the product's information"
    return ""


def _source_of(line, texts) -> str:
    """The URL of the page text the writer named as its main source, '' when none."""
    try:
        number = int(line)
    except (TypeError, ValueError):
        return ""
    return texts[number - 1][2] if 1 <= number <= len(texts) else ""
