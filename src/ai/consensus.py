from __future__ import annotations

import asyncio
from collections import Counter

from src.ai import gemini_analyzer, gpt_analyzer, grok_analyzer
from src.ai.models import Analysis


async def analyze_all(snapshot: dict[str, object]) -> list[Analysis]:
    """Call all providers concurrently; fail closed if any provider fails."""
    return list(await asyncio.gather(
        gpt_analyzer.analyze(snapshot), grok_analyzer.analyze(snapshot), gemini_analyzer.analyze(snapshot)
    ))


def build_consensus(analyses: list[Analysis]) -> dict[str, object]:
    if len(analyses) != 3:
        raise ValueError("consensus requires exactly three analyses")
    counts = Counter(item.direction for item in analyses)
    direction, votes = counts.most_common(1)[0]
    if votes < 2:
        direction = "hold"
    matching = [item for item in analyses if item.direction == direction]
    confidence = sum(item.confidence for item in matching) / len(matching) if matching else 0.0
    return {
        "direction": direction,
        "confidence": round(confidence, 2),
        "ai_sources": {item.source: {"direction": item.direction, "confidence": item.confidence, "reason": item.reason} for item in analyses},
    }


async def consensus_for(snapshot: dict[str, object]) -> dict[str, object]:
    return build_consensus(await analyze_all(snapshot))
