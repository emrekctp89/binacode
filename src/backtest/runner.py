from __future__ import annotations

import argparse
import json
from datetime import datetime, timedelta, timezone

from src.backtest.engine import run_backtest
from src.data.binance_client import BinanceMarketDataClient
from src.data.indicators import ohlcv_frame
from src.db.supabase_client import save_performance


def fetch_history(symbol: str, timeframe: str, days: int) -> list[list[float]]:
    client = BinanceMarketDataClient()
    since = int((datetime.now(timezone.utc) - timedelta(days=days)).timestamp() * 1000)
    rows: list[list[float]] = []
    while True:
        batch = client.fetch_ohlcv(symbol, timeframe, since, 1000)
        if not batch:
            break
        rows.extend(batch)
        next_since = int(batch[-1][0]) + 1
        if next_since <= since or len(batch) < 1000:
            break
        since = next_since
    unique = {int(row[0]): row for row in rows}
    return [unique[key] for key in sorted(unique)]


def main() -> None:
    parser = argparse.ArgumentParser(description="Run an indicator backtest on Binance Spot history")
    parser.add_argument("--symbol", default="BTC/USDT")
    parser.add_argument("--timeframe", default="1d")
    parser.add_argument("--days", type=int, default=365)
    parser.add_argument("--save", action="store_true", help="save metrics to Supabase")
    args = parser.parse_args()
    result = run_backtest(ohlcv_frame(fetch_history(args.symbol, args.timeframe, args.days)))
    print(json.dumps(result.to_dict(), indent=2, ensure_ascii=False))
    if args.save:
        save_performance(result.to_dict())


if __name__ == "__main__":
    main()
