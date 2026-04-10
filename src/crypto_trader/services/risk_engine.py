from __future__ import annotations

from crypto_trader.models.signals import AccountSnapshot, RiskDecision, TradePlan


class RiskEngine:
    def evaluate(self, plan: TradePlan, account: AccountSnapshot | dict) -> RiskDecision:
        balance = account.available_balance if hasattr(account, "available_balance") else float(account.get("available_balance", 10000.0))
        if plan.risk_score >= 7.5:
            return RiskDecision(symbol=plan.symbol, status="SKIPPED", reason="Risk score too high", mode="paper")
        notional = min(balance * 0.02, 500.0)
        return RiskDecision(
            symbol=plan.symbol,
            status="APPROVED",
            reason="Passed paper risk checks",
            approved_notional=round(notional, 2),
            mode="paper",
        )
