"""Fill the compulsory template columns that rules could not fill - with a model reading the saved
facts of the product's own pages. Local Ollama first, then Groq (paid) for what is still missing.

What the model gets: our description, and for every page that is THIS product (template_fill.page_ok)
its 'Label: value' facts and description text, trimmed. Never raw HTML, never pages of other
products. Asked only for the columns still empty, with the allowed values of coded columns.

What is kept (checked in Python, not trusted from the model):
  - a coded column: the answer must be one of the column's labels (template code sheet)
  - a number + unit column: digits and a unit that the column allows
  - every answer must come with a quote, and the quote must really be in the source text
    (accents / case / spacing ignored) - this blocks invented values
  - country of origin and marketing text only from a quote (never from 'brand knowledge')
Every answer is cached (cache.sqlite, llm_checks), so a rerun costs nothing."""
import hashlib
import os
import json
import logging
import re
import time
from pathlib import Path

import requests

import config
import fuzzy
import template_fill as F
import template_reader as T

log = logging.getLogger(__name__)
_groq_calls = 0
_last_usage = {}       # tokens of the last fresh call: {'in': n, 'out': n} (for the prompt log)
_last_by = ""          # 'groq key 2' / 'gemini key 1' / 'local qwen2.5:3b': who gave the last fresh answer
_groq_tokens = {"prompt": 0, "completion": 0, "calls": 0}   # this run: what the free limits count
_groq_off = ""          # set when Groq's daily (free) limit is used up: no more calls this run


# ---------------------------------------------------------------- what the model reads
def page_facts_cached(url, html, cache=None) -> dict:
    """page_facts of a page, kept as a small record in the cache (a few KB instead of the page's
    hundreds of KB), so the model step never parses the big HTML again."""
    key = "facts|" + hashlib.sha1(url.encode("utf-8", "ignore")).hexdigest()
    got = cache.get_llm(key) if cache else None
    if got is None:
        got = F.page_facts(html, url)
        if cache:
            cache.put_llm(key, got)
    return got


def _wanted_words(cols) -> set:
    """Words that make a page fact relevant to the empty columns ('dial', 'finish', 'case', 'shape' ...)."""
    words = set()
    for c in cols:
        for syn in F._synonyms(c):
            words |= {w for w in syn.split() if len(w) > 2 and w not in ("value", "unit", "the", "and")}
    return words


def source_text(p, pages, limit, cols=(), cache=None, max_facts=None) -> str:
    """The text the model reads - kept small for free API limits: per page that is THIS product only
    the facts whose label is about an empty column, a short description (long only when the
    marketing text is wanted), the title, and the site name (not the whole URL). Lines repeated on
    several pages are given once."""
    from urllib.parse import urlparse
    wanted = _wanted_words(cols) if cols else set()
    marketing = any(T.norm(c["attribute"]) == "product marketing" for c in cols)
    origin = any(T.norm(c["attribute"]) == "country of origin" for c in cols)
    desc_len = getattr(config, "TEMPLATE_LLM_DESC_CHARS_MARKETING" if marketing else "TEMPLATE_LLM_DESC_CHARS",
                       900 if marketing else 350)
    blocks, seen = [], set()
    line_urls = {}
    records = []
    for pg in pages:                     # info-collector records, or (url, html) checked and parsed here
        if isinstance(pg, dict):
            if not F.record_ok(p, pg):
                records.append(pg)
        elif not F.page_ok(p, pg[1], pg[0]):
            records.append(page_facts_cached(pg[0], pg[1], cache))
    for pf in records:
        url = pf.get("url", "")
        lines = []
        for k, v in pf["facts"]:
            nk = T.norm(k)
            useful = (not wanted or any(w in nk for w in wanted)
                      or (origin and any(w in nk for w in ("made", "origin", "country"))))
            line = f"- {k}: {v[:120]}"
            if useful and line.lower() not in seen:
                seen.add(line.lower())
                lines.append(line)
        lines = lines[:max_facts or getattr(config, "TEMPLATE_LLM_MAX_FACTS", 15)]
        desc = F.marketing_text(pf["description"]) or ("" if F.is_shop_text(pf["description"])
                                                         else pf["description"])
        desc = desc[:desc_len]
        if desc.lower() in seen:
            desc = ""
        seen.add(desc.lower())
        if not lines and not desc:
            continue
        site = urlparse(url).netloc.removeprefix("www.")
        start = len(blocks)
        blocks.append(f"{site} | {pf['title'][:100]}")
        blocks += [ln[2:] for ln in lines]                       # '- Label: value' -> 'Label: value'
        # the description one sentence per line, so a line can be pointed at
        blocks += [x.strip() for x in re.split(r"(?<=[.!?])\s+", desc) if len(x.strip()) > 3]
        for j in range(start, len(blocks)):
            line_urls[j + 1] = url
    out, total = [], 0
    for i, ln in enumerate(blocks, 1):
        row = f"[{i}] {ln}"
        if total + len(row) > limit:
            break
        out.append(row)
        total += len(row) + 1
    _LINE_URLS[hashlib.sha1("\n".join(out).encode("utf-8", "ignore")).hexdigest()] = line_urls
    return "\n".join(out)


_LINE_URLS = {}     # sha1(source text) -> {line number: page URL}, so every answer names its page


def line_url(sources, answer) -> str:
    """The page URL of the source line an answer points at (or whose text holds its quote)."""
    urls = _LINE_URLS.get(hashlib.sha1((sources or "").encode("utf-8", "ignore")).hexdigest(), {})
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
        for k, txt in source_lines(sources).items():
            if quote in fuzzy.fold(txt) and k in urls:
                return urls[k]
    return ""


def source_lines(sources) -> dict:
    """{line number: text} of a numbered source text."""
    return {int(m.group(1)): m.group(2) for m in re.finditer(r"^\[(\d+)\] (.*)$", sources or "", re.M)}


