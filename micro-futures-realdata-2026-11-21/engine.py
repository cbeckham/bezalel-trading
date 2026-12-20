"""Backtest engine — rules and fills exactly as frozen in PREREGISTRATION.md."""
from datetime import time as dtime

import numpy as np
import pandas as pd

SPEC = {"MES": {"pv": 5.0, "stop": 10.0}, "MNQ": {"pv": 2.0, "stop": 40.0}}
COMM_RT = 1.30
COMM_STRESS = 2.60


def t(s):
    return pd.Timestamp(s).time()


def add_indicators(df):
    df = df.copy()
    df["date"] = df.index.date
    df["tm"] = df.index.time
    tp = (df.high + df.low + df.close) / 3
    v = df.volume.clip(lower=1e-12)
    g = df.groupby("date")
    cv = v.groupby(df.date).cumsum()
    df["vwap"] = (tp * v).groupby(df.date).cumsum() / cv
    ex2 = (tp * tp * v).groupby(df.date).cumsum() / cv
    df["vsig"] = np.sqrt((ex2 - df.vwap ** 2).clip(lower=0))
    df["ema20"] = g.close.transform(lambda s: s.ewm(span=20, adjust=False).mean())
    df["rv20"] = df.volume / df.volume.shift(1).rolling(20).mean()
    df["tod_rv"] = df.volume / df.groupby("tm").volume.transform(
        lambda s: s.shift(1).rolling(20, min_periods=10).mean()
    )
    df["vwap_6"] = g.vwap.shift(6)
    return df


def vol_ok(day, i, filt):
    if filt is None:
        return True
    if filt == "tod_1.5":
        r = day.tod_rv.values[i]
        return (not np.isnan(r)) and r >= 1.5
    if filt == "rv_1.0":
        r = day.rv20.values[i]
        return (not np.isnan(r)) and r >= 1.0
    if filt == "rv_1.2":
        r = day.rv20.values[i]
        return (not np.isnan(r)) and r >= 1.2
    raise ValueError(filt)


def simulate(day, sigs, maxper=2, slip=0.25):
    """sigs: list of (i, dir, stop_pts, target_pts or None). Entry at next bar open ± slip."""
    o, h, l, c = day.open.values, day.high.values, day.low.values, day.close.values
    n = len(day)
    trades = []
    busy_until = -1
    for (i, d, sp, tg) in sigs:
        if len(trades) >= maxper:
            break
        if i <= busy_until or i + 1 >= n:
            continue
        e = o[i + 1] + d * slip
        stop = e - d * sp
        tgt = None if tg is None else e + d * tg
        exitp = None
        j = i + 1
        while j < n:
            stopped = (d == 1 and l[j] <= stop) or (d == -1 and h[j] >= stop)
            if stopped:
                if j > i + 1:
                    exitp = (min(o[j], stop) - slip) if d == 1 else (max(o[j], stop) + slip)
                else:
                    exitp = (stop - slip) if d == 1 else (stop + slip)
                break
            if tgt is not None and ((d == 1 and h[j] >= tgt) or (d == -1 and l[j] <= tgt)):
                exitp = tgt
                break
            if j == n - 1:
                exitp = c[j] - d * slip
                break
            j += 1
        trades.append({
            "entry_time": day.index[i + 1],
            "exit_time": day.index[j],
            "dir": d,
            "entry": e,
            "exit": exitp,
            "pts": d * (exitp - e),
            "stop_pts": sp,
            "target_pts": tg,
        })
        busy_until = j
    return trades


