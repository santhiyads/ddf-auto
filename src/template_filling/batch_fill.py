"""One Gemini call for a GROUP of products (TEMPLATE_LLM "...,gemini-batch").

Product by product the run fills what rules (and the local model) can, and searches Ecosia / Google
for columns no page names. What is still empty is NOT asked per product: the products wait in a
queue, and every TEMPLATE_BATCH_SIZE products ONE Gemini call answers all their missing fields.

    queue = BatchQueue(cache, on_done=write_files)   the run: add(result) per product, flush() at the end
    fill_in_batches(results, cache)                  a list of products at once (fill_templates.py)

One call:
    1. question_of()        per product: its empty fields + its numbered source lines (same filters as
                            a single Groq call: fill_by_model.source_text) - None when nothing to ask
    2. saved answer?        a product asked before with the same lines costs nothing (cache, own key)
    3. groups()             TEMPLATE_BATCH_SIZE products, at most TEMPLATE_BATCH_MAX_CHARS of sources
    4. build_batch_prompt() the fields once per template, then one block per product with its own
                            lines [1], [2] ...: 'PRODUCT 3 ... MISSING: ... SOURCES: ...'
    5. check                each product's answer against ITS OWN lines only (answer_checks, as always):
                            a line of another product never proves anything
    6. failed?              Gemini down / quota / broken JSON / product missing in the answer:
                            those products ask TEMPLATE_BATCH_FALLBACK (Groq) one by one

Every call is logged: output/logs/prompts/<run>/batch_<n>__gemini.txt (+ one file per product)."""
import json
import logging
import time
from datetime import datetime

import config
import fuzzy
from template_filling import llm_profiles, model_providers, prompt_files, prompt_folder, prompt_log, usage_ledger
from template_filling.fill_by_model import (_check_answers, build_prompt, columns_the_pages_mention, columns_to_ask,
                                            field_lines, fill_empty_columns_with_models, fit_token_budget,
                                            learn_examples, saved_answer_key, source_text)
from template_filling.answer_checks import numbered_source_lines
from template_filling.fill_product import product_pages
from template_filling.template_file import read_template, required_columns

log = logging.getLogger(__name__)

# the answer's shape, enforced by Gemini (responseSchema): without it Gemini sometimes gave bare values
# without their line (40-watch re-fill, 2026-12-06) - and a value without its line can't be checked
# Short keys (p / n / a / f / v / l) and only the fields a line states: the answer is mostly output
# tokens, and empty answers were half of it (delivered-watch run, 2026-12-06).
ANSWER_SCHEMA = {
    "type": "OBJECT", "required": ["p"],
    "properties": {"p": {"type": "ARRAY", "items": {
        "type": "OBJECT", "required": ["n", "a"],
        "properties": {"n": {"type": "INTEGER"},
                       "a": {"type": "ARRAY", "items": {
                           "type": "OBJECT", "required": ["f", "v", "l"],
                           "properties": {"f": {"type": "STRING"}, "v": {"type": "STRING"},
                                          "l": {"type": "INTEGER"}}}}}}}}}
BATCH_FORMAT = "2"                # part of each saved answer's key: a new answer shape asks again
PROFILE = "gemini_batch"          # config.LLM_PROFILES entry (sizes, answer tokens, timeout, system prompt)
PROVIDER = "gemini"               # written as method 'llm-gemini' in the review
_batch_number = {"n": 0}


