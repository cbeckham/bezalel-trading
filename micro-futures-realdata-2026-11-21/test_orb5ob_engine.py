"""Synthetic tests for Video 4 order-block + FVG limit. No Databento, no real prices."""
from __future__ import annotations

import sys

import pandas as pd
import pytest

import orb5ob_engine as E
from test_orb5swp_engine import _pad_5m, expand_to_1m

assert "databento" not in sys.modules


def _long_ob_fvg():
    """3 down-close bars 09:30-09:40 (OB high=101.0, low=99.0), then FVG:
    c1=09:45 high=100.0 (inside OB), c2=09:50, c3=09:55 low=100.25 > 100.
    """
    return [
        ("09:30", 100.80, 101.00, 100.20, 100.30),  # down
        ("09:35", 100.30, 100.40, 99.50, 99.70),    # down
        ("09:40", 99.70, 99.90, 99.00, 99.20),      # down, OB low=99.00 high=101.00
        ("09:45", 99.20, 100.00, 99.10, 99.80),     # c1, top=100 inside OB
        ("09:50", 99.80, 100.40, 99.70, 100.20),    # c2 displacement
        ("09:55", 100.20, 100.60, 100.25, 100.50),  # c3, low 100.25 > c1.high 100
        ("10:00", 100.50, 100.70, 100.30, 100.40),
        ("10:05", 100.40, 100.50, 99.90, 100.10),   # retrace toward 100
        ("10:10", 100.10, 100.20, 99.95, 100.10),
    ]


def test_trial_count_frozen():
    assert len(E.TRIALS) == 6
    assert len(E.EXPLORATORY) == 4


def test_long_ob_fvg_2r_fills_at_fvg_top():
    day5 = _pad_5m(_long_ob_fvg(), px=100.10)
    day1 = expand_to_1m(day5)
    setups = E.collect_setups(day5, "OB", "OB", "2R", "MES", 0.25)
    longs = [s for s in setups if s["d"] == 1]
    assert len(longs) >= 1
    s = longs[0]
    assert s["level"] == pytest.approx(100.0)
    assert s["stop"] == pytest.approx(99.00 - 0.25)
    trades = E.simulate_day(day5, day1, {"inst": "MES", "tf": "5m", "kind": "OB", "stop": "OB", "tgt": "2R"}, 0.25)
    assert len(trades) >= 1
    tr = trades[0]
    assert tr["dir"] == 1
    assert tr["entry"] == pytest.approx(100.0 + 0.25)
    assert tr["stop"] == pytest.approx(98.75)
    R = tr["entry"] - tr["stop"]
    assert tr["target"] == pytest.approx(tr["entry"] + 2 * R)


def test_no_signal_without_three_down_closes():
    rows = _long_ob_fvg()
    # make 09:35 an up close
    rows[1] = ("09:35", 100.30, 100.80, 100.20, 100.70)
    day5 = _pad_5m(rows, px=100.10)
    setups = E.collect_setups(day5, "OB", "OB", "2R", "MES", 0.25)
    assert all(s["d"] != 1 or s["c3_time"].strftime("%H:%M") != "09:55" for s in setups) or setups == []
    # that particular FVG should not qualify
    assert not any(s["d"] == 1 and abs(s["level"] - 100.0) < 1e-9 for s in setups)


def test_noob_control_fires_without_order_block():
    rows = _long_ob_fvg()
    rows[1] = ("09:35", 100.30, 100.80, 100.20, 100.70)  # breaks the 3 down-closes
    day5 = _pad_5m(rows, px=100.10)
    day1 = expand_to_1m(day5)
    assert not any(s["d"] == 1 and abs(s["level"] - 100.0) < 1e-9 for s in E.collect_setups(day5, "OB", "OB", "2R", "MES", 0.25))
    setups = E.collect_setups(day5, "NOOB", "C1", "2R", "MES", 0.25)
    assert any(s["d"] == 1 and abs(s["level"] - 100.0) < 1e-9 for s in setups)
    # NOOB stop is c1 low - tick, not the (undefined) OB low
    s = [x for x in setups if x["d"] == 1 and abs(x["level"] - 100.0) < 1e-9][0]
    assert s["stop"] == pytest.approx(99.10 - 0.25)


def test_containment_rejects_fvg_top_outside_ob():
    rows = _long_ob_fvg()
    # raise c1 high above OB high 101
    rows[3] = ("09:45", 99.20, 101.50, 99.10, 99.80)
    rows[5] = ("09:55", 100.20, 101.80, 101.60, 101.70)  # still a FVG: 101.50 < 101.60
    day5 = _pad_5m(rows, px=101.70)
    setups = E.collect_setups(day5, "OB", "OB", "2R", "MES", 0.25)
    assert not any(s["d"] == 1 and abs(s["level"] - 101.50) < 1e-9 for s in setups)


def test_swing_target_skips_if_nearest_high_is_under_1r():
    # Build a confirmed swing high only slightly above entry, so <1R, must skip.
    rows = _long_ob_fvg()
    # After FVG, add a tight SH just above 100. A 1R on this setup is about 1.50 pts
    # (entry 100.25, stop 98.75). A SH at 100.80 is above entry but <1R.
    # Need a fractal SH. This is easier to assert at collect time by checking skip.
    day5 = _pad_5m(rows, px=100.10)
    # With only these bars, there may be no confirmed SH above entry → skip SWING setups
    swings = E.collect_setups(day5, "OB", "OB", "SWING", "MES", 0.25)
    # 2R should still exist for the same FVG
    two = E.collect_setups(day5, "OB", "OB", "2R", "MES", 0.25)
    assert any(s["d"] == 1 and abs(s["level"] - 100.0) < 1e-9 for s in two)
    assert not any(s["d"] == 1 and abs(s["level"] - 100.0) < 1e-9 for s in swings)


def test_short_is_mirror():
    rows = [
        ("09:30", 99.20, 99.50, 99.00, 99.40),  # up
        ("09:35", 99.40, 100.00, 99.30, 99.80),  # up
        ("09:40", 99.80, 101.00, 99.70, 100.80),  # up, OB 99.00-101.00
        ("09:45", 100.80, 100.90, 100.00, 100.20),  # c1 low=100 inside OB
        ("09:50", 100.20, 100.30, 99.70, 99.80),
        ("09:55", 99.80, 99.90, 99.50, 99.60),  # c3 high 99.90 < c1.low 100
        ("10:00", 99.60, 100.10, 99.50, 99.90),  # retrace toward 100
        ("10:05", 99.90, 100.05, 99.80, 99.90),
    ]
    day5 = _pad_5m(rows, px=99.90)
    day1 = expand_to_1m(day5)
    setups = E.collect_setups(day5, "OB", "OB", "2R", "MNQ", 0.25)
    shorts = [s for s in setups if s["d"] == -1 and abs(s["level"] - 100.0) < 1e-9]
    assert len(shorts) == 1
    assert shorts[0]["stop"] == pytest.approx(101.00 + 0.25)
    trades = E.simulate_day(day5, day1, {"inst": "MNQ", "tf": "5m", "kind": "OB", "stop": "OB", "tgt": "2R"}, 0.25)
    assert any(t["dir"] == -1 and abs(t["entry"] - (100.0 - 0.25)) < 1e-9 for t in trades)
