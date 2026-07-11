from __future__ import annotations

from dataclasses import dataclass

import pandas as pd


@dataclass(frozen=True)
class StrategyConfig:
    fast_ema: int = 20
    slow_ema: int = 50
    rsi_entry_max: float = 65
    rsi_exit: float = 75
    stop_loss: float = 0.08
    take_profit: float = 0.20
    position_size: float = 0.50
    trailing_stop: float = 0.10
    volatility_target: float = 0.03
    adx_min: float = 20.0

    def __post_init__(self) -> None:
        if not 1 < self.fast_ema < self.slow_ema:
            raise ValueError("EMA periods must satisfy 1 < fast < slow")
        if not 0 < self.stop_loss < 1 or not 0 < self.take_profit < 1:
            raise ValueError("stop_loss and take_profit must be between 0 and 1")
        if not 0 < self.position_size <= 1:
            raise ValueError("position_size must be between 0 and 1")
        if not 0 < self.trailing_stop < 1 or not 0 < self.volatility_target < 1:
            raise ValueError("trailing_stop and volatility_target must be between 0 and 1")
        if not 0 <= self.adx_min <= 100:
            raise ValueError("adx_min must be between 0 and 100")


def prepare_strategy_data(frame: pd.DataFrame, config: StrategyConfig) -> pd.DataFrame:
    data = frame.copy()
    close = data["close"].astype(float)
    data["ema_fast"] = close.ewm(span=config.fast_ema, adjust=False).mean()
    data["ema_slow"] = close.ewm(span=config.slow_ema, adjust=False).mean()
    return data


def indicator_signal(row: pd.Series, config: StrategyConfig = StrategyConfig()) -> str:
    required = ("rsi_14", "ema_fast", "ema_slow", "macd", "macd_signal", "adx_14")
    if any(pd.isna(row.get(name)) for name in required):
        return "hold"
    bullish = (
        row["ema_fast"] > row["ema_slow"]
        and row["macd"] > row["macd_signal"]
        and row["adx_14"] >= config.adx_min
    )
    if bullish and row["rsi_14"] < config.rsi_entry_max:
        return "buy"
    if row["rsi_14"] > config.rsi_exit or row["ema_fast"] < row["ema_slow"]:
        return "sell"
    return "hold"
