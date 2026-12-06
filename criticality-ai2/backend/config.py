"""Application configuration, loaded from environment variables.

Secrets are never hard-coded; put them in a local ``.env`` file (git-ignored).
"""

import os

from dotenv import load_dotenv

load_dotenv()

MIN_SCENARIO_LENGTH = 20
MAX_SCENARIO_LENGTH = 1000

DEFAULT_MODEL = "gemini-2.5-flash"
LLM_TEMPERATURE = 0.2
LLM_TIMEOUT_SECONDS = 60
LLM_MAX_RETRIES = 2
# Extra attempts when the model returns output that fails schema validation.
MAX_OUTPUT_ATTEMPTS = 2

RATE_LIMIT_REQUESTS = 10
RATE_LIMIT_WINDOW_SECONDS = 60
MAX_REQUEST_BYTES = 8 * 1024


def get_api_key() -> str:
    """Return the Gemini API key or raise a clear, non-leaking error."""
    key = os.getenv("GOOGLE_API_KEY", "").strip()
    if not key:
        raise RuntimeError(
            "GOOGLE_API_KEY is not set. Add it to your .env file (see .env.example)."
        )
    return key


def get_model_name() -> str:
    """Return the Gemini model name, overridable through GEMINI_MODEL."""
    return os.getenv("GEMINI_MODEL", "").strip() or DEFAULT_MODEL
