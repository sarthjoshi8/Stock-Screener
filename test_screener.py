# tests/test_screener.py — Unit tests for screener filter engine
# Author: Sarth Hemant Joshi | github.com/SarthJoshi

import pytest
from app.services.screener import _apply_filters

# Mock stock data for filter testing
def make_stock(**overrides):
    base = {
        "symbol":        "TEST",
        "name":          "Test Corp",
        "sector":        "Technology",
        "price":         150.0,
        "change_pct":    1.5,
        "volume":        5_000_000,
        "market_cap":    500_000_000_000,
        "pe_ratio":      25.0,
        "rsi_14":        55.0,
        "above_sma_50":  True,
        "above_sma_200": True,
    }
    base.update(overrides)
    return base


class TestPriceFilter:
    def test_min_price_pass(self):
        assert _apply_filters(make_stock(price=100), {"min_price": 50}) is True

    def test_min_price_fail(self):
        assert _apply_filters(make_stock(price=30), {"min_price": 50}) is False

    def test_max_price_pass(self):
        assert _apply_filters(make_stock(price=40), {"max_price": 50}) is True

    def test_max_price_fail(self):
        assert _apply_filters(make_stock(price=60), {"max_price": 50}) is False

    def test_price_range_both_pass(self):
        assert _apply_filters(make_stock(price=75), {"min_price": 50, "max_price": 100}) is True

    def test_price_range_out_of_range(self):
        assert _apply_filters(make_stock(price=110), {"min_price": 50, "max_price": 100}) is False


class TestPEFilter:
    def test_max_pe_value_filter(self):
        assert _apply_filters(make_stock(pe_ratio=12), {"max_pe": 15}) is True

    def test_max_pe_value_reject(self):
        assert _apply_filters(make_stock(pe_ratio=20), {"max_pe": 15}) is False

    def test_pe_none_excluded(self):
        assert _apply_filters(make_stock(pe_ratio=None), {"max_pe": 15}) is False


class TestRSIFilter:
    def test_oversold_pass(self):
        assert _apply_filters(make_stock(rsi_14=25), {"max_rsi": 30}) is True

    def test_oversold_fail(self):
        assert _apply_filters(make_stock(rsi_14=45), {"max_rsi": 30}) is False

    def test_overbought_pass(self):
        assert _apply_filters(make_stock(rsi_14=75), {"min_rsi": 70}) is True

    def test_overbought_fail(self):
        assert _apply_filters(make_stock(rsi_14=60), {"min_rsi": 70}) is False

    def test_rsi_range(self):
        assert _apply_filters(make_stock(rsi_14=50), {"min_rsi": 40, "max_rsi": 60}) is True


class TestSectorFilter:
    def test_sector_match(self):
        assert _apply_filters(make_stock(sector="Technology"), {"sector": "Technology"}) is True

    def test_sector_case_insensitive(self):
        assert _apply_filters(make_stock(sector="Technology"), {"sector": "technology"}) is True

    def test_sector_mismatch(self):
        assert _apply_filters(make_stock(sector="Healthcare"), {"sector": "Technology"}) is False


class TestMovingAverageFilter:
    def test_above_sma50_true(self):
        assert _apply_filters(make_stock(above_sma_50=True), {"above_sma_50": True}) is True

    def test_above_sma50_false_rejected(self):
        assert _apply_filters(make_stock(above_sma_50=False), {"above_sma_50": True}) is False

    def test_above_sma200_pass(self):
        assert _apply_filters(make_stock(above_sma_200=True), {"above_sma_200": True}) is True


class TestMarketCapFilter:
    def test_min_market_cap_pass(self):
        assert _apply_filters(make_stock(market_cap=2e12), {"min_market_cap": 1e12}) is True

    def test_min_market_cap_fail(self):
        assert _apply_filters(make_stock(market_cap=5e8), {"min_market_cap": 1e12}) is False


class TestVolumeFilter:
    def test_min_volume_pass(self):
        assert _apply_filters(make_stock(volume=10_000_000), {"min_volume": 5_000_000}) is True

    def test_min_volume_fail(self):
        assert _apply_filters(make_stock(volume=1_000_000), {"min_volume": 5_000_000}) is False


class TestNoFilters:
    def test_empty_filters_always_pass(self):
        assert _apply_filters(make_stock(), {}) is True


class TestCombinedFilters:
    def test_all_pass(self):
        stock = make_stock(
            price=120, pe_ratio=18, rsi_14=45,
            sector="Technology", above_sma_50=True,
            market_cap=5e11
        )
        filters = {
            "min_price": 100, "max_pe": 20, "max_rsi": 60,
            "sector": "Technology", "above_sma_50": True,
            "min_market_cap": 1e11
        }
        assert _apply_filters(stock, filters) is True

    def test_one_fail_rejects_all(self):
        stock = make_stock(
            price=120, pe_ratio=18, rsi_14=75,  # RSI too high
            sector="Technology", above_sma_50=True
        )
        filters = {
            "min_price": 100, "max_pe": 20, "max_rsi": 60,
            "sector": "Technology"
        }
        assert _apply_filters(stock, filters) is False
