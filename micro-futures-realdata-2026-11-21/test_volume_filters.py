"""Unit tests for frozen volume-filter helpers. No Databento."""
from __future__ import annotations

import sys
from datetime import date

import numpy as np
import pandas as pd
import pytest

import volume_filters as V

TZ = "America/New_York"


def _idx(times):
    return pd.DatetimeIndex(pd.to_datetime(times)).tz_localize(TZ)


def test_signal_bar_start_5m_and_15m():
    ts = pd.Timestamp("2020-01-02 10:34:00", tz=TZ)
    assert V.signal_bar_start(ts, 5) == pd.Timestamp("2020-01-02 10:30:00", tz=TZ)
    assert V.signal_bar_start(ts, 15) == pd.Timestamp("2020-01-02 10:30:00", tz=TZ)
    ts2 = pd.Timestamp("2020-01-02 09:30:00", tz=TZ)
    assert V.signal_bar_start(ts2, 5) == ts2
    ts3 = pd.Timestamp("2020-01-02 11:44:00", tz=TZ)
    assert V.signal_bar_start(ts3, 15) == pd.Timestamp("2020-01-02 11:30:00", tz=TZ)


def test_rejection_wick_long_and_short():
    # long: open 10, high 11, low 8, close 10.5 → lower wick 2 / range 3 = 0.666...
    assert V.rejection_wick_fraction(10, 11, 8, 10.5, 1) == pytest.approx(2 / 3)
    # short: open 10, high 13, low 9, close 9.5 → upper wick 3 / range 4 = 0.75
    assert V.rejection_wick_fraction(10, 13, 9, 9.5, -1) == pytest.approx(3 / 4)
    # doji range 0
    assert np.isnan(V.rejection_wick_fraction(10, 10, 10, 10, 1))
    # borderline 50%
    assert V.rejection_wick_fraction(10, 12, 8, 10, 1) == pytest.approx(0.5)


def test_session_vwap_prior_no_lookahead():
    times = _idx([
        "2020-01-02 09:30",
        "2020-01-02 09:31",
        "2020-01-02 09:32",
    ])
    day = pd.DataFrame({
        "open": [10.0, 11.0, 12.0],
        "high": [11.0, 12.0, 13.0],
        "low": [9.0, 10.0, 11.0],
        "close": [11.0, 12.0, 12.0],
        "volume": [100.0, 50.0, 25.0],
    }, index=times)
    vwap = V.session_vwap_prior(day)
    assert np.isnan(vwap[0])
    typ0 = (11 + 9 + 11) / 3  # 10.333...
    typ1 = (12 + 10 + 12) / 3  # 11.333...
    assert vwap[1] == pytest.approx(typ0)
    expected_2 = (typ0 * 100 + typ1 * 50) / 150
    assert vwap[2] == pytest.approx(expected_2)
    # bar 2 volume and prices must not affect vwap[2]
    day2 = day.copy()
    day2.iloc[2, day2.columns.get_loc("volume")] = 9999
    day2.iloc[2, day2.columns.get_loc("close")] = 99
    vwap2 = V.session_vwap_prior(day2)
    assert vwap2[2] == pytest.approx(vwap[2])


def test_prior_vol_sma_excludes_current_bar():
    times = _idx([f"2020-01-02 09:{30+i:02d}" for i in range(25)])
    vol = np.arange(1, 26, dtype=float)
    sig = pd.DataFrame({"volume": vol}, index=times)
    out = V.add_prior_vol_sma(sig, 20)
    assert np.isnan(out["vol_sma20_prior"].iloc[19])
    # at bar 20 (0-based 20, volume=21), mean of volumes 1..20 = 10.5
    assert out["vol_sma20_prior"].iloc[20] == pytest.approx(np.mean(np.arange(1, 21)))
    # changing bar 20 volume does not change its own baseline
    sig2 = sig.copy()
    sig2.iloc[20, 0] = 999
    out2 = V.add_prior_vol_sma(sig2, 20)
    assert out2["vol_sma20_prior"].iloc[20] == pytest.approx(out["vol_sma20_prior"].iloc[20])


def test_pullback_ratio_includes_touch_signal_bar_only_after_extreme():
    times = _idx([
        "2020-01-02 09:30",
        "2020-01-02 09:35",
        "2020-01-02 09:40",
        "2020-01-02 09:45",
        "2020-01-02 09:50",
        "2020-01-02 09:55",
    ])
    day = pd.DataFrame({
        "open": 1.0, "high": 2.0, "low": 0.5, "close": 1.5,
        "volume": [10.0, 20.0, 30.0, 40.0, 50.0, 60.0],
    }, index=times)
    z = {"q": 1, "imp_vol": 15.0}  # p=0,q=1 impulse mean would be 15
    # touch at 09:52 → signal bar 09:50, retracement bars are 09:40,09:45,09:50 vols 30,40,50
    touch = pd.Timestamp("2020-01-02 09:52", tz=TZ)
    ratio = V.pullback_ratio(z, day, touch, 5)
    assert ratio == pytest.approx((30 + 40 + 50) / 3 / 15.0)
    # empty window (touch in extreme bar) is NaN
    touch0 = pd.Timestamp("2020-01-02 09:36", tz=TZ)
    assert np.isnan(V.pullback_ratio(z, day, touch0, 5))


def test_parse_combo_and_passes():
    assert V.parse_combo("PB+VWAP") == frozenset({"PB", "VWAP"})
    feat = {"pb_pass": True, "imp_pass": False, "vwap_pass": True, "rej_pass": True}
    assert V._passes(feat, frozenset({"PB"}))
    assert not V._passes(feat, frozenset({"IMP"}))
    assert not V._passes(feat, frozenset({"PB", "IMP"}))
    assert V._passes(feat, frozenset())


def test_no_databento_imported():
    assert "databento" not in sys.modules
