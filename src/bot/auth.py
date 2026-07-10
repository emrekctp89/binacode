from __future__ import annotations

import os


def allowed_chat_id() -> int:
    value = os.getenv("TELEGRAM_ALLOWED_CHAT_ID")
    if not value:
        raise RuntimeError("TELEGRAM_ALLOWED_CHAT_ID is required")
    try:
        return int(value)
    except ValueError as exc:
        raise RuntimeError("TELEGRAM_ALLOWED_CHAT_ID must be an integer") from exc


def is_allowed(chat_id: int | None) -> bool:
    return chat_id is not None and chat_id == allowed_chat_id()

