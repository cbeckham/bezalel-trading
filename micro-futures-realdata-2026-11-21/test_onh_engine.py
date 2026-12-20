"""Unit tests for frozen ONH/ONL engine rules."""
from datetime import date

import numpy as np
import pandas as pd

import onh_engine as E

TZ = "America/New_York"


def bars(rows, start="2020-01-02 09:30", freq="2min"):
    idx = pd.date_range(start=start, periods=len(rows), freq=freq, tz=TZ)
    df = pd.DataFrame(rows, columns=["open", "high", "low", "close", "volume"], index=idx)
    df["atr"] = 10.0  # tol = max(0.5, 1.0) = 1.0
    df["vol_ma20"] = 100.0
    return df


def m1_from_signal(sig, tf_min=2):
    """Expand each signal bar into tf_min one-minute bars with the same OHLC (flat inside)."""
    rows = []
    times = []
    for ts, r in sig.iterrows():
        for k in range(tf_min):
            t = ts + pd.Timedelta(minutes=k)
            times.append(t)
            rows.append([r.open, r.high, r.low, r.close, r.volume / tf_min])
    # plus some trailing bars to 10:30
    last = times[-1] + pd.Timedelta(minutes=1)
    while last.time() <= E.TIME_EXIT:
        times.append(last)
        rows.append([rows[-1][3], rows[-1][3], rows[-1][3], rows[-1][3], 1.0])
        last = last + pd.Timedelta(minutes=1)
        if len(times) > 400:
            break
    df = pd.DataFrame(rows, columns=["open", "high", "low", "close", "volume"], index=pd.DatetimeIndex(times, tz=TZ))
    return df[~df.index.duplicated(keep="last")].sort_index()


def test_cont_long_lower_volume():
    # ONH=100. After break above, retest comes back to 100 on lower volume and closes above.
    onh, onl = 100.0, 90.0
    rows = [
        [99, 99.5, 98.5, 99.2, 100],       # 09:30 inside
        [99.2, 101.5, 99.0, 101.2, 200],   # 09:32 break
        [101.2, 101.8, 100.2, 101.0, 80],  # 09:34 retest (low 100.2 within tol 1.0), close 101>100, vol 80<200
        [101.0, 102.0, 100.8, 101.5, 90],
        [101.5, 103.0, 101.4, 102.8, 90],
    ]
    day = bars(rows)
    setups = E.volume_setups(day, "MES", date(2020, 1, 2), "2m", 2, onh, onl, "VOL")
    assert len(setups) == 1, setups
    s = setups[0]
    assert s.kind == "CONT" and s.direction == 1 and s.side == "ONH"
    assert s.retest_stop == 100.2 - 0.25


def test_fail_close_inside_even_on_low_volume():
    onh, onl = 100.0, 90.0
    rows = [
        [99, 99.5, 98.5, 99.2, 100],
        [99.2, 101.5, 99.0, 101.2, 200],
        [101.0, 101.2, 99.0, 99.5, 50],  # close back inside, low volume — still FAIL short
        [99.5, 99.8, 98.0, 98.5, 80],
    ]
    day = bars(rows)
    setups = E.volume_setups(day, "MES", date(2020, 1, 2), "2m", 2, onh, onl, "VOL")
    assert len(setups) == 1
    assert setups[0].kind == "FAIL" and setups[0].direction == -1


def test_fail_higher_volume():
    onh, onl = 100.0, 90.0
    rows = [
        [99, 99.5, 98.5, 99.2, 100],
        [99.2, 101.5, 99.0, 101.2, 200],
        [101.0, 101.8, 99.8, 101.4, 400],  # close still above, but higher volume -> FAIL short
    ]
    day = bars(rows)
    setups = E.volume_setups(day, "MES", date(2020, 1, 2), "2m", 2, onh, onl, "VOL")
    assert len(setups) == 1
    assert setups[0].kind == "FAIL" and setups[0].direction == -1


