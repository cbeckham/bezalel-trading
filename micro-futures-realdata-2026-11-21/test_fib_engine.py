"""Unit tests for fib_engine.py — synthetic bars only, no Databento, no study P&L."""
from __future__ import annotations

from datetime import time as dtime

import numpy as np
import pandas as pd
import pytest

import fib_engine as F

TZ = "America/New_York"


def bars_5m(n=40, start="2019-06-03 09:30"):
    idx = pd.date_range(start=start, periods=n, freq="5min", tz=TZ)
    # placeholder OHLC; tests overwrite
    px = np.full(n, 100.0)
    d = pd.DataFrame({"open": px, "high": px + 0.5, "low": px - 0.5, "close": px, "volume": 1}, index=idx)
    d["atr"] = 2.0
    return d


def bars_1m_from(start, n, o, h, l, c):
    idx = pd.date_range(start=start, periods=n, freq="1min", tz=TZ)
    return pd.DataFrame({"open": o, "high": h, "low": l, "close": c, "volume": 1}, index=idx)


def paint_up_impulse(day: pd.DataFrame, p=6, q=16, origin=100.0, extreme=104.0):
    """Paint a single k=2 swing low at p and a single swing high at q.

    Neighbors and the rally are strictly monotonic so no earlier fractal
    high forms, and no second swing low forms before q+k.
    """
    n = len(day)
    mid = (origin + extreme) / 2.0
    o = np.full(n, mid)
    h = np.full(n, mid + 0.25)
    l = np.full(n, mid - 0.25)
    c = np.full(n, mid)
    # pre-low bars: slightly above the origin, flat (no fractal)
    for j in range(0, p):
        l[j], h[j] = origin + 0.75, origin + 1.25
        o[j] = c[j] = origin + 1.00
    # swing low
    l[p], h[p] = origin, origin + 0.50
    o[p] = c[p] = origin + 0.25
    # strictly rising rally: no swing high until q, no swing low after p
    span = q - p
    for j in range(p + 1, q):
        frac = (j - p) / span
        px = origin + (extreme - origin) * frac
        o[j] = c[j] = px
        l[j] = px - 0.20
        h[j] = px + 0.20
        # keep lows above origin so p remains the unique swing low
        l[j] = max(l[j], origin + 0.25)
    # swing high
    h[q], l[q] = extreme, extreme - 0.50
    o[q] = c[q] = extreme - 0.25
    # post-high bars strictly below q, flat, no new extremes
    for j in range(q + 1, n):
        l[j], h[j] = extreme - 1.25, extreme - 0.75
        o[j] = c[j] = extreme - 1.00
    day = day.copy()
    day["open"], day["high"], day["low"], day["close"] = o, h, l, c
    return day


def test_fib_price_up_and_down():
    # up 100 -> 110
    assert F.fib_price(110, 100, 1, 0.0) == 110
    assert F.fib_price(110, 100, 1, 0.50) == 105
    assert abs(F.fib_price(110, 100, 1, 0.618) - (110 - 0.618 * 10)) < 1e-12
    assert abs(F.fib_price(110, 100, 1, 0.786) - (110 - 0.786 * 10)) < 1e-12
    assert F.fib_price(110, 100, 1, 1.0) == 100
    # down 110 -> 100
    assert F.fib_price(100, 110, -1, 0.0) == 100
    assert F.fib_price(100, 110, -1, 0.50) == 105
    assert abs(F.fib_price(100, 110, -1, 0.618) - (100 + 0.618 * 10)) < 1e-12
    assert F.fib_price(100, 110, -1, 1.0) == 110


def test_swing_identification():
    h = np.array([1, 2, 3, 5, 4, 3, 2], dtype=float)
    l = np.array([0, 1, 2, 3, 2, 1, 0], dtype=float)
    # k=2, index 3 high=5: 5>3, 5>2 and 5>=4, 5>=3
    assert F.swing_high(h, 3, 2)
    assert not F.swing_low(l, 3, 2)
    h2 = np.array([5, 4, 3, 1, 2, 3, 4], dtype=float)
    l2 = np.array([4, 3, 2, 0, 1, 2, 3], dtype=float)
    assert F.swing_low(l2, 3, 2)
    assert not F.swing_high(h2, 3, 2)


