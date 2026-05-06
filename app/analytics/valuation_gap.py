from __future__ import annotations


def gap_percent(current_price: float, trend_price: float) -> float:
    if trend_price == 0:
        return 0.0
    return ((current_price - trend_price) / trend_price) * 100.0
