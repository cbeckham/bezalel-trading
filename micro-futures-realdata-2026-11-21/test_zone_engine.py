"""Synthetic-path checks of frozen zone rules. No market data, no Databento."""
from __future__ import annotations

from datetime import datetime, timedelta

import numpy as np
import pandas as pd

import zone_engine as Z

TZ = "America/New_York"


def ts(day, hour, minute):
    return pd.Timestamp(datetime(2020, 6, 15, hour, minute), tz=TZ)


def test_wilder_atr():
    h = np.array([10.0, 12, 13, 13, 14] + [14.0] * 20)
    l = np.array([9.0, 10, 11, 11, 12] + [13.0] * 20)
    c = np.array([9.5, 11, 12, 12.5, 13] + [13.5] * 20)
    atr = Z.wilder_atr(h, l, c, n=5)
    assert np.isnan(atr[3])
    tr0 = 1.0
    tr1 = max(2, abs(12-9.5), abs(10-9.5))  # 2
    tr2 = max(2, abs(13-11), abs(11-11))  # 2
    tr3 = max(2, abs(13-12), abs(11-12))  # 2
    tr4 = max(2, abs(14-12.5), abs(12-12.5))  # 2
    assert abs(atr[4] - np.mean([tr0, tr1, tr2, tr3, tr4])) < 1e-12
    # next: (atr*4 + tr5)/5, tr5 = max(1, abs(14-13), abs(13-13)) = 1
    assert abs(atr[5] - (atr[4] * 4 + 1.0) / 5) < 1e-12
    print("atr ok")


