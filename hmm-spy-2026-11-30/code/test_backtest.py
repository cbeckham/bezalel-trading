#!/usr/bin/env python3
"""Unit tests for timing, labelling, capital conservation, and a planted-regime HMM."""
from __future__ import annotations

import numpy as np

def _approx(a, b, rel=1e-12, abs_=1e-12):
    if not (np.isfinite(a) and np.isfinite(b)):
        raise AssertionError((a, b))
    if abs(a - b) > max(abs_, rel * max(abs(a), abs(b))):
        raise AssertionError(f"{a} != {b} approx")

import pandas as pd


from backtest import (
    BASE_SEED,
    fit_hmm,
    forward_filter,
    investable_state,
    log_emit_diag,
    metrics,
    month_end_mask,
    simulate_buy_hold,
    simulate_next_close,
    simulate_sma200_monthly,
    shuffle_runs,
    walk_forward_hmm,
    HMMConfig,
)


def test_investable_labelling():
    # two bullish, pick lower vol
    means = np.array([0.001, 0.002, -0.001])
    stds = np.array([0.02, 0.01, 0.03])
    # candidates: 0 and 1; lowest vol is 1
    assert investable_state(means, stds) == 1
    # only highest mean if the low-vol one is bearish? no: only μ>0
    means = np.array([-0.001, 0.002, -0.003])
    stds = np.array([0.01, 0.02, 0.03])
    assert investable_state(means, stds) == 1
    # all bearish
    assert investable_state(np.array([-0.001, -0.002]), np.array([0.01, 0.02])) is None
    # tie on vol: higher mean wins
    assert investable_state(np.array([0.001, 0.002]), np.array([0.01, 0.01])) == 1


def test_planted_regime_labels():
    rng = np.random.default_rng(0)
    # 800 calm-bull then 800 crisis
    a = rng.normal(0.0008, 0.008, size=800)
    b = rng.normal(-0.0010, 0.025, size=800)
    x = np.concatenate([a, b]).reshape(-1, 1)
    fitted = fit_hmm(x, 2, refit_serial=0)
    assert fitted is not None
    means = fitted["means"][:, 0]
    stds = np.sqrt(fitted["var"][:, 0])
    inv = investable_state(means, stds)
    assert inv is not None
    assert means[inv] > 0
    # investable should be the lower-vol state
    other = 1 - inv
    assert stds[inv] < stds[other]
    # filtered path should spend most of the first half in investable
    le = log_emit_diag(x, fitted["means"], fitted["var"])
    la = forward_filter(le, fitted["startprob"], fitted["transmat"])
    st = np.argmax(np.exp(la), axis=1)
    share_first = (st[:800] == inv).mean()
    share_second = (st[800:] == inv).mean()
    assert share_first > 0.7, share_first
    assert share_second < 0.3, share_second


def test_next_close_lag_and_costs():
    # 5 days of 10% SPY returns, cash 0, signal buy at close of day 1 (index 1)
    n = 6
    signal = np.array([0, 1, 1, 0, 0, 0], dtype=np.int8)
    # first_refit_idx = 1 => first fill at close of day 2
    r = np.array([np.nan, 0.10, 0.10, 0.10, 0.10, 0.10])
    cash = np.zeros(n)
    out = simulate_next_close(signal, first_refit_idx=1, simple_ret=r, cash_ret=cash, slip=0.01)
    # pos during 0,1,2 cash; fill at close 2 sets pos=signal[1]=1 for day 3
    # fill at close 3 sets pos=signal[2]=1 for day 4
    # fill at close 4 sets pos=signal[3]=0 for day 5
    assert list(out["pos"]) == [0, 0, 0, 1, 1, 0]
    # switches at close 2 (enter) and close 4 (exit)
    assert list(out["switched"]) == [0, 0, 1, 0, 1, 0]
    # day 2: cash then 1% slip (enter)
    _approx(out["strat_ret"][2], (1.0 + 0.0) * 0.99 - 1.0)
    # day 3: 10% SPY, no switch
    _approx(out["strat_ret"][3], 0.10)
    # day 4: 10% SPY then 1% slip (exit)
    _approx(out["strat_ret"][4], 1.10 * 0.99 - 1.0)
    # day 5: cash
    _approx(out["strat_ret"][5], 0.0)
    # capital: never negative
    assert np.all(out["equity"][np.isfinite(out["strat_ret"])] > 0)