def test_impulse_meets_and_fails_threshold():
    day = paint_up_impulse(bars_5m(), origin=100.0, extreme=104.0)
    day["atr"] = 2.0
    # length 4.0, 1.5*2=3.0, should qualify
    imps = F.find_impulses_day(day, "5m", k=2, M=1.5, adj_mult=0.25)
    ups = [z for z in imps if z["d"] == 1 and abs(z["origin"] - 100) < 1e-9]
    assert len(ups) >= 1
    assert ups[0]["impulse_extreme"] == 104.0
    # confirmation of q=16 is 18, first watch is bar 18 start + 5m
    assert ups[0]["confirm_time"] == day.index[18]
    # fails if M too large
    imps2 = F.find_impulses_day(day, "5m", k=2, M=3.0, adj_mult=0.25)
    ups2 = [z for z in imps2 if z["d"] == 1 and abs(z["origin"] - 100) < 1e-9]
    assert ups2 == []


def test_no_lookahead_before_confirmation():
    day = paint_up_impulse(bars_5m(), origin=100.0, extreme=104.0)
    # truncate before confirmation of q=16 (needs bar 18)
    short = day.iloc[:18].copy()  # last index is 17, confirmation missing
    imps = F.find_impulses_day(short, "5m", k=2, M=1.5, adj_mult=0.25)
    ups = [z for z in imps if z["d"] == 1 and abs(z["origin"] - 100) < 1e-9]
    assert ups == []
    # including confirmation bar 18, the impulse appears
    full_enough = day.iloc[:19].copy()
    imps2 = F.find_impulses_day(full_enough, "5m", k=2, M=1.5, adj_mult=0.25)
    ups2 = [z for z in imps2 if z["d"] == 1 and abs(z["origin"] - 100) < 1e-9]
    assert len(ups2) == 1


def test_confluence_in_and_out():
    # zone [100, 100.5], extreme 104, 61.8% is 104 - 0.618*4 = 101.528, not in zone
    # adj 0.25*ATR=0.5, still 101.528 vs zone high 100.5 + 0.5 = 101.0, not adjacent
    day = paint_up_impulse(bars_5m(), origin=100.0, extreme=104.0)
    day["atr"] = 2.0
    imps = F.find_impulses_day(day, "5m", k=2, M=1.5, adj_mult=0.25)
    z = [x for x in imps if x["d"] == 1 and abs(x["origin"] - 100) < 1e-9][0]
    f618 = z["fib618"]
    assert abs(f618 - (104 - 0.618 * 4)) < 1e-9
    # base may be wider than just the pivot bar; still, 61.8% should not be in a tight origin box
    armed_gp = F.arm_setups([z], "GP")
    armed_f = F.arm_setups([z], "F618")
    assert len(armed_f) == 1
    # With tight base near 100 and 4-pt impulse, GP should typically not fire
    # If the painted base is unexpectedly wide, document via assertion on box vs level
    zlo, zhi = min(z["proximal"], z["distal"]), max(z["proximal"], z["distal"])
    buf = z["adj_buf"]
    inside = (f618 >= zlo - buf - 1e-12) and (f618 <= zhi + buf + 1e-12)
    assert z["gp_confluence"] == inside
    assert (len(armed_gp) == 1) == inside

    # Force a wide zone: make prior 3 bars span up toward 61.8%
    day2 = paint_up_impulse(bars_5m(), origin=100.0, extreme=104.0)
    # p=6; bars 3,4,5 highs lifted
    day2.iloc[3, day2.columns.get_loc("high")] = 102.0
    day2.iloc[4, day2.columns.get_loc("high")] = 102.0
    day2.iloc[5, day2.columns.get_loc("high")] = 102.0
    # keep them from becoming new swing highs (k=2 around 3-5): ok if mid-base
    imps2 = F.find_impulses_day(day2, "5m", k=2, M=1.5, adj_mult=0.25)
    z2s = [x for x in imps2 if x["d"] == 1 and abs(x["origin"] - 100) < 1e-9]
    assert z2s, "impulse should still exist after lifting base highs"
    z2 = z2s[0]
    # 61.8% = 101.528; if base high is 102, it is inside the zone
    assert z2["base_high"] >= 102.0 - 1e-9
    assert z2["gp_confluence"] is True
    assert len(F.arm_setups([z2], "GP")) == 1


