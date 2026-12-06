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
from template_filling import model_providers, prompt_files, prompt_log, translate_sources
from template_filling.answer_checks import accept_answer, is_not_a_finish, numbered_source_lines
from template_filling.page_facts import (read_page_facts_cached, why_page_is_not_this_product,
                                         why_record_is_not_this_product)
from template_filling.template_file import allowed_labels, normalize_text, required_columns
from template_filling.text_checks import is_shop_text, marketing_text
from template_filling.value_matching import SKIPPED_COLUMN_KINDS, column_synonyms, columns_to_fill

log = logging.getLogger(__name__)

GENERIC_WORDS = {"value", "unit", "type", "product", "other", "others", "with", "from", "details", "information",
                 "features", "feature"}
_page_of_line = {}      # sha1(source text) -> {line number: page URL}, so every answer names its page
_original_of_line = {}  # sha1(source text) -> {line number: the line before it was translated}


# ---------------------------------------------------------------- 1. which columns
def columns_to_ask(template, provider="groq") -> list:
    """Columns a model may be asked for. With a template prompt file: the built-in choice below, minus
    columns the file marks auto / rules / never, plus (for Groq / Gemini) columns marked 'model' by hand.
    A generated file marks exactly the built-in choice 'model', so nothing changes until someone edits it."""
    columns = _built_in_columns_to_ask(template, provider)
    if not prompt_files.load_prompt_file(template.get("name", "")):
        return columns
    columns = [c for c in columns if prompt_files.fill_mode(template, c) in (None, "model")]
    if provider != "local":
        have = {c["index"] for c in columns}
        columns += [c for c in template["columns"] if c["index"] not in have
                    and prompt_files.fill_mode(template, c) == "model" and c["kind"] not in SKIPPED_COLUMN_KINDS]
    return columns


def _built_in_columns_to_ask(template, provider="groq") -> list:
    """The compulsory columns, then the optional ones.
    Groq (TEMPLATE_LLM_ASK_ALL): EVERY optional column rules may fill (columns_to_fill), in the same
    one call per product, except TEMPLATE_LLM_NEVER_ASK (extra long marketing texts).
    Local model: up to TEMPLATE_LLM_OPTIONAL_MAX optional ones named in TEMPLATE_LLM_OPTIONAL."""
    columns = [c for c in required_columns(template) if c["kind"] not in SKIPPED_COLUMN_KINDS
               and normalize_text(c["attribute"]) not in rules.COLUMNS_NEVER_ASKED]
    if provider != "local" and config.TEMPLATE_LLM_ASK_ALL:
        never = re.compile(rules.TEMPLATE_LLM_NEVER_ASK, re.I)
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
    out = []
    for column in columns:
        if column["required"]:
            out.append(column)
            continue
        synonyms = column_synonyms(column)
        words = {w for s in synonyms for w in re.findall(r"[a-z]{4,}", s)} - GENERIC_WORDS
        short = {w for s in synonyms for w in re.findall(r"[a-z0-9]{2,3}", s)
                 if w not in ("and", "the", "for", "per", "of", "in")}      # SPF, ABV, USB, 4G: whole word only
        if any(f" {w}" in text for w in words) \
                or any(re.search(rf"(?<![a-z0-9]){w}(?![a-z0-9])", text) for w in short) \
                or any(f" {fuzzy.fold(s)} " in text for s in synonyms if len(s) > 3):
            out.append(column)
    return out


# ---------------------------------------------------------------- 2. what the model reads
def _wanted_words(columns) -> set:
    """Words that make a page fact relevant to the empty columns ('dial', 'finish', 'case', 'shape' ...)."""
    words = set()
    for column in columns:
        for synonym in column_synonyms(column):
            words |= {w for w in synonym.split() if len(w) > 2 and w not in ("value", "unit", "the", "and")}
    return words