def test_nf_ignores_volume():
    onh, onl = 100.0, 90.0
    rows = [
        [99, 99.5, 98.5, 99.2, 100],
        [99.2, 101.5, 99.0, 101.2, 200],
        [101.0, 101.8, 99.8, 101.4, 400],  # higher vol but close above -> NF CONT
    ]
    day = bars(rows)
    setups = E.volume_setups(day, "MES", date(2020, 1, 2), "2m", 2, onh, onl, "NF")
    assert setups[0].kind == "CONT" and setups[0].direction == 1


def test_stop_first():
    # Build a 1m series where a bar trades both stop and target.
    idx = pd.date_range("2020-01-02 09:36", periods=5, freq="1min", tz=TZ)
    # entry at 09:36 open 100, long, stop 99, target 101. Bar 09:36 trades 98-102.
    m1 = pd.DataFrame({
        "open": [100, 100, 100, 100, 100],
        "high": [102, 102, 102, 102, 102],
        "low": [98, 99, 99, 99, 99],
        "close": [101, 101, 101, 101, 101],
        "volume": [1, 1, 1, 1, 1],
    }, index=idx)
    setup = E.Setup(
        inst="MES", date=date(2020, 1, 2), tf="2m", family="VOL", kind="CONT", direction=1,
        level=100, side="ONH", onh=100, onl=90, break_i=0, signal_i=1,
        break_time=idx[0], signal_time=idx[0], entry_ts=idx[0], entry_mode="next_open",
        v_brk=1, v_ret=1, brk_o=100, brk_h=102, brk_l=98, brk_c=101,
        sig_o=100, sig_h=102, sig_l=98, sig_c=101, atr_b=10,
        hard_stop_level=99.75, retest_stop=99.0,
    )
    tr = E.simulate_trade(m1, setup, pv=5, slip=0.25, target_kind="R1", stop_style="HARD",
                          scale=False, day_sig=None, tf_min=2)
    assert tr is not None
    assert tr["reason"] == "stop"
    # R = (100.25 - 99) = 1.25, target would be 101.5, both traded; stop first
    assert tr["exit"] <= 99.0  # stop 99 minus slip on entry bar = 98.75


def test_risk_cap_skip():
    idx = pd.date_range("2020-01-02 09:36", periods=3, freq="1min", tz=TZ)
    m1 = pd.DataFrame({"open": [100, 100, 100], "high": [101, 101, 101], "low": [50, 50, 50],
                       "close": [100, 100, 100], "volume": [1, 1, 1]}, index=idx)
    setup = E.Setup(
        inst="MES", date=date(2020, 1, 2), tf="2m", family="VOL", kind="CONT", direction=1,
        level=100, side="ONH", onh=100, onl=90, break_i=0, signal_i=1,
        break_time=idx[0], signal_time=idx[0], entry_ts=idx[0], entry_mode="next_open",
        v_brk=1, v_ret=1, brk_o=100, brk_h=101, brk_l=50, brk_c=100,
        sig_o=100, sig_h=101, sig_l=50, sig_c=100, atr_b=10,
        hard_stop_level=99.75, retest_stop=50.0,  # huge stop, risk >> $150
    )
    tr = E.simulate_trade(m1, setup, pv=5, slip=0.25, target_kind="R1", stop_style="HARD",
                          scale=False, day_sig=None, tf_min=2)
    assert tr is None