def _field_spec(col, tpl=None) -> dict:
    """Name, allowed labels and the instruction of one field. With `tpl`, the instruction and the
    labels offered come from that template's own prompt file (data/template_prompts/<Template>.py)."""
    import template_prompts as TP
    spec = {"name": col["attribute"], "kind": col["kind"]}
    labels = T.labels(col)
    if tpl is not None:
        labels = TP.model_labels(tpl, col) or labels
    if col["kind"] == "code" and labels and len(labels) <= getattr(config, "TEMPLATE_LLM_MAX_CHOICES", 25):
        spec["one_of"] = labels
    guide = TP.ask_text(tpl, col) if tpl is not None else None
    if guide is None:                                   # no prompt file: the notes in config.py
        guide = getattr(config, "TEMPLATE_FIELD_GUIDANCE", {}).get(T.norm(col["attribute"]))
    if guide:
        spec["guidance"] = guide
    return spec


def build_prompt(p, cols, sources, examples=(), *, tpl=None) -> str:
    """A short prompt (free API limits): rules in four lines, one line per field, and a few examples
    of correct answers for this template (from earlier products)."""
    lines = []
    for c in cols:
        spec = _field_spec(c, tpl)
        extra = (" (Yes/No)" if spec.get("one_of") and sorted(spec["one_of"]) == ["No", "Yes"] else
                 f" one of: {'|'.join(spec['one_of'])}" if spec.get("one_of") else "")
        extra += f" ({spec['guidance']})" if spec.get("guidance") else ""
        lines.append(f"- {spec['name']}{extra}")
    ex = ""
    if examples:
        ex = "EXAMPLES (other products):\n" + "\n".join(f'- line "{l[:90]}" -> {f}: {v[:40]}' for f, l, v in examples) + "\n"
    return (
        "Fill these fields for THIS product from SOURCES only; no outside knowledge. Not stated -> value \"\".\n"
        "line = the number [n] of the source line that states the value. 'one of' -> that exact value.\n"
        "Numbers with their unit as written (42 mm, 100 ml).\n"
        f"PRODUCT: {p.get('ITEM_DESC', '')}\nFIELDS:\n" + "\n".join(lines) + "\n" + ex +
        f"SOURCES:\n{sources}\n"
        'JSON: {"fields":{"<field>":{"value":"","line":0}}}')


# ---------------------------------------------------------------- checking an answer
def _in_sources(quote, sources) -> bool:
    q = fuzzy.fold(quote)
    return len(q) >= 3 and q in fuzzy.fold(sources)


_ORIGIN_WORDS = re.compile(r"\bmade in\b|\borigin\b|\bmanufactured in\b|\bproduced in\b|\bproduct of\b|"
                           r"\bcountry\b|\bswiss made\b|\bassembled in\b|\bhergestellt in\b|\bfabriqu[ée] en\b|"
                           r"\bherkunft|\bprovenance\b", re.I)


_PART_WORDS = {"case", "strap", "dial", "bezel", "ring", "band", "bracelet", "crystal", "buckle", "clasp", "lens",
               "frame", "cap", "barrel", "nib", "lining", "sole", "handle"}
_GENERIC_LABELS = {"color", "colour", "material", "materials", "finish", "size", "type", "colors", "colours"}
_PROPS = {"color": "colour", "colour": "colour", "colors": "colour", "colours": "colour", "finish": "finish",
          "material": "material", "materials": "material", "size": "size", "shape": "shape", "width": "size",
          "diameter": "size", "thickness": "thickness"}


def _not_a_finish(value) -> bool:
    """A finish (Sunray, Brushed, Matte, Mother-of-pearl ...) is not a colour or the hour markers."""
    v = T.norm(value)
    if re.search(r"numer|index|indices|marker|hands?\b|arabic|roman", v):
        return True
    colours = {w.lower() for g in getattr(config, "VARIANT_GROUPS", [])[1:2] for w in g}
    colours |= {w.lower() for w in getattr(config, "EXTRA_COLOURS", [])} | {"champagne", "silver", "gold"}
    words = [w for w in v.split() if w not in ("and", "with", "dial")]
    return bool(words) and all(w in colours for w in words)


_NEGATION = re.compile(r"\b(?:no|not|non|without|none|n/a)\b|\bnon-", re.I)


def _yes_no_said(col, label, heard) -> str:
    """'' when the quote states this Yes/No for the column, else why not. Silence is never 'No':
    'No' only when the page says no / not / without about the feature; 'Yes' when it says yes or
    names the feature without a negation. Water Proof needs 'waterproof' (water resistant is not)."""
    attr = T.norm(col["attribute"])
    h = T.norm(heard)
    feature = [w for w in attr.split() if len(w) > 2 and w not in ("display", "type")]
    if attr == "water proof":
        named = bool(re.search(r"\bwater ?-?proof\b", heard, re.I))
    else:
        toks = re.findall(r"[a-z]+", h)
        named = bool(feature) and all(any(t.startswith(w[:7]) or w.startswith(t[:7]) for t in toks if len(t) > 2)
                                      for w in feature)
    neg = bool(_NEGATION.search(heard))
    said_yes = bool(re.search(r"\byes\b", h))
    if label == "Yes":
        if said_yes or (named and not neg):
            return ""
        return f"the quote does not say the product has {col['attribute']}"
    if label == "No":
        if named and (neg or re.search(r":\s*no\b", heard, re.I)):
            return ""
        return f"'No' for {col['attribute']} needs the page to say so (silence is not 'No')"
    return f"'{label}' is not Yes / No"


