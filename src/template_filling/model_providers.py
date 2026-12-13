"""The model calls of template filling: local Ollama, Groq, Gemini - and their API keys.

Every ask_*(prompt, columns) returns the model's JSON answer {'fields': {column: {'value', 'line'}}}.
API keys come from .env, recognised by their value (gsk_... = Groq, AIza... / AQ.... = Gemini), whatever
their name. A key at its daily limit or refused is set aside for the run and the next key is used.

Run state (read by fill_by_model.py and the run summary):
    last_usage      tokens of the last fresh call {'in', 'out'} (for the prompt log)
    last_answered_by 'groq key 2' / 'gemini key 1': who gave the last fresh answer
    groq_tokens / gemini_tokens   tokens this run (what the free limits count)"""
import json
import logging
import os
import re
import time
from pathlib import Path

import requests

import config
from template_filling import usage_ledger
from template_filling.template_file import normalize_text

log = logging.getLogger(__name__)

# system prompts: data/prompt/common/ (template_filling/llm_profiles.py)
GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"
GEMINI_URL = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"

last_usage = {}
last_answered_by = ""
groq_calls = 0
groq_tokens = {"prompt": 0, "completion": 0, "calls": 0}
groq_stopped_why = ""          # set when every Groq key is used up: no more Groq calls this run
dead_groq_keys = {}            # key -> why it is not used any more this run (daily limit / invalid)
calls_per_groq_key = {}
gemini_calls = 0
gemini_tokens = {"prompt": 0, "completion": 0, "calls": 0}
dead_gemini_keys = {}


def reset_run():
    """A new run in the same process (the web app): call counters, used-up keys and the 'Groq stopped'
    reason start again (a key at its daily limit yesterday is tried again today)."""
    global groq_calls, groq_stopped_why, gemini_calls, last_answered_by
    groq_calls = gemini_calls = 0
    groq_stopped_why = last_answered_by = ""
    for state in (groq_tokens, gemini_tokens):
        state.update(prompt=0, completion=0, calls=0)
    for state in (dead_groq_keys, calls_per_groq_key, dead_gemini_keys, last_usage):
        state.clear()
    usage_ledger.reset_run()


def model_name(provider) -> str:
    """The model a provider uses ('local' -> the Ollama model)."""
    from template_filling.llm_profiles import profile
    if provider in config.LLM_PROFILES and profile(provider).get("model"):
        return profile(provider)["model"]
    return {"local": config.TEMPLATE_LLM_LOCAL_MODEL or config.OLLAMA_MODEL,
            "groq": config.GROQ_MODEL, "gemini": config.GEMINI_MODEL}.get(provider, provider)


# ---------------------------------------------------------------- local Ollama
def ask_local(prompt, columns):
    """Ollama, answer forced into the JSON shape (and the allowed values of small code lists)."""
    global last_usage
    from template_filling.fill_by_model import field_spec
    properties = {}
    for column in columns:
        spec = field_spec(column)
        value = {"type": "string"}
        if spec.get("one_of"):
            value["enum"] = spec["one_of"] + [""]
        properties[column["attribute"]] = {"type": "object",
                                           # line FIRST: the small model picks the line, then copies its value
                                           "properties": {"line": {"type": "integer"}, "value": value},
                                           "required": ["line", "value"]}
    schema = {"type": "object", "properties": {"fields": {"type": "object", "properties": properties,
                                                          "required": list(properties)}}, "required": ["fields"]}
    from template_filling.llm_profiles import profile, system_prompt
    settings = profile("local")
    payload = {"model": model_name("local"), "stream": False, "format": schema,
               "keep_alive": config.OLLAMA_KEEP_ALIVE,
               "options": {"temperature": settings["temperature"], "num_ctx": settings["num_ctx"],
                           "num_predict": settings["max_answer_tokens"]},
               "messages": [{"role": "system", "content": system_prompt("local")},
                            {"role": "user", "content": prompt}]}
    server = config.TEMPLATE_LLM_LOCAL_URL or config.OLLAMA_URL
    r = requests.post(f"{server.rstrip('/')}/api/chat", json=payload, timeout=settings["timeout"])
    r.raise_for_status()
    data = r.json()
    last_usage = {"in": data.get("prompt_eval_count", ""), "out": data.get("eval_count", "")}
    usage_ledger.record("local", model_name("local"), "ollama", False, data.get("prompt_eval_count") or 0, 0,
                        data.get("eval_count") or 0, seconds=(data.get("total_duration") or 0) / 1e9)
    return json.loads(data["message"]["content"])


