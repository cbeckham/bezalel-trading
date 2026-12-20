"""Unit tests for poc_engine.py (synthetic data only, zero look-ahead checks)."""
from __future__ import annotations

import numpy as np
import pandas as pd

import poc_engine as E


def _make_1m_from_5m(sig_rows: list[tuple], start="2024-01-02 09:30", vol=100.0):
    """Expand each 5m (o, h, l, c) into five 1m bars such that 5m OHLC is exact."""
    t0 = pd.Timestamp(start, tz="America/New_York")
    m1_rows = []
    sig_idx = []
    for k, (o, h, l, c) in enumerate(sig_rows):
        base = t0 + pd.Timedelta(minutes=5 * k)
        sig_idx.append(base)
        # 5 1m bars: bar0 hits o, bar1 hits l, bar2 mid, bar3 hits h, bar4 hits c
        mid = round(0.5 * (o + c) / 0.25) * 0.25
        bars = [
            (o, max(o, mid), min(o, mid), mid),
            (mid, max(mid, l), l, mid),
            (mid, max(mid, c), min(mid, c), mid),
            (mid, h, min(mid, h), mid),
            (mid, max(mid, c), min(mid, c), c),
        ]
        for j, (bo, bh, bl, bc) in enumerate(bars):
            m1_rows.append((base + pd.Timedelta(minutes=j), bo, bh, bl, bc, vol))
    df1 = pd.DataFrame(m1_rows, columns=["ts", "open", "high", "low", "close", "volume"]).set_index("ts")
    df5 = pd.DataFrame(
        [(sig_idx[k], *r, vol * 5) for k, r in enumerate(sig_rows)],
        columns=["ts", "open", "high", "low", "close", "volume"],
    ).set_index("ts")
    return df5, df1


def test_poc_uniform_binning():
    # Bar 1: low=100.00, high=100.50 (3 ticks: 100.00, 100.25, 100.50), vol=30 -> 10 each
    # Bar 2: low=100.25, high=100.25 (1 tick: 100.25), vol=5 -> +5 at 100.25 -> 100.25 has 15
    l = np.array([100.00, 100.25])
    h = np.array([100.50, 100.25])
    v = np.array([30.0, 5.0])
    poc = E.compute_poc_1m(l, h, v, 100.00, 100.50)
    assert poc == 100.25


def test_pivot_no_lookahead():
    # 7 bars: peak at index 3, strictly lower on 0..2 and 4..6 -> confirmed only at i=6
    h = np.array([10.0, 11.0, 12.0, 15.0, 12.0, 11.0, 10.0])
    l = np.array([9.0, 10.0, 11.0, 13.0, 11.0, 10.0, 9.0])
    for i in range(6):
        assert E.confirm_pivots_at(h, l, i) == []
    pivs = E.confirm_pivots_at(h, l, 6)
    assert pivs == [("H", 3, 15.0)]


