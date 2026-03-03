"""
main.py
-------
Entry point for the AI News Instagram Bot.

Usage:
    python main.py

The script loads environment variables from a .env file, validates that all
required keys are present, then starts the Telegram bot in polling mode.
"""

import asyncio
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
    handlers=[
        logging.StreamHandler(sys.stdout),
    ],
)
logger = logging.getLogger(__name__)

# ── Required environment variables ─────────────────────────────────────────────

REQUIRED_VARS = [
    "TELEGRAM_BOT_TOKEN",
    "OPENAI_API_KEY",
    "INSTAGRAM_ACCESS_TOKEN",
    "INSTAGRAM_ACCOUNT_ID",
    "IMGBB_API_KEY",
]

OPTIONAL_VARS = {
    # Variable: default shown in startup log
    "NEWSAPI_KEY": "(not set — will use RSS fallback)",
    "OPENAI_MODEL": "gpt-4o",
}


def _validate_env() -> None:
    missing = [v for v in REQUIRED_VARS if not os.getenv(v)]
    if missing:
        logger.error(
            "Missing required environment variables: %s\n"
            "Copy .env.example to .env and fill in the values.",
            ", ".join(missing),
        )
        sys.exit(1)


def _log_config() -> None:
    logger.info("=== AI News Instagram Bot starting ===")
    for var in REQUIRED_VARS:
        value = os.getenv(var, "")
        masked = value[:4] + "****" + value[-4:] if len(value) > 8 else "****"
        logger.info("  %-30s %s", var, masked)
    for var, default in OPTIONAL_VARS.items():
        logger.info("  %-30s %s", var, os.getenv(var) or default)


# ── Entry point ─────────────────────────────────────────────────────────────────

def main() -> None:
    _validate_env()
    _log_config()

    app = build_application()

    logger.info("Bot is running. Send /generate_ai_post in Telegram to trigger the workflow.")
    logger.info("Press Ctrl+C to stop.")

    # run_polling manages its own event loop; it is the idiomatic way to run
    # a python-telegram-bot v20+ application.
    app.run_polling(allowed_updates=["message"])


if __name__ == "__main__":
    main()
