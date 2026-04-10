from __future__ import annotations

from typing import List, Optional

from pydantic import BaseModel, Field


class RankedPair(BaseModel):
    symbol: str
    direction_bias: str
    news_impact_score: float
    risk_score: float
    expected_gain_score: float
    confidence_score: float
    rationale: str


class ResearchReport(BaseModel):
    summary: str
    pairs: List[RankedPair]


class TechnicalRank(BaseModel):
    symbol: str
    trend_score: float
    momentum_score: float
    volatility_score: float
    volume_score: float
    structure_score: float
    technical_total_score: float
    likely_range_low: float
    likely_range_high: float
    technical_summary: str


class TechnicalScreenReport(BaseModel):
    summary: str
    rankings: List[TechnicalRank]


class TradePlan(BaseModel):
    symbol: str
    market_type: str = "spot"
    side: str
    entry: float
    stop: float
    take_profit_1: float
    take_profit_2: float
    likely_range_low: float
    likely_range_high: float
    leverage_max: int = 1
    risk_reward_ratio: float
    confidence: float
    recommendation: str
    notes: str
    expected_gain_score: float
    risk_score: float


class TradePlanReport(BaseModel):
    summary: str
    plans: List[TradePlan]


class RiskDecision(BaseModel):
    symbol: str
    status: str
    reason: str
    approved_notional: float = 0.0
    mode: str = "paper"


class AccountSnapshot(BaseModel):
    exchange_status: str
    trading_mode: str
    available_balance: float = 10000.0
    equity: float = 10000.0
    note: Optional[str] = None