def test_long_bos_poc_setup_and_conservative_fill():
    # Construct SL1 (idx 3) -> SH1 (idx 7) -> HL (idx 11) -> BOS & HH (idx 15) -> confirm at 18 (11:00)
    # Prices kept small enough so risk <= $150 on MES ($5/pt -> <= 30 pts)
    bars = [
        # 0..3 -> SL1 at 3 (low=100.0)
        (103, 104, 102, 102.5),
        (102.5, 103.5, 101.5, 102.0),
        (102.0, 103.0, 101.0, 101.5),
        (101.5, 102.0, 100.0, 101.0),  # idx 3 SL1=100.0
        (101.0, 102.5, 100.5, 102.0),
        (102.0, 103.5, 101.5, 103.0),
        (103.0, 105.0, 102.5, 104.5),
        # 7 -> SH1 at 7 (high=108.0)
        (104.5, 108.0, 104.0, 106.0),  # idx 7 SH1=108.0
        (106.0, 107.0, 105.0, 105.5),
        (105.5, 106.5, 104.0, 104.5),
        (104.5, 105.5, 103.0, 103.5),
        # 11 -> HL at 11 (low=102.0 > SL1=100.0)
        (103.5, 104.0, 102.0, 103.0),  # idx 11 HL=102.0
        (103.0, 105.0, 102.5, 104.5),
        (104.5, 107.0, 104.0, 106.5),
        (106.5, 109.5, 106.0, 109.0),  # idx 14 BOS close=109.0 > SH1=108.0
        # 15 -> HH at 15 (high=112.0 > SH1=108.0)
        (109.0, 112.0, 108.5, 110.5),  # idx 15 HH=112.0
        (110.5, 111.5, 109.5, 110.0),
        (110.0, 111.0, 109.0, 109.5),
        (109.5, 110.5, 108.5, 109.0),  # idx 18 confirms HH at 15! first_watch = idx 19
    ]
    df5, df1 = _make_1m_from_5m(bars, vol=100.0)
    # Add post-confirmation 1m bars at 11:05+
    t_fw = df5.index[18] + pd.Timedelta(minutes=5)
    # Check collected setup first
    setups = E.collect_poc_setups(df5, df1, "5m")
    assert len(setups) == 1
    s = setups[0]
    assert s["d"] == 1
    assert s["hl_price"] == 102.0
    assert s["hh_price"] == 112.0
    assert s["first_watch"] == t_fw
    poc = s["poc"]
    assert 102.0 <= poc <= 112.0

    # Test: touching POC WITHOUT trading 1 tick through does NOT fill; then trading <= poc-0.25 DOES fill, then hits HH=112
    extra_1m = [
        (t_fw, 109.0, 109.5, poc, poc + 0.5, 50.0),           # touches poc exactly -> NO FILL
        (t_fw + pd.Timedelta(minutes=1), poc + 0.5, poc + 0.75, poc - 0.25, poc + 0.25, 50.0),  # trades through by 1 tick -> FILL at poc+0.25
        (t_fw + pd.Timedelta(minutes=2), poc + 0.25, 112.25, poc, 112.0, 50.0),  # hits target 112.0
        (pd.Timestamp("2024-01-02 15:55", tz="America/New_York"), 111.0, 111.5, 110.5, 111.0, 50.0),
    ]
    df1_full = pd.concat([df1, pd.DataFrame(extra_1m, columns=["ts", "open", "high", "low", "close", "volume"]).set_index("ts")])
    # Ensure poc allows RR >= 1 (if poc is near 109, risk = 109.25 - 101.75 = 7.5, reward = 112 - 109.25 = 2.75 < 7.5 -> let's force POC around 105.0 by giving huge volume at 105.0!)
    # Set huge volume on bar 13 (104.5..106.5) so POC is around 105.0 -> RR > 1
    df1_full.iloc[13*5 : 14*5, df1_full.columns.get_loc("volume")] = 5000.0
    setups2 = E.collect_poc_setups(df5, df1_full, "5m")
    poc2 = setups2[0]["poc"]
    assert 104.0 <= poc2 <= 106.5
    # Rebuild extra_1m around poc2
    extra_1m = [
        (t_fw, 109.0, 109.5, poc2, poc2 + 0.5, 50.0),           # exact touch -> NO FILL
        (t_fw + pd.Timedelta(minutes=1), poc2 + 0.5, poc2 + 0.75, poc2 - 0.25, poc2 + 0.25, 50.0),  # fill bar!
        (t_fw + pd.Timedelta(minutes=2), poc2 + 0.25, 112.25, poc2, 112.0, 50.0),  # target!
        (pd.Timestamp("2024-01-02 15:55", tz="America/New_York"), 111.0, 111.5, 110.5, 111.0, 50.0),
    ]
    df1_full = pd.concat([df1, pd.DataFrame(extra_1m, columns=["ts", "open", "high", "low", "close", "volume"]).set_index("ts")])
    df1_full.iloc[13*5 : 14*5, df1_full.columns.get_loc("volume")] = 5000.0

    cfg = {"id": "POC_MES_5m_HL", "inst": "MES", "tf": "5m", "stop_kind": "HL", "kind": "POC"}
    trs = E.simulate_poc_day(df5, df1_full, cfg, slip=0.25)
    assert len(trs) == 1
    tr = trs[0]
    assert tr["entry_time"] == t_fw + pd.Timedelta(minutes=1)
    assert tr["entry"] == poc2 + 0.25
    assert tr["stop"] == 102.0 - 0.25
    assert tr["target"] == 112.0
    assert tr["reason"] == "target"
    assert tr["exit"] == 112.0