# ---------------------------------------------------------------- 1. what one product needs
def question_of(result, cache, translate=None):
    """{'result', 'product', 'template', 'columns', 'sources', 'prompt', 'key'} of a filled product
    whose empty fields a page may answer; None when there is nothing to ask."""
    if result.get("models_read") and not result.get("unread_pages"):
        return None            # the per-product model already read every page of it (nothing new to read)
    product = result["product"]
    template = read_template(product["DDF_TEMPLATE"])
    values = result["values"]
    columns = [c for c in columns_to_ask(template, PROVIDER) if c["index"] not in values]
    if not columns:
        return None
    settings = llm_profiles.profile(PROFILE)
    pages = product_pages(product, cache)
    sources = source_text(product, pages, settings["source_chars"], columns, cache,
                          max_facts=settings["facts_per_page"], translate=translate,
                          only_field_lines=bool(settings.get("only_field_lines")))
    if not sources:
        return None
    columns = fit_token_budget(product, columns_the_pages_mention(columns, sources), sources, [], template)
    if not columns:
        return None
    model = llm_profiles.profile(PROFILE).get("model") or config.GEMINI_MODEL
    folder = prompt_folder.is_used_by(PROFILE)          # the user's field definitions + knowledge lines
    prompt = build_prompt(product, columns, sources, [], template=template, folder=folder)
    # with the folder its texts and the system prompt are in the key: editing them asks again
    key_text = (prompt + "\nSYSTEM:" + llm_profiles.system_prompt(PROFILE) if folder
                else build_prompt(product, columns, sources, []))
    key = saved_answer_key(f"gemini-batch-{BATCH_FORMAT}", model, key_text, prompt_files.prompt_version(template))
    return {"result": result, "product": product, "template": template, "columns": columns, "sources": sources,
            "prompt": prompt, "key": key}


# ---------------------------------------------------------------- 3. groups, 4. the prompt
def groups(questions) -> list:
    """The questions split into calls: TEMPLATE_BATCH_SIZE products, TEMPLATE_BATCH_MAX_CHARS sources."""
    out, current, chars = [], [], 0
    for q in questions:
        if current and (len(current) >= config.TEMPLATE_BATCH_SIZE
                        or chars + len(q["sources"]) > config.TEMPLATE_BATCH_MAX_CHARS):
            out.append(current)
            current, chars = [], 0
        current.append(q)
        chars += len(q["sources"])
    if current:
        out.append(current)
    return out


def build_batch_prompt(questions) -> str:
    """The fields once per template, then one block per product with its own numbered lines."""
    parts = ["Fill the MISSING fields of every PRODUCT from that product's own SOURCES only; no outside "
             "knowledge. A field no line states is left out.\nl = the number [n] of the line in THAT product's "
             "SOURCES. 'one of' -> that exact value. Numbers with their unit as written (42 mm, 100 ml)."]
    templates = {}
    for q in questions:
        columns = templates.setdefault(q["template"]["name"], (q["template"], {}))[1]
        columns.update({c["index"]: c for c in q["columns"]})
    for name, (template, columns) in templates.items():
        parts.append(f"FIELDS ({name}):\n" + "\n".join(field_lines([columns[i] for i in sorted(columns)], template)))
    for number, q in enumerate(questions, 1):
        parts.append(f"=== PRODUCT {number} ({q['template']['name']}): {q['product'].get('ITEM_DESC', '')}\n"
                     f"MISSING: {' | '.join(c['attribute'] for c in q['columns'])}\nSOURCES:\n{q['sources']}")
    parts.append('Answer ONLY the fields a line of THAT product states: f = field, v = value, l = its line '
                 'number in THAT product\'s SOURCES (a value without its line is thrown away), n = product number.\n'
                 'JSON: {"p":[{"n":1,"a":[{"f":"Dial Color","v":"Blue","l":4},{"f":"Gender","v":"Women\'s","l":2}]},'
                 '{"n":2,"a":[...]}]}')
    return "\n\n".join(parts)


def answer_of_product(answer, number):
    """The part of a batch answer for product `number` ({'<field>': {...}}), None when it is missing."""
    if not isinstance(answer, dict):
        return None
    if isinstance(answer.get("p"), list):  # the short shape: {"p": [{"n": 1, "a": [{f, v, l}]}]}
        found = next((x for x in answer["p"] if isinstance(x, dict) and str(x.get("n")) == str(number)), None)
        if found is None:
            return {}                      # left out = no line of it states a missing field
        return {a.get("f", ""): {"value": a.get("v", ""), "line": a.get("l", 0)}
                for a in found.get("a") or [] if isinstance(a, dict) and a.get("f")}
    products = answer.get("products", answer)
    if isinstance(products, list) and any(isinstance(x, dict) and "answers" in x for x in products):
        found = next((x for x in products if isinstance(x, dict) and str(x.get("product")) == str(number)), None)
        if found is None:                  # the schema shape: [{"product": 1, "answers": [{field, value, line}]}]
            return None
        return {a.get("field", ""): {"value": a.get("value", ""), "line": a.get("line", 0)}
                for a in found.get("answers") or [] if isinstance(a, dict) and a.get("field")}
    if isinstance(products, list):
        part = products[number - 1] if 0 < number <= len(products) else None
    elif isinstance(products, dict):
        part = next((products[k] for k in (str(number), f"PRODUCT {number}", f"product {number}", number)
                     if k in products), None)
    else:
        part = None
    return part if isinstance(part, dict) else None