def rule_signals(rule, day, sp, vol_filter=None, target_pts=None):
    S = []
    tm = day.tm.values
    c = day.close.values
    o = day.open.values
    h = day.high.values
    l = day.low.values
    if rule == "R2":
        or_mask = day.tm < t("10:00")
        if or_mask.sum() == 0:
            return S
        orh = day.high[or_mask].max()
        orl = day.low[or_mask].min()
        for i in range(len(day)):
            if not (t("10:00") <= tm[i] <= t("12:00")):
                continue
            if not vol_ok(day, i, vol_filter):
                continue
            if c[i] > orh:
                S.append((i, 1, sp, 2 * sp))
                break
            if c[i] < orl:
                S.append((i, -1, sp, 2 * sp))
                break
    elif rule == "R5":
        S = pattern_signals(day, sp, vol_filter=vol_filter)
    elif rule == "R7":
        or_mask = day.tm < t("10:00")
        if or_mask.sum() == 0:
            return S
        orh = day.high[or_mask].max()
        orl = day.low[or_mask].min()
        for i in range(len(day)):
            if not (t("10:00") <= tm[i] <= t("15:00")):
                continue
            if not vol_ok(day, i, vol_filter):
                continue
            if c[i] > orh:
                S.append((i, 1, sp, target_pts))
            elif c[i] < orl:
                S.append((i, -1, sp, target_pts))
    else:
        raise ValueError(rule)
    return S


def pattern_signals(day, sp, k=3, vol_filter="rv_1.2"):
    h = day.high.values
    l = day.low.values
    c = day.close.values
    tm = day.tm.values
    n = len(day)
    S = []
    ph, pl = [], []
    armed = []
    for i in range(n):
        j = i - k
        if j >= k:
            window = h[j - k:j + k + 1]
            if h[j] == max(window) and h[j] > max(np.delete(window, k)):
                ph.append((j, h[j]))
                armed += detect_top(ph, pl, i)
            window = l[j - k:j + k + 1]
            if l[j] == min(window) and l[j] < min(np.delete(window, k)):
                pl.append((j, l[j]))
                armed += detect_bot(ph, pl, i)
        if not (t("10:00") <= tm[i] <= t("15:30")):
            continue
        for a in list(armed):
            d, neck, ht, exp = a
            if i > exp:
                armed.remove(a)
                continue
            if not vol_ok(day, i, vol_filter):
                continue
            if (d == -1 and c[i] < neck) or (d == 1 and c[i] > neck):
                tg = min(max(ht, sp), 3 * sp)
                S.append((i, d, sp, tg))
                armed.remove(a)
    return S


def detect_top(ph, pl, i):
    out = []
    if len(ph) >= 2:
        (a, pa), (b, pb) = ph[-2], ph[-1]
        lows = [p for (x, p) in pl if a < x < b]
        if b - a >= 6 and abs(pa - pb) / pb <= 0.001 and lows:
            neck = min(lows)
            if neck <= min(pa, pb) * (1 - 0.002):
                out.append((-1, neck, max(pa, pb) - neck, i + 12))
    if len(ph) >= 3:
        (a, pa), (b, pb), (cc, pc) = ph[-3], ph[-2], ph[-1]
        t1 = [p for (x, p) in pl if a < x < b]
        t2 = [p for (x, p) in pl if b < x < cc]
        if t1 and t2 and pb >= max(pa, pc) * 1.0005 and abs(pa - pc) / pc <= 0.0015:
            neck = min(min(t1), min(t2))
            out.append((-1, neck, pb - neck, i + 12))
    return out


def detect_bot(ph, pl, i):
    out = []
    if len(pl) >= 2:
        (a, pa), (b, pb) = pl[-2], pl[-1]
        highs = [p for (x, p) in ph if a < x < b]
        if b - a >= 6 and abs(pa - pb) / pb <= 0.001 and highs:
            neck = max(highs)
            if neck >= max(pa, pb) * (1 + 0.002):
                out.append((1, neck, neck - min(pa, pb), i + 12))
    if len(pl) >= 3:
        (a, pa), (b, pb), (cc, pc) = pl[-3], pl[-2], pl[-1]
        t1 = [p for (x, p) in ph if a < x < b]
        t2 = [p for (x, p) in ph if b < x < cc]
        if t1 and t2 and pb <= min(pa, pc) * (1 - 0.0005) and abs(pa - pc) / pc <= 0.0015:
            neck = max(max(t1), max(t2))
            out.append((1, neck, neck - pb, i + 12))
    return out