def accept(col, tpl, answer, sources, method, out) -> str:
    """Write the answer into `out` if it passes the checks; '' when accepted, else why not."""
    value = str((answer or {}).get("value") or "").strip()
    quote = str((answer or {}).get("quote") or "").strip()
    if not value:
        return "no value"
    line = (answer or {}).get("line")
    from_lines = False
    if line not in (None, "", 0, "0"):
        got = []
        for n in (line if isinstance(line, list) else [line]):       # one line, or several ([8, 12])
            try:
                got.append(source_lines(sources).get(int(n), ""))
            except (TypeError, ValueError):
                pass
        got = [g for g in got if g]
        if got:
            quote, from_lines = " ".join(got), True                  # the lines themselves are the quote
    if (not quote or not _in_sources(quote, sources)) and not from_lines and col["kind"] == "text" \
            and len(value) >= 40 and _in_sources(value[:80], sources):
        quote = value               # free text copied word for word from a page: the copy is the proof
    if not quote or not (from_lines or _in_sources(quote, sources)):
        return "quote not found in the sources"
    attr = T.norm(col["attribute"])
    # a 'Label: value' line must be ABOUT this field: 'Case Material: Stainless Steel' is not a strap colour
    m = re.match(r"^\s*([A-Za-z][A-Za-z /&()\-]{1,40}?)\s*:\s*\S", quote)
    if m and attr not in ("product marketing", "country of origin"):
        label_words = {w for w in T.norm(m.group(1)).split() if len(w) > 2}
        field_words = {w for syn in F._synonyms(col) for w in syn.split()
                       if len(w) > 2 and w not in ("value", "unit", "the", "and", "type")}
        if label_words and field_words and not (label_words & field_words):
            return f"the line is about '{m.group(1)}', not {col['attribute']}"
        # 'Case Color' / 'Strap Material' / 'Top Ring Color': a bare 'color:' line could be the dial,
        # the strap or the case - the line must name the part too
        part = [w for w in attr.split() if w in _PART_WORDS]
        if part and not (label_words & set(part)) and label_words <= _GENERIC_LABELS:
            return f"the line '{m.group(1)}' does not say which part ({' '.join(part)})"
        # 'Dial Color: Black' is the colour, not the Dial Finish: the property must be the same
        lp = {_PROPS[w] for w in label_words if w in _PROPS}
        fp = {_PROPS[w] for w in attr.split() if w in _PROPS}
        if lp and fp and not (lp & fp):
            return f"the line gives the {'/'.join(sorted(lp))}, not the {'/'.join(sorted(fp))}"
    if "finish" in attr.split() and _not_a_finish(value):
        return f"'{value}' is a colour / markers, not a finish"
    if attr == "product marketing":
        text = F.marketing_text(quote) or F.marketing_text(value)
        if not text or not _in_sources(text[:60], sources):
            return "marketing text not taken from a source"
        out[col["index"]] = F._val(text, source="sources", method=method, note="quoted")
        return ""
    if attr == "country of origin":
        label, code = F.country_code(col, value)
        if not code:
            return f"'{value}' is not a country in the sheet"
        # the quote must state this country ('Country: France', 'French', 'Pauillac'), not just a place
        said_label, said_code = F.country_code(col, F.country_in_text(quote, col))
        if said_code != code:
            return f"the quote does not say '{label}'"
        # ... AS the origin: 'Alba Philippines (Official Store)' names the shop's country, not where
        # the product was made. A wine's region / appellation line is the origin itself.
        if not _ORIGIN_WORDS.search(quote) and T.norm(tpl.get("name", "")) != "wine":
            return f"the quote names '{label}' but not as the origin (no 'made in' / 'origin')"
        out[col["index"]] = F._val(label, code, "sources", method, note=quote[:120])
        return ""
    if col["kind"] == "code":
        many = bool(col.get("multi"))
        if T.encode(col, value):
            labels = [x.strip() for x in value.split(",")] if many else [value]
        else:
            labels = F._labels_in(value, col, many) or F._labels_in(F.translate(value), col, many)
        if not labels:
            return f"'{value}' is not an allowed value"
        # the quote must state THIS label: 'Parfum Intense' does not prove 'Eau de Parfum Intense'
        heard = f"{quote} {F.translate(quote)}"
        if set(T.labels(col)) == {"Yes", "No"}:
            why = _yes_no_said(col, labels[0], heard)
            if why:
                return why
            out[col["index"]] = F._val(labels[0], T.encode(col, labels[0]), "sources", method, note=quote[:120])
            return ""
        for label in labels:
            if attr == "gender":
                said = F.gender_from_text(heard)
                if not said or said not in T.norm(label).replace("mens", "men").replace("womens", "women"):
                    return f"the quote does not say '{label}'"
            else:
                words = [w for w in T.norm(label).split() if len(w) > 1]
                generic = set(T.norm(col["attribute"]).split()) | set(T.norm(tpl.get("name", "")).split())
                need = [w for w in words if w not in generic] or words      # 'Red Wine' <- 'Wine Type: Red'
                if need and fuzzy.word_share(need, heard) < 1.0:
                    return f"the quote does not say '{label}'"
            if F._body_sense(label, quote):
                return f"'{label}' in the quote is the body ('medium-bodied'), not {col['attribute']}"
        code = T.encode(col, ", ".join(labels)) if many else T.encode(col, labels[0])
        if not code:
            return f"'{value}' is not an allowed value"
        out[col["index"]] = F._val(", ".join(labels), code, "sources", method, note=quote[:120])
        return ""
    if col["kind"] == "number":
        # the number itself must be in the quoted line (13.5 / 13,5), not only somewhere in the answer
        num = re.search(r"\d+(?:[.,]\d+)?", value)
        digits = re.split(r"[.,]", num.group(0)) if num else []
        num_rx = r"(?<![\d.,])" + r"[.,]".join(digits) + r"(?!\d)"
        if not num or not re.search(num_rx, quote):
            return f"the number '{value}' is not in its quote"
        tmp = {}
        if not F._from_text(col, value if re.search(r"[a-zA-Z\"]", value) else f"{value} {quote}", "sources",
                            method, tpl, tmp):
            return f"'{value}' has no number with an allowed unit"
        for k, v in tmp.items():
            v["note"] = quote[:120]
            out[k] = v
        return ""
    if fuzzy.fold(value) not in fuzzy.fold(quote) and fuzzy.word_share(value.split(), quote) < 0.6:
        return "value is not in its quote"
    if F.is_shop_text(value):
        return "the text is about the shop, not the product"
    if not F.latin_text(value):
        return "the text is not in English / Latin letters"
    long_text = attr in [T.norm(x) for x in getattr(config, "TEMPLATE_LLM_GROQ_ONLY", [])]
    if long_text and attr != "ingredients" and not F.prose_ok(value):
        return "not a sentence about the product"
    out[col["index"]] = F._val(value[:1500 if long_text else 200], source="sources", method=method,
                               note=quote[:120])
    return ""