# ---------------------------------------------------------------- 5. check one product's answer
def with_lines(answer, sources) -> dict:
    """Gemini sometimes answers a bare value ('Dial Color': 'Blue') without its line: the line is the
    first of THIS product's lines that states the value (the quote check then proves it or not)."""
    lines = numbered_source_lines(sources)
    out = {}
    for field, given in (answer or {}).items():
        if isinstance(given, dict) or given in (None, ""):
            out[field] = given
            continue
        value = str(given).strip()
        line = next((n for n, text in lines.items() if fuzzy.fold(value) and fuzzy.fold(value) in fuzzy.fold(text)), 0)
        out[field] = {"value": value, "line": line}
    return out


def check(q, answer, fresh, answered_by, cache=None):
    """Keep the answers of one product that its own lines prove (same checks as a single call)."""
    result = q["result"]
    answer = with_lines(answer, q["sources"])
    model_providers.last_answered_by = answered_by
    model_providers.last_usage = {}                       # the tokens are in the batch log
    _check_answers(q["product"], q["template"], result["values"], result.setdefault("notes", []), PROVIDER,
                   q["columns"], q["sources"], q["prompt"], answer, fresh)
    learn_examples(cache, q["template"], result["values"])      # correct answers teach later prompts
    result["missing"] = [c for c in required_columns(q["template"]) if c["index"] not in result["values"]]


# ---------------------------------------------------------------- the whole step
def fill_in_batches(results, cache, ask=None) -> dict:
    """Ask the products' empty fields in groups; the results are updated in place.
    Returns {'asked': products asked, 'calls': Gemini calls, 'saved': saved answers, 'fallback': n}."""
    ask = ask or {"gemini": model_providers.ask_gemini, "groq": model_providers.ask_groq}
    translate = ask.get("groq") if config.TRANSLATE_SOURCES else None
    stats = {"asked": 0, "calls": 0, "saved": 0, "fallback": 0}
    questions = []
    for result in results:
        if result.get("_batch_done"):                      # asked already in this run (the run's queue)
            continue
        result["_batch_done"] = True
        q = question_of(result, cache, translate)
        if q is None:
            continue
        saved = cache.get_llm(q["key"]) if cache else None
        if saved is not None:                              # asked before with the same lines: free
            check(q, saved, False, f"{PROVIDER} batch (saved answer)", cache)
            stats["saved"] += 1
        else:
            questions.append(q)
    left = []
    for group in groups(questions):
        left += _ask_group_or_halves(group, cache, ask, stats)
    for q in left:                                         # Gemini could not answer these
        _fallback(q, cache, ask, stats)
    stats.pop("_last_error", None)
    return stats


def _ask_group_or_halves(group, cache, ask, stats) -> list:
    """Ask a group; when its answer is cut off or broken (40-watch re-fill: thinking tokens filled the
    answer's limit), ask each half once more - smaller answers - before any fallback."""
    left = _ask_group(group, cache, ask, stats)
    if len(left) == len(group) and len(group) >= 4 and stats.get("_last_error", "").find("JSON") >= 0:
        half = len(group) // 2
        log.info("  Gemini batch: answer cut off - asking the %d product(s) in two halves", len(group))
        left = _ask_group(group[:half], cache, ask, stats) + _ask_group(group[half:], cache, ask, stats)
    return left