def source_text(product, pages, limit, columns=(), cache=None, max_facts=None, translate=None) -> str:
    """The text the model reads - kept small for free API limits: per page that is THIS product only
    the facts whose label is about an empty column, a short description (long only when the
    marketing text is wanted), the title, and the site name (not the whole URL). Lines repeated on
    several pages are given once. Every line is numbered ('[7] Alcohol: 13.5%') so an answer can
    point at the line that states it. translate = the model call that translates non-English lines."""
    wanted = _wanted_words(columns) if columns else set()
    marketing = any(normalize_text(c["attribute"]) == "product marketing" for c in columns)
    origin = any(normalize_text(c["attribute"]) == "country of origin" for c in columns)
    description_chars = config.TEMPLATE_LLM_DESC_CHARS_MARKETING if marketing else config.TEMPLATE_LLM_DESC_CHARS
    blocks, seen, url_of_line, title_lines = [], set(), {}, set()
    for page in _pages_of_this_product(product, pages, cache):
        url = page.get("url", "")
        lines = []
        for label, value in page["facts"]:
            folded = normalize_text(label)
            useful = (not wanted or any(w in folded for w in wanted)
                      or (origin and any(w in folded for w in ("made", "origin", "country"))))
            line = f"- {label}: {value[:120]}"
            if useful and line.lower() not in seen:
                seen.add(line.lower())
                lines.append(line)
        lines = lines[:max_facts or config.TEMPLATE_LLM_MAX_FACTS]
        description = marketing_text(page["description"]) or ("" if is_shop_text(page["description"])
                                                               else page["description"])
        description = description[:description_chars]
        if description.lower() in seen:
            description = ""
        seen.add(description.lower())
        if not lines and not description:
            continue
        site = urlparse(url).netloc.removeprefix("www.")
        start = len(blocks)
        title_lines.add(len(blocks))
        blocks.append(f"{site} | {page['title'][:100]}")
        blocks += [line[2:] for line in lines]                        # '- Label: value' -> 'Label: value'
        # the description one sentence per line, so a line can be pointed at
        blocks += [x.strip() for x in re.split(r"(?<=[.!?])\s+", description) if len(x.strip()) > 3]
        for j in range(start, len(blocks)):
            url_of_line[j + 1] = url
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
    """Info-collector records (checked again), or (url, html) pages checked and parsed here."""
    records = []
    for page in pages:
        if isinstance(page, dict):
            if not why_record_is_not_this_product(product, page):
                records.append(page)
        elif not why_page_is_not_this_product(product, page[1], page[0]):
            records.append(read_page_facts_cached(page[0], page[1], cache))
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
def field_spec(column, template=None) -> dict:
    """Name, allowed labels and the instruction of one field. With `template`, the instruction and the
    labels offered come from that template's own prompt file (data/template_prompts/<Template>.py)."""
    spec = {"name": column["attribute"], "kind": column["kind"]}
    labels = allowed_labels(column)
    if template is not None:
        labels = prompt_files.model_labels(template, column) or labels
    if column["kind"] == "code" and labels and len(labels) <= config.TEMPLATE_LLM_MAX_CHOICES:
        spec["one_of"] = labels
    guidance = prompt_files.model_instruction(template, column) if template is not None else None
    if guidance is None:                                # no prompt file: the built-in guidance
        guidance = rules.TEMPLATE_FIELD_GUIDANCE.get(normalize_text(column["attribute"]))
    if guidance:
        spec["guidance"] = guidance
    return spec


def build_prompt(product, columns, sources, examples=(), *, template=None) -> str:
    """A short prompt (free API limits): rules in four lines, one line per field, and a few examples
    of correct answers for this template (from earlier products).
    NOTE: the exact text is part of the saved-answer key - changing it asks every model again."""
    lines = []
    for column in columns:
        spec = field_spec(column, template)
        extra = (" (Yes/No)" if spec.get("one_of") and sorted(spec["one_of"]) == ["No", "Yes"] else
                 f" one of: {'|'.join(spec['one_of'])}" if spec.get("one_of") else "")
        extra += f" ({spec['guidance']})" if spec.get("guidance") else ""
        lines.append(f"- {spec['name']}{extra}")
    shown = ""
    if examples:
        shown = "EXAMPLES (other products):\n" + "\n".join(
            f'- line "{line[:90]}" -> {field}: {value[:40]}' for field, line, value in examples) + "\n"
    return (
        "Fill these fields for THIS product from SOURCES only; no outside knowledge. Not stated -> value \"\".\n"
        "line = the number [n] of the source line that states the value. 'one of' -> that exact value.\n"
        "Numbers with their unit as written (42 mm, 100 ml).\n"
        f"PRODUCT: {product.get('ITEM_DESC', '')}\nFIELDS:\n" + "\n".join(lines) + "\n" + shown +
        f"SOURCES:\n{sources}\n"
        'JSON: {"fields":{"<field>":{"value":"","line":0}}}')