# ---------------------------------------------------------------- the two models
def _model_of(provider) -> str:
    return {"local": getattr(config, "TEMPLATE_LLM_LOCAL_MODEL", None) or config.OLLAMA_MODEL,
            "groq": config.GROQ_MODEL, "gemini": getattr(config, "GEMINI_MODEL", "gemini-2.5-flash")}.get(provider, provider)


def _cache_key(provider, model, prompt, version=1) -> str:
    """Key of a saved model answer. version = the template file's PROMPT_VERSION: 1 gives the key used
    before the prompt files existed (saved answers stay valid); bump it to ask that template again."""
    v = "" if int(version or 1) <= 1 else f"|v{int(version)}"
    return "tpl|" + hashlib.sha1(f"{provider}|{model}|{prompt}{v}".encode("utf-8", "ignore")).hexdigest()


def ask_local(prompt, cols):
    """Ollama, answer forced into the JSON shape (and the allowed values of small code lists)."""
    props = {}
    for c in cols:
        spec = _field_spec(c)
        value = {"type": "string"}
        if spec.get("one_of"):
            value["enum"] = spec["one_of"] + [""]
        props[c["attribute"]] = {"type": "object", "properties": {"value": value, "line": {"type": "integer"}},
                                 "required": ["value", "line"]}
    schema = {"type": "object", "properties": {"fields": {"type": "object", "properties": props,
                                                          "required": list(props)}}, "required": ["fields"]}
    payload = {"model": getattr(config, "TEMPLATE_LLM_LOCAL_MODEL", None) or config.OLLAMA_MODEL,
               "stream": False, "format": schema, "keep_alive": getattr(config, "OLLAMA_KEEP_ALIVE", "30m"),
               "options": {"temperature": 0, "num_ctx": getattr(config, "TEMPLATE_LLM_LOCAL_CTX", 4096),
                           "num_predict": 600},
               "messages": [{"role": "user", "content": prompt}]}
    r = requests.post(f"{config.OLLAMA_URL.rstrip('/')}/api/chat", json=payload,
                      timeout=getattr(config, "TEMPLATE_LLM_LOCAL_TIMEOUT", 240))
    r.raise_for_status()
    data = r.json()
    global _last_usage
    _last_usage = {"in": data.get("prompt_eval_count", ""), "out": data.get("eval_count", "")}
    return json.loads(data["message"]["content"])


_KEY_NAME = re.compile(r"^(?:GROQ_API_KEY(?:_?\d+)?|GROQ_KEY_?\d*|KEY_?\d+)$", re.I)
_dead_keys = {}          # key -> why it is not used any more this run (daily limit / invalid)
_key_calls = {}          # key -> calls made with it this run


def _env_values() -> list:
    """Every value in .env (in the file's order, any name), then the environment's."""
    from dotenv import dotenv_values
    vals = [str(v or "").strip().strip('"').strip("'") for v in dotenv_values(Path(config.BASE_DIR) / ".env").values()]
    vals += [str(v).strip() for v in os.environ.values()]
    return vals


def groq_keys() -> list:
    """Every Groq key in .env, in the order written - recognised by its value (gsk_...), whatever
    its name (GROQ_API_KEY, GROQ_API_KEY_2, key2, groq_3 ...)."""
    out = []
    for v in _env_values():
        if v.startswith("gsk_") and len(v) > 20 and v not in out:
            out.append(v)
    return out


def _groq_key() -> str:
    """The first key that still works this run ('' = none left)."""
    return next((k for k in groq_keys() if k not in _dead_keys), "")


def _key_no(key) -> int:
    keys = groq_keys()
    return keys.index(key) + 1 if key in keys else 0


