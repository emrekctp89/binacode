"""Single-user Telegram bot entrypoint."""

from __future__ import annotations

import os

from dotenv import load_dotenv
from telegram import Update
from telegram.ext import Application, ApplicationBuilder, ContextTypes, MessageHandler, CommandHandler, filters

from src.bot.auth import is_allowed


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not update.effective_chat or not is_allowed(update.effective_chat.id):
        return
    if update.effective_message:
        await update.effective_message.reply_text("Kripto Yatırım Asistanı hazır. Emirler yalnızca onayınızla gönderilir.")


async def ignore_unauthorized(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Intentionally produce no response for every other incoming message."""
    return None


def build_application(token: str | None = None) -> Application:
    load_dotenv()
    bot_token = token or os.getenv("TELEGRAM_BOT_TOKEN")
    if not bot_token:
        raise RuntimeError("TELEGRAM_BOT_TOKEN is required")
    app = ApplicationBuilder().token(bot_token).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.ALL, ignore_unauthorized))
    return app


def main() -> None:
    build_application().run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()

