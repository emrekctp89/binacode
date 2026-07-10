from __future__ import annotations

from dataclasses import asdict, dataclass

import pandas as pd

from src.backtest.strategy import indicator_signal
from src.data.indicators import add_indicators


@dataclass(frozen=True)
class BacktestResult:
    period: str
    total_trades: int
    win_rate: float
    pnl: float
    average_return: float
    max_drawdown: float

    def to_dict(self) -> dict[str, str | int | float]:
        return asdict(self)


def run_backtest(frame: pd.DataFrame, initial_balance: float = 10_000.0, fee_rate: float = 0.001) -> BacktestResult:
    if initial_balance <= 0 or not 0 <= fee_rate < 1:
        raise ValueError("invalid initial_balance or fee_rate")
    data = add_indicators(frame).copy()
    if len(data) < 51:
        raise ValueError("at least 51 candles are required")
    data["signal"] = data.apply(indicator_signal, axis=1)

    cash, quantity, entry_cost = initial_balance, 0.0, 0.0
    returns: list[float] = []
    equity_curve: list[float] = [initial_balance]
    # A signal generated at candle i is executed at candle i+1 open.
    for index in range(1, len(data)):
        prior_signal = data.iloc[index - 1]["signal"]
        price = float(data.iloc[index]["open"])
        if prior_signal == "buy" and quantity == 0 and price > 0:
            entry_cost = cash
            quantity = cash * (1 - fee_rate) / price
            cash = 0.0
        elif prior_signal == "sell" and quantity > 0:
            proceeds = quantity * price * (1 - fee_rate)
            returns.append((proceeds - entry_cost) / entry_cost)
            cash, quantity, entry_cost = proceeds, 0.0, 0.0
        equity_curve.append(cash + quantity * float(data.iloc[index]["close"]))

    if quantity > 0:
        proceeds = quantity * float(data.iloc[-1]["close"]) * (1 - fee_rate)
        returns.append((proceeds - entry_cost) / entry_cost)
        cash = proceeds
        equity_curve[-1] = cash

    equity = pd.Series(equity_curve, dtype=float)
    drawdown = equity / equity.cummax() - 1
    total = len(returns)
    return BacktestResult(
        period="backtest",
        total_trades=total,
        win_rate=round((sum(value > 0 for value in returns) / total * 100) if total else 0.0, 3),
        pnl=round(cash - initial_balance, 8),
        average_return=round((sum(returns) / total * 100) if total else 0.0, 5),
        max_drawdown=round(abs(float(drawdown.min())) * 100, 5),
    )
