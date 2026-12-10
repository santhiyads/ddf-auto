"""Save exactly what went to a model and what came back: one readable .txt per call plus a row in
prompts_index.csv (opens in Excel), in output/logs/prompts/<run date_time>/. Key values are never
written - only 'groq key 3'. Answers reused from the cache are logged too ('saved answer', no tokens)."""
import csv
import json
import logging
import re
from datetime import datetime
from pathlib import Path

import config
from template_filling import llm_profiles, model_providers, prompt_files, usage_ledger

log = logging.getLogger(__name__)
_run_folder = {"path": None}       # this run's folder (made on first use)


def prompt_log_folder() -> Path:
    if _run_folder["path"] is None:
        base = Path(config.TEMPLATE_PROMPT_LOG_DIR or Path(config.LOG_DIR) / "prompts")
        _run_folder["path"] = base / datetime.now().strftime("%Y%m%d_%H%M%S")
        _run_folder["path"].mkdir(parents=True, exist_ok=True)
    return _run_folder["path"]


def prompt_file_note(template) -> str:
    """Which instructions the prompt used: the template's prompt file, or the built-in ones."""
    from template_filling import prompt_folder
    name = template.get("name", "")
    texts = (f" | definitions: {prompt_folder.source_of(name, 'field_aware.txt')}"
             f" | knowledge: {prompt_folder.source_of(name, 'domain_knowledge.txt')}")
    if prompt_files.load_prompt_file(name):
        return f"data/template_prompts/{name}.py (PROMPT_VERSION {prompt_files.prompt_version(template)}){texts}"
    return "built-in (src/template_filling/fill_by_model.py build_prompt)" + texts


def settings_line(provider) -> str:
    """The model's settings used for this call (config.LLM_PROFILES), on one line for the log."""
    settings = llm_profiles.profile(provider)
    keys = ("fields_per_call", "source_chars", "facts_per_page", "only_field_lines", "examples",
            "max_answer_tokens", "temperature", "reasoning", "num_ctx")
    return " | ".join(f"{k}={settings.get(k)}" for k in keys)


def log_prompt(product, template, provider, answered_by, prompt, answer, checks, usage=None):
    """checks: [(column, answer, verdict)] - what was done with each answer ('USED', 'NOT USED: why')."""
    if not config.TEMPLATE_PROMPT_LOG:
        return
    try:
        from image_search.download_image import product_name           # same name as the photo folder
        folder = prompt_log_folder()
        item = str(product.get("ITEM") or "").strip()
        barcode = str(product.get("BARCODE") or "").strip()
        who = re.sub(r"[^A-Za-z0-9 ._()-]+", "_", answered_by or provider).strip()
        stem = re.sub(r'[<>:"/\\|?*]+', "_", f"{product_name(product)}__{template.get('name', '')}__{who}")
        path, n = folder / f"{stem}.txt", 1
        while path.exists():                       # same product + model asked again (retry pass)
            n += 1
            path = folder / f"{stem}__{n}.txt"
        usage = usage or {}
        cost = dict(usage_ledger.last_cost) if usage else {}      # the fresh call's cost (token_usage.csv)
        tokens = (f"{usage.get('in', '?')} in (cached {cost.get('cached', 0)}) + {usage.get('out', '?')} out "
                  f"+ {cost.get('thinking', 0)} thinking tokens, Rs {cost.get('inr', 0)}" if usage
                  else ("saved answer - no tokens" if "saved" in str(answered_by) else "tokens not reported"))
        used = [c for c in checks if c[2] == "USED"]
        lines = [f"===== PRODUCT  {item} | {barcode} | {product.get('ITEM_DESC', '')} | template {template.get('name', '')}",
                 f"===== MODEL    {answered_by} ({model_providers.model_name(provider)}) | "
                 f"{datetime.now():%Y-%m-%d %H:%M:%S} | {tokens}",
                 f"===== PROMPT FILE {prompt_file_note(template)}",
                 f"===== SYSTEM   {llm_profiles.system_prompt(provider)}",
                 f"===== SETTINGS {settings_line(provider)}",
                 "===== PROMPT", prompt,
                 "===== ANSWER", json.dumps(answer, ensure_ascii=False, indent=1),
                 f"===== CHECKED  {len(used)} of {len(checks)} field(s) used"]
        for column, column_answer, verdict in checks:
            a = column_answer if isinstance(column_answer, dict) else {"value": column_answer}
            lines.append(f"  {column} = {str(a.get('value', ''))[:80]!r} (line {a.get('line', '-')}) -> {verdict}")
        path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        index = folder / "prompts_index.csv"
        new = not index.exists()
        with open(index, "a", newline="", encoding="utf-8-sig") as f:
            writer = csv.writer(f)
            if new:
                writer.writerow(["TIME", "ITEM", "BARCODE", "TEMPLATE", "MODEL / KEY", "TOKENS IN", "TOKENS OUT",
                                 "TOKENS CACHED", "TOKENS THINKING", "COST INR", "FIELDS ASKED", "FIELDS USED", "FILE"])
            writer.writerow([f"{datetime.now():%Y-%m-%d %H:%M:%S}", item, barcode, template.get("name", ""),
                             answered_by, usage.get("in", ""), usage.get("out", ""), cost.get("cached", ""),
                             cost.get("thinking", ""), cost.get("inr", ""), len(checks), len(used), path.name])
    except Exception as e:                         # the log must never stop template filling
        log.warning("    prompt log not written: %s", e)
