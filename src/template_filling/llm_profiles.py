"""One approach per model: what each model is given and how it is called (config.LLM_PROFILES).

    profile("local")        {'model', 'num_ctx', 'fields_per_call', 'source_chars', 'facts_per_page',
                             'only_field_lines', 'examples', 'max_answer_tokens', 'temperature',
                             'reasoning', 'timeout', 'system_prompt'}
    system_prompt("groq")   the text of data/prompt/common/<file> (a short built-in text if the file is missing)
    batches(columns, "local")   the fields split into the calls this model gets ([all] for Groq / Gemini)

A small local model (Ollama) reads a short, focused list - few fields per call and only the lines about
them - so it stays inside its context and answers better. Groq / Gemini read everything in one call."""
from functools import lru_cache

import config

DEFAULT_SYSTEM = "You extract catalogue data and answer in JSON only."


def profile(provider) -> dict:
    """The settings of a provider ('local', 'groq', 'gemini'); Groq's for an unknown name."""
    return config.LLM_PROFILES.get(provider) or config.LLM_PROFILES["groq"]


@lru_cache(maxsize=None)
def _read_prompt_file(name) -> str:
    path = config.LLM_PROMPTS_DIR / name
    try:
        return path.read_text(encoding="utf-8").strip()
    except OSError:
        return ""


def system_prompt(provider) -> str:
    """The system prompt of a provider: for the models in config.PROMPT_FOLDER_PROFILES its file in
    data/prompt/common/ (prompt_folder.system_prompt), else its own file there (online_groq_system.txt ...)."""
    from template_filling import prompt_folder
    if prompt_folder.is_used_by(provider) and prompt_folder.system_prompt(provider):
        return prompt_folder.system_prompt(provider)
    return _read_prompt_file(profile(provider).get("system_prompt") or "") or DEFAULT_SYSTEM


def batches(columns, provider) -> list:
    """The fields of one product split into this model's calls: [[4 fields], [4 fields], ...] for the
    local model, [all fields] for Groq / Gemini (fields_per_call = 0)."""
    size = int(profile(provider).get("fields_per_call") or 0) or int(config.PROMPT_MAX_FIELDS_PER_CALL or 0)
    columns = list(columns)
    if not size or len(columns) <= size:
        return [columns] if columns else []
    return [columns[i:i + size] for i in range(0, len(columns), size)]
