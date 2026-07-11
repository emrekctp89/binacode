import pandas as pd

from src.data.indicators import add_indicators, ohlcv_frame


def test_indicators_are_added_without_mutating_input() -> None:
    rows = [[index * 86_400_000, 100 + index, 102 + index, 99 + index, 101 + index, 10] for index in range(80)]
    frame = ohlcv_frame(rows)
    result = add_indicators(frame)
    assert "rsi_14" not in frame
    assert {"rsi_14", "macd", "ema_20", "ema_50", "bb_upper", "bb_lower", "atr_14", "atr_pct", "adx_14"} <= set(result.columns)
    assert pd.notna(result.iloc[-1]["rsi_14"])
