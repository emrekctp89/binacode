from src.backtest.validation import validate_assets
from src.backtest.strategy import StrategyConfig
from tests.test_backtest import price_frame


def test_readiness_requires_every_asset_to_pass(monkeypatch) -> None:
    monkeypatch.setattr("src.backtest.optimizer.candidate_configs", lambda maximum: [StrategyConfig()])
    report = validate_assets({"BTC/USDT": price_frame(400), "ETH/USDT": price_frame(400)})
    assert len(report.assets) == 2
    assert report.ready_for_paper_trading == all(item.passed for item in report.assets)


def test_readiness_requires_multiple_assets(monkeypatch) -> None:
    monkeypatch.setattr("src.backtest.optimizer.candidate_configs", lambda maximum: [StrategyConfig()])
    try:
        validate_assets({"BTC/USDT": price_frame(400)})
    except ValueError as error:
        assert "two assets" in str(error)
    else:
        raise AssertionError("single-asset validation must fail")
