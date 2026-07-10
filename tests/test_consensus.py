import pytest

from src.ai.consensus import analyze_all, build_consensus
from src.ai.models import Analysis


def test_consensus_uses_majority_and_matching_confidence() -> None:
    result = build_consensus([
        Analysis("openai", "buy", 80, "a"), Analysis("xai", "buy", 60, "b"), Analysis("gemini", "sell", 90, "c")
    ])
    assert result["direction"] == "buy"
    assert result["confidence"] == 70


@pytest.mark.asyncio
async def test_models_are_called_with_same_snapshot(monkeypatch: pytest.MonkeyPatch) -> None:
    seen = []
    async def fake(snapshot):
        seen.append(snapshot)
        return Analysis(str(len(seen)), "hold", 50, "test")
    monkeypatch.setattr("src.ai.consensus.gpt_analyzer.analyze", fake)
    monkeypatch.setattr("src.ai.consensus.grok_analyzer.analyze", fake)
    monkeypatch.setattr("src.ai.consensus.gemini_analyzer.analyze", fake)
    snapshot = {"close": 100}
    assert len(await analyze_all(snapshot)) == 3
    assert seen == [snapshot, snapshot, snapshot]
