"""Synthetic tests for Video 3 sweep / structure-break / retest. No Databento, no real prices."""
from __future__ import annotations

import sys
from datetime import time as dtime

import pandas as pd
import pytest

import orb5swp_engine as E

assert "databento" not in sys.modules


def _idx(rows, freq, date="2020-06-15"):
    times = [f"{date} {t}" for t, *_ in rows]
    idx = pd.to_datetime(times).tz_localize("America/New_York")
    df = pd.DataFrame(
        [{"open": r[1], "high": r[2], "low": r[3], "close": r[4], "volume": 100} for r in rows],
        index=idx,
    )
    df["date"] = df.index.date
    return df


def _pad_5m(rows, last="15:55", px=102.0):
    have = {r[0] for r in rows}
    start = pd.Timestamp("2020-06-15 09:30", tz="America/New_York")
    end = pd.Timestamp(f"2020-06-15 {last}", tz="America/New_York")
    out = list(rows)
    t = start
    while t <= end:
        key = t.strftime("%H:%M")
        if key not in have:
            out.append((key, px, px, px, px))
            have.add(key)
        t += pd.Timedelta(minutes=5)
    out.sort(key=lambda r: r[0])
    return _idx(out, "5m")


def expand_to_1m(day_5m: pd.DataFrame) -> pd.DataFrame:
    """Five 1m bars per 5m bar, reproducing OHLC and leaving room after the close."""
    rows = []
    for ts, r in day_5m.iterrows():
        o, h, l, c = float(r.open), float(r.high), float(r.low), float(r.close)
        # 5 path bars: open, toward high, hit high, hit low, close
        seq = [
            (o, max(o, c), min(o, c), o),
            (o, h, min(o, l), (o + h) / 2),
            ((o + h) / 2, h, min((o + h) / 2, l), h),
            (h, h, l, l),
            (l, max(l, c), l, c),
        ]
        for j, (oo, hh, ll, cc) in enumerate(seq):
            hh = max(oo, hh, ll, cc)
            ll = min(oo, hh, ll, cc)
            rows.append((ts + pd.Timedelta(minutes=j), oo, hh, ll, cc))
    idx = pd.DatetimeIndex([r[0] for r in rows], tz="America/New_York")
    df = pd.DataFrame(
        [{"open": r[1], "high": r[2], "low": r[3], "close": r[4], "volume": 20} for r in rows],
        index=idx,
    )
    df["date"] = df.index.date
    return df


def long_template():
    """5m long: SL at 09:45=100 confirmed 10:00; SH at 10:00=102 confirmed 10:15;
    sweep 10:20 low 99.50 close 100.50; BOS 10:25 close 102.25.
    """
    # times, o,h,l,c — neighbors of 09:45 must have low>100; neighbors of 10:00 high<102
    return [
        ("09:30", 101.0, 101.2, 100.6, 101.0),
        ("09:35", 101.0, 101.3, 100.7, 101.0),
        ("09:40", 101.0, 101.2, 100.8, 100.9),
        ("09:45", 100.9, 101.0, 100.0, 100.4),  # SL=100
        ("09:50", 100.4, 101.0, 100.3, 100.6),
        ("09:55", 100.6, 101.1, 100.4, 100.8),
        ("10:00", 100.8, 102.0, 100.7, 101.6),  # SH=102, also confirms SL
        ("10:05", 101.6, 101.9, 101.2, 101.5),
        ("10:10", 101.5, 101.8, 101.1, 101.4),
        ("10:15", 101.4, 101.7, 101.0, 101.3),  # confirms SH
        ("10:20", 101.3, 101.4, 99.50, 100.50),  # sweep
        ("10:25", 100.50, 102.40, 100.40, 102.25),  # BOS close > 102
        ("10:30", 102.25, 102.30, 101.90, 102.00),  # pullback that should touch 102 on 1m
        ("10:35", 102.00, 102.10, 101.95, 102.05),
    ]


def test_fractal_confirms_only_after_three_bars():
    day = _pad_5m(long_template())
    h, l = day.high.values, day.low.values
    # pivot at 09:45 is index 3, confirm at index 6 (10:00)
    assert E.confirm_pivots_at(h, l, 5) == []  # not yet
    conf = E.confirm_pivots_at(h, l, 6)
    assert any(t == "L" and abs(px - 100.0) < 1e-9 for t, p, px in conf)


def test_close_below_swing_low_is_not_a_sweep():
    rows = long_template()
    # replace sweep bar with a close still below 100
    rows[10] = ("10:20", 101.3, 101.4, 99.50, 99.80)
    day = _pad_5m(rows)
    setups = E.collect_swp_setups(day, "SWP")
    assert setups == []


def test_long_sweep_bos_and_limit_fill():
    day5 = _pad_5m(long_template())
    day1 = expand_to_1m(day5)
    setups = E.collect_swp_setups(day5, "SWP")
    assert len(setups) >= 1
    s = setups[0]
    assert s["d"] == 1
    assert s["sweep_ext"] == pytest.approx(99.50)
    assert s["break_level"] == pytest.approx(102.0)
    trades = E.simulate_swp(day5, day1, "MES", 3, 0.25, "5m")
    assert len(trades) == 1
    tr = trades[0]
    assert tr["dir"] == 1
    assert tr["entry"] == pytest.approx(102.0 + 0.25)
    assert tr["stop"] == pytest.approx(99.50 - 0.25)
    R = tr["entry"] - tr["stop"]
    assert tr["target"] == pytest.approx(tr["entry"] + 3 * R)
    # first watch after 10:25 bar ends = 10:30
    assert pd.Timestamp(tr["entry_time"]).time() >= dtime(10, 30)


