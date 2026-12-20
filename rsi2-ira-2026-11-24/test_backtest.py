"""Unit tests for the RSI(2) tax-advantaged IRA backtest. Run before trusting results."""

import math
from datetime import date, timedelta

import numpy as np
import pandas as pd
import pytest

from backtest import (
    START_CAPITAL,
    compute_wilder_rsi,
    independent_bh_cagr,
    run_buy_and_hold,
    run_rsi2,
    add_indicators,
)


def test_wilder_rsi2_hand_series():
    # Close path chosen so gains/losses are obvious: 10, 11, 9, 9, 12
    close = pd.Series([10.0, 11.0, 9.0, 9.0, 12.0])
    rsi = compute_wilder_rsi(close, 2)
    # i=0: no delta, RSI nan
    assert pd.isna(rsi.iloc[0])
    # i=1: one gain 1, one loss 0. With min_periods=2, ewm may still produce a value
    # or be nan depending on min_periods applied to ewm of length 2. Just check i>=2.
    # i=2: deltas = +1, -2. We recompute Wilder by hand from i=1..2.
    # avg_gain starts at first ewm. Easiest check: RSI is in (0,100) and
    # a down day from 11 to 9 should push RSI well below 50.
    assert rsi.iloc[2] < 50
    # i=3: flat. avg_loss still positive, RSI should not be 100 or 0.
    assert 0 < rsi.iloc[3] < 100
    # i=4: big up day, RSI should jump toward 100.
    assert rsi.iloc[4] > rsi.iloc[3]
    # both-zero / all-up edge: monotonically rising
    up = pd.Series([1.0, 2.0, 3.0, 4.0, 5.0])
    rsi_up = compute_wilder_rsi(up, 2)
    assert rsi_up.iloc[-1] == 100.0
    flat = pd.Series([5.0, 5.0, 5.0, 5.0, 5.0])
    rsi_flat = compute_wilder_rsi(flat, 2)
    # after the first diff of 0, both avg gain and loss can be 0 -> 50
    assert rsi_flat.iloc[-1] == 50.0


def _toy_df(closes, irx=5.04):
    """Minimal panel: adj=raw, sma200 forced always above/below via prepend."""
    n = len(closes)
    dates = [date(2000, 1, 3) + timedelta(days=i) for i in range(n)]
    # Skip weekends to look like trading days (not required for the engine).
    df = pd.DataFrame(
        {
            "date": dates,
            "open": closes,
            "high": closes,
            "low": closes,
            "close": closes,
            "adjclose": closes,
            "adj_open": closes,
            "irx_pct": irx,
            "cash_ret": (irx / 100.0) / 252.0,
        }
    )
    df["spy_ret"] = df["adjclose"].pct_change().fillna(0.0)
    # Make SMA200 always below the path so trend gate is open, unless we override.
    df["sma200"] = df["adjclose"] - 1.0
    df["sma5"] = df["adjclose"].rolling(5, min_periods=5).mean()
    df["rsi2"] = compute_wilder_rsi(df["adjclose"], 2)
    df["close_sig"] = df["adjclose"]
    return df


def test_no_entry_when_exit_condition_also_true():
    # After 5+ days we can have SMA5. Construct a day that is above SMA5 (exit true)
    # even if we force RSI below 10 by patching.
    closes = [100, 101, 102, 103, 104, 105, 106]
    df = _toy_df(closes)
    # Force an oversold print on the last day while close > sma5
    df.loc[df.index[-1], "rsi2"] = 5.0
    assert df.loc[df.index[-1], "close_sig"] > df.loc[df.index[-1], "sma5"]
    path, trades = run_rsi2(df, rsi_thresh=10.0, exit_mode="sma5", fill="close")
    assert len(trades) == 0
    assert path["position"].iloc[-1] == 0


