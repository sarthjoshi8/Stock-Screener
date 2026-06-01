# routes/stocks.py — Stock data endpoints
# Author: Sarth Hemant Joshi | github.com/SarthJoshi

from fastapi import APIRouter, HTTPException, Query
from app.services.market_data import get_quote, get_history, get_fundamentals, search_symbols
from app.services.indicators  import compute_all

router = APIRouter()


@router.get("/search")
async def search(q: str = Query(..., min_length=1)):
    """Search stocks by symbol or company name."""
    return await search_symbols(q)


@router.get("/{symbol}")
async def quote(symbol: str):
    """Get real-time quote + technical indicators for a symbol."""
    try:
        q    = await get_quote(symbol)
        hist = await get_history(symbol, period="1y", interval="1d")
        closes  = [h["close"]  for h in hist]
        volumes = [h["volume"] for h in hist]
        indicators = compute_all(closes, volumes) if len(closes) >= 26 else {}
        return {**q, "indicators": indicators}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/{symbol}/history")
async def history(
    symbol:   str,
    period:   str = Query("1y",  regex="^(1d|5d|1mo|3mo|6mo|1y|2y|5y)$"),
    interval: str = Query("1d",  regex="^(1m|5m|15m|30m|1h|1d|1wk|1mo)$"),
):
    """Get OHLCV price history."""
    try:
        return await get_history(symbol, period=period, interval=interval)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/{symbol}/fundamentals")
async def fundamentals(symbol: str):
    """Get fundamental data — P/E, market cap, EPS, etc."""
    try:
        return await get_fundamentals(symbol)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
