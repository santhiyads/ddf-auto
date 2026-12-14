"""Fill the template columns rules could not fill - with a model reading the saved facts of the
product's own pages. Models in order (TEMPLATE_LLM): local Ollama, then Groq; Gemini is Groq's backup.

    fill_empty_columns_with_models()
      for each model:
        1. columns_to_ask()     the empty columns this model may answer
        2. source_text()        what it reads: per page that is THIS product only the facts about those
                                columns, a short description, the title - numbered lines, small (free limits)
        3. build_prompt()       short rules + one line per column + a few correct examples
        4. saved answer?        cache (llm_checks) - the same question never costs a second call
        5. ask the model        model_providers.ask_local / ask_groq / ask_gemini
        6. answer_checks        each answer kept only when its quoted line states it
        7. prompt_log           the prompt and what was done with every answer
      learn_examples()          correct answers become examples for this template's next products

Never raw HTML, never pages of other products, never 'brand knowledge'."""
import hashlib
import logging
import re
import time
from urllib.parse import urlparse

import config
import fuzzy
import temporary_rules as rules
from template_filling import client_values, usage_ledger
from template_filling import (llm_profiles, model_providers, prompt_files, prompt_folder, prompt_log,
                              translate_sources)
from template_filling.answer_checks import accept_answer, is_not_a_finish, numbered_source_lines
from template_filling.answer_models import field_answer
from template_filling.page_facts import (clean_record, read_page_facts_cached, why_page_is_not_this_product,
                                         why_record_is_not_this_product)
from template_filling.template_file import allowed_labels, normalize_text, required_columns
from template_filling.text_checks import cut_text, is_shop_sentence, is_shop_text, marketing_text
from template_filling.value_matching import (SKIPPED_COLUMN_KINDS, column_synonyms, columns_to_fill,
                                             is_long_text_column, is_written_column)

log = logging.getLogger(__name__)

GENERIC_WORDS = {"value", "unit", "type", "product", "other", "others", "with", "from", "details", "information",
                 "features", "feature",
                 # words of every shop page (2026-12-14 prompt logs: 'Best With' asked because of 'the best in
                 # fragrances', Ingredients because of 'contains')
                 "best", "contains", "combine", "full", "list"}
_page_of_line = {}      # sha1(source text) -> {line number: page URL}, so every answer names its page
_original_of_line = {}  # sha1(source text) -> {line number: the line before it was translated}


# ---------------------------------------------------------------- 1. which columns
def is_brand_country(template, column) -> bool:
    """The country of origin of a template where it is the brand's headquarters (a rule, not a model)."""
    return (normalize_text(column["attribute"]) == "country of origin"
            and rules.country_from_brand(template.get("name")))


def columns_to_ask(template, provider="groq") -> list:
    """Columns a model may be asked for. With a template prompt file: the built-in choice below, minus
    columns the file marks auto / rules / never, plus (for Groq / Gemini) columns marked 'model' by hand.
    A generated file marks exactly the built-in choice 'model', so nothing changes until someone edits it."""
    rule_filled = prompt_folder.rule_filled_columns(template.get("name", ""))   # rule_filled_fields.txt
    columns = [c for c in _built_in_columns_to_ask(template, provider) if not is_written_column(c)
               and normalize_text(c["attribute"]) not in rule_filled]
    if not prompt_files.load_prompt_file(template.get("name", "")):
        return columns
    columns = [c for c in columns if prompt_files.fill_mode(template, c) in (None, "model")]
    if provider != "local":
        have = {c["index"] for c in columns}
        columns += [c for c in template["columns"] if c["index"] not in have
                    and prompt_files.fill_mode(template, c) == "model" and c["kind"] not in SKIPPED_COLUMN_KINDS]
    return [c for c in columns if not is_brand_country(template, c) and not is_written_column(c)
            and normalize_text(c["attribute"]) not in rule_filled]


def _built_in_columns_to_ask(template, provider="groq") -> list:
    """The compulsory columns, then the optional ones.
    Groq (TEMPLATE_LLM_ASK_ALL): EVERY optional column rules may fill (columns_to_fill), in the same
    one call per product, except TEMPLATE_LLM_NEVER_ASK (extra long marketing texts).
    Local model: up to TEMPLATE_LLM_OPTIONAL_MAX optional ones named in TEMPLATE_LLM_OPTIONAL."""
    columns = [c for c in required_columns(template) if c["kind"] not in SKIPPED_COLUMN_KINDS
               and normalize_text(c["attribute"]) not in rules.COLUMNS_NEVER_ASKED
               and not is_brand_country(template, c)]
    if provider != "local" and config.TEMPLATE_LLM_ASK_ALL:
        never = re.compile(rules.TEMPLATE_LLM_NEVER_ASK, re.I)
        columns = [c for c in columns if not is_brand_country(template, c)]
        have = {c["index"] for c in columns}
        columns += [c for c in columns_to_fill(template) if c["index"] not in have and not c["required"]
                    and c["kind"] not in SKIPPED_COLUMN_KINDS and not never.search(normalize_text(c["attribute"]))]
        return columns
    wanted = [normalize_text(x) for x in rules.TEMPLATE_LLM_OPTIONAL]
    optional = [c for c in columns_to_fill(template) if not c["required"] and c["kind"] not in SKIPPED_COLUMN_KINDS
                and normalize_text(c["attribute"]).replace(" value", "") in wanted]
    optional.sort(key=lambda c: wanted.index(normalize_text(c["attribute"]).replace(" value", "")))
    return columns + optional[:config.TEMPLATE_LLM_OPTIONAL_MAX]