def ask_groq(prompt, cols):
    """Groq chat completion (OpenAI-compatible), JSON answer. Waits and retries on 429 (per-minute
    limit). A key at its DAILY limit, or refused as invalid, is set aside and the next key in .env
    is used; Groq stops for the run only when every key is used up."""
    global _groq_calls, _groq_off
    if _groq_off:
        raise RuntimeError(_groq_off)
    if not groq_keys():
        raise RuntimeError("no GROQ_API_KEY in .env")
    cap = getattr(config, "GROQ_MAX_CALLS_PER_RUN", 200) * max(1, len(groq_keys()))
    if _groq_calls >= cap:
        raise RuntimeError(f"Groq budget reached ({_groq_calls} calls this run, GROQ_MAX_CALLS_PER_RUN per key)")
    body = {"model": config.GROQ_MODEL, "temperature": 0,
            "max_completion_tokens": getattr(config, "GROQ_MAX_COMPLETION_TOKENS", 4000),
            "response_format": {"type": "json_object"},
            "messages": [{"role": "system", "content": "You extract catalogue data and answer in JSON only."},
                         {"role": "user", "content": prompt}]}
    if str(config.GROQ_MODEL).startswith("openai/gpt-oss"):
        body["reasoning_effort"] = getattr(config, "GROQ_REASONING", "low")
    waits = 0
    while True:
        key = _groq_key()
        if not key:
            _groq_off = (f"all {len(groq_keys())} Groq key(s) used up for today - no more Groq calls this run "
                         "(rerun tomorrow or add a key to .env; answers so far are kept)")
            log.warning("    %s", _groq_off)
            raise RuntimeError(_groq_off)
        _groq_calls += 1
        _key_calls[key] = _key_calls.get(key, 0) + 1
        r = requests.post("https://api.groq.com/openai/v1/chat/completions", json=body,
                          headers={"Authorization": f"Bearer {key}"}, timeout=getattr(config, "GROQ_TIMEOUT", 60))
        if r.status_code == 429:
            msg = ""
            try:
                msg = r.json().get("error", {}).get("message", "")
            except ValueError:
                pass
            if re.search(r"per day|\bTPD\b|\bRPD\b|daily", msg, re.I):
                _dead_keys[key] = "daily limit"
                log.warning("    Groq key %d reached its daily limit - next key", _key_no(key))
                continue
            if waits < 2:
                waits += 1
                wait = min(float(r.headers.get("retry-after", 10) or 10), 60)
                log.info("    Groq rate limit (per minute) - waiting %.0f s", wait)
                time.sleep(wait)
                continue
            raise RuntimeError("Groq: still rate limited")
        if r.status_code == 401:
            _dead_keys[key] = "invalid"
            log.warning("    Groq key %d refused as invalid - next key (check it in .env)", _key_no(key))
            continue
        r.raise_for_status()
        data = r.json()
        use = data.get("usage") or {}
        _groq_tokens["prompt"] += int(use.get("prompt_tokens") or 0)
        _groq_tokens["completion"] += int(use.get("completion_tokens") or 0)
        _groq_tokens["calls"] += 1
        log.info("    groq tokens: %s in + %s out (%d field(s) asked, key %d)", use.get("prompt_tokens", "?"),
                 use.get("completion_tokens", "?"), len(cols), _key_no(key))
        global _last_by, _last_usage
        _last_by = f"groq key {_key_no(key)}"
        _last_usage = {"in": use.get("prompt_tokens", ""), "out": use.get("completion_tokens", "")}
        return json.loads(data["choices"][0]["message"]["content"])


_GEM_KEY_NAME = re.compile(r"^(?:GEMINI_API_KEY(?:_?\d+)?|GOOGLE_API_KEY(?:_?\d+)?)$", re.I)
_gem_dead = {}
_gem_calls = 0
_gem_tokens = {"prompt": 0, "completion": 0, "calls": 0}


def gemini_keys() -> list:
    """Every Google (Gemini) API key in .env, in the order written - recognised by its value
    (AIza... or the newer AQ....), whatever its name (GEMINI_API_KEY, gkey1 ...)."""
    out = []
    for v in _env_values():
        if v.startswith(("AIza", "AQ.")) and len(v) > 30 and v not in out:
            out.append(v)
    return out


def ask_gemini(prompt, cols):
    """Google Gemini (generateContent, JSON answer) - the backup when Groq is used up or fails
    (TEMPLATE_LLM_FALLBACK). A key at its daily quota or refused is set aside; the next key is used."""
    global _gem_calls
    keys = gemini_keys()
    if not keys:
        raise RuntimeError("no GEMINI_API_KEY in .env")
    cap = getattr(config, "GEMINI_MAX_CALLS_PER_RUN", 300) * len(keys)
    if _gem_calls >= cap:
        raise RuntimeError(f"Gemini budget reached ({_gem_calls} calls this run, GEMINI_MAX_CALLS_PER_RUN per key)")
    models = [getattr(config, "GEMINI_MODEL", "gemini-3.8-flash")] + [
        m for m in getattr(config, "GEMINI_MODELS_BACKUP", []) if m != getattr(config, "GEMINI_MODEL", "")]
    model = models[0]
    body = {"systemInstruction": {"parts": [{"text": "You extract catalogue data and answer in JSON only."}]},
            "contents": [{"role": "user", "parts": [{"text": prompt}]}],
            "generationConfig": {"temperature": 0, "responseMimeType": "application/json",
                                 "maxOutputTokens": getattr(config, "GEMINI_MAX_OUTPUT_TOKENS", 4000)}}
    waits = 0
    while True:
        key = next((k for k in keys if k not in _gem_dead), "")
        if not key:
            raise RuntimeError(f"all {len(keys)} Gemini key(s) used up for today")
        _gem_calls += 1
        try:
            r = requests.post(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
                              json=body, headers={"x-goog-api-key": key}, timeout=getattr(config, "GEMINI_TIMEOUT", 90))
        except requests.RequestException as e:
            r = None
            why = f"no answer ({type(e).__name__})"
        if r is None or r.status_code in (500, 503, 504):
            # the model is busy ('high demand') or did not answer: the next model in GEMINI_MODELS_BACKUP
            why = why if r is None else f"busy (HTTP {r.status_code})"
            nxt = models.index(model) + 1
            if nxt >= len(models):
                raise RuntimeError(f"Gemini: every model {why} - try later")
            log.info("    Gemini %s %s - trying %s", model, why, models[nxt])
            model = models[nxt]
            continue
        if r.status_code == 429:
            if re.search(r"per ?day|daily|PerDay", r.text, re.I) or waits >= 2:
                _gem_dead[key] = "quota"
                log.warning("    Gemini key %d at its quota - next key", keys.index(key) + 1)
                continue
            waits += 1
            wait = min(float(r.headers.get("retry-after", 20) or 20), 60)
            log.info("    Gemini rate limit (per minute) - waiting %.0f s", wait)
            time.sleep(wait)
            continue
        if r.status_code in (400, 401, 403) and re.search(r"API key|PERMISSION|API_KEY", r.text, re.I):
            _gem_dead[key] = "invalid"
            log.warning("    Gemini key %d refused (check it in .env) - next key", keys.index(key) + 1)
            continue
        if r.status_code == 404:
            raise RuntimeError(f"Gemini model '{model}' not found - set GEMINI_MODEL in config.py")
        r.raise_for_status()
        data = r.json()
        use = data.get("usageMetadata") or {}
        _gem_tokens["prompt"] += int(use.get("promptTokenCount") or 0)
        _gem_tokens["completion"] += int(use.get("candidatesTokenCount") or 0)
        _gem_tokens["calls"] += 1
        log.info("    gemini tokens: %s in + %s out (%d field(s) asked, key %d)", use.get("promptTokenCount", "?"),
                 use.get("candidatesTokenCount", "?"), len(cols), keys.index(key) + 1)
        global _last_by, _last_usage
        _last_by = f"gemini key {keys.index(key) + 1}"
        _last_usage = {"in": use.get("promptTokenCount", ""), "out": use.get("candidatesTokenCount", "")}
        text = "".join(pt.get("text", "") for pt in
                       (((data.get("candidates") or [{}])[0].get("content") or {}).get("parts") or []))
        text = re.sub(r"^```(?:json)?\s*|\s*```$", "", text.strip())
        return json.loads(text or "{}")