def test_gap_through_786_invalidates_without_touch():
    day = paint_up_impulse(bars_5m(), origin=100.0, extreme=104.0)
    z = [x for x in F.find_impulses_day(day, "5m", k=2, M=1.5, adj_mult=0.25) if x["d"] == 1][0]
    z = F.arm_setups([z], "F50")[0]
    # first watch time; build 1m bars that gap down: open already below fib786, high below 50%
    start = z["first_watch_time"]
    f50, f786 = z["fib50"], z["fib786"]
    assert f786 < f50
    n = 10
    # all bars sit below fib786 and never trade f50
    px = f786 - 0.5
    o = np.full(n, px)
    h = np.full(n, px + 0.1)
    l = np.full(n, px - 0.1)
    c = np.full(n, px)
    assert h.max() < f50
    d1 = bars_1m_from(start, n, o, h, l, c)
    assert F.first_touch_bar(d1, z) is None


def test_continuous_retrace_is_a_touch_not_786_cancel():
    day = paint_up_impulse(bars_5m(), origin=100.0, extreme=104.0)
    z = F.arm_setups([x for x in F.find_impulses_day(day, "5m", k=2, M=1.5, adj_mult=0.25) if x["d"] == 1][:1], "F50")[0]
    start = z["first_watch_time"]
    # first 1m bar trades from above 50% down through 50% and even through 78.6%
    o = np.array([z["impulse_extreme"] - 0.1, 101.0])
    h = np.array([z["impulse_extreme"] - 0.1, 101.0])
    l = np.array([z["origin"] + 0.1, 101.0])  # trades through 50% and 78.6%
    c = np.array([z["fib50"] - 0.25, 101.0])
    d1 = bars_1m_from(start, 2, o, h, l, c)
    assert F.first_touch_bar(d1, z) == 0


def test_stop_first_same_bar():
    day = paint_up_impulse(bars_5m(), origin=100.0, extreme=110.0)
    day["atr"] = 2.0
    imps = [x for x in F.find_impulses_day(day, "5m", k=2, M=1.5, adj_mult=0.25) if x["d"] == 1]
    assert imps
    z = F.arm_setups(imps[:1], "F50")[0]
    plan = F._target_and_risk(z, "MES", slip=0.25, tgt_kind="T40")
    assert plan is not None
    start = z["first_watch_time"]
    # bar 0: trades the entry (low <= fib50), does not open through stop
    # also trades stop and target — stop should win
    entry_level = z["entry_level"]
    stop, target = plan["stop"], plan["target"]
    o = np.array([entry_level + 0.5])
    h = np.array([max(target + 1, o[0])])
    l = np.array([min(stop - 1, entry_level)])
    c = np.array([entry_level])
    # pad to include a 15:59-like last bar? only one bar: entry is also last, stop first then
    d1 = bars_1m_from(start, 1, o, h, l, c)
    # start must be before 15:55; 2019-06-03 first_watch is morning/midday, ok
    assert d1.index[0].time() < dtime(15, 55)
    trades = F.simulate_day(d1, [z], "MES", slip=0.25, tgt_kind="T40")
    assert len(trades) == 1
    assert trades[0]["reason"] == "stop"
    # entry-bar stop fill = stop - d*slip
    assert abs(trades[0]["exit"] - (stop - 0.25)) < 1e-12


def test_risk_cap_skip():
    day = paint_up_impulse(bars_5m(), origin=100.0, extreme=200.0)
    day["atr"] = 2.0
    imps = [x for x in F.find_impulses_day(day, "5m", k=2, M=1.5, adj_mult=0.25) if x["d"] == 1]
    z = F.arm_setups(imps[:1], "F50")[0]
    # F50 stop ~ 50% of 100 pts = 50 pts * $5 = $250 > $150
    plan = F._target_and_risk(z, "MES", slip=0.25, tgt_kind="IMP")
    assert plan is None
    start = z["first_watch_time"]
    o = h = np.array([z["entry_level"] + 1.0, z["entry_level"] + 1.0])
    l = np.array([z["entry_level"] - 0.25, z["entry_level"] + 0.5])
    c = np.array([z["entry_level"], z["entry_level"] + 0.5])
    d1 = bars_1m_from(start, 2, o, h, l, c)
    trades = F.simulate_day(d1, [z], "MES", slip=0.25, tgt_kind="IMP")
    assert trades == []


