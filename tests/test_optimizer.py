from src.backtest.optimizer import optimize_walk_forward
from tests.test_backtest import price_frame


def test_optimizer_returns_separate_training_and_testing_results() -> None:
    result = optimize_walk_forward(price_frame(300))
    assert result.training.period == "backtest"
    assert result.testing.period == "backtest"
    assert 0 < result.config.position_size <= 1