def _for_provider(provider, col) -> bool:
    """Local (small model): choice lists and numbers and short facts; long free text only for Groq."""
    if provider != "local":
        return True
    if T.norm(col["attribute"]) in [T.norm(x) for x in getattr(config, "TEMPLATE_LLM_GROQ_ONLY", [])]:
        return False
    return not (col["kind"] == "code" and len(col.get("codes") or {}) > getattr(config, "TEMPLATE_LLM_MAX_CHOICES", 25)
                and T.norm(col["attribute"]) != "country of origin")


def _examples(cache, tpl, cols, n=4) -> list:
    """Up to one correct answer per asked field from earlier products of this template."""
    if not cache:
        return []
    have = cache.get_llm("tplex|" + tpl["name"]) or {}
    out = []
    for c in cols:
        for line, value in [x for x in have.get(c["attribute"], []) if _good_pair(c["attribute"], x[0], x[1], tpl)][:1]:
            out.append((c["attribute"], line, value))
    return out[:n]


def _good_example(attribute, note, tpl) -> bool:
    """A country of origin example must show the origin wording ('Made in Japan'), never a shop
    name ('Alba Philippines (Official Store)'): a bad example teaches the model the same mistake."""
    if T.norm(attribute) == "country of origin" and T.norm(tpl.get("name", "")) != "wine":
        return bool(_ORIGIN_WORDS.search(str(note or "")))
    return True


def _good_pair(attribute, note, value, tpl) -> bool:
    """_good_example + the value itself: a 'finish' that is a colour / the numerals is a bad example."""
    if "finish" in T.norm(attribute).split() and _not_a_finish(value):
        return False
    return _good_example(attribute, note, tpl)


def learn(cache, tpl, values):
    """Remember correct answers (page facts and checked model answers) as examples for this template."""
    if not cache:
        return
    key = "tplex|" + tpl["name"]
    have = cache.get_llm(key) or {}
    changed = False
    by_index = {c["index"]: c for c in tpl["columns"]}
    for idx, v in values.items():
        col = by_index.get(int(idx))
        if not col or v.get("method") not in ("page", "llm-local", "llm-groq") or not v.get("note"):
            continue
        if T.norm(col["attribute"]) in ("product marketing", "tasting notes"):
            continue                                            # long texts make poor examples
        if not _good_pair(col["attribute"], v["note"], v["value"], tpl):
            continue
        lst = have.setdefault(col["attribute"], [])
        pair = [v["note"][:120], v["value"][:60]]
        if pair not in lst and len(lst) < 3:
            lst.append(pair)
            changed = True
    if changed:
        cache.put_llm(key, have)


def _ask_columns(tpl, provider="groq") -> list:
    """Columns a model may be asked for. With a template prompt file: the built-in choice below, minus
    columns the file marks auto / rules / never, plus (for Groq / Gemini) columns marked 'model' by hand.
    A generated file marks exactly the built-in choice 'model', so nothing changes until someone edits it."""
    import template_prompts as TP
    cols = _ask_columns_builtin(tpl, provider)
    if not TP.load(tpl.get("name", "")):
        return cols
    cols = [c for c in cols if TP.fill_mode(tpl, c) in (None, "model")]
    if provider != "local":
        have = {c["index"] for c in cols}
        cols += [c for c in tpl["columns"] if c["index"] not in have and TP.fill_mode(tpl, c) == "model"
                 and c["kind"] not in ("image", "fixed", "unit")]
    return cols


def _ask_columns_builtin(tpl, provider="groq") -> list:
    """Columns a model may be asked for: the compulsory ones, then the optional ones.
    Groq (TEMPLATE_LLM_ASK_ALL): EVERY optional column template_fill may fill (F.fill_columns), in
    the same one call per product, except TEMPLATE_LLM_NEVER_ASK (extra long marketing texts).
    Local model: up to TEMPLATE_LLM_OPTIONAL_MAX optional ones named in TEMPLATE_LLM_OPTIONAL
    (a small model with a small window)."""
    skip = ("gtin", "description", "brand name", "status", "barcode type", "target markets")
    cols = [c for c in T.required_columns(tpl) if c["kind"] not in ("image", "fixed", "unit")
            and T.norm(c["attribute"]) not in skip]
    if provider != "local" and getattr(config, "TEMPLATE_LLM_ASK_ALL", True):
        never = re.compile(getattr(config, "TEMPLATE_LLM_NEVER_ASK", r"$^"), re.I)
        have = {c["index"] for c in cols}
        cols += [c for c in F.fill_columns(tpl) if c["index"] not in have and not c["required"]
                 and c["kind"] not in ("image", "fixed", "unit") and not never.search(T.norm(c["attribute"]))]
        return cols
    wanted = [T.norm(x) for x in getattr(config, "TEMPLATE_LLM_OPTIONAL", [])]
    opt = [c for c in F.fill_columns(tpl) if not c["required"] and c["kind"] not in ("image", "fixed", "unit")
           and T.norm(c["attribute"]).replace(" value", "") in wanted]
    opt.sort(key=lambda c: wanted.index(T.norm(c["attribute"]).replace(" value", "")))
    return cols + opt[:getattr(config, "TEMPLATE_LLM_OPTIONAL_MAX", 6)]