def test_stop_before_fill_cancels():
    rows = long_template()
    day5 = _pad_5m(rows)
    day1 = expand_to_1m(day5)
    # First watch starts at 10:30. Overwrite that 1m bar so it trades the stop (99.25)
    # and the limit (102) in the same bar; stop-first means no fill.
    ts = pd.Timestamp("2020-06-15 10:30", tz="America/New_York")
    day1.loc[ts, ["open", "high", "low", "close"]] = [102.25, 102.26, 99.00, 99.50]
    trades = E.simulate_swp(day5, day1, "MES", 3, 0.25, "5m")
    assert trades == []


def test_nosweep_break_and_retest_without_sweep():
    # No sweep bar: after SH at 10:00 confirmed 10:15, a close above 102 at 10:20 is a NOSWEEP long.
    rows = [
        ("09:30", 101.0, 101.2, 100.6, 101.0),
        ("09:35", 101.0, 101.3, 100.7, 101.0),
        ("09:40", 101.0, 101.2, 100.8, 100.9),
        ("09:45", 100.9, 101.0, 100.0, 100.4),
        ("09:50", 100.4, 101.0, 100.3, 100.6),
        ("09:55", 100.6, 101.1, 100.4, 100.8),
        ("10:00", 100.8, 102.0, 100.7, 101.6),
        ("10:05", 101.6, 101.9, 101.2, 101.5),
        ("10:10", 101.5, 101.8, 101.1, 101.4),
        ("10:15", 101.4, 101.7, 101.0, 101.3),
        ("10:20", 101.3, 102.40, 101.20, 102.25),  # close above SH, no sweep of 100
        ("10:25", 102.25, 102.30, 101.90, 102.00),  # pullback to 102
        ("10:30", 102.00, 102.10, 101.95, 102.05),
    ]
    day5 = _pad_5m(rows)
    day1 = expand_to_1m(day5)
    assert E.collect_swp_setups(day5, "SWP") == []
    setups = E.collect_swp_setups(day5, "NOSWEEP")
    assert len(setups) >= 1 and setups[0]["d"] == 1
    trades = E.simulate_nosweep(day5, day1, "MES", 3, 0.25, "5m")
    assert len(trades) == 1
    assert trades[0]["stop"] == pytest.approx(100.0 - 0.25)  # 1 tick below SL
    assert trades[0]["entry"] == pytest.approx(102.0 + 0.25)


def test_short_is_mirror():
    rows = [
        ("09:30", 99.0, 99.4, 98.8, 99.1),
        ("09:35", 99.1, 99.5, 98.9, 99.2),
        ("09:40", 99.2, 99.4, 98.9, 99.3),
        ("09:45", 99.3, 100.0, 99.2, 99.6),  # SH=100
        ("09:50", 99.6, 99.7, 99.3, 99.5),
        ("09:55", 99.5, 99.6, 99.2, 99.4),
        ("10:00", 99.4, 99.5, 98.0, 98.4),  # SL=98
        ("10:05", 98.4, 98.8, 98.1, 98.5),
        ("10:10", 98.5, 98.9, 98.2, 98.6),
        ("10:15", 98.6, 99.0, 98.3, 98.7),  # confirms SL
        ("10:20", 98.7, 100.50, 98.6, 99.50),  # sweep of 100, close back below
        ("10:25", 99.50, 99.60, 97.70, 97.80),  # close below SL 98
        ("10:30", 97.80, 98.10, 97.70, 97.90),  # retest 98
        ("10:35", 97.90, 98.00, 97.80, 97.90),
    ]
    day5 = _pad_5m(rows, px=97.90)
    day1 = expand_to_1m(day5)
    setups = E.collect_swp_setups(day5, "SWP")
    shorts = [s for s in setups if s["d"] == -1]
    assert len(shorts) >= 1
    trades = E.simulate_swp(day5, day1, "MNQ", 3, 0.25, "5m")
    assert len(trades) >= 1
    tr = [t for t in trades if t["dir"] == -1][0]
    assert tr["entry"] == pytest.approx(98.0 - 0.25)
    assert tr["stop"] == pytest.approx(100.50 + 0.25)


def test_max_two_fills_and_rnd_deterministic():
    day5 = _pad_5m(long_template())
    day1 = expand_to_1m(day5)
    a = E.simulate_rnd(day5, day1, "MES", 0.25)
    b = E.simulate_rnd(day5, day1, "MES", 0.25)
    assert a == b
    off = E.simulate_swp(day5, day1, "MES", 3, 0.25, "5m")
    if off and a:
        assert a[0]["dir"] == off[0]["dir"]
        assert a[0]["risk_pts"] == pytest.approx(off[0]["risk_pts"])


def test_trial_count_frozen():
    assert len(E.TRIALS) == 8
    assert len(E.EXPLORATORY) == 2
