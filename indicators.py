# services/indicators.py — Technical Indicator Engine
# Author: Sarth Hemant Joshi | github.com/SarthJoshi
#
# Pure Python implementations of common technical indicators.
# All functions accept a list of closing prices (floats) and return
# a list of the same length, with None for periods with insufficient data.

from typing import Optional
import statistics
import math


def sma(prices: list[float], period: int) -> list[Optional[float]]:
    """
    Simple Moving Average.
    SMA(t) = average of prices[t-period+1 : t+1]
    """
    result = []
    for i in range(len(prices)):
        if i < period - 1:
            result.append(None)
        else:
            window = prices[i - period + 1 : i + 1]
            result.append(sum(window) / period)
    return result


def ema(prices: list[float], period: int) -> list[Optional[float]]:
    """
    Exponential Moving Average.
    Uses multiplier k = 2 / (period + 1).
    First EMA = SMA of first `period` values.
    """
    if len(prices) < period:
        return [None] * len(prices)

    k = 2 / (period + 1)
    result: list[Optional[float]] = [None] * (period - 1)

    # Seed with SMA
    first_ema = sum(prices[:period]) / period
    result.append(first_ema)

    for price in prices[period:]:
        prev = result[-1]
        result.append(price * k + prev * (1 - k))

    return result


def rsi(prices: list[float], period: int = 14) -> list[Optional[float]]:
    """
    Relative Strength Index (Wilder's smoothing).
    RSI = 100 - 100 / (1 + RS)  where RS = avg_gain / avg_loss
    """
    if len(prices) < period + 1:
        return [None] * len(prices)

    result: list[Optional[float]] = [None] * period
    changes = [prices[i] - prices[i - 1] for i in range(1, len(prices))]

    gains  = [max(c, 0) for c in changes]
    losses = [abs(min(c, 0)) for c in changes]

    # Initial averages
    avg_gain = sum(gains[:period])  / period
    avg_loss = sum(losses[:period]) / period

    def _rsi_val(ag, al):
        if al == 0:
            return 100.0
        return 100 - 100 / (1 + ag / al)

    result.append(_rsi_val(avg_gain, avg_loss))

    # Wilder's smoothing
    for i in range(period, len(changes)):
        avg_gain = (avg_gain * (period - 1) + gains[i])  / period
        avg_loss = (avg_loss * (period - 1) + losses[i]) / period
        result.append(_rsi_val(avg_gain, avg_loss))

    return result


def macd(
    prices: list[float],
    fast: int = 12,
    slow: int = 26,
    signal: int = 9,
) -> dict[str, list[Optional[float]]]:
    """
    MACD = EMA(fast) - EMA(slow)
    Signal = EMA(MACD, signal_period)
    Histogram = MACD - Signal
    """
    ema_fast   = ema(prices, fast)
    ema_slow   = ema(prices, slow)

    macd_line = [
        f - s if f is not None and s is not None else None
        for f, s in zip(ema_fast, ema_slow)
    ]

    # EMA of MACD (only non-None values seeded correctly)
    valid_macd = [(i, v) for i, v in enumerate(macd_line) if v is not None]
    signal_line: list[Optional[float]] = [None] * len(prices)

    if len(valid_macd) >= signal:
        vals = [v for _, v in valid_macd]
        ema_signal = ema(vals, signal)
        for j, (orig_i, _) in enumerate(valid_macd):
            signal_line[orig_i] = ema_signal[j]

    histogram = [
        m - s if m is not None and s is not None else None
        for m, s in zip(macd_line, signal_line)
    ]

    return {"macd": macd_line, "signal": signal_line, "histogram": histogram}


def bollinger_bands(
    prices: list[float],
    period: int = 20,
    std_dev: float = 2.0,
) -> dict[str, list[Optional[float]]]:
    """
    Bollinger Bands:
      Middle Band = SMA(period)
      Upper Band  = Middle + std_dev * rolling_stdev
      Lower Band  = Middle - std_dev * rolling_stdev
    """
    middle = sma(prices, period)
    upper: list[Optional[float]]  = []
    lower: list[Optional[float]]  = []

    for i in range(len(prices)):
        if i < period - 1:
            upper.append(None)
            lower.append(None)
        else:
            window = prices[i - period + 1 : i + 1]
            sd = statistics.pstdev(window)
            upper.append(middle[i] + std_dev * sd)
            lower.append(middle[i] - std_dev * sd)

    return {"upper": upper, "middle": middle, "lower": lower}


def volume_sma(volumes: list[float], period: int = 20) -> list[Optional[float]]:
    """Simple moving average of volume — used to flag abnormal volume spikes."""
    return sma(volumes, period)


def compute_all(closes: list[float], volumes: list[float] = None) -> dict:
    """
    Compute all indicators and return latest values as a summary dict.
    Useful for screener filters.
    """
    if len(closes) < 26:
        return {}

    rsi_vals  = rsi(closes, 14)
    macd_vals = macd(closes)
    bb        = bollinger_bands(closes, 20)
    sma_20    = sma(closes, 20)
    sma_50    = sma(closes, 50)
    sma_200   = sma(closes, 200)
    ema_12    = ema(closes, 12)

    current_price = closes[-1]

    def last(lst):
        for v in reversed(lst):
            if v is not None:
                return round(v, 4)
        return None

    return {
        "price":          round(current_price, 2),
        "rsi_14":         last(rsi_vals),
        "macd_line":      last(macd_vals["macd"]),
        "macd_signal":    last(macd_vals["signal"]),
        "macd_histogram": last(macd_vals["histogram"]),
        "bb_upper":       last(bb["upper"]),
        "bb_middle":      last(bb["middle"]),
        "bb_lower":       last(bb["lower"]),
        "sma_20":         last(sma_20),
        "sma_50":         last(sma_50),
        "sma_200":        last(sma_200),
        "ema_12":         last(ema_12),
        "above_sma_20":   current_price > last(sma_20)  if last(sma_20)  else None,
        "above_sma_50":   current_price > last(sma_50)  if last(sma_50)  else None,
        "above_sma_200":  current_price > last(sma_200) if last(sma_200) else None,
    }
