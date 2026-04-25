"""Application configuration — reads all settings from environment variables."""

import logging
import os
import sys

from dotenv import load_dotenv

load_dotenv()

# ── Core credentials ──────────────────────────────────────────────────────────
API_TOKEN: str | None = os.getenv("API_TOKEN")
OPENAI_API_KEY: str | None = os.getenv("OPENAI_API_KEY")
GROQ_API_KEY: str | None = os.getenv("GROQ_API_KEY")

# ── Storage ───────────────────────────────────────────────────────────────────
DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite+aiosqlite:///./joblens.db")
LANCE_DIR: str = os.getenv("LANCE_DIR", "./lance_data")
UPLOAD_DIR: str = os.getenv("UPLOAD_DIR", "./uploads")

# ── LLM / Embedding ───────────────────────────────────────────────────────────
LLM_PROVIDER: str = os.getenv("LLM_PROVIDER", "groq")
LLM_MODEL: str = os.getenv("LLM_MODEL", "")
EMBEDDING_MODEL: str = os.getenv("EMBEDDING_MODEL", "text-embedding-3-small")
LLM_TIMEOUT_SECONDS: int = int(os.getenv("LLM_TIMEOUT_SECONDS", "30"))

# ── Background processing ─────────────────────────────────────────────────────
BG_MAX_RETRIES: int = int(os.getenv("BG_MAX_RETRIES", "3"))

# ── Logging ───────────────────────────────────────────────────────────────────
LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")

# ── Rate limiting ─────────────────────────────────────────────────────────────
RATE_LIMIT_RPM: int = int(os.getenv("RATE_LIMIT_RPM", "60"))
RATE_LIMIT_LLM_RPH: int = int(os.getenv("RATE_LIMIT_LLM_RPH", "100"))

# ── Webhooks ──────────────────────────────────────────────────────────────────
N8N_WEBHOOK_URL: str | None = os.getenv("N8N_WEBHOOK_URL")
SLACK_WEBHOOK_URL: str | None = os.getenv("SLACK_WEBHOOK_URL")

# ── Debug mode ────────────────────────────────────────────────────────────────
DEBUG: bool = os.getenv("DEBUG", "false").lower() == "true"


def validate_config() -> None:
    """Validate required environment variables at startup.

    Exits with status 1 if any required variable is missing.
    """
    _logger = logging.getLogger(__name__)
    errors: list[str] = []

    if not OPENAI_API_KEY and not GROQ_API_KEY:
        errors.append("Either OPENAI_API_KEY or GROQ_API_KEY is required but neither is set")

    if not API_TOKEN and not DEBUG:
        errors.append(
            "API_TOKEN is required but not set "
            "(set DEBUG=true to disable authentication)"
        )

    if errors:
        for msg in errors:
            _logger.error(msg)
        sys.exit(1)

    if not API_TOKEN and DEBUG:
        _logger.warning(
            "API_TOKEN is not set; authentication is DISABLED because DEBUG=true"
        )