def columns_the_pages_mention(columns, sources) -> list:
    """Compulsory columns always; an optional column only when the page text mentions it (one of its
    name words of 4+ letters, or a synonym from TEMPLATE_FIELD_SYNONYMS). Asking 170 fields of a food
    template when the page names 12 of them only spends tokens on empty answers."""
    if not config.TEMPLATE_ASK_ONLY_MENTIONED:
        return columns
    text = " " + fuzzy.fold(sources) + " "
    return [column for column in columns if column["required"] or page_mentions(column, text)]


def page_mentions(column, text) -> bool:
    """The folded source text names this column: one of its name words of 4+ letters, a short code word
    (SPF, ABV) as a whole word, or a whole synonym."""
    synonyms = column_synonyms(column)
    words = {w for s in synonyms for w in re.findall(r"[a-z]{4,}", s)} - GENERIC_WORDS
    short = {w for s in synonyms for w in re.findall(r"[a-z0-9]{2,3}", s)
             if w not in ("and", "the", "for", "per", "of", "in")}          # SPF, ABV, USB, 4G: whole word only
    return any(f" {w}" in text for w in words) \
        or any(re.search(rf"(?<![a-z0-9]){w}(?![a-z0-9])", text) for w in short) \
        or any(f" {fuzzy.fold(s)} " in text for s in synonyms if len(s) > 3)


def nothing_the_pages_can_fill(columns, sources) -> bool:
    """True when the sources name NONE of the asked columns, compulsory ones included: the call could only
    answer '' (user 2026-12-14: UEFA 12 EDT, 2,773 tokens for 9 fields no line was about)."""
    text = " " + fuzzy.fold(sources) + " "
    return bool(columns) and not any(page_mentions(c, text) for c in columns)


# ---------------------------------------------------------------- 2. what the model reads
def _wanted_words(columns) -> set:
    """Words that make a page fact relevant to the empty columns ('dial', 'finish', 'case', 'shape' ...)."""
    words = set()
    for column in columns:
        for synonym in column_synonyms(column):
            words |= {w for w in synonym.split() if len(w) > 2 and w not in ("value", "unit", "the", "and")}
    return words


def mentions_a_field(sentence, wanted) -> bool:
    """A description sentence that names one of the asked fields' words ('dial', 'origin', 'strap' ...)."""
    words = set(normalize_text(sentence).split())
    return any(w in words or (len(w) > 4 and any(x.startswith(w) for x in words)) for w in wanted)


SAVED_DESCRIPTION_CHARS = 1500     # info records before 2026-12-06 cut the description here, mid-word


def description_lines(description, sent_before, only_wanted=None) -> list:
    """The description one sentence per line (so an answer can point at it), without: sentences about
    buying (shop text), a sentence already sent (also inside a longer line), a cut-off last piece
    ('Easy Ret...', 'Its chron'), and - with only_wanted (small model) - sentences naming no asked field."""
    sentences = [x.strip() for x in re.split(r"(?<=[.!?])\s+", description) if len(x.strip()) > 3]
    if sentences and (sentences[-1].endswith(("...", "…")) or (
            len(description) >= SAVED_DESCRIPTION_CHARS and not re.search(r"[.!?)\"'”]$", sentences[-1]))):
        sentences = sentences[:-1]
    sent = " | ".join(sent_before).lower()
    out = []
    for sentence in sentences:
        if is_shop_sentence(sentence) or (len(sentence) >= 20 and sentence.lower().rstrip(".") in sent):
            continue
        if only_wanted and not mentions_a_field(sentence, only_wanted):
            continue
        out.append(sentence)
        sent += " | " + sentence.lower()
    return out


def source_text(product, pages, limit, columns=(), cache=None, max_facts=None, translate=None,
                only_field_lines=False, all_lines=False, description_chars=None) -> str:
    """The text the model reads - kept small for free API limits: per page that is THIS product only
    the facts whose label is about an empty column, a short description (long only when the
    marketing text is wanted), the title, and the site name (not the whole URL). Lines repeated on
    several pages are given once. Every line is numbered ('[7] Alcohol: 13.5%') so an answer can
    point at the line that states it. translate = the model call that translates non-English lines.
    only_field_lines (small local model): description sentences only when they name an asked field,
    unless a long text (marketing, tasting notes, ingredients) is asked.
    all_lines (Groq, 2026-12-08): every fact of every page, not only those about the asked fields, and
    the description up to description_chars."""
    wanted = _wanted_words(columns) if columns and not all_lines else set()
    long_text = any(is_long_text_column(c) for c in columns)
    marketing = any(normalize_text(c["attribute"]) == "product marketing" for c in columns)
    origin = any(normalize_text(c["attribute"]) == "country of origin" for c in columns)
    description_chars = description_chars or (config.TEMPLATE_LLM_DESC_CHARS_MARKETING if marketing
                                              else config.TEMPLATE_LLM_DESC_CHARS)
    blocks, seen, url_of_line, title_lines = [], set(), {}, set()
    for page in _pages_of_this_product(product, pages, cache):
        url = page.get("url", "")
        lines = []
        for label, value in page["facts"]:
            folded = normalize_text(label)
            useful = (not wanted or any(w in folded for w in wanted)
                      or (origin and any(w in folded for w in ("made", "origin", "country"))))
            line = f"- {label}: {cut_text(value, 120)}"
            if useful and line.lower() not in seen and not is_shop_sentence(line[2:]):
                seen.add(line.lower())
                lines.append(line)
        lines = lines[:max_facts or config.TEMPLATE_LLM_MAX_FACTS]
        description = marketing_text(page["description"]) or ("" if is_shop_text(page["description"])
                                                               else page["description"])
        description = cut_text(description, description_chars)
        if description.lower() in seen:
            description = ""
        seen.add(description.lower())
        if not lines and not description:
            continue
        site = urlparse(url).netloc.removeprefix("www.")
        start = len(blocks)
        title_lines.add(len(blocks))
        blocks.append(f"{site} | {cut_text(page['title'], 100)}")
        blocks += [line[2:] for line in lines]                        # '- Label: value' -> 'Label: value'
        blocks += description_lines(description, blocks,
                                    wanted if only_field_lines and wanted and not long_text else None)
        for j in range(start, len(blocks)):
            url_of_line[j + 1] = url
    blocks = blocks[:_lines_that_fit(blocks, limit)]       # translate only the lines that are sent
    blocks, original_of_line = _in_english(blocks, title_lines, cache, translate)
    out, total = [], 0
    for number, line in enumerate(blocks, 1):
        row = f"[{number}] {line}"
        if total + len(row) > limit:
            break
        out.append(row)
        total += len(row) + 1
    text_key = hashlib.sha1("\n".join(out).encode("utf-8", "ignore")).hexdigest()
    _page_of_line[text_key] = url_of_line
    _original_of_line[text_key] = original_of_line
    return "\n".join(out)


