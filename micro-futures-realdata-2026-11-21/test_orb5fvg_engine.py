"""Synthetic-bar tests for orb5fvg_engine.py. No real CME prices, no Databento."""
from __future__ import annotations

import sys
from datetime import time as dtime

import numpy as np
import pandas as pd
import pytest

import orb5fvg_engine as E

assert "databento" not in sys.modules


def _day(rows, date="2020-06-15"):
    """rows: list of (HH:MM, open, high, low, close). Index in America/New_York."""
    idx = pd.to_datetime([f"{date} {t}" for t, *_ in rows]).tz_localize("America/New_York")
    df = pd.DataFrame(
        [{"open": r[1], "high": r[2], "low": r[3], "close": r[4], "volume": 100} for r in rows],
        index=idx,
    )
    df["date"] = df.index.date
    return df


def _fill_rth(base_rows, last="15:55", px=100.0):
    """Pad a session from 09:30 to last with flat bars so manage/time-exit works."""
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


def test_opening_range_includes_wicks():
    rows = []
    # 09:30-09:34: body around 100, wick high 101.5 on 09:32, wick low 99.0 on 09:33
    for m, o, h, l, c in [
        ("09:30", 100, 100.25, 99.75, 100),
        ("09:31", 100, 100.50, 99.80, 100.1),
        ("09:32", 100.1, 101.50, 100.00, 100.2),
        ("09:33", 100.2, 100.30, 99.00, 100.1),
        ("09:34", 100.1, 100.20, 100.00, 100.1),
    ]:
        rows.append((m, o, h, l, c))
    rows.append(("09:35", 100.1, 100.2, 100.0, 100.1))
    day = _day(rows)
    orh, orl = E.opening_range(day)
    assert orh == 101.50
    assert orl == 99.00


def test_opening_range_requires_4_bars():
    rows = [("09:30", 100, 101, 99, 100), ("09:31", 100, 101, 99, 100), ("09:35", 100, 100, 100, 100)]
    assert E.opening_range(_day(rows)) is None


def _orb_inside():
    """Standard OR 09:30-09:34, ORH=100.00, ORL=99.00, all inside."""
    return [
        ("09:30", 99.50, 100.00, 99.20, 99.60),
        ("09:31", 99.60, 99.90, 99.30, 99.50),
        ("09:32", 99.50, 99.80, 99.10, 99.40),
        ("09:33", 99.40, 99.70, 99.00, 99.40),
        ("09:34", 99.40, 99.80, 99.20, 99.50),  # candle1 candidate, high 99.80 <= ORH
    ]


def test_fvg_long_does_not_require_c2_close_beyond():
    # c2 trades through ORH=100 but closes back inside at 99.90
    rows = _orb_inside() + [
        ("09:35", 99.50, 100.40, 99.40, 99.90),  # c2: high > ORH, close inside
        ("09:36", 100.20, 100.50, 100.15, 100.40),  # c3: low 100.15 > c1 high 99.80 and > ORH
    ]
    day = _fill_rth(rows, px=100.40)
    orh, orl = E.opening_range(day)
    assert orh == 100.00
    fvgs = E.find_fvgs(day, orh, orl, "1100")
    longs = [f for f in fvgs if f["d"] == 1]
    assert len(longs) == 1
    assert longs[0]["i2"] == list(day.index.time).index(dtime(9, 35))
    assert longs[0]["c3_close"] == 100.40
    # close of c2 is below ORH — still a valid primary signal
    assert day.loc[day.index.time == dtime(9, 35), "close"].iloc[0] < orh


def test_wick_through_without_fvg_is_not_a_signal():
    rows = _orb_inside() + [
        ("09:35", 99.50, 100.40, 99.40, 99.90),  # wick through
        ("09:36", 99.80, 99.95, 99.60, 99.70),  # no gap: c3.low 99.60 < c1.high 99.80; also <= ORH
    ]
    day = _fill_rth(rows, px=99.70)
    orh, orl = E.opening_range(day)
    assert E.find_fvgs(day, orh, orl, "1100") == []