# ---------------------------------------------------------------- API keys (.env)
def _env_values() -> list:
    """Every value in .env (in the file's order, any name), then the environment's."""
    from dotenv import dotenv_values
    values = [str(v or "").strip().strip('"').strip("'")
              for v in dotenv_values(Path(config.BASE_DIR) / ".env").values()]
    values += [str(v).strip() for v in os.environ.values()]
    return values


def groq_keys() -> list:
    """Every Groq key in .env, in the order written - recognised by its value (gsk_...), whatever
    its name (GROQ_API_KEY, GROQ_API_KEY_2, key2, groq_3 ...)."""
    keys = []
    for value in _env_values():
        if value.startswith("gsk_") and len(value) > 20 and value not in keys:
            keys.append(value)
    return keys


def gemini_keys() -> list:
    """Every Google (Gemini) API key in .env - recognised by its value (AIza... or the newer AQ....),
    whatever its name (GEMINI_API_KEY, gkey1 ...) - in GEMINI_KEY_ORDER: the free keys first and the paid
    key (GEMINI_PAID_KEY_NAMES) when they are used up, or the paid key first / only."""
    keys = []
    for value in _env_values():
        if value.startswith(("AIza", "AQ.")) and len(value) > 30 and value not in keys:
            keys.append(value)
    paid = paid_gemini_keys()
    free = [k for k in keys if k not in paid]
    order = config.GEMINI_KEY_ORDER
    return paid if order == "paid_only" else (paid + free if order == "paid_first" else free + paid)


def paid_gemini_keys() -> list:
    """The paid Google key(s): the .env values named in GEMINI_PAID_KEY_NAMES (their cost is counted
    against PAID_SPEND_LIMIT_INR)."""
    from dotenv import dotenv_values
    named = {k.lower(): v for k, v in dotenv_values(Path(config.BASE_DIR) / ".env").items()}
    named.update({k.lower(): v for k, v in os.environ.items()})      # Windows writes environment names in capitals
    values = [str(named.get(n.lower()) or "").strip().strip('"').strip("'") for n in config.GEMINI_PAID_KEY_NAMES]
    # a key never holds a space: 'API Key: AQ.Ab8...' copied with its label from Google's page -> the key
    # (2026-12-11: the label made Google refuse the paid key)
    values = [v.split()[-1] if v.split() else "" for v in values]
    return [v for v in dict.fromkeys(values) if v]


def gemini_key_label(key, keys=None) -> str:
    """'gemini paid' / 'gemini free 2' - what the logs show instead of the key."""
    if key in paid_gemini_keys():
        return "gemini paid"
    free = [k for k in (keys or gemini_keys()) if k not in paid_gemini_keys()]
    return f"gemini free {free.index(key) + 1}" if key in free else "gemini key ?"


def _working_groq_key() -> str:
    """The first key that still works this run ('' = none left)."""
    return next((k for k in groq_keys() if k not in dead_groq_keys), "")


def _groq_key_number(key) -> int:
    keys = groq_keys()
    return keys.index(key) + 1 if key in keys else 0