def _lines_that_fit(blocks, limit) -> int:
    """How many numbered lines fit in `limit` characters."""
    total = 0
    for number, line in enumerate(blocks, 1):
        total += len(f"[{number}] {line}") + 1
        if total > limit + 1:
            return number - 1
    return len(blocks)


def _in_english(blocks, title_lines, cache, translate):
    """The source lines with every non-English line translated (TRANSLATE_SOURCES, Groq), and
    {line number: original line} of the lines that were translated. Of a 'site | title' line only
    the title is translated."""
    if not config.TRANSLATE_SOURCES:
        return blocks, {}
    texts = [line.split(" | ", 1)[1] if j in title_lines and " | " in line else line
             for j, line in enumerate(blocks)]
    english = translate_sources.translate_lines(texts, cache, translate)
    out, original_of_line = [], {}
    for j, (line, text) in enumerate(zip(blocks, texts)):
        if text in english and english[text] != text:
            original_of_line[j + 1] = line
            line = line[: len(line) - len(text)] + english[text]
        out.append(line)
    return out, original_of_line


def original_of_answer(sources, answer) -> str:
    """The original (non-English) text of the source lines an answer points at; '' when not translated."""
    originals = _original_of_line.get(hashlib.sha1((sources or "").encode("utf-8", "ignore")).hexdigest(), {})
    line = answer.get("line") if isinstance(answer, dict) else None
    found = []
    for x in (line if isinstance(line, list) else [line]):
        try:
            if int(x or 0) in originals:
                found.append(originals[int(x)])
        except (TypeError, ValueError):
            pass
    return " | ".join(found)


def _pages_of_this_product(product, pages, cache) -> list:
    """Info-collector records (checked again), or (url, html) pages checked and parsed here.
    ENGLISH_PAGES_ONLY: a page not in English is not read (its English version comes via info_pages)."""
    from template_filling.info_pages import is_english_page
    records = []
    for page in pages:
        if isinstance(page, dict):
            foreign = (config.ENGLISH_PAGES_ONLY and translate_sources.needs_translation(page.get("title", ""))
                       and not (page.get("identity") == "barcode"           # kept by our barcode (Perfume)
                                and product.get("DDF_TEMPLATE") in config.FOREIGN_PAGES_WITH_BARCODE))
            if not foreign and not why_record_is_not_this_product(product, page):
                records.append(clean_record(page))
        elif config.ENGLISH_PAGES_ONLY and not is_english_page(page[1]):
            continue
        elif not why_page_is_not_this_product(product, page[1], page[0]):
            records.append(clean_record(read_page_facts_cached(page[0], page[1], cache)))
    return records


def page_of_answer(sources, answer) -> str:
    """The page URL of the source line an answer points at (or whose text holds its quote)."""
    urls = _page_of_line.get(hashlib.sha1((sources or "").encode("utf-8", "ignore")).hexdigest(), {})
    line = (answer or {}).get("line")
    found = []
    for x in (line if isinstance(line, list) else [line]):
        try:
            if int(x or 0) in urls and urls[int(x)] not in found:
                found.append(urls[int(x)])
        except (TypeError, ValueError):
            pass
    if found:
        return " | ".join(found)          # several lines: every page they are on
    quote = fuzzy.fold(str((answer or {}).get("quote") or ""))
    if len(quote) >= 3:
        for number, text in numbered_source_lines(sources).items():
            if quote in fuzzy.fold(text) and number in urls:
                return urls[number]
    return ""


# ---------------------------------------------------------------- 3. the prompt
def field_spec(column, template=None, folder=False) -> dict:
    """Name, allowed labels and the instruction of one field. With `template`, the instruction and the
    labels offered come from that template's own prompt file (data/template_prompts/<Template>.py).
    folder=True: the user's definition in data/prompt/<Template>/field_aware.txt wins when it has one."""
    spec = {"name": column["attribute"], "kind": column["kind"]}
    labels = allowed_labels(column)
    if template is not None:
        labels = prompt_files.model_labels(template, column) or labels
    if column["kind"] == "code" and labels and len(labels) <= config.TEMPLATE_LLM_MAX_CHOICES:
        spec["one_of"] = labels
    elif template is not None and client_values.choices(template.get("name", ""), column):
        spec["one_of"] = client_values.choices(template.get("name", ""), column)     # the client's wording
    guidance = prompt_files.model_instruction(template, column) if template is not None else None
    if guidance is None:                                # no prompt file: the built-in guidance
        guidance = rules.TEMPLATE_FIELD_GUIDANCE.get(normalize_text(column["attribute"]))
    if folder and template is not None:
        guidance = prompt_folder.meaning_of(template.get("name", ""), column) or guidance   # own file, else the library
    if guidance:
        spec["guidance"] = guidance
    return spec


