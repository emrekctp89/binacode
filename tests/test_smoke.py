from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from src.bot.telegram_bot import start
from src.data.binance_client import BinanceMarketDataClient


def test_binance_price_can_be_fetched_without_order_api() -> None:
    with patch("src.data.binance_client.ccxt.binance") as exchange_factory:
        exchange_factory.return_value.fetch_ticker.return_value = {"last": 60000.0}
        client = BinanceMarketDataClient()
        assert client.fetch_ticker("BTC/USDT")["last"] == 60000.0
        assert not hasattr(client, "create_order")


@pytest.mark.asyncio
async def test_start_replies_to_allowed_chat(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("TELEGRAM_ALLOWED_CHAT_ID", "123")
    update = MagicMock()
    update.effective_chat.id = 123
    update.effective_message.reply_text = AsyncMock()
    await start(update, MagicMock())
    update.effective_message.reply_text.assert_awaited_once()


@pytest.mark.asyncio
async def test_start_silently_ignores_other_chats(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("TELEGRAM_ALLOWED_CHAT_ID", "123")
    update = MagicMock()
    update.effective_chat.id = 999
    update.effective_message.reply_text = AsyncMock()
    await start(update, MagicMock())
    update.effective_message.reply_text.assert_not_awaited()

