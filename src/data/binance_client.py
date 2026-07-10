"""Read-only Binance Spot market-data client."""

from __future__ import annotations

import os
from typing import Any

import ccxt
from dotenv import load_dotenv


class BinanceMarketDataClient:
    """A deliberately read-only wrapper; no order API is exposed."""

    def __init__(self) -> None:
        load_dotenv()
        config: dict[str, Any] = {
            "enableRateLimit": True,
            "options": {"defaultType": "spot"},
        }
        if os.getenv("BINANCE_API_KEY"):
            config["apiKey"] = os.environ["BINANCE_API_KEY"]
        if os.getenv("BINANCE_API_SECRET"):
            config["secret"] = os.environ["BINANCE_API_SECRET"]
        self.exchange = ccxt.binance(config)

    def fetch_ticker(self, symbol: str = "BTC/USDT") -> dict[str, Any]:
        return self.exchange.fetch_ticker(symbol)

    def fetch_ohlcv(
        self, symbol: str, timeframe: str = "1d", since: int | None = None, limit: int = 500
    ) -> list[list[float]]:
        return self.exchange.fetch_ohlcv(symbol, timeframe, since, limit)


def main() -> None:
    ticker = BinanceMarketDataClient().fetch_ticker("BTC/USDT")
    print(f"BTC/USDT: {ticker['last']} USDT")


if __name__ == "__main__":
    main()