def field_lines(columns, template=None, folder=False, guidance_chars=None) -> list:
    """One line per field: '- Dial Color one of: Black|Blue|... (instruction)'.
    guidance_chars: the instruction cut to this length (the small local model)."""
    lines = []
    for column in columns:
        spec = field_spec(column, template, folder)
        extra = (" (Yes/No)" if spec.get("one_of") and sorted(spec["one_of"]) == ["No", "Yes"] else
                 f" one of: {'|'.join(spec['one_of'])}" if spec.get("one_of") else "")
        guidance = short_text(spec["guidance"], guidance_chars) if guidance_chars and spec.get("guidance") \
            else spec.get("guidance")
        extra += f" ({guidance})" if guidance else ""
        extra += rules.FIELD_HINTS.get(normalize_text(column["attribute"]), "")    # Perfume family only
        extra += rules.TEMPLATE_FIELD_HINTS.get(((template or {}).get("name", ""), normalize_text(column["attribute"])), "")
        lines.append(f"- {spec['name']}{extra}")
    return lines


def build_prompt(product, columns, sources, examples=(), *, template=None, folder=False) -> str:
    """A short prompt (free API limits): rules in four lines, one line per field, and a few examples
    of correct answers for this template (from earlier products).
    folder=True (config.PROMPT_FOLDER_PROFILES): the field definitions of data/prompt/<Template>/ and a
    KNOWLEDGE block with only the domain_knowledge.txt lines of the fields asked.
    NOTE: the exact text is part of the saved-answer key - changing it asks every model again."""
    lines = field_lines(columns, template, folder)
    shown = ""
    if examples:
        shown = "EXAMPLES (other products):\n" + "\n".join(
            f'- line "{line[:90]}" -> {field}: {value[:40]}' for field, line, value in examples) + "\n"
    if folder and template is not None:
        facts = prompt_folder.knowledge_lines(template.get("name", ""), [c["attribute"] for c in columns])
        if facts:
            shown = "KNOWLEDGE:\n" + "\n".join(f"- {fact}" for fact in facts) + "\n" + shown
    return (
        "Fill these fields for THIS product from SOURCES only; no outside knowledge. Not stated -> value \"\".\n"
        "line = the number [n] of the source line that states the value. 'one of' -> that exact value.\n"
        "Numbers with their unit as written (42 mm, 100 ml).\n"
        f"PRODUCT: {product.get('ITEM_DESC', '')}\nFIELDS:\n" + "\n".join(lines) + "\n" + shown +
        f"SOURCES:\n{sources}\n"
        'JSON: {"fields":{"<field>":{"value":"","line":0}}}')


def short_text(text, limit) -> str:
    """A text for the small local model: whole when short, else its first clause (up to '; ' or '. ')
    when that fits, else cut at a word."""
    text = str(text or "").strip()
    if len(text) <= limit:
        return text
    first = re.split(r"(?<=[.;])\s", text, maxsplit=1)[0].rstrip(";")
    return first if len(first) <= limit else cut_text(text, limit)


def build_local_prompt(product, columns, sources, examples=(), template=None) -> str:
    """The small local model's prompt (qwen2.5:3b, one chunk of sources). Written for a 3B model:
    numbered short rules, the most common mistake of the 58-watch test shown as a rule (53 of 152
    answers quoted a line about ANOTHER field: 'Case material finish' for Clasp Type), and the line
    is chosen before the value (the answer schema puts "line" first)."""
    shown = ""
    if examples:
        shown = "EXAMPLES (other products):\n" + "\n".join(
            f'- line "{line[:90]}" -> {field}: {value[:40]}' for field, line, value in examples) + "\n"
    lines = field_lines(columns, None)
    if template is not None:              # the user's prompt folder, SHORT (7B model, small context)
        lines = field_lines(columns, template, True, config.PROMPT_FOLDER_LOCAL_CHARS)
        facts = prompt_folder.knowledge_lines(template.get("name", ""), [c["attribute"] for c in columns])
        if facts:
            shown = "KNOWLEDGE:\n" + "\n".join(f"- {short_text(fact, config.PROMPT_FOLDER_LOCAL_CHARS)}"
                                                for fact in facts[:config.PROMPT_FOLDER_LOCAL_FACTS]) + "\n" + shown
    return (
        f"PRODUCT: {product.get('ITEM_DESC', '')}\n"
        "TASK: for each FIELD, find the SOURCES line that states it.\n"
        "RULES:\n"
        "1. The line must be about THAT field. 'Case material: Steel' is not a Strap Material; "
        "'Clasp color: Gold' is not a Clasp Type; 'Top notes: Bergamot' is not a Fragrance Family.\n"
        "2. line = the number [n] of that line. value = what that line says. For 'one of', give the "
        "option that means the same as the line.\n"
        "3. No line about the field -> line 0, value \"\". Never guess: empty is better than wrong.\n"
        "4. Numbers keep their unit as written (42 mm, 5 ATM, 100 ml).\n"
        "FIELDS:\n" + "\n".join(lines) + "\n" + shown +
        f"SOURCES:\n{sources}\n"
        'JSON: {"fields":{"<field>":{"line":0,"value":""}}}')