# ---------------------------------------------------------------- Groq
def ask_groq(prompt, columns, system=None):
    """Groq chat completion (OpenAI-compatible), JSON answer. Waits and retries on 429 (per-minute
    limit). A key at its DAILY limit, or refused as invalid, is set aside and the next key in .env
    is used; Groq stops for the run only when every key is used up.
    system: another system prompt (the marketing writer); None = the Groq profile's."""
    global groq_calls, groq_stopped_why, last_answered_by, last_usage
    if groq_stopped_why:
        raise RuntimeError(groq_stopped_why)
    if not groq_keys():
        raise RuntimeError("no GROQ_API_KEY in .env")
    budget = config.GROQ_MAX_CALLS_PER_RUN * max(1, len(groq_keys()))
    if groq_calls >= budget:
        raise RuntimeError(f"Groq budget reached ({groq_calls} calls this run, GROQ_MAX_CALLS_PER_RUN per key)")
    from template_filling.llm_profiles import profile, system_prompt
    settings = profile("groq")
    body = {"model": model_name("groq"), "temperature": settings["temperature"],
            "max_completion_tokens": settings["max_answer_tokens"],
            "response_format": {"type": "json_object"},
            "messages": [{"role": "system", "content": system or system_prompt("groq")},
                         {"role": "user", "content": prompt}]}
    if str(model_name("groq")).startswith("openai/gpt-oss") and settings.get("reasoning"):
        body["reasoning_effort"] = settings["reasoning"]
    waits = 0
    while True:
        key = _working_groq_key()
        if not key:
            groq_stopped_why = (f"all {len(groq_keys())} Groq key(s) used up for today - no more Groq calls this run "
                                "(rerun tomorrow or add a key to .env; answers so far are kept)")
            log.warning("    %s", groq_stopped_why)
            raise RuntimeError(groq_stopped_why)
        groq_calls += 1
        calls_per_groq_key[key] = calls_per_groq_key.get(key, 0) + 1
        r = requests.post(GROQ_URL, json=body, headers={"Authorization": f"Bearer {key}"}, timeout=settings["timeout"])
        if r.status_code == 429:
            message = ""
            try:
                message = r.json().get("error", {}).get("message", "")
            except ValueError:
                pass
            if re.search(r"per day|\bTPD\b|\bRPD\b|daily", message, re.I):
                dead_groq_keys[key] = "daily limit"
                log.warning("    Groq key %d reached its daily limit - next key", _groq_key_number(key))
                continue
            if waits < 2:
                waits += 1
                wait = min(float(r.headers.get("retry-after", 10) or 10), 60)
                log.info("    Groq rate limit (per minute) - waiting %.0f s", wait)
                time.sleep(wait)
                continue
            raise RuntimeError("Groq: still rate limited")
        if r.status_code == 401:
            dead_groq_keys[key] = "invalid"
            log.warning("    Groq key %d refused as invalid - next key (check it in .env)", _groq_key_number(key))
            continue
        r.raise_for_status()
        data = r.json()
        usage = data.get("usage") or {}
        groq_tokens["prompt"] += int(usage.get("prompt_tokens") or 0)
        groq_tokens["completion"] += int(usage.get("completion_tokens") or 0)
        groq_tokens["calls"] += 1
        log.info("    groq tokens: %s in + %s out (%d field(s) asked, key %d)", usage.get("prompt_tokens", "?"),
                 usage.get("completion_tokens", "?"), len(columns), _groq_key_number(key))
        usage_ledger.record("groq", model_name("groq"), f"groq {_groq_key_number(key)}", False,
                            usage.get("prompt_tokens") or 0, groq_cached_tokens(usage),
                            usage.get("completion_tokens") or 0,
                            (usage.get("completion_tokens_details") or {}).get("reasoning_tokens") or 0,
                            seconds=_elapsed(r))
        last_answered_by = f"groq key {_groq_key_number(key)}"
        last_usage = {"in": usage.get("prompt_tokens", ""), "out": usage.get("completion_tokens", "")}
        return json.loads(data["choices"][0]["message"]["content"])


def _elapsed(response) -> float:
    """Seconds the request took (0 for a test's fake response)."""
    try:
        return response.elapsed.total_seconds()
    except AttributeError:
        return 0.0


def groq_cached_tokens(usage) -> int:
    """Prompt tokens Groq served from its cache (usage.prompt_tokens_details.cached_tokens), 0 when absent."""
    return int((usage.get("prompt_tokens_details") or {}).get("cached_tokens") or 0)