def test_fvg_inside_range_without_clearance_rejected():
    # c3.low > c1.high but c3.low still <= ORH — not a break of the range
    rows = _orb_inside() + [
        ("09:35", 99.50, 100.40, 99.40, 99.90),
        ("09:36", 99.95, 100.10, 99.90, 100.00),  # low 99.90 > c1 high 99.80 but <= ORH 100
    ]
    day = _fill_rth(rows, px=100.00)
    orh, orl = E.opening_range(day)
    assert E.find_fvgs(day, orh, orl, "1100") == []


def test_market_fill_is_c3_close_plus_one_tick_stop_at_c2_wick():
    rows = _orb_inside() + [
        ("09:35", 99.50, 100.40, 99.20, 99.90),
        ("09:36", 100.20, 100.50, 100.15, 100.40),
        ("09:37", 100.40, 100.45, 100.30, 100.40),
    ]
    day = _fill_rth(rows, px=100.40)
    orh, orl = E.opening_range(day)
    fvgs = E.find_fvgs(day, orh, orl, "1100")
    trades = E.simulate_market_fvg(day, "MES", fvgs, "BO", 2, 0.25, "1100")
    assert len(trades) == 1
    tr = trades[0]
    assert tr["entry"] == pytest.approx(100.40 + 0.25)
    assert tr["stop"] == pytest.approx(99.20 - 0.25)  # c2 low minus 1 tick
    assert tr["dir"] == 1
    R = tr["entry"] - tr["stop"]
    assert tr["target"] == pytest.approx(tr["entry"] + 2 * R)


def test_stop_first_when_both_hit_on_same_bar():
    # After entry at 09:36 close, the 09:37 bar trades both stop and target.
    rows = _orb_inside() + [
        ("09:35", 99.50, 100.40, 99.20, 99.90),
        ("09:36", 100.20, 100.50, 100.15, 100.40),
        ("09:37", 100.40, 120.00, 90.00, 110.00),
    ]
    day = _fill_rth(rows, px=110.00)
    orh, orl = E.opening_range(day)
    fvgs = E.find_fvgs(day, orh, orl, "1100")
    trades = E.simulate_market_fvg(day, "MES", fvgs, "BO", 2, 0.25, "1100")
    assert len(trades) == 1
    assert trades[0]["reason"] == "stop"
    # later-bar stop fill: min(open, stop) - slip
    stop = 99.20 - 0.25
    assert trades[0]["exit"] == pytest.approx(min(100.40, stop) - 0.25)


def test_risk_cap_skips_and_takes_later_fvg():
    # First FVG has a huge c2 wick so risk > $150 on MES ($5/pt => 30 pts).
    # Second FVG later is tight and should be taken (market continues to next valid).
    rows = _orb_inside() + [
        ("09:35", 99.50, 100.40, 50.00, 99.90),  # enormous c2 low
        ("09:36", 100.20, 100.50, 100.15, 100.40),
        # come back inside, then a tighter break
        ("09:37", 100.20, 100.30, 99.50, 99.60),
        ("09:38", 99.60, 99.90, 99.40, 99.50),  # inside, high <= ORH
        ("09:39", 99.50, 100.30, 99.40, 100.10),  # c2 tight
        ("09:40", 100.20, 100.40, 100.15, 100.30),  # c3
        ("09:41", 100.30, 100.35, 100.20, 100.30),
    ]
    day = _fill_rth(rows, px=100.30)
    orh, orl = E.opening_range(day)
    fvgs = E.find_fvgs(day, orh, orl, "1100")
    assert len(fvgs) >= 2
    first_plan = E.market_plan(fvgs[0], "BO", 2, "MES", 0.25)
    assert first_plan is None  # risk cap
    trades = E.simulate_market_fvg(day, "MES", fvgs, "BO", 2, 0.25, "1100")
    assert len(trades) == 1
    assert trades[0]["c3_time"] == fvgs[1]["c3_time"]


