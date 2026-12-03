"""Holds the NopeCHA API key, read from the project's .env file (never hard-coded).

.env (project root) must contain a line:  NOPECHA_KEY=<your key>"""
import logging
import os
from pathlib import Path

from dotenv import load_dotenv

PROJECT_DIR = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_DIR / ".env")

log = logging.getLogger(__name__)


class NoPechaClient:
    def __init__(self):
        self.api_key = (os.getenv("NOPECHA_API_KEY") or os.getenv("NOPECHA_KEY") or "").strip()

    @property
    def configured(self) -> bool:
        return bool(self.api_key)

    def check_configuration(self) -> bool:
        """Logs whether the key is set. Does not stop the run: nothing in the pipeline needs it."""
        if self.configured:
            log.info("NopeCHA API key is configured (from .env).")
        else:
            log.warning("NopeCHA API key is missing: add NOPECHA_KEY=<key> to %s",
                        PROJECT_DIR / ".env")
        return self.configured