_SYSTEM_TEXT = "You extract catalogue data and answer in JSON only."
_PROMPT_LOG = {"dir": None}       # this run's folder output/logs/prompts/<date_time>/ (made on first use)


def _prompt_log_dir():
    if _PROMPT_LOG["dir"] is None:
        from datetime import datetime
        base = Path(getattr(config, "TEMPLATE_PROMPT_LOG_DIR", None) or Path(config.LOG_DIR) / "prompts")
        _PROMPT_LOG["dir"] = base / datetime.now().strftime("%Y%m%d_%H%M%S")
        _PROMPT_LOG["dir"].mkdir(parents=True, exist_ok=True)
    return _PROMPT_LOG["dir"]


_GENERIC_WORDS = {"value", "unit", "type", "product", "other", "others", "with", "from", "details", "information",
                  "features", "feature"}


def _relevant_columns(cols, sources) -> list:
    """Compulsory columns always; an optional column only when the page text mentions it (one of its
    name words of 4+ letters, or a synonym from TEMPLATE_FIELD_SYNONYMS). Asking 170 fields of a food
    template when the page names 12 of them only spends tokens on empty answers."""
    if not getattr(config, "TEMPLATE_ASK_ONLY_MENTIONED", True):
        return cols
    text = " " + fuzzy.fold(sources) + " "
    out = []
    for c in cols:
        if c["required"]:
            out.append(c)
            continue
        words = {w for syn in F._synonyms(c) for w in re.findall(r"[a-z]{4,}", syn)} - _GENERIC_WORDS
        short = {w for syn in F._synonyms(c) for w in re.findall(r"[a-z0-9]{2,3}", syn)
                 if w not in ("and", "the", "for", "per", "of", "in")}      # SPF, ABV, USB, 4G: whole word only
        if any(f" {w}" in text for w in words) or any(re.search(rf"(?<![a-z0-9]){w}(?![a-z0-9])", text) for w in short) \
                or any(f" {fuzzy.fold(s)} " in text for s in F._synonyms(c) if len(s) > 3):
            out.append(c)
    return out


def _fit_budget(p, cols, sources, examples, tpl) -> list:
    """Drop optional columns (last first) until the prompt is within TEMPLATE_PROMPT_MAX_TOKENS
    (about 4 characters per token). Compulsory columns are never dropped."""
    limit = int(getattr(config, "TEMPLATE_PROMPT_MAX_TOKENS", 2500) or 0)
    if not limit:
        return cols
    cols = list(cols)
    while len(build_prompt(p, cols, sources, examples, tpl=tpl)) // 4 > limit:
        opt = [i for i, c in enumerate(cols) if not c["required"]]
        if not opt:
            break
        cols.pop(opt[-1])
    return cols


def _prompt_file_note(tpl) -> str:
    import template_prompts as TP
    if TP.load(tpl.get("name", "")):
        return f"data/template_prompts/{tpl.get('name', '')}.py (PROMPT_VERSION {TP.version(tpl)})"
    return "built-in (src/template_llm.py build_prompt)"


def log_prompt(p, tpl, provider, by, prompt, answer, checks, usage=None):
    """Save exactly what went to the model and what came back, one readable .txt per call, plus a
    row in prompts_index.csv (opens in Excel). Key values are never written - only 'groq key 3'.
    Answers reused from the cache are logged too ('saved answer', no tokens)."""
    if not getattr(config, "TEMPLATE_PROMPT_LOG", True):
        return
    try:
        import csv
        from datetime import datetime
        folder = _prompt_log_dir()
        item = str(p.get("ITEM") or "").strip()
        bc = str(p.get("BARCODE") or "").strip()
        who = re.sub(r"[^A-Za-z0-9 ._()-]+", "_", by or provider).strip()
        from image_downloader import product_name           # same '<ITEM>_<BARCODE>' as the photo folder
        stem = re.sub(r'[<>:"/\\|?*]+', "_", f"{product_name(p)}__{tpl.get('name', '')}__{who}")
        path, n = folder / f"{stem}.txt", 1
        while path.exists():                       # same product + model asked again (retry pass)
            n += 1
            path = folder / f"{stem}__{n}.txt"
        usage = usage or {}
        tok = (f"{usage.get('in', '?')} in + {usage.get('out', '?')} out tokens" if usage
               else ("saved answer - no tokens" if "saved" in str(by) else "tokens not reported"))
        used = [c for c in checks if c[2] == "USED"]
        lines = [f"===== PRODUCT  {item} | {bc} | {p.get('ITEM_DESC', '')} | template {tpl.get('name', '')}",
                 f"===== MODEL    {by} ({_model_of(provider)}) | {datetime.now():%Y-%m-%d %H:%M:%S} | {tok}",
                 f"===== PROMPT FILE {_prompt_file_note(tpl)}",
                 f"===== SYSTEM   {'-' if provider == 'local' else _SYSTEM_TEXT}",
                 "===== PROMPT", prompt,
                 "===== ANSWER", json.dumps(answer, ensure_ascii=False, indent=1),
                 f"===== CHECKED  {len(used)} of {len(checks)} field(s) used"]
        for attr, ans, verdict in checks:
            a = ans if isinstance(ans, dict) else {"value": ans}
            lines.append(f"  {attr} = {str(a.get('value', ''))[:80]!r} (line {a.get('line', '-')}) -> {verdict}")
        path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        idx = folder / "prompts_index.csv"
        new = not idx.exists()
        with open(idx, "a", newline="", encoding="utf-8-sig") as f:
            w = csv.writer(f)
            if new:
                w.writerow(["TIME", "ITEM", "BARCODE", "TEMPLATE", "MODEL / KEY", "TOKENS IN", "TOKENS OUT",
                            "FIELDS ASKED", "FIELDS USED", "FILE"])
            w.writerow([f"{datetime.now():%Y-%m-%d %H:%M:%S}", item, bc, tpl.get("name", ""), by,
                        usage.get("in", ""), usage.get("out", ""), len(checks), len(used), path.name])
    except Exception as e:                         # the log must never stop template filling
        log.warning("    prompt log not written: %s", e)


