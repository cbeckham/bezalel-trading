"""Synthetic-bar tests for Video 2 retest+engulfing. No real CME prices, no Databento."""
from __future__ import annotations

import sys
from datetime import time as dtime

import pandas as pd
import pytest

import orb5fvg_engine as V1
import orb5fvg2_engine as V2

assert "databento" not in sys.modules


def _day(rows, date="2020-06-15"):
    idx = pd.to_datetime([f"{date} {t}" for t, *_ in rows]).tz_localize("America/New_York")
    df = pd.DataFrame(
        [{"open": r[1], "high": r[2], "low": r[3], "close": r[4], "volume": 100} for r in rows],
        index=idx,
    )
    df["date"] = df.index.date
    return df


def _fill_rth(base_rows, last="15:55", px=100.0):
    have = {r[0] for r in base_rows}
    start = pd.Timestamp("2020-06-15 09:30", tz="America/New_York")
    end = pd.Timestamp(f"2020-06-15 {last}", tz="America/New_York")
    rows = list(base_rows)
    t = start
    while t <= end:
        key = t.strftime("%H:%M")
        if key not in have:
            rows.append((key, px, px, px, px))
            have.add(key)
        t += pd.Timedelta(minutes=1)
    rows.sort(key=lambda r: r[0])
    return _day(rows)


def _orb_inside():
    return [
        ("09:30", 99.50, 100.00, 99.20, 99.60),
        ("09:31", 99.60, 99.90, 99.30, 99.50),
        ("09:32", 99.50, 99.80, 99.10, 99.40),
        ("09:33", 99.40, 99.70, 99.00, 99.40),
        ("09:34", 99.40, 99.80, 99.20, 99.50),  # c1 high 99.80, low 99.20
    ]


def _long_fvg():
    # ORH=100, c1=09:34 high 99.80 low 99.20; c2 wicks through; c3 low 100.15
    # gap = [99.80, 100.15]
    return _orb_inside() + [
        ("09:35", 99.50, 100.40, 99.40, 99.90),
        ("09:36", 100.20, 100.50, 100.15, 100.40),
    ]


def test_trial_count_frozen():
    assert len(V2.TRIALS) == 12


def test_retest_plus_full_range_engulfing_long():
    # After FVG, 09:37 stays above gap, 09:38 wicks into gap (retest), 09:39 bullish engulf of 09:38 full range.
    rows = _long_fvg() + [
        ("09:37", 100.40, 100.60, 100.30, 100.50),  # above gap
        ("09:38", 100.30, 100.40, 100.00, 100.20),  # retest into [99.80, 100.15]
        # engulf must open <= retest.low 100.00 and close > retest.high 100.40
        ("09:39", 99.95, 100.70, 99.90, 100.55),
        ("09:40", 100.55, 100.60, 100.50, 100.55),
    ]
    day = _fill_rth(rows, px=100.55)
    trades = V2.simulate_engulf(day, "MES", "ENGW", 3, 0.25, "1100")
    assert len(trades) == 1
    tr = trades[0]
    assert tr["dir"] == 1
    assert tr["entry"] == pytest.approx(100.55 + 0.25)
    assert tr["stop"] == pytest.approx(99.20 - 0.25)  # c1 low minus tick
    assert pd.Timestamp(tr["entry_time"]).time() == dtime(9, 39)
    assert pd.Timestamp(tr["retest_time"]).time() == dtime(9, 38)
    R = tr["entry"] - tr["stop"]
    assert tr["target"] == pytest.approx(tr["entry"] + 3 * R)


def test_no_signal_without_engulfing_of_prior_retest():
    rows = _long_fvg() + [
        ("09:37", 100.40, 100.60, 100.00, 100.20),  # retest
        ("09:38", 100.20, 100.30, 100.10, 100.25),  # does not engulf 09:37 range
        ("09:39", 100.25, 100.35, 100.15, 100.30),
    ]
    day = _fill_rth(rows, px=100.30)
    assert V2.simulate_engulf(day, "MES", "ENGW", 3, 0.25, "1100") == []


def test_engulfing_must_be_of_immediately_prior_gap_touch():
    # 09:38 touches gap, 09:39 is above the gap (not a retest), 09:40 engulfs 09:39 — must NOT trigger
    rows = _long_fvg() + [
        ("09:37", 100.40, 100.60, 100.00, 100.20),  # retest
        ("09:38", 100.30, 100.45, 100.25, 100.40),  # above gap [99.80, 100.15]
        ("09:39", 100.20, 100.80, 100.10, 100.70),  # would engulf 09:38 but 09:38 did not touch gap
        ("09:40", 100.70, 100.75, 100.60, 100.70),
    ]
    day = _fill_rth(rows, px=100.70)
    orh, orl, fvg = V2.first_fvg(day, "1100")
    gap_lo, gap_hi = V2.gap_bounds(fvg)
    # confirm 09:38 is not a retest
    bar = day[day.index.time == dtime(9, 38)].iloc[0]
    assert not V2.touches_gap(bar.high, bar.low, gap_lo, gap_hi)
    assert V2.simulate_engulf(day, "MES", "ENGW", 3, 0.25, "1100") == []


def test_stop_hit_before_trigger_invalidates():
    # Retest bar itself trades through C1 stop
    rows = _long_fvg() + [
        ("09:37", 100.20, 100.40, 98.00, 99.00),  # trades stop at c1.low-tick = 98.95
        ("09:38", 98.90, 101.00, 98.80, 100.80),  # would be a huge engulf
        ("09:39", 100.80, 100.90, 100.70, 100.80),
    ]
    day = _fill_rth(rows, px=100.80)
    assert V2.simulate_engulf(day, "MES", "ENGW", 3, 0.25, "1100") == []
    assert V2.simulate_noeng(day, "MES", 3, 0.25, "1100") == []


