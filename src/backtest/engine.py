from __future__ import annotations

from dataclasses import asdict, dataclass

import pandas as pd

from src.backtest.strategy import StrategyConfig, indicator_signal, prepare_strategy_data
from src.data.indicators import add_indicators


@dataclass(frozen=True)
class BacktestResult:
    period: str
    total_trades: int
    win_rate: float
    pnl: float
    average_return: float
    max_drawdown: float
    strategy_return: float
    benchmark_return: float
    excess_return: float

    def to_dict(self) -> dict[str, str | int | float]:
        return asdict(self)


def run_backtest(
    frame: pd.DataFrame,
    initial_balance: float = 10_000.0,
    fee_rate: float = 0.001,
    config: StrategyConfig = StrategyConfig(),
) -> BacktestResult:
    if initial_balance <= 0 or not 0 <= fee_rate < 1:
        raise ValueError("invalid initial_balance or fee_rate")
    data = prepare_strategy_data(add_indicators(frame), config)
    minimum = config.slow_ema + 1
    if len(data) < minimum:
        raise ValueError(f"at least {minimum} candles are required")
    data["signal"] = data.apply(lambda row: indicator_signal(row, config), axis=1)

    cash, quantity, entry_cost, entry_price, peak_close = initial_balance, 0.0, 0.0, 0.0, 0.0
    returns: list[float] = []
    equity_curve: list[float] = [initial_balance]
    # A signal generated at candle i is executed at candle i+1 open.
    for index in range(1, len(data)):
        prior_signal = data.iloc[index - 1]["signal"]
        price = float(data.iloc[index]["open"])
        current_close = float(data.iloc[index]["close"])
        prior_close = float(data.iloc[index - 1]["close"])
        risk_exit = quantity > 0 and (
            prior_close <= entry_price * (1 - config.stop_loss)
            or prior_close >= entry_price * (1 + config.take_profit)
            or prior_close <= peak_close * (1 - config.trailing_stop)
        )
        if prior_signal == "buy" and quantity == 0 and price > 0:
            atr_pct = float(data.iloc[index - 1].get("atr_pct", config.volatility_target))
            volatility_size = config.volatility_target / atr_pct if atr_pct > 0 else config.position_size
            effective_size = min(config.position_size, volatility_size)
            entry_cost = cash * effective_size
            entry_price = price
            peak_close = price
            quantity = entry_cost * (1 - fee_rate) / price
            cash -= entry_cost
        elif quantity > 0 and (prior_signal == "sell" or risk_exit):
            proceeds = quantity * price * (1 - fee_rate)
            returns.append((proceeds - entry_cost) / entry_cost)
            cash += proceeds
            quantity, entry_cost, entry_price, peak_close = 0.0, 0.0, 0.0, 0.0
        equity_curve.append(cash + quantity * current_close)
        if quantity > 0:
            peak_close = max(peak_close, current_close)

    if quantity > 0:
        proceeds = quantity * float(data.iloc[-1]["close"]) * (1 - fee_rate)
        returns.append((proceeds - entry_cost) / entry_cost)
        cash = proceeds
        equity_curve[-1] = cash

    equity = pd.Series(equity_curve, dtype=float)
    drawdown = equity / equity.cummax() - 1
    total = len(returns)
    strategy_return = (cash / initial_balance - 1) * 100
    benchmark_return = (
        (float(data.iloc[-1]["close"]) * (1 - fee_rate))
        / (float(data.iloc[1]["open"]) / (1 - fee_rate)) - 1
    ) * 100
    return BacktestResult(
        period="backtest",
        total_trades=total,
        win_rate=round((sum(value > 0 for value in returns) / total * 100) if total else 0.0, 3),
        pnl=round(cash - initial_balance, 8),
        average_return=round((sum(returns) / total * 100) if total else 0.0, 5),
        max_drawdown=round(abs(float(drawdown.min())) * 100, 5),
        strategy_return=round(strategy_return, 5),
        benchmark_return=round(benchmark_return, 5),
        excess_return=round(strategy_return - benchmark_return, 5),
    )