# ---------------------------------------------------------------- Gemini (Groq's backup)
def gemini_models(own=None) -> list:
    """The models to try in order. A profile naming its own model (per product: flash-lite) falls back to
    GEMINI_MODELS_BACKUP only, never to the thinking GEMINI_MODEL: on 2026-12-10 that one took 1515 s for
    10 watches and its thinking cut an answer off (MAX_TOKENS)."""
    if own:
        return list(dict.fromkeys([own] + [m for m in config.GEMINI_MODELS_BACKUP if m != config.GEMINI_MODEL]))
    return list(dict.fromkeys([config.GEMINI_MODEL] + config.GEMINI_MODELS_BACKUP))


def refuse_if_groq_only():
    """config.GROQ_ONLY (tests, user 2026-12-13): no Gemini request at all - the caller's Groq fallback answers."""
    if config.GROQ_ONLY:
        raise RuntimeError("Gemini is off (config.GROQ_ONLY: Groq only for tests)")


def ask_gemini(prompt, columns, profile_name="gemini", schema=None, system=None):
    """Google Gemini (generateContent, JSON answer) - the backup when Groq is used up or fails
    (TEMPLATE_LLM_FALLBACK). A key at its daily quota or refused is set aside; the next key is used."""
    global gemini_calls, last_answered_by, last_usage
    refuse_if_groq_only()
    keys = gemini_keys()
    if not keys:
        raise RuntimeError("no GEMINI_API_KEY in .env")
    budget = config.GEMINI_MAX_CALLS_PER_RUN * len(keys)
    if gemini_calls >= budget:
        raise RuntimeError(f"Gemini budget reached ({gemini_calls} calls this run, GEMINI_MAX_CALLS_PER_RUN per key)")
    from template_filling.llm_profiles import profile, system_prompt
    settings = profile(profile_name)                 # "gemini_batch": a group of products in one call
    models = gemini_models(settings.get("model"))
    model = models[0]
    body = {"systemInstruction": {"parts": [{"text": system if system is not None else system_prompt(profile_name)}]},
            "contents": [{"role": "user", "parts": [{"text": prompt}]}],
            "generationConfig": {"temperature": settings["temperature"], "responseMimeType": "application/json",
                                 "maxOutputTokens": settings["max_answer_tokens"]}}
    if schema:                  # the answer's shape is enforced (value + line for every field)
        body["generationConfig"]["responseSchema"] = schema
    waits = 0
    while True:
        key = next((k for k in keys if k not in dead_gemini_keys), "")
        if not key:
            why = "; ".join(sorted(set(dead_gemini_keys.values())))
            raise RuntimeError(f"all {len(keys)} Gemini key(s) used up for today ({why})")
        paid = key in paid_gemini_keys()
        if paid:                    # the hard limit: checked BEFORE the request, nothing is sent past it
            try:
                usage_ledger.check_budget(model, len(json.dumps(body)), settings["max_answer_tokens"])
            except usage_ledger.BudgetReached as e:
                dead_gemini_keys[key] = "paid limit reached"
                usage_ledger.warn_once(str(e))
                continue
        gemini_calls += 1
        try:
            r = requests.post(GEMINI_URL.format(model=model), json=body, headers={"x-goog-api-key": key},
                              timeout=settings["timeout"])
        except requests.RequestException as e:
            r = None
            why = f"no answer ({type(e).__name__})"
        if r is None or r.status_code in (500, 503, 504):
            # the model is busy ('high demand') or did not answer: the next model in GEMINI_MODELS_BACKUP
            why = why if r is None else f"busy (HTTP {r.status_code})"
            following = models.index(model) + 1
            if following >= len(models):
                raise RuntimeError(f"Gemini: every model {why} - try later")
            log.info("    Gemini %s %s - trying %s", model, why, models[following])
            model = models[following]
            continue
        if r.status_code == 429:
            if re.search(r"per ?day|daily|PerDay", r.text, re.I) or waits >= 2:
                dead_gemini_keys[key] = "quota"
                log.warning("    Gemini key %d at its quota - next key", keys.index(key) + 1)
                continue
            waits += 1
            wait = min(float(r.headers.get("retry-after", 20) or 20), 60)
            log.info("    Gemini rate limit (per minute) - waiting %.0f s", wait)
            time.sleep(wait)
            continue
        if r.status_code in (400, 401, 403) and re.search(r"API key|PERMISSION|API_KEY", r.text, re.I):
            dead_gemini_keys[key] = "invalid"
            log.warning("    Gemini key %d refused (check it in .env) - next key", keys.index(key) + 1)
            continue
        if r.status_code == 404:
            raise RuntimeError(f"Gemini model '{model}' not found - set GEMINI_MODEL in config.py")
        r.raise_for_status()
        data = r.json()
        usage = data.get("usageMetadata") or {}
        gemini_tokens["prompt"] += int(usage.get("promptTokenCount") or 0)
        gemini_tokens["completion"] += int(usage.get("candidatesTokenCount") or 0)
        gemini_tokens["calls"] += 1
        candidate = (data.get("candidates") or [{}])[0]
        finish = candidate.get("finishReason", "")
        log.info("    gemini tokens: %s in + %s out + %s thinking (%d field(s) asked, key %d, %s, %s)",
                 usage.get("promptTokenCount", "?"), usage.get("candidatesTokenCount", "?"),
                 usage.get("thoughtsTokenCount", 0), len(columns), keys.index(key) + 1, model, finish or "-")
        last_answered_by = f"gemini key {keys.index(key) + 1}"
        last_usage = {"in": usage.get("promptTokenCount", ""), "out": usage.get("candidatesTokenCount", "")}
        record_gemini(model, key, keys, usage, _elapsed(r), finish)
        parts = (candidate.get("content") or {}).get("parts") or []
        text = re.sub(r"^```(?:json)?\s*|\s*```$", "", "".join(p.get("text", "") for p in parts).strip())
        try:
            return json.loads(text or "{}")
        except ValueError:
            # cut off (MAX_TOKENS: thinking counts against the answer's limit) or broken: the caller decides
            raise ValueError(f"Gemini answer is not complete JSON (finish {finish or '?'}, "
                             f"{len(text)} characters, {usage.get('thoughtsTokenCount', 0)} thinking tokens)")


