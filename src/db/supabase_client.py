from __future__ import annotations

import os

from dotenv import load_dotenv
from supabase import Client, create_client


def get_supabase_client() -> Client:
    load_dotenv()
    url, key = os.getenv("SUPABASE_URL"), os.getenv("SUPABASE_KEY")
    if not url or not key:
        raise RuntimeError("SUPABASE_URL and SUPABASE_KEY are required")
    return create_client(url, key)


def save_performance(metrics: dict[str, object]) -> dict[str, object]:
    payload = {
        "period": metrics["period"],
        "total_trades": metrics["total_trades"],
        "win_rate": metrics["win_rate"],
        "pnl": metrics["pnl"],
        "average_return": metrics.get("average_return", 0),
        "max_drawdown": metrics.get("max_drawdown", 0),
        "strategy_return": metrics.get("strategy_return", 0),
        "benchmark_return": metrics.get("benchmark_return", 0),
        "excess_return": metrics.get("excess_return", 0),
    }
    response = get_supabase_client().table("performance").insert(payload).execute()
    return response.data[0] if response.data else payload
