from __future__ import annotations

from datetime import datetime, timezone

from crypto_trader.agents.crew_setup import run_research_crew
from crypto_trader.config.settings import get_settings
from crypto_trader.services.binance_gateway import BinanceGateway
from crypto_trader.services.market_data import get_market_context
from crypto_trader.services.news_service import get_daily_news_context
from crypto_trader.services.risk_engine import RiskEngine
from crypto_trader.services.setup_agent import run_setup_checks


def _agent_summary(stage: str, agent: str, status: str, brief: str, output_summary: str) -> dict:
    return {
        "stage": stage,
        "agent": agent,
        "status": status,
        "brief": brief,
        "output_summary": output_summary,
    }


def run_daily_flow(stop_new_trades: bool = False) -> dict:
    settings = get_settings()
    timeline = []
    agent_summaries = []

    setup = run_setup_checks()
    timeline.append({"stage": "setup", "status": setup["status"], "timestamp": datetime.now(timezone.utc).isoformat()})
    agent_summaries.append(
        _agent_summary(
            "1",
            "Setup & Environment Agent",
            setup["status"],
            "Validated runtime, env file, Streamlit, Ollama, packaging, and Binance toggle.",
            setup["summary"],
        )
    )

    news_context = get_daily_news_context()
    market_context = get_market_context(symbols=settings.symbols)
    timeline.append({"stage": "context", "status": "completed", "timestamp": datetime.now(timezone.utc).isoformat()})

    research_report, technical_report, trade_plan_report = run_research_crew(news_context, market_context)

    agent_summaries.append(
        _agent_summary(
            "2",
            "Research Agent",
            "completed",
            "Explored macro, politics, and crypto context to shortlist tradable pairs.",
            research_report.summary,
        )
    )
    agent_summaries.append(
        _agent_summary(
            "3",
            "Technical Screening Agent",
            "completed",
            "Scored shortlisted pairs across trend, momentum, volatility, volume, and structure.",
            technical_report.summary,
        )
    )
    agent_summaries.append(
        _agent_summary(
            "4",
            "Trade Planning Agent",
            "completed",
            "Built conservative entries, stops, targets, and likely price envelopes.",
            trade_plan_report.summary,
        )
    )

    gateway = BinanceGateway()
    account = gateway.get_account_snapshot()
    binance_status = gateway.status()
    risk_engine = RiskEngine()

    decisions = []
    for plan in trade_plan_report.plans:
        decision = risk_engine.evaluate(plan, account)
        execution_result = None

        if stop_new_trades:
            decision.status = "SKIPPED"
            decision.reason = "Stopped by UI control"
        elif decision.status in {"APPROVED", "PENDING"}:
            execution_result = gateway.place_order(decision)

        decisions.append(
            {
                "symbol": plan.symbol,
                "recommendation": plan.recommendation,
                "decision_status": decision.status,
                "decision_reason": decision.reason,
                "approved_notional": decision.approved_notional,
                "execution_result": execution_result,
            }
        )

    agent_summaries.append(
        _agent_summary(
            "5",
            "Risk Engine",
            "completed",
            "Applied simple paper-risk constraints and notional sizing.",
            f"{sum(1 for d in decisions if d['decision_status']=='APPROVED')} approved, {sum(1 for d in decisions if d['decision_status']!='APPROVED')} skipped.",
        )
    )
    exec_status = "skipped" if binance_status != "connected" else "completed"
    exec_brief = "Skipped exchange routing because Binance is disabled or keys are missing." if binance_status != "connected" else "Exchange gateway available."
    agent_summaries.append(
        _agent_summary(
            "6",
            "Binance Gateway / Execution Agent",
            exec_status,
            exec_brief,
            account.note or binance_status,
        )
    )

    timeline.append({"stage": "execution", "status": exec_status, "timestamp": datetime.now(timezone.utc).isoformat()})

    plans = trade_plan_report.plans
    avg_gain = round(sum(p.expected_gain_score for p in plans) / len(plans), 2) if plans else 0
    avg_risk = round(sum(p.risk_score for p in plans) / len(plans), 2) if plans else 0

    return {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "setup": setup,
        "research_report": research_report.model_dump(),
        "technical_report": technical_report.model_dump(),
        "trade_plan_report": trade_plan_report.model_dump(),
        "account": account.model_dump(),
        "decisions": decisions,
        "timeline": timeline,
        "agent_summaries": agent_summaries,
        "summary": {
            "trading_mode": settings.trading_mode,
            "binance_status": binance_status,
            "average_gain": avg_gain,
            "average_risk": avg_risk,
            "binance_enabled": settings.binance_enabled,
            "stop_new_trades": stop_new_trades,
        },
    }