def record_gemini(model, key, keys, usage, seconds, finish="", searches=0, provider="gemini"):
    """The token / cost log of one Gemini answer (usageMetadata): tool-use prompt tokens count as input,
    thinking tokens as output (usage_ledger prices them)."""
    tokens_in = int(usage.get("promptTokenCount") or 0) + int(usage.get("toolUsePromptTokenCount") or 0)
    usage_ledger.record(provider, model, gemini_key_label(key, keys), key in paid_gemini_keys(), tokens_in,
                        int(usage.get("cachedContentTokenCount") or 0), int(usage.get("candidatesTokenCount") or 0),
                        int(usage.get("thoughtsTokenCount") or 0), searches, seconds, finish)


def may_answer(provider, column) -> bool:
    """Local (small model): choice lists, numbers and short facts; long free text only for Groq / Gemini."""
    import temporary_rules as rules
    if provider != "local":
        return True
    if normalize_text(column["attribute"]) in [normalize_text(x) for x in rules.TEMPLATE_LLM_GROQ_ONLY]:
        return False
    return not (column["kind"] == "code" and len(column.get("codes") or {}) > config.TEMPLATE_LLM_MAX_CHOICES
                and normalize_text(column["attribute"]) != "country of origin")


def log_run_totals():
    """One line per provider used this run: calls and tokens."""
    if groq_tokens["calls"]:
        total = groq_tokens["prompt"] + groq_tokens["completion"]
        log.info("Groq this run: %d call(s), %d tokens in + %d out (%.0f per call)", groq_tokens["calls"],
                 groq_tokens["prompt"], groq_tokens["completion"], total / groq_tokens["calls"])
    if gemini_tokens["calls"]:
        log.info("Gemini this run: %d call(s), %d tokens in + %d out", gemini_tokens["calls"],
                 gemini_tokens["prompt"], gemini_tokens["completion"])
    usage_ledger.write_run_totals()