def test_short_is_mirror():
    # ORH 101, ORL 100. Build from high side then break down.
    rows = [
        ("09:30", 100.50, 101.00, 100.40, 100.60),
        ("09:31", 100.60, 100.90, 100.50, 100.70),
        ("09:32", 100.70, 100.95, 100.40, 100.60),
        ("09:33", 100.60, 100.80, 100.20, 100.50),
        ("09:34", 100.50, 100.80, 100.30, 100.50),  # c1 low 100.30 >= ORL 100.20? ORL is 100.20
    ]
    # ORL = 100.20 from 09:33. c1=09:34 low 100.30 >= 100.20.
    rows += [
        ("09:35", 100.50, 100.60, 99.80, 100.30),  # c2 low < ORL, close may be inside
        ("09:36", 99.90, 99.95, 99.70, 99.80),  # c3 high 99.95 < c1 low 100.30 and < ORL
        ("09:37", 99.80, 99.90, 99.70, 99.80),
    ]
    day = _fill_rth(rows, px=99.80)
    orh, orl = E.opening_range(day)
    assert orl == 100.20
    fvgs = E.find_fvgs(day, orh, orl, "1100")
    shorts = [f for f in fvgs if f["d"] == -1]
    assert len(shorts) == 1
    trades = E.simulate_market_fvg(day, "MNQ", fvgs, "BO", 2, 0.25, "1100")
    assert len(trades) == 1
    assert trades[0]["dir"] == -1
    assert trades[0]["entry"] == pytest.approx(99.80 - 0.25)
    assert trades[0]["stop"] == pytest.approx(100.60 + 0.25)


def test_limit_fills_on_first_touch_and_expires():
    rows = _orb_inside() + [
        ("09:35", 99.50, 100.40, 99.20, 99.90),
        ("09:36", 100.20, 100.50, 100.15, 100.40),  # limit at c3.low=100.15
        # 09:37-09:38 do not touch 100.15
        ("09:37", 100.40, 100.60, 100.30, 100.50),
        ("09:38", 100.50, 100.70, 100.40, 100.60),
        ("09:39", 100.50, 100.55, 100.10, 100.20),  # touches 100.15
        ("09:40", 100.20, 100.30, 100.10, 100.20),
    ]
    day = _fill_rth(rows, px=100.20)
    orh, orl = E.opening_range(day)
    fvgs = E.find_fvgs(day, orh, orl, "1100")
    trades = E.simulate_limit_fvg(day, "MES", fvgs, "BO", 2, 0.25, "1100")
    assert len(trades) == 1
    assert trades[0]["entry_kind"] == "LMT"
    assert trades[0]["entry"] == pytest.approx(100.15 + 0.25)
    assert pd.Timestamp(trades[0]["entry_time"]).time() == dtime(9, 39)

    # If price never comes back, no fill; day's slot consumed (no second hunt is implicit)
    rows2 = _orb_inside() + [
        ("09:35", 99.50, 100.40, 99.20, 99.90),
        ("09:36", 100.20, 100.50, 100.15, 100.40),
    ]
    day2 = _fill_rth(rows2, px=100.80)
    fvgs2 = E.find_fvgs(day2, *E.opening_range(day2), "1100")
    assert E.simulate_limit_fvg(day2, "MES", fvgs2, "BO", 2, 0.25, "1100") == []


