from __future__ import annotations

from dataclasses import dataclass

import pandas as pd

from src.backtest.optimizer import OptimizationResult, optimize_walk_forward


@dataclass(frozen=True)
class AssetValidation:
    symbol: str
    optimization: OptimizationResult
    passed: bool
    reasons: tuple[str, ...]


@dataclass(frozen=True)
class ValidationReport:
    assets: tuple[AssetValidation, ...]

    @property
    def ready_for_paper_trading(self) -> bool:
        return len(self.assets) >= 2 and all(asset.passed for asset in self.assets)


def validate_asset(symbol: str, frame: pd.DataFrame) -> AssetValidation:
    result = optimize_walk_forward(frame)
    test = result.testing
    reasons: list[str] = []
    if test.total_trades < 5:
        reasons.append("test döneminde en az 5 işlem gerekli")
    if test.pnl <= 0:
        reasons.append("test PnL pozitif değil")
    if test.average_return <= 0:
        reasons.append("ortalama işlem getirisi pozitif değil")
    if test.max_drawdown > 10:
        reasons.append("maksimum drawdown %10 sınırını aşıyor")
    return AssetValidation(symbol, result, not reasons, tuple(reasons))


def validate_assets(frames: dict[str, pd.DataFrame]) -> ValidationReport:
    if len(frames) < 2:
        raise ValueError("validation requires at least two assets")
    return ValidationReport(tuple(validate_asset(symbol, frame) for symbol, frame in frames.items()))