def fit_token_budget(product, columns, sources, examples, template, limit=None, folder=False) -> list:
    """Drop optional columns (last first) until the prompt is within TEMPLATE_PROMPT_MAX_TOKENS
    (about 4 characters per token). Compulsory columns are never dropped."""
    limit = int((config.TEMPLATE_PROMPT_MAX_TOKENS if limit is None else limit) or 0)
    if not limit:
        return columns
    columns = list(columns)
    while len(build_prompt(product, columns, sources, examples, template=template, folder=folder)) // 4 > limit:
        optional = [i for i, c in enumerate(columns) if not c["required"]]
        if not optional:
            break
        columns.pop(optional[-1])
    return columns


def saved_answer_key(provider, model, prompt, version=1) -> str:
    """Key of a saved model answer. version = the template file's PROMPT_VERSION: 1 gives the key used
    before the prompt files existed (saved answers stay valid); raise it to ask that template again."""
    suffix = "" if int(version or 1) <= 1 else f"|v{int(version)}"
    return "tpl|" + hashlib.sha1(f"{provider}|{model}|{prompt}{suffix}".encode("utf-8", "ignore")).hexdigest()


# ---------------------------------------------------------------- examples (learned from correct answers)
def examples_for(cache, template, columns, n=4, sources="", product=None) -> list:
    """Up to one correct answer per asked field from OTHER products of this template: an example whose
    line is in this product's sources, or that names this product's code / barcode, is not shown
    (it would give the answer twice and cost tokens)."""
    if not cache or not n:
        return []
    saved = cache.get_llm("tplex|" + template["name"]) or {}
    own = _own_words(product, sources)
    out = []
    for column in columns:
        good = [x for x in saved.get(column["attribute"], [])
                if is_good_example_pair(column["attribute"], x[0], x[1], template)
                and not _is_from_this_product(x[0], own)][:1]
        for line, value in good:
            out.append((column["attribute"], line, value))
    return out[:n]


def _own_words(product, sources) -> dict:
    """What marks this product's own lines: its folded source text, model codes and barcode."""
    from search_queries import item_description
    desc = (product or {}).get("ITEM_DESC", "")
    codes = [fuzzy.fold(c).replace(" ", "") for c in item_description.model_codes(desc)]
    barcode = str((product or {}).get("BARCODE") or "")
    return {"sources": fuzzy.fold(sources or ""), "codes": [c for c in codes if len(c) >= 4] + ([barcode] if barcode else [])}


def _is_from_this_product(line, own) -> bool:
    folded = fuzzy.fold(str(line or ""))
    if len(folded) >= 20 and folded[:60] in own["sources"]:
        return True
    compact = folded.replace(" ", "")
    return any(code in compact for code in own["codes"])


def is_good_example(attribute, note, template) -> bool:
    """A country of origin example must show the origin wording ('Made in Japan'), never a shop
    name ('Alba Philippines (Official Store)'): a bad example teaches the model the same mistake."""
    if normalize_text(attribute) == "country of origin" and normalize_text(template.get("name", "")) != "wine":
        return bool(rules.ORIGIN_WORDING.search(str(note or "")))
    return True


def is_good_example_pair(attribute, note, value, template) -> bool:
    """is_good_example + the value itself: a 'finish' that is a colour / the numerals is a bad example."""
    if "finish" in normalize_text(attribute).split() and is_not_a_finish(value):
        return False
    column = next((c for c in template.get("columns", []) if c["attribute"] == attribute), None)
    wanted = client_values.choices(template.get("name", ""), column) if column else []
    if wanted and value not in wanted:
        return False                    # an example teaches the wording: only the client's ('Sunray Dial')
    return is_good_example(attribute, note, template)


def learn_examples(cache, template, values):
    """Remember correct answers (page facts and checked model answers) as examples for this template."""
    if not cache:
        return
    key = "tplex|" + template["name"]
    saved = cache.get_llm(key) or {}
    changed = False
    column_at = {c["index"]: c for c in template["columns"]}
    for index, value in values.items():
        column = column_at.get(int(index))
        if not column or value.get("method") not in ("page", "llm-local", "llm-groq") or not value.get("note"):
            continue
        if normalize_text(column["attribute"]) in ("product marketing", "tasting notes"):
            continue                                            # long texts make poor examples
        if not is_good_example_pair(column["attribute"], value["note"], value["value"], template):
            continue
        pairs = saved.setdefault(column["attribute"], [])
        pair = [value["note"][:120], value["value"][:60]]
        if pair not in pairs and len(pairs) < 3:
            pairs.append(pair)
            changed = True
    if changed:
        cache.put_llm(key, saved)


# ---------------------------------------------------------------- the whole model step
def fill_empty_columns_with_models(product, template, pages, result, cache=None, providers=("local", "groq"),
                                   ask=None, only=None):
    """Ask the models (in order) for the columns still empty in result['values'].
    only = column indexes to ask (the template search asks just the cells still empty); None = all.
    `ask` = {'local': fn, 'groq': fn} replaces the real calls (tests)."""
    ask = ask or {"local": model_providers.ask_local, "groq": model_providers.ask_groq,
                  "gemini": model_providers.ask_gemini}
    values = result["values"]
    notes = result.setdefault("notes", [])
    learn_examples(cache, template, values)                      # page facts found by the rules
    with usage_ledger.for_products([product]):                  # the token / cost log: this product's calls
        for provider in providers:
            columns = [c for c in columns_to_ask(template, provider)
                       if c["index"] not in values and model_providers.may_answer(provider, c)
                       and (only is None or c["index"] in only)]
            if not columns:
                break
            if not _ask_one_provider(product, template, pages, values, notes, cache, provider, columns, ask):
                break
    learn_examples(cache, template, values)                      # checked model answers
    result["missing"] = [c for c in required_columns(template) if c["index"] not in values]
    return result


