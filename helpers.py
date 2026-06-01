# utils/helpers.py — Utility helpers
# Author: Sarth Hemant Joshi | github.com/SarthJoshi

from datetime import datetime
import pytz

ET_TZ = pytz.timezone("US/Eastern")


def format_market_cap(cap: float) -> str:
    """Format large numbers: 1_500_000_000 → '1.50B'"""
    if cap is None:
        return "N/A"
    if cap >= 1_000_000_000_000:
        return f"{cap / 1_000_000_000_000:.2f}T"
    if cap >= 1_000_000_000:
        return f"{cap / 1_000_000_000:.2f}B"
    if cap >= 1_000_000:
        return f"{cap / 1_000_000:.2f}M"
    return str(cap)


def format_change(change: float, pct: float) -> str:
    """Format change: +2.35 (+1.32%)"""
    sign = "+" if change >= 0 else ""
    return f"{sign}{change:.2f} ({sign}{pct:.2f}%)"


def is_market_hours() -> bool:
    now = datetime.now(ET_TZ)
    return (
        now.weekday() < 5
        and 9 * 60 + 30 <= now.hour * 60 + now.minute <= 16 * 60
    )


def safe_round(value, decimals: int = 2):
    try:
        return round(float(value), decimals)
    except (TypeError, ValueError):
        return None
