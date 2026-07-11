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


@dataclass(frozen=True)
class SharedOptimizationResult:
    config: StrategyConfig
    training: dict[str, BacktestResult]
    testing: dict[str, BacktestResult]


def candidate_configs(max_slow: int = 101) -> list[StrategyConfig]:
    return [
        StrategyConfig(fast, slow, rsi, 75, stop, target, size, trail, 0.03, adx)
        for fast, slow, rsi, stop, target, size, trail, adx in product(
            (10, 20), (50, 100), (60, 70), (0.05, 0.08), (0.25, 0.50), (0.25,), (0.08, 0.12), (15, 20, 25)
        )
        if fast < slow and slow < max_slow
    ]


def optimize_walk_forward(frame: pd.DataFrame, split_ratio: float = 0.70) -> OptimizationResult:
    """Select on the first period and report the untouched final period."""
    if not 0.5 <= split_ratio <= 0.85:
        raise ValueError("split_ratio must be between 0.5 and 0.85")
    split = int(len(frame) * split_ratio)
    training = frame.iloc[:split].copy()
    testing = frame.iloc[split:].copy()
    candidates = candidate_configs(min(len(training), len(testing)))
    if not candidates:
        raise ValueError("not enough candles for walk-forward optimization")
    scored = [(run_backtest(training, config=item), item) for item in candidates]
    training_result, best = max(scored, key=lambda pair: (pair[0].pnl - pair[0].max_drawdown * 50, pair[0].pnl))
    return OptimizationResult(best, training_result, run_backtest(testing, config=best))


def optimize_shared(frames: dict[str, pd.DataFrame], split_ratio: float = 0.70) -> SharedOptimizationResult:
    """Choose one configuration on multiple assets, then evaluate their held-out tails."""
    if len(frames) < 2:
        raise ValueError("shared optimization requires at least two assets")
    splits = {symbol: int(len(frame) * split_ratio) for symbol, frame in frames.items()}
    minimum = min(min(split, len(frames[symbol]) - split) for symbol, split in splits.items())
    candidates = candidate_configs(minimum)
    if not candidates:
        raise ValueError("not enough candles for shared optimization")

    def training_results(config: StrategyConfig) -> dict[str, BacktestResult]:
        return {symbol: run_backtest(frame.iloc[:splits[symbol]], config=config) for symbol, frame in frames.items()}

    evaluated = [(training_results(config), config) for config in candidates]
    training, best = max(
        evaluated,
        key=lambda item: (
            min(result.strategy_return - result.max_drawdown for result in item[0].values()),
            sum(result.strategy_return for result in item[0].values()),
        ),
    )
    testing = {
        symbol: run_backtest(frame.iloc[splits[symbol]:], config=best)
        for symbol, frame in frames.items()
    }
    return SharedOptimizationResult(best, training, testing)
