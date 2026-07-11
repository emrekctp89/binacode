from __future__ import annotations

from dataclasses import dataclass
from itertools import product

import pandas as pd

from src.backtest.engine import BacktestResult, run_backtest
from src.backtest.strategy import StrategyConfig


@dataclass(frozen=True)
class OptimizationResult:
    config: StrategyConfig
    training: BacktestResult
    testing: BacktestResult


def optimize_walk_forward(frame: pd.DataFrame, split_ratio: float = 0.70) -> OptimizationResult:
    """Select on the first period and report the untouched final period."""
    if not 0.5 <= split_ratio <= 0.85:
        raise ValueError("split_ratio must be between 0.5 and 0.85")
    split = int(len(frame) * split_ratio)
    training = frame.iloc[:split].copy()
    testing = frame.iloc[split:].copy()
    candidates = [
        StrategyConfig(fast, slow, rsi, 75, stop, target, size)
        for fast, slow, rsi, stop, target, size in product(
            (10, 20), (50, 100), (60, 70), (0.05, 0.08), (0.15, 0.25), (0.25, 0.50)
        )
        if fast < slow and slow < len(training) and slow < len(testing)
    ]
    if not candidates:
        raise ValueError("not enough candles for walk-forward optimization")
    scored = [(run_backtest(training, config=item), item) for item in candidates]
    training_result, best = max(scored, key=lambda pair: (pair[0].pnl - pair[0].max_drawdown * 50, pair[0].pnl))
    return OptimizationResult(best, training_result, run_backtest(testing, config=best))
