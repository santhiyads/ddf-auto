"""Translate the non-English lines a model will read into English (Groq), so 'Warna: Hitam',
'Rebsorte: Grenache' or 'لندن' can be used too.

    needs_translation()     a line with non-Latin letters, or with a word of rules.FOREIGN_WORDS
    translate_lines()       {original: English} - saved per line in the cache ('translate|...'), so a
                            line is paid for once; the lines not saved yet go in ONE Groq call
    is_faithful()           a translation is kept only when every number of the original is still in it
                            (a model that changes '5 ATM' or '13.5%' is not trusted)

The model then reads the English line, and its answer is checked against that line as usual; the
value's note keeps the original text as evidence (fill_by_model)."""
import hashlib
import json
import logging
import re

import config
import fuzzy
import temporary_rules as rules

log = logging.getLogger(__name__)

NUMBER = re.compile(r"\d+(?:[.,]\d+)?")
TRANSLATE_PROMPT = (
    "Translate each line into English. Keep numbers, units, codes, brand, product and place names exactly as "
    "written. Translate only - never add, explain or drop anything. A line already in English stays unchanged.\n"
    'Answer JSON: {"lines": ["<line 1 in English>", "<line 2 in English>", ...]} - the same number of lines, '
    "in the same order.\nLINES:\n")


def needs_translation(text) -> bool:
    """A line not in English: non-Latin letters (Arabic, Cyrillic, CJK, Thai ...), or a foreign word."""
    text = str(text or "")
    letters = [ch for ch in text if ch.isalpha()]
    if not letters:
        return False
    if any(ord(ch) >= 0x250 for ch in letters):
        return True
    words = set(re.findall(r"[^\W\d_]+", text.lower()))
    return bool(words & rules.FOREIGN_WORDS) or bool(set(re.findall(r"[^\W\d_]+", fuzzy.fold(text))) & rules.FOREIGN_WORDS)


def is_faithful(original, english) -> bool:
    """Every number of the original is still in the translation, and the translation is not empty."""
    if not str(english or "").strip():
        return False
    numbers = {n.replace(",", ".") for n in NUMBER.findall(str(english))}
    return all(n.replace(",", ".") in numbers for n in NUMBER.findall(str(original)))


def _key(line) -> str:
    return "translate|" + hashlib.sha1(f"{config.GROQ_MODEL}|{line}".encode("utf-8", "ignore")).hexdigest()


def translate_lines(lines, cache=None, ask=None) -> dict:
    """{original line: English line} for the lines that need it. Saved translations first; the rest in one
    Groq call of at most TRANSLATE_MAX_CHARS characters (later lines stay as they are this time).
    ask = the model call (fill_by_model passes Groq's, or a test's fake); None = saved translations only.
    Groq fails / no key: those lines stay as they are - the originals are used, nothing breaks."""
    wanted = list(dict.fromkeys(x for x in lines if needs_translation(x)))
    english, to_ask = {}, []
    for line in wanted:
        saved = cache.get_llm(_key(line)) if cache else None
        if isinstance(saved, dict) and saved.get("english"):
            english[line] = saved["english"]
        else:
            to_ask.append(line)
    batch, size = [], 0
    for line in to_ask:
        if size + len(line) > config.TRANSLATE_MAX_CHARS:
            break
        batch.append(line)
        size += len(line) + 1
    if not batch or ask is None:
        return english
    prompt = TRANSLATE_PROMPT + "\n".join(f"{i}. {line}" for i, line in enumerate(batch, 1))
    try:
        answer = ask(prompt, [])
    except Exception as e:
        log.warning("    translation skipped (%s) - the original lines are used", str(e)[:120])
        return english
    out = answer.get("lines") if isinstance(answer, dict) else None
    if not isinstance(out, list) or len(out) != len(batch):
        log.warning("    translation skipped: %s line(s) asked, %s returned", len(batch),
                    len(out) if isinstance(out, list) else "none")
        return english
    kept = 0
    for line, text in zip(batch, out):
        text = re.sub(r"^\s*\d+\.\s*", "", str(text or "")).strip()
        if is_faithful(line, text):
            english[line] = text
            kept += 1
            if cache:
                cache.put_llm(_key(line), {"original": line, "english": text})
    log.info("    translated %d of %d non-English line(s) into English", kept, len(batch))
    return english