def _ask_one_provider(product, template, pages, values, notes, cache, provider, columns, ask) -> bool:
    """One model: its fields in the calls it can handle (llm_profiles.batches - the small local model
    gets a few fields at a time, Groq / Gemini all in one). False = nothing to read: stop asking."""
    if int(llm_profiles.profile(provider).get("chunk_chars") or 0):
        return _ask_in_chunks(product, template, pages, values, notes, cache, provider, columns, ask)
    calls = llm_profiles.batches(columns, provider)
    if len(calls) > 1:
        log.info("    %s: %d field(s) in %d calls of at most %d", provider, len(columns), len(calls),
                 llm_profiles.profile(provider)["fields_per_call"])
    for number, batch in enumerate(calls, 1):
        label = f"{provider} call {number}/{len(calls)}" if len(calls) > 1 else provider
        status = _ask_one_call(product, template, pages, values, notes, cache, provider, batch, ask, label)
        if status == "no sources" and number == 1:
            return False                                  # no page of this product to read at all
        if status == "failed":
            break                                         # model down / timed out: skip its other batches
    return True


def _ask_one_call(product, template, pages, values, notes, cache, provider, columns, ask, label="",
                  sources=None) -> str:
    """One question to one model: 'asked', 'failed', 'no sources' or 'nothing to ask'.
    sources = numbered lines already made (one chunk of source_chunks); None = made here."""
    local = provider == "local"
    settings = llm_profiles.profile(provider)
    if sources is None:
        sources = source_text(product, pages, settings["source_chars"], columns, cache,
                              max_facts=settings["facts_per_page"], translate=None if local else ask.get("groq"),
                              only_field_lines=bool(settings.get("only_field_lines")),
                              all_lines=bool(settings.get("all_lines")),
                              description_chars=settings.get("description_chars"))
    if not sources:
        notes.append(f"{provider}: no page of this product to read - model not asked")
        return "no sources"
    all_columns = columns
    # tokens: Groq/Gemini are asked an OPTIONAL column only when the page text mentions it (a Candy
    # prompt went from ~11,000 to ~1,200 tokens), and a prompt never exceeds TEMPLATE_PROMPT_MAX_TOKENS.
    # The local model keeps its short built-in prompt; with the prompt folder it gets short definitions too.
    prompt_template = None if local else template
    folder = prompt_folder.is_used_by(provider)                    # the user's data/prompt/ texts
    if not local:
        if config.TEMPLATE_ASK_ONLY_MENTIONED and nothing_the_pages_can_fill(columns, sources):
            notes.append(f"{provider}: the pages name none of the asked fields - model not asked")
            return "nothing to ask"
        columns = columns_the_pages_mention(columns, sources)
    examples = examples_for(cache, template, columns, settings["examples"], sources, product)
    columns = fit_token_budget(product, columns, sources, examples, prompt_template, settings.get("prompt_max_tokens"),
                               folder)
    if not columns:
        return "nothing to ask"
    examples = examples_for(cache, template, columns, settings["examples"], sources, product)
    prompt = (build_local_prompt(product, columns, sources, examples, template if folder else None) if local
              else build_prompt(product, columns, sources, examples, template=prompt_template, folder=folder))
    save_sources_file(product, label or provider, sources, cache)
    answer, provider, columns, prompt, key = _saved_answer(product, template, cache, provider, columns, all_columns,
                                                           sources, prompt, prompt_template, folder)
    fresh = answer is None
    if fresh:
        answer, provider, key = _ask_model(product, template, notes, provider, columns, sources, prompt, ask, key)
        if answer is None:
            return "failed"                               # this model failed: the next one may still answer
        if cache:
            cache.put_llm(key, answer)
    _check_answers(product, template, values, notes, provider, columns, sources, prompt, answer, fresh)
    return "asked"


def _ask_in_chunks(product, template, pages, values, notes, cache, provider, columns, ask) -> bool:
    """The small local model reads ALL the cached sources of the product, one chunk at a time
    (source_chunks), and is asked in each chunk only the still-empty fields the chunk names
    (fields_per_call at a time), at most max_calls calls per product. False = nothing to read."""
    settings = llm_profiles.profile(provider)
    chunks = source_chunks(product, pages, int(settings["chunk_chars"]), cache)
    if not chunks:
        notes.append(f"{provider}: no page of this product to read - model not asked")
        return False
    started, calls, limit = time.time(), 0, int(settings.get("max_calls") or 0)
    for number, chunk in enumerate(chunks, 1):
        left = [c for c in columns if c["index"] not in values]
        if not left:
            break
        for batch in llm_profiles.batches(columns_the_chunk_names(left, chunk), provider):
            batch = [c for c in batch if c["index"] not in values]
            if not batch:
                continue
            if limit and calls >= limit:
                notes.append(f"{provider}: stopped after {calls} calls (max_calls)")
                log.info("    %s: %d calls - limit reached", provider, calls)
                return True
            status = _ask_one_call(product, template, pages, values, notes, cache, provider, batch, ask,
                                   f"{provider} part {number}/{len(chunks)}", sources=chunk)
            calls += 1
            if status == "failed":
                return True                               # model down / timed out
    filled = len([c for c in columns if c["index"] in values])
    log.info("    %s: %d chunk(s), %d call(s), %d of %d field(s) filled, %.0f s",
             provider, len(chunks), calls, filled, len(columns), time.time() - started)
    return True