def test_r3_distance():
    idx = pd.date_range("2020-01-02 09:36", periods=6, freq="1min", tz=TZ)
    # entry 100.25, stop 99, R=1.25, 3R target = 100.25+3.75=104. Don't hit stop; hit 104 on bar 3.
    m1 = pd.DataFrame({
        "open": [100, 101, 102, 103, 104, 104],
        "high": [101, 102, 103, 104.5, 105, 105],
        "low": [99.5, 100.5, 101.5, 102.5, 103.5, 103.5],
        "close": [101, 102, 103, 104, 104, 104],
        "volume": [1] * 6,
    }, index=idx)
    setup = E.Setup(
        inst="MES", date=date(2020, 1, 2), tf="2m", family="VOL", kind="CONT", direction=1,
        level=100, side="ONH", onh=100, onl=90, break_i=0, signal_i=1,
        break_time=idx[0], signal_time=idx[0], entry_ts=idx[0], entry_mode="next_open",
        v_brk=1, v_ret=1, brk_o=100, brk_h=101, brk_l=99.5, brk_c=101,
        sig_o=100, sig_h=101, sig_l=99.5, sig_c=101, atr_b=10,
        hard_stop_level=99.75, retest_stop=99.0,
    )
    tr = E.simulate_trade(m1, setup, pv=5, slip=0.25, target_kind="R3", stop_style="HARD",
                          scale=False, day_sig=None, tf_min=2)
    assert tr["reason"] == "target"
    assert abs(tr["target_pts"] - 3 * 1.25) < 1e-9
    assert abs(tr["exit"] - (100.25 + 3.75)) < 1e-9


def test_rejection_candle_yes_and_no():
    onh, onl = 100.0, 90.0
    # hammer-like retest: low 99.5, close 101, long lower wick, small upper
    rows = [
        [99, 99.5, 98.5, 99.2, 100],
        [99.2, 101.5, 99.0, 101.2, 200],  # break
        [100.8, 101.2, 99.4, 101.1, 80],  # bullish rejection
    ]
    day = bars(rows)
    setups = E.rej_setups(day, "MES", date(2020, 1, 2), "2m", 2, onh, onl)
    assert len(setups) == 1 and setups[0].direction == 1
    # shooting star close still above — should NOT confirm
    rows2 = [
        [99, 99.5, 98.5, 99.2, 100],
        [99.2, 101.5, 99.0, 101.2, 200],
        [101.0, 102.5, 99.5, 100.2, 80],  # long upper wick, close barely above
    ]
    day2 = bars(rows2)
    assert E.rej_setups(day2, "MES", date(2020, 1, 2), "2m", 2, onh, onl) == []


def test_close_stop_ignores_wick():
    # 5m signal bars; long at close of first bar; second 5m bar wicks through ONH but closes above.
    sig_idx = pd.date_range("2020-01-02 09:30", periods=4, freq="5min", tz=TZ)
    sig = pd.DataFrame({
        "open": [101, 101.5, 101.2, 101.3],
        "high": [102, 102, 102, 102],
        "low": [100.5, 99.0, 101.0, 101.0],  # bar 2 wicks below 100
        "close": [101.5, 101.2, 101.4, 101.5],  # but closes above ONH=100
        "volume": [10, 10, 10, 10],
        "atr": [5, 5, 5, 5],
    }, index=sig_idx)
    # 1m: expand
    m1 = m1_from_signal(sig, 5)
    setup = E.bo_setups(sig, "MES", date(2020, 1, 2), "5m", 5, 100.0, 90.0)
    assert len(setup) >= 1 and setup[0].direction == 1
    s = setup[0]
    tr = E.simulate_trade(m1, s, pv=5, slip=0.25, target_kind="R3", stop_style="CLOSE",
                          scale=False, day_sig=sig, tf_min=5)
    assert tr is not None
    assert tr["reason"] != "close_through", tr


def test_close_stop_fires_on_close_through():
    sig_idx = pd.date_range("2020-01-02 09:30", periods=4, freq="5min", tz=TZ)
    sig = pd.DataFrame({
        "open": [101, 101.5, 101.2, 99.0],
        "high": [102, 102, 102, 101.0],
        "low": [100.5, 100.8, 99.5, 98.5],
        "close": [101.5, 101.2, 99.4, 98.8],  # bar 2 (09:40) closes through ONH=100
        "volume": [10, 10, 10, 10],
        "atr": [5, 5, 5, 5],
    }, index=sig_idx)
    m1 = m1_from_signal(sig, 5)
    setups = E.bo_setups(sig, "MES", date(2020, 1, 2), "5m", 5, 100.0, 90.0)
    s = setups[0]
    tr = E.simulate_trade(m1, s, pv=5, slip=0.25, target_kind="R3", stop_style="CLOSE",
                          scale=False, day_sig=sig, tf_min=5)
    assert tr is not None
    assert tr["reason"] == "close_through", tr


