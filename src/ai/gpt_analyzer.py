from __future__ import annotations

import os

import httpx

from src.ai.models import Analysis, analysis_prompt


async def analyze(snapshot: dict[str, object]) -> Analysis:
    key = os.getenv("OPENAI_API_KEY")
    if not key:
        raise RuntimeError("OPENAI_API_KEY is required")
    async with httpx.AsyncClient(timeout=30) as client:
        response = await client.post(
            "https://api.openai.com/v1/chat/completions",
            headers={"Authorization": f"Bearer {key}"},
            json={"model": os.getenv("OPENAI_MODEL", "gpt-4.1-mini"), "messages": [{"role": "user", "content": analysis_prompt(snapshot)}], "temperature": 0},
        )
        response.raise_for_status()
        return Analysis.from_text("openai", response.json()["choices"][0]["message"]["content"])