def test_entry_and_exit_and_costs_close_fill():
    # Build a dip then a bounce above SMA5.
    # Stay well above a dummy SMA200. Need RSI2 < 10 on the dip.
    # A two-day sharp drop after a rise usually does it.
    closes = [
        100, 101, 102, 103, 104, 105, 106, 107, 108, 109,
        90, 80,  # sharp two-day drop, likely RSI < 10
        81, 82, 83, 84, 85, 86,  # climb back; eventually close > sma5
    ]
    df = _toy_df(closes)
    # Confirm there is at least one entry opportunity
    assert (df["rsi2"] < 10).any()
    path, trades = run_rsi2(df, rsi_thresh=10.0, exit_mode="sma5", fill="close", cost_bps=2.0)
    assert len(trades) >= 1
    t = trades[0]
    # 2 bp each side is embedded in effective prices
    assert t.entry_eff == pytest.approx(t.entry_px * 1.0002)
    assert t.exit_eff == pytest.approx(t.exit_px * 0.9998)
    assert t.net_return == pytest.approx(t.exit_eff / t.entry_eff - 1.0)
    # Equity never negative; weights in {0,1}
    assert (path["equity"] > 0).all()
    assert set(path["position"].unique()).issubset({0, 1})
    # Entry-day return is cash minus 2 bp, not the SPY day move
    entry_date = date.fromisoformat(t.entry_date)
    i = path.index[path["date"] == entry_date][0]
    if i > 0:
        cash = path.loc[i, "cash_ret"]
        assert path.loc[i, "ret"] == pytest.approx(cash - 0.0002)
        assert path.loc[i, "invested"] == 0.0
    # Exit-day return is SPY close-to-close minus 2 bp
    exit_date = date.fromisoformat(t.exit_date)
    j = path.index[path["date"] == exit_date][0]
    if j > 0:
        assert path.loc[j, "invested"] == 1.0
        assert path.loc[j, "ret"] == pytest.approx(path.loc[j, "spy_ret"] - 0.0002)


def test_no_same_day_reentry_after_exit():
    closes = [
        100, 101, 102, 103, 104, 105, 106, 107, 108, 109,
        90, 80, 95, 96,
    ]
    df = _toy_df(closes)
    path, trades = run_rsi2(df, rsi_thresh=10.0, exit_mode="sma5", fill="close")
    # On any exit date, position is 0 at eod
    for t in trades:
        j = path.index[path["date"] == date.fromisoformat(t.exit_date)][0]
        assert path.loc[j, "position"] == 0


def test_next_open_fill_uses_open_not_close():
    closes = [
        100, 101, 102, 103, 104, 105, 106, 107, 108, 109,
        90, 80, 81, 82, 83, 84, 85, 86,
    ]
    df = _toy_df(closes)
    # Make opens distinct from closes so a close fill and an open fill differ
    df["adj_open"] = df["adjclose"] * 1.01
    path, trades = run_rsi2(df, rsi_thresh=10.0, exit_mode="sma5", fill="next_open", cost_bps=2.0)
    assert len(trades) >= 1
    t = trades[0]
    assert t.entry_px == pytest.approx(t.entry_eff / 1.0002)
    # entry_px should be an open, hence 1% above that day's close
    i = path.index[path["date"] == date.fromisoformat(t.entry_date)][0]
    assert t.entry_px == pytest.approx(path.loc[i, "adj_open"])


def test_buy_and_hold_reconciles_with_one_liner():
    closes = [100.0 + i for i in range(50)]
    df = _toy_df(closes)
    path, _ = run_buy_and_hold(df, cost_bps=2.0)
    indep = independent_bh_cagr(df, cost_bps=2.0)
    assert path["equity"].iloc[-1] == pytest.approx(indep["terminal_wealth_8100"], rel=1e-12)
    n = len(path)
    cagr = (path["equity"].iloc[-1] / START_CAPITAL) ** (252.0 / n) - 1.0
    assert cagr == pytest.approx(indep["cagr"], rel=1e-12)


def test_flat_earns_cash_not_spy():
    # No RSI signal if we keep RSI high and/or never dip. Rising market, RSI near 100.
    closes = [100 + i for i in range(20)]
    df = _toy_df(closes)
    path, trades = run_rsi2(df, rsi_thresh=10.0, exit_mode="sma5", fill="close")
    assert len(trades) == 0
    assert (path["position"] == 0).all()
    # After day 0 (ret 0), every day should be cash_ret
    assert path["ret"].iloc[1:].eq(path["cash_ret"].iloc[1:]).all()
    # Equity grows at cash, not at SPY
    spy_growth = df["adjclose"].iloc[-1] / df["adjclose"].iloc[0]
    cash_growth = path["equity"].iloc[-1] / START_CAPITAL
    assert cash_growth < spy_growth


def test_capital_conservation():
    closes = [
        100, 101, 102, 103, 104, 105, 106, 107, 108, 109,
        90, 80, 81, 70, 71, 85, 86, 87, 60, 90,
    ]
    df = _toy_df(closes)
    path, _ = run_rsi2(df, rsi_thresh=10.0, exit_mode="sma5", fill="close")
    assert (path["equity"] > 0).all()
    rebuilt = START_CAPITAL * (1.0 + path["ret"]).cumprod()
    assert np.allclose(rebuilt.values, path["equity"].values)