def test_cls_requires_close_beyond_and_fills_next_open():
    # Wick through but close inside: CLS should NOT fire at 09:35.
    # Later a close beyond at 09:40 should fire, fill at 09:41 open + tick.
    rows = _orb_inside() + [
        ("09:35", 99.50, 100.40, 99.40, 99.90),  # wick only
        ("09:36", 99.90, 99.95, 99.70, 99.80),
        ("09:37", 99.80, 99.90, 99.60, 99.70),
        ("09:38", 99.70, 99.90, 99.60, 99.80),
        ("09:39", 99.80, 100.10, 99.70, 99.90),
        ("09:40", 99.90, 100.50, 99.90, 100.25),  # close > ORH
        ("09:41", 100.20, 100.30, 100.10, 100.25),
        ("09:42", 100.25, 100.30, 100.10, 100.20),
    ]
    day = _fill_rth(rows, px=100.20)
    orh, orl = E.opening_range(day)
    sig = E.find_cls_signal(day, orh, orl, "1100")
    assert sig is not None
    assert day.index[sig["i"]].time() == dtime(9, 40)
    trades = E.simulate_cls(day, "MES", orh, orl, 2, 0.25, "1100")
    assert len(trades) == 1
    assert trades[0]["entry"] == pytest.approx(100.20 + 0.25)
    assert pd.Timestamp(trades[0]["entry_time"]).time() == dtime(9, 41)
    assert trades[0]["stop"] == pytest.approx(99.90 - 0.25)


def test_rnd_is_deterministic_and_uses_primary_geometry():
    rows = _orb_inside() + [
        ("09:35", 99.50, 100.40, 99.20, 99.90),
        ("09:36", 100.20, 100.50, 100.15, 100.40),
    ]
    day = _fill_rth(rows, px=100.40)
    orh, orl = E.opening_range(day)
    fvgs = E.find_fvgs(day, orh, orl, "1100")
    a = E.simulate_rnd(day, "MES", fvgs, 0.25)
    b = E.simulate_rnd(day, "MES", fvgs, 0.25)
    assert len(a) == 1 and a == b
    # same direction and same risk distance as primary
    primary = E.simulate_market_fvg(day, "MES", fvgs, "BO", 2, 0.25, "1100")
    assert a[0]["dir"] == primary[0]["dir"]
    assert a[0]["risk_pts"] == pytest.approx(primary[0]["risk_pts"])


def test_1100_window_rejects_late_c3():
    rows = _orb_inside()
    # stay inside until 10:58/10:59/11:00 — c3 at 11:00 is too late for 1100
    # Build a late FVG at 10:59/11:00/11:01 — c3 start 11:01? We need c3 start 11:00
    # candle2 10:59, candle3 11:00 — c3 start == 11:00, rejected for 1100
    # first add inside bars 09:35-10:57 with high <= 100
    day_stub = _fill_rth(rows, last="15:55", px=99.50)
    # overwrite 10:58, 10:59, 11:00
    def setbar(day, hhmm, o, h, l, c):
        ts = pd.Timestamp(f"2020-06-15 {hhmm}", tz="America/New_York")
        day.loc[ts, ["open", "high", "low", "close"]] = [o, h, l, c]
    setbar(day_stub, "10:58", 99.50, 99.80, 99.40, 99.50)  # c1
    setbar(day_stub, "10:59", 99.50, 100.40, 99.40, 99.90)  # c2
    setbar(day_stub, "11:00", 100.20, 100.50, 100.15, 100.40)  # c3 at 11:00 — too late
    orh, orl = E.opening_range(day_stub)
    assert E.find_fvgs(day_stub, orh, orl, "1100") == []
    # same structure but earlier: c3 at 10:59 is allowed
    setbar(day_stub, "10:57", 99.50, 99.80, 99.40, 99.50)
    setbar(day_stub, "10:58", 99.50, 100.40, 99.40, 99.90)
    setbar(day_stub, "10:59", 100.20, 100.50, 100.15, 100.40)
    fvgs = E.find_fvgs(day_stub, orh, orl, "1100")
    assert any(f["d"] == 1 and f["c3_time"].time() == dtime(10, 59) for f in fvgs)


def test_trial_count_frozen():
    assert len(E.TRIALS) == 20
    assert len({t["id"] for t in E.TRIALS}) == 20
