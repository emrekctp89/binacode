"""Technical indicators used by the Phase 1 strategy."""

from __future__ import annotations

import pandas as pd


REQUIRED_OHLCV_COLUMNS = ("timestamp", "open", "high", "low", "close", "volume")


def ohlcv_frame(rows: list[list[float]]) -> pd.DataFrame:
    frame = pd.DataFrame(rows, columns=REQUIRED_OHLCV_COLUMNS)
    if frame.empty:
        return frame
    frame["timestamp"] = pd.to_datetime(frame["timestamp"], unit="ms", utc=True)
    return frame


def add_indicators(frame: pd.DataFrame) -> pd.DataFrame:
    """Return a copy with RSI, MACD, EMAs and Bollinger Bands."""
    if "close" not in frame:
        raise ValueError("frame must contain a close column")
    result = frame.copy()
    close = result["close"].astype(float)

    delta = close.diff()
    gain = delta.clip(lower=0).ewm(alpha=1 / 14, adjust=False, min_periods=14).mean()
    loss = (-delta.clip(upper=0)).ewm(alpha=1 / 14, adjust=False, min_periods=14).mean()
    rs = gain / loss.replace(0, float("nan"))
    result["rsi_14"] = (100 - (100 / (1 + rs))).fillna(100).where(gain.notna())

    result["ema_20"] = close.ewm(span=20, adjust=False).mean()
    result["ema_50"] = close.ewm(span=50, adjust=False).mean()
    ema_12 = close.ewm(span=12, adjust=False).mean()
    ema_26 = close.ewm(span=26, adjust=False).mean()
    result["macd"] = ema_12 - ema_26
    result["macd_signal"] = result["macd"].ewm(span=9, adjust=False).mean()
    middle = close.rolling(20).mean()
    deviation = close.rolling(20).std(ddof=0)
    result["bb_middle"] = middle
    result["bb_upper"] = middle + 2 * deviation
    result["bb_lower"] = middle - 2 * deviation
    if {"high", "low"} <= set(result.columns):
        previous_close = close.shift(1)
        true_range = pd.concat(
            [
                result["high"].astype(float) - result["low"].astype(float),
                (result["high"].astype(float) - previous_close).abs(),
                (result["low"].astype(float) - previous_close).abs(),
            ],
            axis=1,
        ).max(axis=1)
        result["atr_14"] = true_range.ewm(alpha=1 / 14, adjust=False, min_periods=14).mean()
        result["atr_pct"] = result["atr_14"] / close
        high_delta = result["high"].astype(float).diff()
        low_delta = -result["low"].astype(float).diff()
        plus_dm = high_delta.where((high_delta > low_delta) & (high_delta > 0), 0.0)
        minus_dm = low_delta.where((low_delta > high_delta) & (low_delta > 0), 0.0)
        plus_di = 100 * plus_dm.ewm(alpha=1 / 14, adjust=False, min_periods=14).mean() / result["atr_14"]
        minus_di = 100 * minus_dm.ewm(alpha=1 / 14, adjust=False, min_periods=14).mean() / result["atr_14"]
        denominator = (plus_di + minus_di).replace(0, float("nan"))
        result["adx_14"] = (100 * (plus_di - minus_di).abs() / denominator).ewm(
            alpha=1 / 14, adjust=False, min_periods=14
        ).mean()
    return result
