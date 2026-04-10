from __future__ import annotations

from crypto_trader.config.settings import get_settings
from crypto_trader.models.signals import AccountSnapshot, RiskDecision


class BinanceGateway:
    def __init__(self) -> None:
        self.settings = get_settings()

    def status(self) -> str:
        if not self.settings.binance_enabled:
            return "disabled"
        if not (self.settings.binance_api_key and self.settings.binance_api_secret):
            return "enabled_missing_keys"
        return "connected"

    def get_account_snapshot(self) -> AccountSnapshot:
        status = self.status()
        note = None
        if status == "disabled":
            note = "Binance integration disabled by config."
        elif status == "enabled_missing_keys":
            note = "Binance enabled, but API keys are missing."
        else:
            note = "Binance connected in paper-safe scaffold mode."
        return AccountSnapshot(
            exchange_status=status,
            trading_mode=self.settings.trading_mode,
            note=note,
        )

    def ping(self) -> bool:
        return self.status() == "connected"

    def place_order(self, decision: RiskDecision) -> dict:
        if self.status() != "connected":
            return {
                "status": "SKIPPED",
                "reason": "Binance not connected or disabled",
                "symbol": decision.symbol,
            }
        return {
            "status": "PAPER_ORDER_CREATED",
            "symbol": decision.symbol,
            "notional": decision.approved_notional,
            "mode": self.settings.trading_mode,
        }