def _ask_group(group, cache, ask, stats) -> list:
    """One Gemini call for a group; returns the questions it did not answer."""
    _batch_number["n"] += 1
    number = _batch_number["n"]
    prompt = build_batch_prompt(group)
    columns = list({c["index"]: c for q in group for c in q["columns"]}.values())
    started, answer, error = time.time(), None, ""
    model_providers.last_usage = {}
    stats["_last_error"] = ""
    try:
        # the token log splits this call's cost by each product's share of the prompt
        with usage_ledger.for_products([q["product"] for q in group], [len(q["sources"]) + 1 for q in group]):
            answer = ask["gemini"](prompt, columns, PROFILE, schema=ANSWER_SCHEMA)
        stats["calls"] += 1
    except Exception as e:                                 # quota / busy / broken JSON
        error = f"{type(e).__name__}: {e}"[:300]
        stats["_last_error"] = error
        log.warning("  Gemini batch %d failed (%s) - %d product(s) go to the fallback", number, error, len(group))
    usage, answered_by = dict(model_providers.last_usage or {}), model_providers.last_answered_by
    log.info("  Gemini batch %d: %d product(s), %d field(s), %.0f s, %s in + %s out tokens", number, len(group),
             sum(len(q["columns"]) for q in group), time.time() - started, usage.get("in", "?"), usage.get("out", "?"))
    _log_batch(number, group, prompt, answer, usage, error)
    left = []
    for i, q in enumerate(group, 1):
        part = answer_of_product(answer, i) if answer is not None else None
        if part is None:
            left.append(q)
            continue
        if cache:
            cache.put_llm(q["key"], part)                  # saved per product: a re-run asks only new ones
        try:
            check(q, part, True, f"{answered_by or PROVIDER} batch {number}", cache)
            stats["asked"] += 1
        except Exception as e:                             # one odd answer never stops the others
            log.warning("  Gemini batch %d: answer of %s not usable (%s)", number, q["product"].get("_KEY"), e)
            left.append(q)
    return left


def _fallback(q, cache, ask, stats):
    """A product Gemini did not answer: one call of TEMPLATE_BATCH_FALLBACK (or left for the next run)."""
    provider = config.TEMPLATE_BATCH_FALLBACK
    if not provider or provider not in ask:
        q["result"].setdefault("notes", []).append("Gemini batch failed - asked again in the next run")
        return
    pages = product_pages(q["product"], cache)
    fill_empty_columns_with_models(q["product"], q["template"], pages, q["result"], cache, [provider], ask=ask)
    stats["fallback"] += 1


def _log_batch(number, group, prompt, answer, usage, error):
    """output/logs/prompts/<run>/batch_<n>__gemini.txt: the products, the prompt, the answer, the tokens."""
    if not config.TEMPLATE_PROMPT_LOG:
        return
    try:
        path = prompt_log.prompt_log_folder() / f"batch_{number:03d}__gemini.txt"
        lines = [f"===== BATCH {number} | {datetime.now():%Y-%m-%d %H:%M:%S} | "
                 f"{usage.get('in', '?')} in + {usage.get('out', '?')} out tokens"
                 + (f" | FAILED: {error}" if error else ""),
                 "===== PRODUCTS"] + [f"  {i}. {q['product'].get('_KEY', '')} {q['product'].get('ITEM_DESC', '')}"
                                      for i, q in enumerate(group, 1)]
        lines += [f"===== SYSTEM   {llm_profiles.system_prompt(PROFILE)}",
                  f"===== SETTINGS {prompt_log.settings_line(PROFILE)}",
                  "===== PROMPT", prompt, "===== ANSWER", json.dumps(answer, ensure_ascii=False, indent=1)]
        path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    except Exception as e:                                 # the log never stops the filling
        log.warning("  batch log not written: %s", e)


# ---------------------------------------------------------------- the run's queue
class BatchQueue:
    """Products wait here until TEMPLATE_BATCH_SIZE of them are ready, then one call fills them.
    on_done(results) runs after each call (the run writes the template files)."""

    def __init__(self, cache, on_done=None, ask=None, providers=None):
        self.cache, self.on_done, self.ask = cache, on_done, ask
        if providers is None:
            providers = [x.strip() for x in config.TEMPLATE_LLM.split(",") if x.strip()]
        self.providers = providers
        self.waiting = []

    def add(self, result):
        self.waiting.append(result)
        if len(self.waiting) >= config.TEMPLATE_BATCH_SIZE:
            self.flush()

    def flush(self):
        if not self.waiting:
            return
        results, self.waiting = self.waiting, []
        from template_filling.fill_product import finish_group
        try:
            finish_group(results, self.cache, self.providers, self.ask)
        except Exception as e:                             # never lose the rules' values
            log.warning("  group step (Gemini batch / online answers) failed: %s", e)
        if self.on_done:
            self.on_done(results)