def source_chunks(product, pages, chunk_chars, cache=None) -> list:
    """ALL the source lines of this product's pages - every fact and the whole description, nothing
    filtered by field - split into chunks of at most chunk_chars characters, so a small model with a
    short context still reads everything, one chunk at a time. Each chunk is numbered from [1] and
    every page part in it starts with that page's 'site | title' line. Lines repeated on several
    pages are given once."""
    seen, parts = set(), []                    # parts: [(url, title line, [lines])]
    for page in _pages_of_this_product(product, pages, cache):
        url = page.get("url", "")
        site = urlparse(url).netloc.removeprefix("www.")
        lines = []
        for label, value in page["facts"]:
            line = f"{label}: {cut_text(value, 200)}"
            if line.lower() not in seen and not is_shop_sentence(line):
                seen.add(line.lower())
                lines.append(line)
        description = marketing_text(page["description"]) or ("" if is_shop_text(page["description"])
                                                               else page["description"])
        for sentence in description_lines(description, lines):
            if sentence.lower() not in seen:
                seen.add(sentence.lower())
                lines.append(sentence)
        if lines:
            parts.append((url, f"{site} | {cut_text(page['title'], 100)}", lines))
    chunks, current, size = [], [], 0
    for url, title, lines in parts:
        head = True
        for line in lines:
            line = cut_text(line, max(60, chunk_chars - len(title) - 20))
            extra = len(line) + 8 + (len(title) + 8 if head else 0)
            if current and size + extra > chunk_chars:
                chunks.append(current)
                current, size, head = [], 0, True
                extra = len(line) + len(title) + 16
            if head:
                current.append((url, title))
                head = False
            current.append((url, line))
            size += extra
    if current:
        chunks.append(current)
    return [_numbered_chunk(chunk) for chunk in chunks]


def _numbered_chunk(chunk) -> str:
    """'[1] site | title\n[2] Label: value ...' and the page of every line (for page_of_answer)."""
    text = "\n".join(f"[{n}] {line}" for n, (_url, line) in enumerate(chunk, 1))
    key = hashlib.sha1(text.encode("utf-8", "ignore")).hexdigest()
    _page_of_line[key] = {n: url for n, (url, _line) in enumerate(chunk, 1)}
    _original_of_line[key] = {}
    return text


def columns_the_chunk_names(columns, chunk) -> list:
    """The columns a chunk can answer: it names one of the column's words ('dial', 'strap', 'clasp')
    or one of its allowed values ('Sunray', 'Deployment Clasp'). The others are not asked of this
    chunk - each call costs ~15 s on the local model."""
    text = " " + fuzzy.fold(chunk) + " "
    out = []
    for column in columns:
        words = {w for w in _wanted_words([column]) if len(w) > 3} - GENERIC_WORDS
        labels = [fuzzy.fold(x) for x in allowed_labels(column) if len(str(x)) > 3]
        if any(f" {w}" in text for w in words) or any(f" {x} " in text for x in labels):
            out.append(column)
    return out


def save_sources_file(product, provider, sources, cache=None):
    """The numbered lines a model reads, readable next to the product's info record:
    cache/product_info/<KEY>.sources.txt (the latest call of each model, page of every line)."""
    try:
        key = str(product.get("_KEY") or product.get("BARCODE") or "").strip()
        if not key or cache is None or not hasattr(cache, "info_path"):
            return
        path = cache.info_path(key, ".sources.txt")
        path.parent.mkdir(parents=True, exist_ok=True)
        pages = _page_of_line.get(hashlib.sha1(sources.encode("utf-8", "ignore")).hexdigest(), {})
        lines = [f"# {product.get('ITEM_DESC', '')} | model: {provider} | {time.strftime('%Y-%m-%d %H:%M')}"]
        for number, line in enumerate(sources.splitlines(), 1):
            lines.append(f"{line}    <- {pages.get(number, '')}")
        previous = path.read_text(encoding="utf-8") if path.exists() else ""
        if f"model: {provider} |" in previous:          # keep only the latest call of this model
            blocks = [b for b in previous.split("\n\n") if b.strip() and f"model: {provider} |" not in b]
            previous = "\n\n".join(blocks)
        path.write_text((previous + "\n\n" if previous.strip() else "") + "\n".join(lines) + "\n", encoding="utf-8")
    except OSError as e:
        log.debug("sources file not written: %s", e)


def _folder_key_prompt(product, columns, sources, template, provider) -> str:
    """The question as the saved-answer key sees it when the user's prompt folder is used: the field
    definitions, the knowledge lines and the system prompt are in it, so editing a data/prompt/ file
    asks the model again (answers to the old prompts are not reused)."""
    return (build_prompt(product, columns, sources, [], template=template, folder=True)
            + "\nSYSTEM:" + llm_profiles.system_prompt(provider))


