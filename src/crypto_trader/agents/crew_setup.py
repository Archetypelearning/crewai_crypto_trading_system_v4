from __future__ import annotations

from crypto_trader.models.signals import (
    RankedPair,
    ResearchReport,
    TechnicalRank,
    TechnicalScreenReport,
    TradePlan,
    TradePlanReport,
)

BASE_PRICES = {
    "BTCUSDT": 68500.0,
    "ETHUSDT": 3350.0,
    "SOLUSDT": 182.0,
    "BNBUSDT": 610.0,
}

def run_research_crew(news_context: str, market_context: str) -> tuple[ResearchReport, TechnicalScreenReport, TradePlanReport]:
    pairs = [
        RankedPair(
            symbol="BTCUSDT",
            direction_bias="LONG",
            news_impact_score=7.8,
            risk_score=4.3,
            expected_gain_score=7.1,
            confidence_score=7.6,
            rationale="Resilient macro-sensitive leader with healthy liquidity.",
        ),
        RankedPair(
            symbol="ETHUSDT",
            direction_bias="LONG",
            news_impact_score=7.1,
            risk_score=4.9,
            expected_gain_score=6.8,
            confidence_score=7.0,
            rationale="Strong beta to broad market continuation and ecosystem strength.",
        ),
        RankedPair(
            symbol="SOLUSDT",
            direction_bias="LONG",
            news_impact_score=6.7,
            risk_score=6.1,
            expected_gain_score=7.9,
            confidence_score=6.8,
            rationale="Higher upside candidate but with wider risk profile.",
        ),
    ]
    research = ResearchReport(
        summary="Shortlisted liquid pairs with favorable bias and balanced risk/gain characteristics.",
        pairs=pairs,
    )

    rankings = []
    plans = []
    for p in pairs:
        base = BASE_PRICES[p.symbol]
        low = round(base * (1 - (0.018 + p.risk_score / 300)), 4)
        high = round(base * (1 + (0.02 + p.expected_gain_score / 250)), 4)
        total = round((p.expected_gain_score + p.confidence_score + 10 - p.risk_score) / 3, 2)
        rankings.append(
            TechnicalRank(
                symbol=p.symbol,
                trend_score=round(6.5 + p.confidence_score / 5, 2),
                momentum_score=round(6.0 + p.expected_gain_score / 5, 2),
                volatility_score=round(5.0 + p.risk_score / 4, 2),
                volume_score=7.2,
                structure_score=6.9,
                technical_total_score=total,
                likely_range_low=low,
                likely_range_high=high,
                technical_summary=f"Likely range between {low} and {high} with continuation bias.",
            )
        )

        entry = round((base + low) / 2, 4)
        stop = round(low * 0.995, 4)
        tp1 = round(base * (1 + p.expected_gain_score / 220), 4)
        tp2 = round(high * 0.998, 4)
        rr = round((tp1 - entry) / max(entry - stop, 1e-9), 2)
        plans.append(
            TradePlan(
                symbol=p.symbol,
                side="BUY" if p.direction_bias == "LONG" else "SELL",
                entry=entry,
                stop=stop,
                take_profit_1=tp1,
                take_profit_2=tp2,
                likely_range_low=low,
                likely_range_high=high,
                leverage_max=1,
                risk_reward_ratio=rr,
                confidence=p.confidence_score,
                recommendation="Watch / staged entry" if p.risk_score < 5.5 else "Smaller size / breakout only",
                notes=f"Bias={p.direction_bias}. Use likely range as planning envelope.",
                expected_gain_score=p.expected_gain_score,
                risk_score=p.risk_score,
            )
        )

    technical = TechnicalScreenReport(
        summary="Screened the shortlist across trend, momentum, volatility, volume, and structure.",
        rankings=rankings,
    )
    planning = TradePlanReport(
        summary="Generated conservative trade plans with likely price ranges and target structure.",
        plans=plans,
    )
    return research, technical, planning
