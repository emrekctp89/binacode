import pandas as pd
import pytest

from src.backtest.engine import run_backtest
from src.backtest.strategy import StrategyConfig


def price_frame(count: int = 120) -> pd.DataFrame:
    prices = [100 + index * 0.4 + ((index % 20) - 10) * 1.5 for index in range(count)]
    return pd.DataFrame({
        "timestamp": pd.date_range("2025-01-01", periods=count, freq="D", tz="UTC"),
        "open": prices, "high": [p + 2 for p in prices], "low": [p - 2 for p in prices],
        "close": prices, "volume": [1000] * count,
    })


def test_backtest_returns_all_required_metrics() -> None:
    result = run_backtest(price_frame())
    assert result.period == "backtest"
    assert 0 <= result.win_rate <= 100
    assert result.max_drawdown >= 0
    assert isinstance(result.pnl, float)


def test_backtest_executes_signal_on_following_open(monkeypatch: pytest.MonkeyPatch) -> None:
    signals = iter(["hold"] * 50 + ["buy", "hold", "sell"] + ["hold"] * 67)
    monkeypatch.setattr("src.backtest.engine.indicator_signal", lambda row, config: next(signals))
    frame = price_frame()
    frame.loc[51, "open"] = 100
    frame.loc[53, "open"] = 110
    result = run_backtest(frame, fee_rate=0, config=StrategyConfig(stop_loss=0.99, take_profit=0.99))
    assert result.total_trades == 1
    assert result.pnl == pytest.approx(500)


def test_backtest_rejects_too_little_history() -> None:
    with pytest.raises(ValueError, match="51"):
        run_backtest(price_frame(20))