def fill_missing(p, tpl, pages, result, cache=None, providers=("local", "groq"), ask=None):
    """Ask the models (in order) for the compulsory columns still empty in result['values'].
    `ask` = {'local': fn, 'groq': fn} replaces the real calls (tests)."""
    import template_prompts as TP
    ask = ask or {"local": ask_local, "groq": ask_groq, "gemini": ask_gemini}
    out = result["values"]
    notes = result.setdefault("notes", [])
    learn(cache, tpl, out)                                      # page facts found by the rules
    for provider in providers:
        cols = [c for c in _ask_columns(tpl, provider) if c["index"] not in out and _for_provider(provider, c)]
        if not cols:
            break
        limit = getattr(config, "TEMPLATE_LLM_LOCAL_CHARS" if provider == "local" else "TEMPLATE_LLM_GROQ_CHARS",
                        3000 if provider == "local" else 9000)
        sources = source_text(p, pages, limit, cols, cache,
                              max_facts=None if provider == "local" else getattr(config, "TEMPLATE_LLM_GROQ_MAX_FACTS", 40))
        if not sources:
            notes.append(f"{provider}: no page of this product to read - model not asked")
            break
        full_cols = cols
        # tokens: Groq/Gemini are asked an OPTIONAL column only when the page text mentions it (a Candy
        # prompt went from ~11,000 to ~1,200 tokens), and a prompt never exceeds TEMPLATE_PROMPT_MAX_TOKENS.
        # The local model keeps its short built-in prompt (compulsory columns, no per-template notes).
        ptpl = None if provider == "local" else tpl
        if provider != "local":
            cols = _relevant_columns(cols, sources)
        cols = _fit_budget(p, cols, sources, _examples(cache, tpl, cols), ptpl)
        if not cols:
            break
        prompt = build_prompt(p, cols, sources, _examples(cache, tpl, cols), tpl=ptpl)
        model = (getattr(config, "TEMPLATE_LLM_LOCAL_MODEL", None) or config.OLLAMA_MODEL) if provider == "local" \
            else config.GROQ_MODEL
        # cache key WITHOUT the learned examples: they grow as other products are filled, and the
        # same product + same page text must not cost a second model call (Groq free limits)
        ver = TP.version(tpl)
        key = _cache_key(provider, model, build_prompt(p, cols, sources, []), ver)
        answer = cache.get_llm(key) if cache else None
        if answer is None and cache and cols != full_cols:
            # an answer saved for the bigger question (before the filter) is used, never paid again
            answer = cache.get_llm(_cache_key(provider, model, build_prompt(p, full_cols, sources, []), ver))
            if answer is not None:
                cols = full_cols                          # and the log shows that question, as it was asked
                prompt = build_prompt(p, cols, sources, _examples(cache, tpl, cols), tpl=ptpl)
        if answer is None and cache and ver <= 1:  # answers saved before this key change
            answer = cache.get_llm(_cache_key(provider, model, build_prompt(p, cols, sources, _examples(cache, tpl, cols))))
            if answer is not None:
                cache.put_llm(key, answer)
        backup = getattr(config, "TEMPLATE_LLM_FALLBACK", {}).get(provider)
        if answer is None and backup and cache:   # answered by the backup in an earlier run
            answer = cache.get_llm(_cache_key(backup, _model_of(backup), build_prompt(p, cols, sources, []), ver))
            if answer is not None:
                provider = backup
        fresh = answer is None
        if answer is None:
            globals()["_last_usage"] = {}
            t0 = time.time()
            try:
                answer = ask[provider](prompt, cols)
            except Exception as e:
                notes.append(f"{provider}: {e}"[:200])
                log.warning("    %s model failed: %s", provider, e)
                if not backup or backup not in ask:
                    continue
                # the same one request to the backup model (Groq used up -> Gemini); never both
                provider, key = backup, _cache_key(backup, _model_of(backup), build_prompt(p, cols, sources, []), ver)
                try:
                    answer = ask[provider](prompt, cols)
                except Exception as e2:
                    notes.append(f"{provider}: {e2}"[:200])
                    log.warning("    %s model failed too: %s", provider, e2)
                    continue
            log.info("    %s model answered in %.0f s (%d field(s) asked)", provider, time.time() - t0, len(cols))
            if cache:
                cache.put_llm(key, answer)
        fields = (answer or {}).get("fields") or {}
        if fresh:
            by = _last_by if provider != "local" else f"local {_model_of('local')}"
        else:
            by = f"{provider} (saved answer)"
        checks = []                                             # for the prompt log: what was done with each answer
        for col in cols:
            ans = fields.get(col["attribute"])
            before = set(out)
            why = accept(col, tpl, ans, sources, f"llm-{provider}", out)
            if not why:                                         # the template file's extra rules: only stricter
                extra = TP.extra_check(tpl, col, (ans or {}).get("value", "") if isinstance(ans, dict) else ans, "")
                if extra:
                    for idx in set(out) - before:
                        out.pop(idx, None)
                    why = extra
            checks.append((col["attribute"], ans, "USED" if not why else
                           ("empty (not stated)" if why == "no value" else f"NOT USED: {why}")))
            if why and why != "no value":
                notes.append(f"{provider} {col['attribute']}: not used ({why})")
            elif not why:
                url = line_url(sources, ans)                    # evidence: the page the quoted line is from
                for idx in set(out) - before:
                    out[idx]["by"] = by
                    if url:
                        out[idx]["source"] = url
        log_prompt(p, tpl, provider, by, prompt, answer, checks, _last_usage if fresh else {})
    learn(cache, tpl, out)                                      # checked model answers
    result["missing"] = [c for c in T.required_columns(tpl) if c["index"] not in out]
    return result