def _saved_answer(product, template, cache, provider, columns, all_columns, sources, prompt, prompt_template,
                  folder=False):
    """A saved answer to this question (or to the same question before the token filters), else None.
    The key leaves out the learned examples: they grow as other products are filled, and the same
    product + same page text must not cost a second model call (free limits)."""
    model = model_providers.model_name("local") if provider == "local" else config.GROQ_MODEL
    version = prompt_files.prompt_version(template)
    if folder:
        key = saved_answer_key(provider, model, _folder_key_prompt(product, columns, sources, template, provider),
                               version)
        return (cache.get_llm(key) if cache else None), provider, columns, prompt, key
    key = saved_answer_key(provider, model, build_prompt(product, columns, sources, []), version)
    answer = cache.get_llm(key) if cache else None
    if answer is None and cache and columns != all_columns:
        # an answer saved for the bigger question (before the filter) is used, never paid again
        answer = cache.get_llm(saved_answer_key(provider, model, build_prompt(product, all_columns, sources, []),
                                                version))
        if answer is not None:
            columns = all_columns                         # and the log shows that question, as it was asked
            prompt = build_prompt(product, columns, sources, examples_for(cache, template, columns),
                                  template=prompt_template)
    if answer is None and cache and version <= 1:         # answers saved before the examples left the key
        old_key = saved_answer_key(provider, model, build_prompt(product, columns, sources,
                                                                 examples_for(cache, template, columns)))
        answer = cache.get_llm(old_key)
        if answer is not None:
            cache.put_llm(key, answer)
    backup = config.TEMPLATE_LLM_FALLBACK.get(provider)
    if answer is None and backup and cache:               # answered by the backup in an earlier run
        answer = cache.get_llm(saved_answer_key(backup, model_providers.model_name(backup),
                                                build_prompt(product, columns, sources, []), version))
        if answer is not None:
            provider = backup
    return answer, provider, columns, prompt, key


def _ask_model(product, template, notes, provider, columns, sources, prompt, ask, key):
    """Ask the model; on failure the same one request goes to its backup (Groq used up -> Gemini),
    never both. Returns (answer or None, provider that answered, key to save the answer under)."""
    model_providers.last_usage = {}
    started = time.time()
    backup = config.TEMPLATE_LLM_FALLBACK.get(provider)
    try:
        answer = ask[provider](prompt, columns)
    except Exception as e:
        notes.append(f"{provider}: {e}"[:200])
        log.warning("    %s model failed: %s", provider, e)
        if not backup or backup not in ask:
            return None, provider, key
        provider = backup
        key = saved_answer_key(backup, model_providers.model_name(backup), build_prompt(product, columns, sources, []),
                               prompt_files.prompt_version(template))
        try:
            answer = ask[provider](prompt, columns)
        except Exception as e2:
            notes.append(f"{provider}: {e2}"[:200])
            log.warning("    %s model failed too: %s", provider, e2)
            return None, provider, key
    log.info("    %s model answered in %.0f s (%d field(s) asked)", provider, time.time() - started, len(columns))
    return answer, provider, key


def answer_fields(answer, columns) -> dict:
    """{field: answer} from a model's JSON. Asked for {"fields": {...}}, Groq sometimes leaves the
    wrapper out ({"Dial Color": {...}}) - about half the calls on 2026-12-06; both shapes are read,
    so a paid, correct answer is never thrown away. Keys are matched loosely: Groq also writes
    'country_of_origin' / 'Strap color' for 'country of origin' / 'Strap Color' (40-watch test)."""
    if isinstance(answer, list):                 # Gemini sometimes wraps the object in a list: [{...}]
        merged = {}
        for part in answer:
            if isinstance(part, dict):
                merged.update(part)
        answer = merged
    if not isinstance(answer, dict):
        return {}
    given = answer["fields"] if isinstance(answer.get("fields"), dict) else answer
    by_key = {_folded_key(k): v for k, v in given.items()}
    found = {}
    for column in columns:
        name = column["attribute"]
        if name in given:
            found[name] = field_answer(given[name])            # the shape: answer_models.FieldAnswer
        elif _folded_key(name) in by_key:
            found[name] = field_answer(by_key[_folded_key(name)])
    return found


def _folded_key(key) -> str:
    """'country_of_origin' / 'Country Of Origin' / 'country-of-origin' -> 'country of origin'."""
    return " ".join(re.sub(r"[^a-z0-9]+", " ", str(key).lower()).split())


def _check_answers(product, template, values, notes, provider, columns, sources, prompt, answer, fresh):
    """Keep each answer that passes the checks; log the prompt and every verdict."""
    fields = answer_fields(answer, columns)
    if fresh:
        answered_by = model_providers.last_answered_by if provider != "local" else f"local {model_providers.model_name('local')}"
    else:
        answered_by = f"{provider} (saved answer)"
    checks = []
    for column in columns:
        column_answer = fields.get(column["attribute"])
        before = set(values)
        why = accept_answer(column, template, column_answer, sources, f"llm-{provider}", values)
        if not why:                                     # the template file's extra rules: only stricter
            value = column_answer.get("value", "") if isinstance(column_answer, dict) else column_answer
            extra = prompt_files.extra_check(template, column, value, "")
            if extra:
                for index in set(values) - before:
                    values.pop(index, None)
                why = extra
        checks.append((column["attribute"], column_answer, "USED" if not why else
                       ("empty (not stated)" if why == "no value" else f"NOT USED: {why}")))
        if why and why != "no value":
            notes.append(f"{provider} {column['attribute']}: not used ({why})")
        elif not why:
            url = page_of_answer(sources, column_answer)            # evidence: the page the quoted line is from
            original = original_of_answer(sources, column_answer)  # a translated line: keep its original
            for index in set(values) - before:
                values[index]["by"] = answered_by
                if url:
                    values[index]["source"] = url
                if original:              # the page's own words first, so QC sees what the page says
                    values[index]["note"] = (f"PAGE: {original[:250]} | TRANSLATED: "
                                             f"{values[index].get('note', '')}")[:500]
    prompt_log.log_prompt(product, template, provider, answered_by, prompt, answer, checks,
                          model_providers.last_usage if fresh else {})