def test_scale_takes_1r_then_be():
    # entry 100.25, stop 99, R=1.25, 1R target=101.50. Hit 1R on bar 2, then price falls through BE on later bar.
    idx = pd.date_range("2020-01-02 09:36", periods=8, freq="1min", tz=TZ)
    m1 = pd.DataFrame({
        "open":  [100, 100.5, 101.2, 101.6, 101.0, 100.4, 100.0, 99.5],
        "high":  [100.6, 101.0, 101.7, 101.8, 101.1, 100.5, 100.1, 99.8],
        "low":   [99.8, 100.3, 101.1, 101.4, 100.6, 100.2, 99.9, 99.0],
        "close": [100.5, 101.0, 101.6, 101.5, 100.7, 100.3, 100.0, 99.2],
        "volume": [1] * 8,
    }, index=idx)
    setup = E.Setup(
        inst="MES", date=date(2020, 1, 2), tf="2m", family="REJ", kind="REJ", direction=1,
        level=100, side="ONH", onh=100, onl=90, break_i=0, signal_i=1,
        break_time=idx[0], signal_time=idx[0] - pd.Timedelta(minutes=2),
        entry_ts=idx[0], entry_mode="next_open",
        v_brk=1, v_ret=1, brk_o=100, brk_h=101, brk_l=99.8, brk_c=100.5,
        sig_o=100, sig_h=101, sig_l=99.8, sig_c=100.5, atr_b=10,
        hard_stop_level=99.0, retest_stop=99.0,
    )
    # Use HARD so trail/BE is the runner exit. planned entry = 100.25, stop 99, R=1.25, 1R=101.50
    # After 1R, BE=100.25. Later low 99.9 should hit BE.
    tr = E.simulate_trade(m1, setup, pv=5, slip=0.25, target_kind="R1", stop_style="HARD",
                          scale=True, day_sig=None, tf_min=2)
    assert tr is not None, "expected a scale trade"
    assert tr["reason_u1"] == "1R", tr
    assert tr["n_units"] == 2
    # unit1 pts = 1.25; unit2 should be near 0 if stopped at BE (exit around 100.25-slip)
    assert tr["pts_u1"] > 0


def test_tercile_no_lookahead():
    # Reproduce the trailing rule: first 20 size=1; 21st uses only prior 20.
    ranges = list(range(1, 21)) + [100]  # 21st is huge
    valid_hist = []
    sizes = []
    for x in ranges:
        if len(valid_hist) >= 20:
            prev = np.array(valid_hist[-20:], dtype=float)
            q33, q67 = np.quantile(prev, [1 / 3, 2 / 3])
            t = 0 if x <= q33 else (1 if x <= q67 else 2)
            sizes.append((t, [3, 2, 1][t]))
        else:
            sizes.append((-1, 1))
        valid_hist.append(x)
    assert sizes[0] == (-1, 1)
    assert sizes[19] == (-1, 1)
    assert sizes[20][0] == 2  # 100 is high vs 1..20
    assert sizes[20][1] == 1  # BRANDON: high vol -> 1 contract
    # PRO would be 3; we only asserted Brandon here
    assert [1, 2, 3][sizes[20][0]] == 3


if __name__ == "__main__":
    tests = [v for k, v in list(globals().items()) if k.startswith("test_")]
    failed = 0
    for fn in tests:
        try:
            fn()
            print("OK", fn.__name__)
        except Exception as e:
            failed += 1
            print("FAIL", fn.__name__, type(e).__name__, e)
    raise SystemExit(failed)
