from __future__ import annotations

import argparse
import json
from dataclasses import asdict

from src.backtest.runner import fetch_history
from src.backtest.validation import validate_assets
from src.data.indicators import ohlcv_frame


def main() -> None:
    parser = argparse.ArgumentParser(description="Validate a Spot strategy across multiple assets")
    parser.add_argument("--symbols", nargs="+", default=["BTC/USDT", "BNB/USDT"])
    parser.add_argument("--days", type=int, default=1825, help="history per asset; default is five years")
    parser.add_argument("--timeframe", default="1d")
    args = parser.parse_args()
    frames = {
        symbol: ohlcv_frame(fetch_history(symbol, args.timeframe, args.days))
        for symbol in args.symbols
    }
    report = validate_assets(frames)
    payload = {
        "ready_for_paper_trading": report.ready_for_paper_trading,
        "assets": [
            {
                "symbol": asset.symbol,
                "passed": asset.passed,
                "reasons": list(asset.reasons),
                "config": asdict(asset.optimization.config),
                "training": asset.optimization.training.to_dict(),
                "testing": asset.optimization.testing.to_dict(),
            }
            for asset in report.assets
        ],
    }
    print(json.dumps(payload, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