def test_zone_and_fills():
    # Build 5m bars: warmup with quiet 1-point ranges so ATR is ~1,
    # then a 3-bar base of height 0.5, then a 2-bar impulse up of +2.5,
    # then a return to the base high.
    start = pd.Timestamp("2020-06-15 09:30", tz=TZ)
    bars = []
    px = 1000.0
    # 20 quiet 5m bars, range 1.0, close unchanged-ish
    for i in range(20):
        t = start + pd.Timedelta(minutes=5 * i)
        bars.append((t, px, px + 0.5, px - 0.5, px, 100))
    # base at bars 20,21,22: tight 0.4 range around 1000
    # 11:10, 11:15, 11:20
    for i, (o, h, l, c) in enumerate([
        (1000.0, 1000.2, 999.8, 1000.0),
        (1000.0, 1000.15, 999.85, 999.95),
        (999.95, 1000.1, 999.8, 1000.05),
    ]):
        t = start + pd.Timedelta(minutes=5 * (20 + i))
        bars.append((t, o, h, l, c, 100))
    base_high = 1000.2
    base_low = 999.8
    # impulse 11:25 and 11:30: strong up, last close >= base_high + 2*ATR
    # We'll attach a known ATR after.
    bars.append((start + pd.Timedelta(minutes=5 * 23), 1000.3, 1002.0, 1000.3, 1001.8, 200))  # body 1.5 / range 1.7 ok
    bars.append((start + pd.Timedelta(minutes=5 * 24), 1001.8, 1004.0, 1001.8, 1003.5, 200))  # close 1003.5, disp=3.3
    # a few more bars so the day continues
    bars.append((start + pd.Timedelta(minutes=5 * 25), 1003.5, 1003.6, 1003.0, 1003.2, 100))
    df = pd.DataFrame(bars, columns=["t", "open", "high", "low", "close", "volume"]).set_index("t")
    atr = Z.wilder_atr(df.high.values, df.low.values, df.close.values, 14)
    # Force ATR at last base bar (index 22) to 1.0 so thresholds are 0.8 / 0.5 / 2.0
    atr[22] = 1.0
    df["atr"] = atr
    zones = Z.find_zones_day(df, "5m")
    assert len(zones) >= 1, zones
    z = zones[0]
    assert z["d"] == 1, z
    assert abs(z["proximal"] - base_high) < 1e-9
    assert abs(z["distal"] - base_low) < 1e-9
    assert z["K"] == 2 or z["K"] == 1
    assert z["first_watch_time"] == z["confirm_time"] + pd.Timedelta(minutes=5)
    print("zone form ok", z["L"], z["K"], z["confirm_time"], "imp", z["impulse_extreme"])

    # 1m bars from 11:30 (if K=1 confirm at 11:25, watch 11:30; if K=2 confirm 11:30, watch 11:35)
    watch = z["first_watch_time"]
    rows = []
    # 20 minutes of 1m above the zone, then a touch of proximal, then go to target or stop
    t0 = watch
    # first 3 minutes stay above proximal
    px = 1003.0
    for i in range(3):
        t = t0 + pd.Timedelta(minutes=i)
        rows.append((t, px, px + 0.25, px - 0.25, px, 10))
    # touch bar: low goes to proximal
    t_touch = t0 + pd.Timedelta(minutes=3)
    rows.append((t_touch, 1001.0, 1001.25, 1000.2, 1001.0, 10))
    # then grind up through an 8-point T40 target (entry = 1000.2+0.25=1000.45, target=1008.45)
    # so we need a later bar that reaches 1008.45
    t = t_touch + pd.Timedelta(minutes=1)
    rows.append((t, 1001.0, 1008.50, 1001.0, 1008.0, 10))
    # pad to 15:59
    t = t + pd.Timedelta(minutes=1)
    end = pd.Timestamp("2020-06-15 16:00", tz=TZ)
    while t < end:
        rows.append((t, 1008.0, 1008.1, 1007.9, 1008.0, 10))
        t += pd.Timedelta(minutes=1)
    d1 = pd.DataFrame(rows, columns=["t", "open", "high", "low", "close", "volume"]).set_index("t")
    z["zid"] = 0
    trades = Z.simulate_day(d1, [z], "MES", slip=0.25, tgt_kind="T40")
    assert len(trades) == 1, trades
    tr = trades[0]
    assert tr["reason"] == "target"
    assert abs(tr["entry"] - (1000.2 + 0.25)) < 1e-9
    assert abs(tr["exit"] - (tr["entry"] + 8.0)) < 1e-9
    print("target fill ok", tr)

    # Same touch bar also trades the stop: stop first
    rows2 = []
    for i in range(3):
        t = t0 + pd.Timedelta(minutes=i)
        rows2.append((t, 1003.0, 1003.25, 1002.75, 1003.0, 10))
    stop = base_low - 0.25  # 999.55
    rows2.append((t_touch, 1001.0, 1008.50, 999.50, 1001.0, 10))  # both target and stop
    t = t_touch + pd.Timedelta(minutes=1)
    while t < end:
        rows2.append((t, 1001.0, 1001.1, 1000.9, 1001.0, 10))
        t += pd.Timedelta(minutes=1)
    d2 = pd.DataFrame(rows2, columns=["t", "open", "high", "low", "close", "volume"]).set_index("t")
    trades = Z.simulate_day(d2, [z], "MES", slip=0.25, tgt_kind="T40")
    assert len(trades) == 1
    assert trades[0]["reason"] == "stop"
    # entry bar stop fill = stop - slip
    assert abs(trades[0]["exit"] - (stop - 0.25)) < 1e-9
    print("stop-first on entry bar ok", trades[0])

    # gap through open <= stop: no fill
    rows3 = []
    for i in range(3):
        t = t0 + pd.Timedelta(minutes=i)
        rows3.append((t, 1003.0, 1003.25, 1002.75, 1003.0, 10))
    rows3.append((t_touch, 999.00, 1001.0, 998.50, 1000.0, 10))  # opens through stop
    t = t_touch + pd.Timedelta(minutes=1)
    while t < end:
        rows3.append((t, 1000.0, 1000.1, 999.9, 1000.0, 10))
        t += pd.Timedelta(minutes=1)
    d3 = pd.DataFrame(rows3, columns=["t", "open", "high", "low", "close", "volume"]).set_index("t")
    trades = Z.simulate_day(d3, [z], "MES", slip=0.25, tgt_kind="T40")
    assert len(trades) == 0, trades
    print("gap-through no fill ok")


if __name__ == "__main__":
    test_wilder_atr()
    test_zone_and_fills()
    print("ALL SYNTHETIC CHECKS PASSED")