def test_target_reached_before_touch_expires():
    bars = [
        (103, 104, 102, 102.5), (102.5, 103.5, 101.5, 102.0), (102.0, 103.0, 101.0, 101.5),
        (101.5, 102.0, 100.0, 101.0),  # 3 SL1=100
        (101.0, 102.5, 100.5, 102.0), (102.0, 103.5, 101.5, 103.0), (103.0, 105.0, 102.5, 104.5),
        (104.5, 108.0, 104.0, 106.0),  # 7 SH1=108
        (106.0, 107.0, 105.0, 105.5), (105.5, 106.5, 104.0, 104.5), (104.5, 105.5, 103.0, 103.5),
        (103.5, 104.0, 102.0, 103.0),  # 11 HL=102
        (103.0, 105.0, 102.5, 104.5), (104.5, 107.0, 104.0, 106.5), (106.5, 109.5, 106.0, 109.0),
        (109.0, 112.0, 108.5, 110.5),  # 15 HH=112
        (110.5, 111.5, 109.5, 110.0), (110.0, 111.0, 109.0, 109.5), (109.5, 110.5, 108.5, 109.0),
    ]
    df5, df1 = _make_1m_from_5m(bars, vol=100.0)
    df1.iloc[13*5 : 14*5, df1.columns.get_loc("volume")] = 5000.0
    poc = E.collect_poc_setups(df5, df1, "5m")[0]["poc"]
    t_fw = df5.index[18] + pd.Timedelta(minutes=5)
    extra_1m = [
        (t_fw, 109.0, 112.25, 108.5, 111.0, 50.0),  # hits target 112 BEFORE touching POC -> expires!
        (t_fw + pd.Timedelta(minutes=1), 111.0, 111.0, poc - 0.5, poc, 50.0),  # later touch ignored
        (pd.Timestamp("2024-01-02 15:55", tz="America/New_York"), 110.0, 110.0, 109.0, 109.5, 50.0),
    ]
    df1_full = pd.concat([df1, pd.DataFrame(extra_1m, columns=["ts", "open", "high", "low", "close", "volume"]).set_index("ts")])
    cfg = {"id": "POC_MES_5m_HL", "inst": "MES", "tf": "5m", "stop_kind": "HL", "kind": "POC"}
    trs = E.simulate_poc_day(df5, df1_full, cfg, slip=0.25)
    assert trs == []


def test_pb_stop_causal_and_same_bar_stop_first():
    # Bearish mirror: SH1 (idx 3, high=112) -> SL1 (idx 7, low=104) -> LH (idx 11, high=110) -> BOS (idx 14) -> LL (idx 15, low=100)
    bars = [
        (109, 110, 108, 109.5), (109.5, 110.5, 108.5, 110.0), (110.0, 111.0, 109.0, 110.5),
        (110.5, 112.0, 110.0, 111.0),  # 3 SH1=112
        (111.0, 111.5, 109.5, 110.0), (110.0, 110.5, 108.5, 109.0), (109.0, 109.5, 107.0, 107.5),
        (107.5, 108.0, 104.0, 106.0),  # 7 SL1=104
        (106.0, 107.0, 105.0, 106.5), (106.5, 108.0, 105.5, 107.5), (107.5, 109.0, 106.5, 108.5),
        (108.5, 110.0, 108.0, 109.0),  # 11 LH=110
        (109.0, 109.5, 107.0, 107.5), (107.5, 108.0, 105.0, 105.5),
        (105.5, 106.0, 102.5, 103.0),  # 14 BOS close=103 < SL1=104 (high=106)
        (103.0, 103.5, 100.0, 101.5),  # 15 LL=100
        (101.5, 102.5, 100.5, 102.0), (102.0, 103.0, 101.0, 102.5), (102.5, 103.5, 101.5, 103.0),
    ]
    df5, df1 = _make_1m_from_5m(bars, vol=100.0)
    # Place POC around 105.0 by putting high vol on bar 13 (105..108) -> actually bar 14 has high=106.0 so PB max high >= 106.0 > POC!
    df1.iloc[13*5 : 14*5, df1.columns.get_loc("volume")] = 5000.0
    poc = E.collect_poc_setups(df5, df1, "5m")[0]["poc"]
    assert 105.0 <= poc <= 108.0
    # Wait: bar 14 has high=106.0. If poc=105.5, pb_ext=106.0 -> stop=106.25 > poc (valid!).
    # Force POC to 105.0 by giving volume at 105.0 on bar 13
    df1.iloc[13*5 + 1, df1.columns.get_loc("low")] = 105.0
    df1.iloc[13*5 + 1, df1.columns.get_loc("high")] = 105.0
    df1.iloc[13*5 + 1, df1.columns.get_loc("volume")] = 50000.0
    poc = E.collect_poc_setups(df5, df1, "5m")[0]["poc"]
    assert poc == 105.0
    t_fw = df5.index[18] + pd.Timedelta(minutes=5)
    # On fill bar, BOTH trades through POC+0.25 AND hits stop (106.25) AND hits target (100) -> stop-first!
    extra_1m = [
        (t_fw, 103.0, 106.5, 100.0, 101.0, 50.0),
        (pd.Timestamp("2024-01-02 15:55", tz="America/New_York"), 101.0, 101.5, 100.5, 101.0, 50.0),
    ]
    df1_full = pd.concat([df1, pd.DataFrame(extra_1m, columns=["ts", "open", "high", "low", "close", "volume"]).set_index("ts")])
    cfg = {"id": "POC_MES_5m_PB", "inst": "MES", "tf": "5m", "stop_kind": "PB", "kind": "POC"}
    trs = E.simulate_poc_day(df5, df1_full, cfg, slip=0.25)
    assert len(trs) == 1
    assert trs[0]["stop"] == 106.25
    assert trs[0]["reason"] == "stop"
    assert trs[0]["entry"] == 105.0 - 0.25
    assert trs[0]["exit"] == 106.25 + 0.25


