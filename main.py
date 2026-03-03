"""
main.py
-------
Entry point for the AI News Instagram Bot.

Usage:
    python main.py

Loads environment variables from .env, validates all required keys are present,
then starts the Telegram bot in polling mode.
"""

import logging
import os
import sys

from dotenv import load_dotenv

# Load .env before importing anything that reads os.environ
load_dotenv()

from bot import build_application  # noqa: E402  (must come after load_dotenv)

# ── Logging ────────────────────────────────────────────────────────────────────

logging.basicConfig(
    format="%(asctime)s | %(levelname)-8s | %(name)s — %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    level=logging.INFO,
    handlers=[logging.StreamHandler(sys.stdout)],
)
logger = logging.getLogger(__name__)

# ── Always-required variables ──────────────────────────────────────────────────

BASE_REQUIRED = [
    "TELEGRAM_BOT_TOKEN",
    "OPENAI_API_KEY",          # still needed for DALL-E 3 image generation
    "INSTAGRAM_ACCESS_TOKEN",
    "INSTAGRAM_ACCOUNT_ID",
    "IMGBB_API_KEY",
]

# LLM-provider-specific required variables
LLM_PROVIDER_REQUIRED: dict[str, list[str]] = {
    "groq":   ["GROQ_API_KEY"],
    "ollama": [],               # no key needed; Ollama runs locally
    "openai": [],               # OPENAI_API_KEY already in BASE_REQUIRED
}

# Optional variables with their defaults (shown in startup log only)
OPTIONAL_VARS: dict[str, str] = {
    "LLM_PROVIDER":   "groq",
    "GROQ_MODEL":     "llama-3.3-70b-versatile",
    "OLLAMA_BASE_URL": "http://localhost:11434/v1",
    "OLLAMA_MODEL":   "llama3.2",
    "OPENAI_MODEL":   "gpt-4o-mini",
    "NEWSAPI_KEY":    "(not set — will use RSS fallback)",
}


def _validate_env() -> None:
    provider = os.getenv("LLM_PROVIDER", "groq").lower()

    if provider not in LLM_PROVIDER_REQUIRED:
        logger.error(
            "Unknown LLM_PROVIDER '%s'. Choose one of: %s",
            provider, ", ".join(LLM_PROVIDER_REQUIRED),
        )
        sys.exit(1)

    required = BASE_REQUIRED + LLM_PROVIDER_REQUIRED[provider]
    missing  = [v for v in required if not os.getenv(v)]

    if missing:
        logger.error(
            "Missing required environment variables: %s\n"
            "Copy .env.example to .env and fill in the values.",
            ", ".join(missing),
        )
        sys.exit(1)


def _log_config() -> None:
    provider = os.getenv("LLM_PROVIDER", "groq").lower()
    required = BASE_REQUIRED + LLM_PROVIDER_REQUIRED.get(provider, [])

    logger.info("=== AI News Instagram Bot starting ===")
    logger.info("  LLM provider: %s", provider)
    for var in required:
        value  = os.getenv(var, "")
        masked = value[:4] + "****" + value[-4:] if len(value) > 8 else "****"
        logger.info("  %-30s %s", var, masked)
    for var, default in OPTIONAL_VARS.items():
        if var == "LLM_PROVIDER":
            continue
        logger.info("  %-30s %s", var, os.getenv(var) or default)


# ── Entry point ─────────────────────────────────────────────────────────────────

def main() -> None:
    _validate_env()
    _log_config()

    app = build_application()

    logger.info("Bot is running. Send /generate_ai_post in Telegram to trigger the workflow.")
    logger.info("Press Ctrl+C to stop.")

    app.run_polling(allowed_updates=["message"])


if __name__ == "__main__":
    main()
