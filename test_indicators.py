# tests/test_indicators.py — Unit tests for technical indicator engine
# Author: Sarth Hemant Joshi | github.com/SarthJoshi

import pytest
from app.services.indicators import sma, ema, rsi, macd, bollinger_bands, compute_all

# Sample price series (20 trading days)
PRICES = [
    100.0, 102.5, 101.0, 103.5, 105.0,
    104.0, 106.5, 108.0, 107.5, 109.0,
    110.5, 109.0, 111.0, 112.5, 111.5,
    113.0, 114.5, 113.5, 115.0, 116.0,
    115.5, 117.0, 118.5, 117.5, 119.0,
    120.5, 119.5, 121.0, 122.5, 121.5,
]

VOLUMES = [1_000_000] * len(PRICES)


class TestSMA:
    def test_sma_first_n_minus_1_are_none(self):
        result = sma(PRICES, 5)
        assert all(v is None for v in result[:4])

    def test_sma_5_first_value(self):
        result = sma(PRICES, 5)
        expected = sum(PRICES[:5]) / 5
        assert result[4] == pytest.approx(expected, rel=1e-6)

    def test_sma_output_length_matches_input(self):
        assert len(sma(PRICES, 10)) == len(PRICES)

    def test_sma_20_returns_value_at_index_19(self):
        result = sma(PRICES, 20)
        assert result[18] is None
        assert result[19] is not None

    def test_sma_period_1_equals_prices(self):
        result = sma(PRICES, 1)
        assert result == pytest.approx(PRICES, rel=1e-6)


class TestEMA:
    def test_ema_output_length(self):
        assert len(ema(PRICES, 12)) == len(PRICES)

    def test_ema_first_value_equals_sma_seed(self):
        result   = ema(PRICES, 5)
        expected = sum(PRICES[:5]) / 5
        assert result[4] == pytest.approx(expected, rel=1e-6)

    def test_ema_reacts_faster_than_sma(self):
        """EMA should weight recent data more — diverge from SMA on trend."""
        sma_vals = sma(PRICES, 10)
        ema_vals = ema(PRICES, 10)
        # On an uptrend, EMA should be above SMA (more responsive to recent prices)
        last_sma = next(v for v in reversed(sma_vals) if v is not None)
        last_ema = next(v for v in reversed(ema_vals) if v is not None)
        assert last_ema > last_sma

    def test_ema_insufficient_data(self):
        result = ema([1.0, 2.0], period=5)
        assert all(v is None for v in result)


class TestRSI:
    def test_rsi_output_length(self):
        assert len(rsi(PRICES, 14)) == len(PRICES)

    def test_rsi_range_0_to_100(self):
        vals = [v for v in rsi(PRICES, 14) if v is not None]
        assert all(0 <= v <= 100 for v in vals)

    def test_rsi_uptrend_above_50(self):
        """Consistent uptrend prices should give RSI > 50."""
        uptrend = [100 + i * 0.5 for i in range(30)]
        vals = [v for v in rsi(uptrend, 14) if v is not None]
        assert all(v > 50 for v in vals)

    def test_rsi_downtrend_below_50(self):
        """Consistent downtrend should give RSI < 50."""
        downtrend = [100 - i * 0.5 for i in range(30)]
        vals = [v for v in rsi(downtrend, 14) if v is not None]
        assert all(v < 50 for v in vals)

    def test_rsi_all_gains_returns_100(self):
        """All gains → RSI = 100."""
        all_up = [100 + i for i in range(20)]
        vals = [v for v in rsi(all_up, 14) if v is not None]
        assert vals[-1] == pytest.approx(100.0)


class TestMACD:
    def test_macd_returns_three_keys(self):
        result = macd(PRICES)
        assert "macd" in result
        assert "signal" in result
        assert "histogram" in result

    def test_macd_output_lengths_match(self):
        result = macd(PRICES)
        assert len(result["macd"])     == len(PRICES)
        assert len(result["signal"])   == len(PRICES)
        assert len(result["histogram"])== len(PRICES)

    def test_histogram_equals_macd_minus_signal(self):
        result = macd(PRICES)
        for m, s, h in zip(result["macd"], result["signal"], result["histogram"]):
            if m is not None and s is not None and h is not None:
                assert h == pytest.approx(m - s, rel=1e-5)


class TestBollingerBands:
    def test_bb_returns_three_bands(self):
        result = bollinger_bands(PRICES, 20)
        assert "upper" in result
        assert "middle" in result
        assert "lower" in result

    def test_upper_above_middle_above_lower(self):
        result = bollinger_bands(PRICES, 20)
        for u, m, l in zip(result["upper"], result["middle"], result["lower"]):
            if all(v is not None for v in [u, m, l]):
                assert u >= m >= l

    def test_bb_width_positive(self):
        result = bollinger_bands(PRICES, 20)
        widths = [
            u - l for u, l in zip(result["upper"], result["lower"])
            if u is not None and l is not None
        ]
        assert all(w >= 0 for w in widths)


class TestComputeAll:
    def test_returns_dict(self):
        result = compute_all(PRICES, VOLUMES)
        assert isinstance(result, dict)

    def test_contains_key_indicators(self):
        result = compute_all(PRICES, VOLUMES)
        for key in ["price", "rsi_14", "sma_20", "above_sma_50"]:
            assert key in result

    def test_insufficient_data_returns_empty(self):
        result = compute_all([100.0] * 10)
        assert result == {}
