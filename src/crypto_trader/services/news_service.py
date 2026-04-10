from __future__ import annotations

from datetime import datetime, timezone


def get_daily_news_context() -> str:
    return (
        f"Timestamp: {datetime.now(timezone.utc).isoformat()}\n"
        "Macro: Placeholder for rates, inflation, jobs, liquidity, dollar strength.\n"
        "Politics: Placeholder for sanctions, elections, trade policy, conflict risk.\n"
        "Crypto: Placeholder for ETF flows, exchange/regulatory headlines, hacks, listings.\n"
        "Task: Rank the strongest crypto pairs for today's trading watchlist."
    )