def test_matched_rnd_control():
    bars = [
        (103, 104, 102, 102.5), (102.5, 103.5, 101.5, 102.0), (102.0, 103.0, 101.0, 101.5),
        (101.5, 102.0, 100.0, 101.0),
        (101.0, 102.5, 100.5, 102.0), (102.0, 103.5, 101.5, 103.0), (103.0, 105.0, 102.5, 104.5),
        (104.5, 108.0, 104.0, 106.0),
        (106.0, 107.0, 105.0, 105.5), (105.5, 106.5, 104.0, 104.5), (104.5, 105.5, 103.0, 103.5),
        (103.5, 104.0, 102.0, 103.0),
        (103.0, 105.0, 102.5, 104.5), (104.5, 107.0, 104.0, 106.5), (106.5, 109.5, 106.0, 109.0),
        (109.0, 112.0, 108.5, 110.5),
        (110.5, 111.5, 109.5, 110.0), (110.0, 111.0, 109.0, 109.5), (109.5, 110.5, 108.5, 109.0),
    ]
    df5, df1 = _make_1m_from_5m(bars, vol=100.0)
    df1.iloc[13*5 : 14*5, df1.columns.get_loc("volume")] = 5000.0
    poc = E.collect_poc_setups(df5, df1, "5m")[0]["poc"]
    t_fw = df5.index[18] + pd.Timedelta(minutes=5)
    extra_1m = [
        (t_fw, 109.0, 109.5, poc - 0.25, poc + 0.25, 50.0),
        (t_fw + pd.Timedelta(minutes=1), poc + 0.25, 109.0, poc, 108.0, 50.0),
        (t_fw + pd.Timedelta(minutes=2), 108.0, 112.25, 107.5, 112.0, 50.0),
        (pd.Timestamp("2024-01-02 15:55", tz="America/New_York"), 111.0, 111.5, 110.5, 111.0, 50.0),
    ]
    df1_full = pd.concat([df1, pd.DataFrame(extra_1m, columns=["ts", "open", "high", "low", "close", "volume"]).set_index("ts")])
    cfg = {"id": "POC_MES_5m_HL", "inst": "MES", "tf": "5m", "stop_kind": "HL", "kind": "POC"}
    rcfg = {"id": "POC_MES_5m_HL_RND", "inst": "MES", "tf": "5m", "stop_kind": "HL", "kind": "RND", "parent_id": "POC_MES_5m_HL"}
    off = E.simulate_poc_day(df5, df1_full, cfg, slip=0.25)
    rnd = E.simulate_rnd_day(df5, df1_full, rcfg, slip=0.25, official_trades=off)
    assert len(off) == 1 and len(rnd) == 1
    assert rnd[0]["dir"] == off[0]["dir"]
    assert abs(rnd[0]["risk_pts"] - off[0]["risk_pts"]) < 1e-12
    assert abs(rnd[0]["reward_pts"] - off[0]["reward_pts"]) < 1e-12
    assert rnd[0]["entry_time"] >= off[0]["first_watch"]