def fit_token_budget(product, columns, sources, examples, template) -> list:
    """Drop optional columns (last first) until the prompt is within TEMPLATE_PROMPT_MAX_TOKENS
    (about 4 characters per token). Compulsory columns are never dropped."""
    limit = int(config.TEMPLATE_PROMPT_MAX_TOKENS or 0)
    if not limit:
        return columns
    columns = list(columns)
    while len(build_prompt(product, columns, sources, examples, template=template)) // 4 > limit:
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
def examples_for(cache, template, columns, n=4) -> list:
    """Up to one correct answer per asked field from earlier products of this template."""
    if not cache:
        return []
    saved = cache.get_llm("tplex|" + template["name"]) or {}
    out = []
    for column in columns:
        good = [x for x in saved.get(column["attribute"], [])
                if is_good_example_pair(column["attribute"], x[0], x[1], template)][:1]
        for line, value in good:
            out.append((column["attribute"], line, value))
    return out[:n]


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
    """One model's question and answer. False = stop asking further models (nothing to read / ask)."""
    local = provider == "local"
    sources = source_text(product, pages, config.TEMPLATE_LLM_LOCAL_CHARS if local else config.TEMPLATE_LLM_GROQ_CHARS,
                          columns, cache, max_facts=None if local else config.TEMPLATE_LLM_GROQ_MAX_FACTS,
                          translate=ask.get("groq"))
    if not sources:
        notes.append(f"{provider}: no page of this product to read - model not asked")
        return False
    all_columns = columns
    # tokens: Groq/Gemini are asked an OPTIONAL column only when the page text mentions it (a Candy
    # prompt went from ~11,000 to ~1,200 tokens), and a prompt never exceeds TEMPLATE_PROMPT_MAX_TOKENS.
    # The local model keeps its short built-in prompt (compulsory columns, no per-template notes).
    prompt_template = None if local else template
    if not local:
        columns = columns_the_pages_mention(columns, sources)
    columns = fit_token_budget(product, columns, sources, examples_for(cache, template, columns), prompt_template)
    if not columns:
        return False
    prompt = build_prompt(product, columns, sources, examples_for(cache, template, columns), template=prompt_template)
    answer, provider, columns, prompt, key = _saved_answer(product, template, cache, provider, columns, all_columns,
                                                           sources, prompt, prompt_template)
    fresh = answer is None
    if fresh:
        answer, provider, key = _ask_model(product, template, notes, provider, columns, sources, prompt, ask, key)
        if answer is None:
            return True                                   # this model failed: the next one may still answer
        if cache:
            cache.put_llm(key, answer)
    _check_answers(product, template, values, notes, provider, columns, sources, prompt, answer, fresh)
    return True


def _saved_answer(product, template, cache, provider, columns, all_columns, sources, prompt, prompt_template):
    """A saved answer to this question (or to the same question before the token filters), else None.
    The key leaves out the learned examples: they grow as other products are filled, and the same
    product + same page text must not cost a second model call (free limits)."""
    model = model_providers.model_name("local") if provider == "local" else config.GROQ_MODEL
    version = prompt_files.prompt_version(template)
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


def _check_answers(product, template, values, notes, provider, columns, sources, prompt, answer, fresh):
    """Keep each answer that passes the checks; log the prompt and every verdict."""
    fields = (answer or {}).get("fields") or {}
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
