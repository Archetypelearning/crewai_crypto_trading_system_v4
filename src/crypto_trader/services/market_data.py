from __future__ import annotations

from typing import Iterable


BASE_PRICES = {
    "BTCUSDT": 68500.0,
    "ETHUSDT": 3350.0,
    "SOLUSDT": 182.0,
    "BNBUSDT": 610.0,
    "XRPUSDT": 0.62,
}


def get_market_context(symbols: Iterable[str]) -> str:
    lines = []
    for symbol in symbols:
        price = BASE_PRICES.get(symbol, 100.0)
        lines.append(
            f"{symbol}: price={price}, trend_hint=up, momentum_hint=moderate, volume_hint=healthy, volatility_hint=medium"
        )
    return "\n".join(lines)