MAXPER = {"R2": 1, "R5": 2, "R7": 3}

TRIALS = [
    {"id": "R2_MES_NF", "rule": "R2", "inst": "MES", "vol": None},
    {"id": "R2_MES_TOD", "rule": "R2", "inst": "MES", "vol": "tod_1.5"},
    {"id": "R2_MES_RV", "rule": "R2", "inst": "MES", "vol": "rv_1.0"},
    {"id": "R2_MNQ_NF", "rule": "R2", "inst": "MNQ", "vol": None},
    {"id": "R2_MNQ_TOD", "rule": "R2", "inst": "MNQ", "vol": "tod_1.5"},
    {"id": "R2_MNQ_RV", "rule": "R2", "inst": "MNQ", "vol": "rv_1.0"},
    {"id": "R5_MES_NF", "rule": "R5", "inst": "MES", "vol": None},
    {"id": "R5_MES_RV12", "rule": "R5", "inst": "MES", "vol": "rv_1.2"},
    {"id": "R5_MES_RV10", "rule": "R5", "inst": "MES", "vol": "rv_1.0"},
    {"id": "R5_MNQ_NF", "rule": "R5", "inst": "MNQ", "vol": None},
    {"id": "R5_MNQ_RV12", "rule": "R5", "inst": "MNQ", "vol": "rv_1.2"},
    {"id": "R5_MNQ_RV10", "rule": "R5", "inst": "MNQ", "vol": "rv_1.0"},
    {"id": "R7_MES_T30", "rule": "R7", "inst": "MES", "vol": "rv_1.0", "stop_pts": 8.0, "target_pts": 6.0},
    {"id": "R7_MES_T20", "rule": "R7", "inst": "MES", "vol": "rv_1.0", "stop_pts": 6.0, "target_pts": 4.0},
    {"id": "R7_MNQ_T30", "rule": "R7", "inst": "MNQ", "vol": "rv_1.0", "stop_pts": 20.0, "target_pts": 15.0},
    {"id": "R7_MNQ_T20", "rule": "R7", "inst": "MNQ", "vol": "rv_1.0", "stop_pts": 15.0, "target_pts": 10.0},
]
assert len(TRIALS) == 16


def trial_stop_pts(cfg):
    if "stop_pts" in cfg:
        return cfg["stop_pts"]
    return SPEC[cfg["inst"]]["stop"]


def trial_target_pts(cfg):
    return cfg.get("target_pts")


def run_trial_cfg(df, cfg, slip_ticks=1):
    rule, inst = cfg["rule"], cfg["inst"]
    pv = SPEC[inst]["pv"]
    sp = trial_stop_pts(cfg)
    tg = trial_target_pts(cfg)
    slip = 0.25 * slip_ticks
    maxper = MAXPER[rule]
    days = list(df.groupby("date"))
    out = []
    for dt, day in days:
        sigs = rule_signals(rule, day, sp, vol_filter=cfg["vol"], target_pts=tg)
        for tr in simulate(day, sigs, maxper=maxper, slip=slip):
            tr["date"] = dt
            tr["usd_gross_slip"] = tr["pts"] * pv
            out.append(tr)
    return pd.DataFrame(out)


def benchmark(df, inst, slip_ticks=1):
    pv = SPEC[inst]["pv"]
    slip = 0.25 * slip_ticks
    out = []
    for dt, d in df.groupby("date"):
        if len(d) < 3:
            continue
        e = d.open.values[1] + slip
        x = d.close.values[-1] - slip
        out.append({"date": dt, "usd_gross_slip": (x - e) * pv, "pts": x - e})
    return pd.DataFrame(out)
