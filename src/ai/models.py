from __future__ import annotations

import json
from dataclasses import dataclass


@dataclass(frozen=True)
class Analysis:
    source: str
    direction: str
    confidence: float
    reason: str

    @classmethod
    def from_text(cls, source: str, text: str) -> "Analysis":
        cleaned = text.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()
        data = json.loads(cleaned)
        direction = str(data["direction"]).lower()
        confidence = float(data["confidence"])
        if direction not in {"buy", "sell", "hold"} or not 0 <= confidence <= 100:
            raise ValueError("AI response contains an invalid direction or confidence")
        return cls(source, direction, confidence, str(data.get("reason", "")))


def analysis_prompt(snapshot: dict[str, object]) -> str:
    return (
        "Analyze this historical market snapshot without using future data. Return only JSON with "
        'keys direction (buy|sell|hold), confidence (0-100), reason (short string). Snapshot: '
        + json.dumps(snapshot, ensure_ascii=False, default=str)
    )
