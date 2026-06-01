# services/market_data.py — Market data fetcher (Alpha Vantage + yfinance)
# Author: Sarth Hemant Joshi | github.com/SarthJoshi

import os
import httpx
import yfinance as yf
from datetime import datetime, timedelta
from app.utils.cache import set_cache, get_cache

AV_BASE  = "https://www.alphavantage.co/query"
AV_KEY   = os.getenv("ALPHA_VANTAGE_API_KEY", "demo")

QUOTE_TTL   = 60     # 1 min cache for quotes
HISTORY_TTL = 3600   # 1 hour cache for OHLCV history
INFO_TTL    = 86400  # 24h for fundamentals


async def get_quote(symbol: str) -> dict:
    """
    Fetch real-time quote for a symbol.
    Uses Alpha Vantage GLOBAL_QUOTE endpoint.
    Falls back to yfinance if AV rate-limited.
    """
    symbol = symbol.upper()
    cache_key = f"quote:{symbol}"

    cached = await get_cache(cache_key)
    if cached:
        return cached

    try:
        async with httpx.AsyncClient(timeout=10) as client:
            resp = await client.get(AV_BASE, params={
                "function": "GLOBAL_QUOTE",
                "symbol":   symbol,
                "apikey":   AV_KEY,
            })
            resp.raise_for_status()
            raw = resp.json().get("Global Quote", {})

        if raw and raw.get("05. price"):
            data = _parse_av_quote(raw, symbol)
            await set_cache(cache_key, data, QUOTE_TTL)
            return data
    except Exception:
        pass  # Fall through to yfinance

    # yfinance fallback
    return await _yf_quote(symbol, cache_key)


async def get_history(symbol: str, period: str = "1y", interval: str = "1d") -> list[dict]:
    """
    Fetch OHLCV history using yfinance.
    period: 1d, 5d, 1mo, 3mo, 6mo, 1y, 2y, 5y
    interval: 1m, 5m, 15m, 30m, 1h, 1d, 1wk, 1mo
    """
    symbol = symbol.upper()
    cache_key = f"history:{symbol}:{period}:{interval}"

    cached = await get_cache(cache_key)
    if cached:
        return cached

    ticker = yf.Ticker(symbol)
    df     = ticker.history(period=period, interval=interval)
    df.reset_index(inplace=True)

    records = []
    for _, row in df.iterrows():
        records.append({
            "date":   str(row.get("Date") or row.get("Datetime")),
            "open":   round(float(row["Open"]),   2),
            "high":   round(float(row["High"]),   2),
            "low":    round(float(row["Low"]),    2),
            "close":  round(float(row["Close"]),  2),
            "volume": int(row["Volume"]),
        })

    await set_cache(cache_key, records, HISTORY_TTL)
    return records


async def get_fundamentals(symbol: str) -> dict:
    """
    Fetch fundamentals (P/E, market cap, EPS, dividend yield, etc.)
    using yfinance .info property.
    """
    symbol = symbol.upper()
    cache_key = f"fundamentals:{symbol}"

    cached = await get_cache(cache_key)
    if cached:
        return cached

    ticker = yf.Ticker(symbol)
    info   = ticker.info

    data = {
        "symbol":        symbol,
        "name":          info.get("shortName"),
        "sector":        info.get("sector"),
        "industry":      info.get("industry"),
        "market_cap":    info.get("marketCap"),
        "pe_ratio":      info.get("trailingPE"),
        "forward_pe":    info.get("forwardPE"),
        "eps":           info.get("trailingEps"),
        "dividend_yield":info.get("dividendYield"),
        "52w_high":      info.get("fiftyTwoWeekHigh"),
        "52w_low":       info.get("fiftyTwoWeekLow"),
        "avg_volume":    info.get("averageVolume"),
        "beta":          info.get("beta"),
        "book_value":    info.get("bookValue"),
        "pb_ratio":      info.get("priceToBook"),
        "debt_to_equity":info.get("debtToEquity"),
        "roe":           info.get("returnOnEquity"),
        "revenue_growth":info.get("revenueGrowth"),
    }

    await set_cache(cache_key, data, INFO_TTL)
    return data


async def search_symbols(query: str) -> list[dict]:
    """Search for stocks by name or symbol using Alpha Vantage SYMBOL_SEARCH."""
    try:
        async with httpx.AsyncClient(timeout=8) as client:
            resp = await client.get(AV_BASE, params={
                "function": "SYMBOL_SEARCH",
                "keywords": query,
                "apikey":   AV_KEY,
            })
            resp.raise_for_status()
            matches = resp.json().get("bestMatches", [])
            return [
                {
                    "symbol": m["1. symbol"],
                    "name":   m["2. name"],
                    "type":   m["3. type"],
                    "region": m["4. region"],
                }
                for m in matches[:8]
            ]
    except Exception:
        return []


# ── Private helpers ───────────────────────────────────────────────────────────

def _parse_av_quote(raw: dict, symbol: str) -> dict:
    price    = float(raw.get("05. price", 0))
    prev     = float(raw.get("08. previous close", price))
    change   = price - prev
    chg_pct  = (change / prev * 100) if prev else 0
    return {
        "symbol":        symbol,
        "price":         round(price, 2),
        "change":        round(change, 2),
        "change_pct":    round(chg_pct, 4),
        "open":          float(raw.get("02. open", 0)),
        "high":          float(raw.get("03. high", 0)),
        "low":           float(raw.get("04. low", 0)),
        "volume":        int(raw.get("06. volume", 0)),
        "prev_close":    round(prev, 2),
        "last_updated":  raw.get("07. latest trading day"),
        "source":        "alphavantage",
    }


async def _yf_quote(symbol: str, cache_key: str) -> dict:
    ticker = yf.Ticker(symbol)
    info   = ticker.info
    price  = info.get("regularMarketPrice") or info.get("currentPrice", 0)
    prev   = info.get("regularMarketPreviousClose", price)
    change = price - prev
    data = {
        "symbol":     symbol,
        "price":      round(float(price), 2),
        "change":     round(float(change), 2),
        "change_pct": round((change / prev * 100) if prev else 0, 4),
        "open":       info.get("regularMarketOpen", 0),
        "high":       info.get("regularMarketDayHigh", 0),
        "low":        info.get("regularMarketDayLow", 0),
        "volume":     info.get("regularMarketVolume", 0),
        "prev_close": round(float(prev), 2),
        "source":     "yfinance",
    }
    await set_cache(cache_key, data, QUOTE_TTL)
    return data
