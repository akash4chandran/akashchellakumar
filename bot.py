"""
bot.py
------
Telegram bot command handlers.
All heavy work is delegated to the service layer; the bot just
orchestrates calls and sends status updates back to the chat.
"""

import logging
import os
from pathlib import Path

from telegram import Update
from telegram.constants import ParseMode
from telegram.ext import Application, CommandHandler, ContextTypes

from services.content_generator import ContentGenerator
from services.image_generator import ImageGenerator
from services.instagram_poster import InstagramPoster
from services.news_fetcher import NewsFetcher

logger = logging.getLogger(__name__)


# ── Helpers ────────────────────────────────────────────────────────────────────

async def _reply(update: Update, text: str) -> None:
    """Send a plain-text reply to the user."""
    await update.message.reply_text(text, parse_mode=ParseMode.HTML)


# ── Command handlers ────────────────────────────────────────────────────────────

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await _reply(
        update,
        "👋 <b>AI News Instagram Bot</b>\n\n"
        "Available commands:\n"
        "  /generate_ai_post — fetch latest AI news and post to Instagram\n"
        "  /help             — show this message",
    )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await start(update, context)


async def generate_ai_post(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """
    Main workflow trigger.
    Sends incremental status updates so the user always knows what's happening.
    """
    image_path: Path | None = None

    try:
        # ── 1. Fetch news ──────────────────────────────────────────────────────
        await _reply(update, "📰 <b>Step 1/5</b> — Fetching latest AI news…")

        fetcher = NewsFetcher(newsapi_key=os.getenv("NEWSAPI_KEY"))
        article = await fetcher.fetch()

        await _reply(
            update,
            f"✅ <b>News found:</b>\n"
            f"<i>{article.title}</i>\n"
            f"Source: {article.source}",
        )

        # ── 2. Generate image prompt + caption via LLM ─────────────────────────
        await _reply(update, "🤖 <b>Step 2/5</b> — Analysing news with AI…")

        generator = ContentGenerator(
            openai_api_key=os.environ["OPENAI_API_KEY"],
            model=os.getenv("OPENAI_MODEL", "gpt-4o"),
        )
        content = await generator.generate(article)

        await _reply(update, "✅ Caption &amp; image prompt generated.")

        # ── 3. Generate image with DALL-E 3 ────────────────────────────────────
        await _reply(update, "🎨 <b>Step 3/5</b> — Generating image with DALL-E 3…")

        img_gen = ImageGenerator(openai_api_key=os.environ["OPENAI_API_KEY"])
        image_path = await img_gen.generate(content.image_prompt)

        await _reply(update, "✅ Image generated successfully.")

        # ── 4. Post to Instagram ───────────────────────────────────────────────
        await _reply(update, "📲 <b>Step 4/5</b> — Uploading &amp; publishing to Instagram…")

        poster = InstagramPoster(
            access_token=os.environ["INSTAGRAM_ACCESS_TOKEN"],
            instagram_account_id=os.environ["INSTAGRAM_ACCOUNT_ID"],
        )
        result = await poster.post(image_path=image_path, caption=content.caption)

        await _reply(
            update,
            f"✅ <b>Posted to Instagram!</b>\n"
            f"🔗 <a href='{result.permalink}'>View post</a>\n"
            f"Post ID: <code>{result.post_id}</code>",
        )

        # ── 5. Clean up ────────────────────────────────────────────────────────
        await _reply(update, "🧹 <b>Step 5/5</b> — Cleaning up temporary files…")
        _cleanup(image_path)

        await _reply(
            update,
            "🎉 <b>All done!</b> Your AI news post is live on Instagram.",
        )

    except Exception as exc:  # noqa: BLE001
        logger.exception("Workflow failed: %s", exc)
        # Always clean up even on failure
        if image_path:
            _cleanup(image_path)
        await _reply(
            update,
            f"❌ <b>Error:</b> {_sanitise(str(exc))}\n\n"
            "Please check the server logs for details.",
        )


# ── Utility ─────────────────────────────────────────────────────────────────────

def _cleanup(path: Path) -> None:
    try:
        path.unlink(missing_ok=True)
        logger.info("Deleted temporary image: %s", path)
    except OSError as exc:
        logger.warning("Could not delete %s: %s", path, exc)


def _sanitise(text: str) -> str:
    """Escape HTML special chars for Telegram HTML parse mode."""
    return (
        text.replace("&", "&amp;")
            .replace("<", "&lt;")
            .replace(">", "&gt;")
    )


# ── Bot factory ─────────────────────────────────────────────────────────────────

def build_application() -> Application:
    token = os.environ["TELEGRAM_BOT_TOKEN"]
    app = Application.builder().token(token).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("generate_ai_post", generate_ai_post))

    return app
