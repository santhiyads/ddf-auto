"""Thin Ollama client (vision + text-only). Replace this class to use another local model runtime."""
import base64
import io
import json
import logging
import time

import requests
from PIL import Image

import config

log = logging.getLogger(__name__)
_timeouts_in_row = 0          # Ollama circuit breaker state (see OllamaVision._chat)
_rest_until = 0.0


class OllamaResting(Exception):
    """Ollama timed out repeatedly and is being rested; no call was made."""


def downscale_for_model(data: bytes, max_side: int = config.VISION_MAX_SIDE) -> bytes:
    """Copy for the model only; the saved original is never touched."""
    im = Image.open(io.BytesIO(data)).convert("RGB")
    im.thumbnail((max_side, max_side))
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=90)
    return buf.getvalue()


class OllamaVision:
    def __init__(self, url=config.OLLAMA_URL, model=config.OLLAMA_MODEL,
                 timeout=config.OLLAMA_TIMEOUT):
        self.url, self.model, self.timeout = url.rstrip("/"), model, timeout
        self.judge_model = getattr(config, "LLM_JUDGE_MODEL", None) or model

    def available(self) -> bool:
        try:
            r = requests.get(f"{self.url}/api/tags", timeout=5)
            names = [m["name"] for m in r.json().get("models", [])]
            base = self.model.split(":")[0]
            ok = any(n == self.model or (":" not in self.model and n.split(":")[0] == base)
                     for n in names)
            if not ok:
                log.error("Ollama model '%s' not installed. Installed: %s", self.model, names)
            return ok
        except Exception as e:
            log.error("Ollama not reachable at %s: %s", self.url, e)
            return False

    @staticmethod
    def _parse_json(txt: str) -> dict:
        try:
            return json.loads(txt)
        except json.JSONDecodeError:
            s, e = txt.find("{"), txt.rfind("}")
            if s >= 0 and e > s:
                return json.loads(txt[s:e + 1])
            raise ValueError(f"Model did not return JSON: {txt[:200]}")

    def _chat(self, message: dict, model=None, timeout=None, num_predict=None) -> dict:
        """One Ollama call. Circuit breaker: after OLLAMA_TIMEOUT_LIMIT timeouts in a row Ollama
        is given OLLAMA_REST_MINUTES; calls in that time fail at once (OllamaResting) instead of
        each waiting minutes - the caller then treats the image as undecided (REVIEW_REQUIRED)."""
        global _timeouts_in_row, _rest_until
        if time.time() < _rest_until:
            raise OllamaResting(f"Ollama resting after timeouts until "
                                f"{time.strftime('%H:%M', time.localtime(_rest_until))}")
        try:
            out = self._chat_once(message, model, timeout, num_predict)
        except requests.Timeout:
            _timeouts_in_row += 1
            if _timeouts_in_row >= getattr(config, "OLLAMA_TIMEOUT_LIMIT", 2):
                _rest_until = time.time() + getattr(config, "OLLAMA_REST_MINUTES", 10) * 60
                _timeouts_in_row = 0
                log.warning("Ollama timed out %d times in a row - no model calls for %d min "
                            "(images stay REVIEW_REQUIRED meanwhile)",
                            getattr(config, "OLLAMA_TIMEOUT_LIMIT", 2),
                            getattr(config, "OLLAMA_REST_MINUTES", 10))
            raise
        _timeouts_in_row = 0
        return out

    def _chat_once(self, message: dict, model=None, timeout=None, num_predict=None) -> dict:
        payload = {"model": model or self.model, "stream": False, "format": "json",
                   "keep_alive": getattr(config, "OLLAMA_KEEP_ALIVE", "30m"),   # don't reload per product
                   "options": {"temperature": 0,
                               "num_ctx": getattr(config, "OLLAMA_NUM_CTX", 2048),  # less RAM
                               "num_predict": num_predict or getattr(config, "OLLAMA_NUM_PREDICT", 200)},
                   "messages": [message]}
        r = requests.post(f"{self.url}/api/chat", json=payload, timeout=timeout or self.timeout)
        r.raise_for_status()
        return self._parse_json(r.json()["message"]["content"])

    def judge(self, prompt: str) -> dict:
        """Text-only verdict about an image's context (LLM judge). Uses LLM_JUDGE_MODEL."""
        return self._chat({"role": "user", "content": prompt}, model=self.judge_model,
                          timeout=getattr(config, "LLM_JUDGE_TIMEOUT", 90))

    def read_page(self, prompt: str) -> dict:
        """Text-only 'page reader': page summary + numbered image list -> verdict (page_reader.py).
        Same text model as the judge; a longer answer and prompt than the judge."""
        return self._chat({"role": "user", "content": prompt}, model=self.judge_model,
                          timeout=getattr(config, "PAGE_READER_TIMEOUT", 120))

    def inspect(self, image_bytes: bytes, prompt: str) -> dict:
        """Vision call: the model sees a downscaled copy of the image."""
        return self._chat({"role": "user", "content": prompt,
                           "images": [base64.b64encode(downscale_for_model(image_bytes)).decode()]})

    def ask(self, prompt: str) -> dict:
        """Text-only call (same model, no image) - used to validate search-result URLs."""
        return self._chat({"role": "user", "content": prompt})

    def text(self, prompt: str, num_predict=None, timeout=None) -> dict:
        """Text-only JSON answer from the text model (DDF category pick, search-query writing)."""
        return self._chat({"role": "user", "content": prompt}, model=self.judge_model,
                          timeout=timeout, num_predict=num_predict)