def test_noeng_enters_at_first_retest_close():
    rows = _long_fvg() + [
        ("09:37", 100.40, 100.60, 100.30, 100.50),
        ("09:38", 100.30, 100.40, 100.00, 100.20),  # first retest
        ("09:39", 100.20, 100.30, 100.10, 100.25),
    ]
    day = _fill_rth(rows, px=100.25)
    trades = V2.simulate_noeng(day, "MES", 3, 0.25, "1100")
    assert len(trades) == 1
    assert trades[0]["entry"] == pytest.approx(100.20 + 0.25)
    assert pd.Timestamp(trades[0]["entry_time"]).time() == dtime(9, 38)
    assert trades[0]["stop"] == pytest.approx(99.20 - 0.25)


def test_body_engulf_does_not_require_full_wick_coverage():
    # Retest has long wicks; body-only engulf covers the body but not the wicks (ENGW would fail).
    rows = _long_fvg() + [
        ("09:37", 100.40, 100.80, 99.90, 100.10),  # retest: body 100.40->100.10, range 99.90-100.80
        # ENGB long: bullish body covering [100.10, 100.40]. Open 100.05 close 100.50 works.
        # ENGW would need open <= 99.90 and close > 100.80.
        ("09:38", 100.05, 100.55, 100.00, 100.50),
        ("09:39", 100.50, 100.55, 100.45, 100.50),
    ]
    day = _fill_rth(rows, px=100.50)
    assert V2.simulate_engulf(day, "MES", "ENGW", 3, 0.25, "1100") == []
    trades = V2.simulate_engulf(day, "MES", "ENGB", 3, 0.25, "1100")
    assert len(trades) == 1
    assert trades[0]["entry"] == pytest.approx(100.50 + 0.25)


def test_short_full_range_engulfing_matches_video():
    rows = [
        ("09:30", 100.50, 101.00, 100.40, 100.60),
        ("09:31", 100.60, 100.90, 100.50, 100.70),
        ("09:32", 100.70, 100.95, 100.40, 100.60),
        ("09:33", 100.60, 100.80, 100.20, 100.50),
        ("09:34", 100.50, 100.80, 100.30, 100.50),  # c1 low 100.30, high 100.80; ORL=100.20
        ("09:35", 100.50, 100.60, 99.80, 100.30),  # c2
        ("09:36", 99.90, 99.95, 99.70, 99.80),  # c3 high 99.95; gap [99.95, 100.30]
        ("09:37", 99.80, 99.90, 99.70, 99.80),  # below gap
        ("09:38", 99.90, 100.10, 99.80, 100.00),  # retest into gap
        # short ENGW: close < retest.low 99.80 and open >= retest.high 100.10
        ("09:39", 100.10, 100.15, 99.60, 99.70),
        ("09:40", 99.70, 99.80, 99.60, 99.70),
    ]
    day = _fill_rth(rows, px=99.70)
    trades = V2.simulate_engulf(day, "MNQ", "ENGW", 3, 0.25, "1100")
    assert len(trades) == 1
    assert trades[0]["dir"] == -1
    assert trades[0]["entry"] == pytest.approx(99.70 - 0.25)
    assert trades[0]["stop"] == pytest.approx(100.80 + 0.25)  # c1 high + tick
    assert pd.Timestamp(trades[0]["entry_time"]).time() == dtime(9, 39)


def test_rnd_deterministic_and_matches_primary_geometry():
    rows = _long_fvg() + [
        ("09:37", 100.40, 100.60, 100.30, 100.50),
        ("09:38", 100.30, 100.40, 100.00, 100.20),
        ("09:39", 99.95, 100.70, 99.90, 100.55),
        ("09:40", 100.55, 100.60, 100.50, 100.55),
    ]
    day = _fill_rth(rows, px=100.55)
    a = V2.simulate_rnd(day, "MES", 0.25)
    b = V2.simulate_rnd(day, "MES", 0.25)
    assert len(a) == 1 and a == b
    prim = V2.simulate_engulf(day, "MES", "ENGW", 3, 0.25, "1100")
    assert a[0]["dir"] == prim[0]["dir"]
    assert a[0]["risk_pts"] == pytest.approx(prim[0]["risk_pts"])
    # V2 stream should not have to match V1 stream; just be stable


def test_1100_cutoff_blocks_late_trigger():
    rows = _long_fvg()
    day = _fill_rth(rows, px=100.50)
    def setbar(hhmm, o, h, l, c):
        ts = pd.Timestamp(f"2020-06-15 {hhmm}", tz="America/New_York")
        day.loc[ts, ["open", "high", "low", "close"]] = [o, h, l, c]
    setbar("10:58", 100.30, 100.40, 100.00, 100.20)  # retest
    setbar("10:59", 99.95, 100.70, 99.90, 100.55)  # engulf at 10:59 — allowed
    setbar("11:00", 100.55, 100.60, 100.50, 100.55)
    trades = V2.simulate_engulf(day, "MES", "ENGW", 3, 0.25, "1100")
    assert len(trades) == 1
    # move trigger to 11:00 — rejected
    setbar("10:58", 100.50, 100.60, 100.40, 100.50)  # not a retest (above gap)
    setbar("10:59", 100.30, 100.40, 100.00, 100.20)  # retest
    setbar("11:00", 99.95, 100.70, 99.90, 100.55)  # too late
    assert V2.simulate_engulf(day, "MES", "ENGW", 3, 0.25, "1100") == []
    # FULL window allows 11:00 trigger (start < 15:55)
    trades_full = V2.simulate_engulf(day, "MES", "ENGW", 3, 0.25, "FULL")
    assert len(trades_full) == 1
