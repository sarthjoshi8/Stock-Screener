# models/schemas.py — Pydantic request/response models
# Author: Sarth Hemant Joshi | github.com/SarthJoshi

from pydantic import BaseModel, Field, validator
from typing   import Optional
from datetime import datetime


class StockQuote(BaseModel):
    symbol:     str
    price:      float
    change:     float
    change_pct: float
    open:       Optional[float]
    high:       Optional[float]
    low:        Optional[float]
    volume:     Optional[int]
    prev_close: Optional[float]
    source:     Optional[str]


class OHLCVBar(BaseModel):
    date:   str
    open:   float
    high:   float
    low:    float
    close:  float
    volume: int


class StockWithIndicators(BaseModel):
    symbol:      str
    name:        Optional[str]
    sector:      Optional[str]
    price:       Optional[float]
    change_pct:  Optional[float]
    market_cap:  Optional[float]
    pe_ratio:    Optional[float]
    rsi_14:      Optional[float]
    macd_line:   Optional[float]
    sma_20:      Optional[float]
    sma_50:      Optional[float]
    above_sma_50: Optional[bool]
    above_sma_200:Optional[bool]


class ScreenerFilters(BaseModel):
    min_price:      Optional[float] = None
    max_price:      Optional[float] = None
    min_pe:         Optional[float] = None
    max_pe:         Optional[float] = None
    min_market_cap: Optional[float] = None
    min_rsi:        Optional[float] = None
    max_rsi:        Optional[float] = None
    sector:         Optional[str]   = None
    above_sma_50:   Optional[bool]  = None
    above_sma_200:  Optional[bool]  = None
    min_volume:     Optional[int]   = None
    min_change_pct: Optional[float] = None
    max_change_pct: Optional[float] = None

    class Config:
        json_schema_extra = {
            "example": {
                "max_rsi":       30,
                "above_sma_200": True,
                "min_market_cap":1_000_000_000,
                "sector":        "Technology",
            }
        }


class PortfolioHolding(BaseModel):
    symbol:     str
    qty:        float = Field(..., gt=0)
    buy_price:  float = Field(..., gt=0)
    buy_date:   Optional[datetime] = None
    notes:      Optional[str]      = None


class PortfolioHoldingOut(PortfolioHolding):
    id:             int
    current_price:  Optional[float]
    pnl:            Optional[float]
    pnl_pct:        Optional[float]
    current_value:  Optional[float]


class AlertCreate(BaseModel):
    symbol:      str
    target_price:float
    direction:   str  # "above" or "below"

    @validator("direction")
    def validate_direction(cls, v):
        if v not in ("above", "below"):
            raise ValueError('direction must be "above" or "below"')
        return v