def test_buy_hold_matches_oneliner():
    r = np.array([0.01, -0.02, 0.03, 0.00, 0.05])
    # start_idx=0, end inclusive 4, slip 0.0003
    out = simulate_buy_hold(r, 0, 4, 0.0003)
    # one-liner: prod(1+r) * (1-slip)
    gross = np.prod(1.0 + r)
    end = gross * (1.0 - 0.0003)
    _approx(out["equity"][-1], end)
    n = 5
    cagr = end ** (252 / n) - 1
    met = metrics(out["strat_ret"], np.zeros(5), pos=np.ones(5, dtype=int), switched=np.array([1, 0, 0, 0, 0]))
    _approx(met["cagr"], cagr)
    _approx(met["end_wealth"], end)


def test_shuffle_preserves_counts():
    rng = np.random.default_rng(0)
    pos = np.array([0, 0, 1, 1, 1, 0, 0, 1, 1, 0], dtype=np.int8)
    for _ in range(50):
        sh = shuffle_runs(pos, rng)
        assert sh.sum() == pos.sum()
        sw0 = int((pos[1:] != pos[:-1]).sum())
        sw1 = int((sh[1:] != sh[:-1]).sum())
        assert sw0 == sw1
        assert sh[0] == pos[0]


def test_month_end_mask():
    dates = pd.DatetimeIndex(["2020-01-30", "2020-01-31", "2020-02-03", "2020-02-28", "2020-03-02"])
    m = month_end_mask(dates)
    assert list(m.astype(int)) == [0, 1, 0, 1, 1]


def test_sma200_executes_next_close():
    rng = np.random.default_rng(1)
    # 250 days, steadily rising then falling
    px = np.concatenate([np.linspace(100, 150, 200), np.linspace(150, 100, 80)])
    dates = pd.bdate_range("2010-01-01", periods=len(px))
    simple = np.r_[np.nan, px[1:] / px[:-1] - 1]
    cash = np.zeros(len(px))
    out = simulate_sma200_monthly(px, dates, simple, cash, slip=0.0)
    # First decision only after 200 observations (index 199) and only on a month end
    first = out["first_decision_idx"]
    assert first is not None
    assert first >= 199
    # The first fill is the next day, still in whatever was decided; pos during first fill day is cash
    assert out["pos"][out["first_fill_idx"]] == 0
    # After that, position equals the last month-end comparison
    # On a month-end t that is after first, fill at t+1, pos during t+2 == decision at t? 
    # pos during t+1 is still old (fill at close t+1). pos during t+2 = decision at t.
    me = month_end_mask(dates)
    t = first
    if t + 2 < len(px):
        # decision at first month-end: close > sma
        sma200 = px[t - 199 : t + 1].mean()
        dec = 1 if px[t] > sma200 else 0
        assert out["pos"][t + 2] == dec


def test_walk_forward_no_lookahead():
    """Perturbing returns after date t must not change signals through t."""
    rng = np.random.default_rng(2)
    n = 1300  # just past min train, plus a couple of months
    # start mid-month so we get a month-end after 1260
    dates = pd.bdate_range("2000-01-03", periods=n)
    rets = rng.normal(0.0004, 0.01, size=n)
    rets[0] = np.nan
    px = 100 * np.exp(np.nan_to_num(rets, nan=0.0).cumsum())
    px[0] = 100
    panel = pd.DataFrame(
        {
            "log_ret": rets,
            "rv20": pd.Series(rets).rolling(20, min_periods=20).std(ddof=1) * np.sqrt(252),
            "adj_close": px,
        },
        index=dates,
    )
    cfg = HMMConfig("t", 2, False, "expanding", "monthly", "next_close", 0.0003)
    a = walk_forward_hmm(panel, cfg)
    assert a["first_refit_idx"] is not None
    t = a["first_refit_idx"] + 5
    panel2 = panel.copy()
    panel2.iloc[t + 1 :, panel2.columns.get_loc("log_ret")] = rng.normal(-0.02, 0.03, size=n - (t + 1))
    b = walk_forward_hmm(panel2, cfg)
    np.testing.assert_array_equal(a["signal"][: t + 1], b["signal"][: t + 1])
    np.testing.assert_array_equal(a["state"][: t + 1], b["state"][: t + 1])


if __name__ == "__main__":
    import sys
    import traceback

    tests = [
        test_investable_labelling,
        test_planted_regime_labels,
        test_next_close_lag_and_costs,
        test_buy_hold_matches_oneliner,
        test_shuffle_preserves_counts,
        test_month_end_mask,
        test_sma200_executes_next_close,
        test_walk_forward_no_lookahead,
    ]
    failed = 0
    for fn in tests:
        try:
            fn()
            print(f"PASS {fn.__name__}")
        except Exception:
            failed += 1
            print(f"FAIL {fn.__name__}")
            traceback.print_exc()
    sys.exit(1 if failed else 0)