def test_time_exit_last_bar():
    day = paint_up_impulse(bars_5m(), origin=100.0, extreme=104.0)
    z = F.arm_setups([x for x in F.find_impulses_day(day, "5m", k=2, M=1.5, adj_mult=0.25) if x["d"] == 1][:1], "F50")[0]
    start = z["first_watch_time"]
    # two bars: first touches entry, second is last and does not hit stop/target
    plan = F._target_and_risk(z, "MES", 0.25, "IMP")
    assert plan is not None
    o = np.array([z["entry_level"] + 0.5, z["entry_level"] + 0.6])
    h = np.array([z["entry_level"] + 0.6, z["entry_level"] + 0.7])
    l = np.array([z["entry_level"] - 0.1, z["entry_level"] + 0.4])
    c = np.array([z["entry_level"] + 0.4, z["entry_level"] + 0.5])
    # ensure we don't hit stop or target
    assert l.min() > plan["stop"]
    assert h.max() < plan["target"]
    d1 = bars_1m_from(start, 2, o, h, l, c)
    trades = F.simulate_day(d1, [z], "MES", 0.25, "IMP")
    assert len(trades) == 1
    assert trades[0]["reason"] == "time"
    assert abs(trades[0]["exit"] - (c[1] - 0.25)) < 1e-12


def test_replacement_cancels_unfilled_setup():
    # Swing low, swing high H1, then a higher high H2 with no swing low in between
    # so the zigzag extends the same up-leg (replacement, not a new opposing leg).
    day = bars_5m(n=50)
    n = len(day)
    origin, e1, e2 = 100.0, 104.0, 108.0
    p, q1, q2 = 6, 16, 28
    o = np.full(n, 102.0)
    h = np.full(n, 102.25)
    l = np.full(n, 101.75)
    c = np.full(n, 102.0)
    for j in range(0, p):
        l[j], h[j], o[j], c[j] = origin + 0.75, origin + 1.25, origin + 1.0, origin + 1.0
    l[p], h[p], o[p], c[p] = origin, origin + 0.50, origin + 0.25, origin + 0.25
    for j in range(p + 1, q1):
        frac = (j - p) / (q1 - p)
        px = origin + (e1 - origin) * frac
        o[j] = c[j] = px
        l[j], h[j] = max(px - 0.20, origin + 0.25), px + 0.20
    h[q1], l[q1], o[q1], c[q1] = e1, e1 - 0.50, e1 - 0.25, e1 - 0.25
    # After H1, immediately continue higher (no pullback swing low) so the
    # zigzag extends the same up-leg when H2 confirms.
    for j in range(q1 + 1, q2):
        frac = (j - q1) / (q2 - q1)
        px = e1 + (e2 - e1) * frac
        o[j] = c[j] = px
        l[j], h[j] = px - 0.20, px + 0.20
        # keep highs of bars 17-18 below e1 so q1 remains a k=2 swing high
        if j <= q1 + 2:
            h[j] = min(h[j], e1 - 0.10)
            l[j] = min(l[j], h[j] - 0.20)
            o[j] = c[j] = (h[j] + l[j]) / 2
    h[q2], l[q2], o[q2], c[q2] = e2, e2 - 0.50, e2 - 0.25, e2 - 0.25
    for j in range(q2 + 1, n):
        l[j], h[j], o[j], c[j] = e2 - 1.25, e2 - 0.75, e2 - 1.00, e2 - 1.00
    day["open"], day["high"], day["low"], day["close"] = o, h, l, c
    day["atr"] = 2.0
    imps = [x for x in F.find_impulses_day(day, "5m", k=2, M=1.5, adj_mult=0.25) if x["d"] == 1]
    # Expect a 104-extreme setup that is later replaced, and a 108-extreme setup
    extremes = sorted(set(round(z["impulse_extreme"], 2) for z in imps))
    assert 104.0 in extremes
    assert 108.0 in extremes
    old = [z for z in imps if abs(z["impulse_extreme"] - 104.0) < 1e-9][0]
    new = [z for z in imps if abs(z["impulse_extreme"] - 108.0) < 1e-9][0]
    assert old["expire_replace_time"] is not None
    assert old["expire_replace_time"] == new["first_watch_time"]
    # If 1m path never touches 50% of the 104-leg before replacement, no touch
    old = F.arm_setups([old], "F50")[0]
    start = old["first_watch_time"]
    # stay near the 104 high (no retrace to ~102) until after replace time
    n1 = 40
    o1 = np.full(n1, 103.8)
    h1 = np.full(n1, 104.0)
    l1 = np.full(n1, 103.5)
    c1 = np.full(n1, 103.7)
    d1 = bars_1m_from(start, n1, o1, h1, l1, c1)
    assert F.first_touch_bar(d1, old) is None


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__, "-q"]))
