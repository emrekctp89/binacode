from __future__ import annotations

import os

import httpx

from src.ai.models import Analysis, analysis_prompt


async def analyze(snapshot: dict[str, object]) -> Analysis:
    key = os.getenv("GEMINI_API_KEY")
    if not key:
        raise RuntimeError("GEMINI_API_KEY is required")
    model = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
    async with httpx.AsyncClient(timeout=30) as client:
        response = await client.post(
            f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
            params={"key": key},
            json={"contents": [{"parts": [{"text": analysis_prompt(snapshot)}]}], "generationConfig": {"temperature": 0, "responseMimeType": "application/json"}},
        )
        response.raise_for_status()
        text = response.json()["candidates"][0]["content"]["parts"][0]["text"]
        return Analysis.from_text("gemini", text)
