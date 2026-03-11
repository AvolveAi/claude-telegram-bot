#!/usr/bin/env python3
"""Telegram bot that forwards messages to Claude Code CLI and returns responses."""

import asyncio
import logging
import os
import subprocess
from pathlib import Path

from dotenv import load_dotenv
from telegram import Update
from telegram.ext import ApplicationBuilder, ContextTypes, MessageHandler, filters

# Load .env from same directory as this script
load_dotenv(Path(__file__).parent / ".env")

BOT_TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
ALLOWED_USERS = {int(uid.strip()) for uid in os.environ.get("ALLOWED_USERS", "").split(",") if uid.strip()}
CLAUDE_TIMEOUT = int(os.environ.get("CLAUDE_TIMEOUT_SECONDS", "300"))

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
)
log = logging.getLogger(__name__)


def run_claude(prompt: str) -> str:
    """Run claude -p and return output."""
    env = {k: v for k, v in os.environ.items() if not k.startswith("CLAUDE")}  # strip nested session vars
    result = subprocess.run(
        ["/opt/homebrew/bin/claude", "-p", prompt],
        capture_output=True,
        text=True,
        timeout=CLAUDE_TIMEOUT,
        env=env,
    )
    output = result.stdout.strip()
    if result.returncode != 0 and not output:
        output = result.stderr.strip() or "Claude returned no output."
    return output or "No response."


def split_message(text: str, limit: int = 4096) -> list[str]:
    """Split long responses into Telegram-safe chunks."""
    if len(text) <= limit:
        return [text]
    chunks = []
    while text:
        chunks.append(text[:limit])
        text = text[limit:]
    return chunks


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user_id = update.effective_user.id
    if ALLOWED_USERS and user_id not in ALLOWED_USERS:
        log.warning("Blocked user %s", user_id)
        return

    prompt = update.message.text
    log.info("User %s: %s", user_id, prompt[:80])

    # Send a typing indicator while Claude works
    await context.bot.send_chat_action(chat_id=update.effective_chat.id, action="typing")

    try:
        loop = asyncio.get_event_loop()
        response = await loop.run_in_executor(None, run_claude, prompt)
    except subprocess.TimeoutExpired:
        response = f"Timed out after {CLAUDE_TIMEOUT}s."
    except Exception as e:
        response = f"Error: {e}"

    for chunk in split_message(response):
        await update.message.reply_text(chunk)


def main() -> None:
    log.info("Starting bot (allowed users: %s)", ALLOWED_USERS)
    app = ApplicationBuilder().token(BOT_TOKEN).build()
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    app.run_polling(drop_pending_updates=True)


if __name__ == "__main__":
    main()
