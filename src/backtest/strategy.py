from __future__ import annotations

import pandas as pd


def indicator_signal(row: pd.Series) -> str:
    """Conservative long-only signal based only on the current/previous data."""
    required = ("rsi_14", "ema_20", "ema_50", "macd", "macd_signal", "bb_lower")
    if any(pd.isna(row.get(name)) for name in required):
        return "hold"
    bullish = row["ema_20"] > row["ema_50"] and row["macd"] > row["macd_signal"]
    if bullish and row["rsi_14"] < 70:
        return "buy"
    if row["rsi_14"] > 70 or row["ema_20"] < row["ema_50"] or row["macd"] < row["macd_signal"]:
        return "sell"
    return "hold"
