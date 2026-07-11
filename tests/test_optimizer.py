from src.backtest.optimizer import optimize_shared, optimize_walk_forward
from src.backtest.strategy import StrategyConfig
from tests.test_backtest import price_frame


def test_optimizer_returns_separate_training_and_testing_results(monkeypatch) -> None:
    monkeypatch.setattr("src.backtest.optimizer.candidate_configs", lambda maximum: [StrategyConfig()])
    result = optimize_walk_forward(price_frame(300))
    assert result.training.period == "backtest"
    assert result.testing.period == "backtest"
    assert 0 < result.config.position_size <= 1


def test_shared_optimizer_uses_one_config_for_all_assets(monkeypatch) -> None:
    monkeypatch.setattr("src.backtest.optimizer.candidate_configs", lambda maximum: [StrategyConfig()])
    result = optimize_shared({"BTC": price_frame(400), "ETH": price_frame(400)})
    assert set(result.training) == {"BTC", "ETH"}
    assert set(result.testing) == {"BTC", "ETH"}
