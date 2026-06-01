# services/scheduler.py — Background price refresh scheduler
# Author: Sarth Hemant Joshi | github.com/SarthJoshi
#
# Refreshes prices every 60 seconds during US market hours (9:30–16:00 ET).
# Cached prices are broadcast to all active WebSocket subscribers.

import asyncio
from datetime import datetime, time
import pytz

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from app.services.market_data import get_quote
from app.utils.cache import set_cached_price

# Symbols to keep warm in cache (most-watched)
WATCHLIST = ["AAPL", "MSFT", "GOOGL", "AMZN", "NVDA", "META", "TSLA", "NFLX"]

ET_TZ = pytz.timezone("US/Eastern")


def is_market_open() -> bool:
    """Check if US market is currently open (Mon–Fri, 09:30–16:00 ET)."""
    now = datetime.now(ET_TZ)
    if now.weekday() >= 5:  # Saturday or Sunday
        return False
    market_open  = time(9,  30)
    market_close = time(16,  0)
    return market_open <= now.time() <= market_close


async def refresh_prices():
    """Fetch latest prices for watchlist and update cache."""
    if not is_market_open():
        return

    tasks = [get_quote(sym) for sym in WATCHLIST]
    results = await asyncio.gather(*tasks, return_exceptions=True)

    for sym, result in zip(WATCHLIST, results):
        if isinstance(result, dict):
            await set_cached_price(sym, result)


def start_scheduler():
    """Start the APScheduler background job. Call once on app startup."""
    scheduler = AsyncIOScheduler()
    scheduler.add_job(
        refresh_prices,
        trigger="interval",
        seconds=60,
        id="price_refresh",
        replace_existing=True,
    )
    scheduler.start()
    print("[Scheduler] Price refresh job started (60s interval)")
    return scheduler
