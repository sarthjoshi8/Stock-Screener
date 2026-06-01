# services/screener.py — Stock Screener Filter Engine
# Author: Sarth Hemant Joshi | github.com/SarthJoshi

from app.services.market_data import get_history, get_fundamentals, get_quote
from app.services.indicators  import compute_all
import asyncio

# Pre-defined universe of liquid stocks to screen
# In production this would be loaded from a DB / S&P 500 CSV
DEFAULT_UNIVERSE = [
    "AAPL", "MSFT", "GOOGL", "AMZN", "NVDA", "META", "TSLA", "BRK-B",
    "JPM",  "V",    "JNJ",   "WMT",  "XOM",  "MA",   "UNH",  "HD",
    "PG",   "BAC",  "ABBV",  "CVX",  "KO",   "AVGO", "PEP",  "MRK",
    "LLY",  "PFE",  "TMO",   "COST", "DIS",  "NFLX", "ADBE", "CRM",
    "ORCL", "INTC", "AMD",   "QCOM", "TXN",  "IBM",  "NOW",  "INFY",
]


async def run_screener(filters: dict, universe: list[str] = None) -> list[dict]:
    """
    Run the screener against the stock universe with given filters.

    Supported filters (all optional):
      min_price, max_price        — price range
      min_pe, max_pe              — P/E ratio range
      min_market_cap              — minimum market cap (USD)
      min_rsi, max_rsi            — RSI filter (e.g. oversold: max_rsi=30)
      sector                      — e.g. "Technology"
      above_sma_50                — True/False
      above_sma_200               — True/False
      min_volume                  — minimum average daily volume
      min_change_pct, max_change_pct — day change %
    """
    symbols = universe or DEFAULT_UNIVERSE

    # Fetch all symbols concurrently
    tasks   = [_get_stock_data(sym) for sym in symbols]
    results = await asyncio.gather(*tasks, return_exceptions=True)

    stocks = [r for r in results if isinstance(r, dict)]
    filtered = [s for s in stocks if _apply_filters(s, filters)]

    # Sort by total_clicks desc (relevance / market cap)
    filtered.sort(key=lambda x: x.get("market_cap") or 0, reverse=True)
    return filtered


async def _get_stock_data(symbol: str) -> dict:
    """Aggregate quote + fundamentals + indicators for a single symbol."""
    try:
        quote, fundamentals, history = await asyncio.gather(
            get_quote(symbol),
            get_fundamentals(symbol),
            get_history(symbol, period="1y", interval="1d"),
            return_exceptions=True,
        )

        closes  = [h["close"]  for h in history if isinstance(history, list)] if isinstance(history, list) else []
        volumes = [h["volume"] for h in history if isinstance(history, list)] if isinstance(history, list) else []

        indicators = compute_all(closes, volumes) if len(closes) >= 26 else {}

        return {
            "symbol":        symbol,
            "name":          fundamentals.get("name")        if isinstance(fundamentals, dict) else None,
            "sector":        fundamentals.get("sector")      if isinstance(fundamentals, dict) else None,
            "price":         quote.get("price")              if isinstance(quote, dict) else None,
            "change_pct":    quote.get("change_pct")         if isinstance(quote, dict) else None,
            "volume":        quote.get("volume")             if isinstance(quote, dict) else None,
            "market_cap":    fundamentals.get("market_cap")  if isinstance(fundamentals, dict) else None,
            "pe_ratio":      fundamentals.get("pe_ratio")    if isinstance(fundamentals, dict) else None,
            "dividend_yield":fundamentals.get("dividend_yield") if isinstance(fundamentals, dict) else None,
            "beta":          fundamentals.get("beta")        if isinstance(fundamentals, dict) else None,
            **indicators,
        }
    except Exception as e:
        return {}


def _apply_filters(stock: dict, f: dict) -> bool:
    """Return True if stock passes all provided filters."""
    price      = stock.get("price")
    pe         = stock.get("pe_ratio")
    market_cap = stock.get("market_cap")
    rsi_val    = stock.get("rsi_14")
    sector     = stock.get("sector", "")
    volume     = stock.get("volume")
    change_pct = stock.get("change_pct")

    checks = [
        (f.get("min_price")      is None or (price      is not None and price      >= f["min_price"])),
        (f.get("max_price")      is None or (price      is not None and price      <= f["max_price"])),
        (f.get("min_pe")         is None or (pe         is not None and pe         >= f["min_pe"])),
        (f.get("max_pe")         is None or (pe         is not None and pe         <= f["max_pe"])),
        (f.get("min_market_cap") is None or (market_cap is not None and market_cap >= f["min_market_cap"])),
        (f.get("min_rsi")        is None or (rsi_val    is not None and rsi_val    >= f["min_rsi"])),
        (f.get("max_rsi")        is None or (rsi_val    is not None and rsi_val    <= f["max_rsi"])),
        (f.get("min_volume")     is None or (volume     is not None and volume     >= f["min_volume"])),
        (f.get("min_change_pct") is None or (change_pct is not None and change_pct >= f["min_change_pct"])),
        (f.get("max_change_pct") is None or (change_pct is not None and change_pct <= f["max_change_pct"])),
        (f.get("above_sma_50")   is None or stock.get("above_sma_50")  == f["above_sma_50"]),
        (f.get("above_sma_200")  is None or stock.get("above_sma_200") == f["above_sma_200"]),
        (not f.get("sector")     or (sector and f["sector"].lower() in sector.lower())),
    ]
    return all(checks)
