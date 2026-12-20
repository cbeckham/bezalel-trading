"""Video 2: FVG retest + engulfing. Rules frozen in PREREG_ADDENDUM_ORB5FVG2.md.

Reuses Video 1 opening-range and FVG-defined-break detection.
Does not import or call Databento. Never reads the API key.
"""
from __future__ import annotations

import hashlib
import sys
from datetime import time as dtime

import numpy as np
import pandas as pd

import orb5fvg_engine as V1

assert "databento" not in sys.modules, "Databento must not be imported"

TICK = V1.TICK
PV = V1.PV
MAX_RISK = V1.MAX_RISK
OR_END = V1.OR_END
WINDOW_1100 = V1.WINDOW_1100
FLAT = V1.FLAT
SEED = V1.SEED

TRIALS = [
    {"id": "ORB5FVG2_MES_ENGW_C1_3R_1100", "inst": "MES", "trigger": "ENGW", "R": 3, "window": "1100", "kind": "ENG"},
    {"id": "ORB5FVG2_MNQ_ENGW_C1_3R_1100", "inst": "MNQ", "trigger": "ENGW", "R": 3, "window": "1100", "kind": "ENG"},
    {"id": "ORB5FVG2_MES_ENGW_C1_2R_1100", "inst": "MES", "trigger": "ENGW", "R": 2, "window": "1100", "kind": "ENG"},
    {"id": "ORB5FVG2_MNQ_ENGW_C1_2R_1100", "inst": "MNQ", "trigger": "ENGW", "R": 2, "window": "1100", "kind": "ENG"},
    {"id": "ORB5FVG2_MES_ENGB_C1_3R_1100", "inst": "MES", "trigger": "ENGB", "R": 3, "window": "1100", "kind": "ENG"},
    {"id": "ORB5FVG2_MNQ_ENGB_C1_3R_1100", "inst": "MNQ", "trigger": "ENGB", "R": 3, "window": "1100", "kind": "ENG"},
    {"id": "ORB5FVG2_MES_ENGW_C1_3R_FULL", "inst": "MES", "trigger": "ENGW", "R": 3, "window": "FULL", "kind": "ENG"},
    {"id": "ORB5FVG2_MNQ_ENGW_C1_3R_FULL", "inst": "MNQ", "trigger": "ENGW", "R": 3, "window": "FULL", "kind": "ENG"},
    {"id": "ORB5FVG2_MES_NOENG_C1_3R_1100", "inst": "MES", "trigger": "NOENG", "R": 3, "window": "1100", "kind": "NOENG"},
    {"id": "ORB5FVG2_MNQ_NOENG_C1_3R_1100", "inst": "MNQ", "trigger": "NOENG", "R": 3, "window": "1100", "kind": "NOENG"},
    {"id": "ORB5FVG2_MES_RND_C1_3R_1100", "inst": "MES", "trigger": "RND", "R": 3, "window": "1100", "kind": "RND"},
    {"id": "ORB5FVG2_MNQ_RND_C1_3R_1100", "inst": "MNQ", "trigger": "RND", "R": 3, "window": "1100", "kind": "RND"},
]
assert len(TRIALS) == 12
assert len({t["id"] for t in TRIALS}) == 12

PRIMARY_ID = {
    "MES": "ORB5FVG2_MES_ENGW_C1_3R_1100",
    "MNQ": "ORB5FVG2_MNQ_ENGW_C1_3R_1100",
}


def gap_bounds(fvg: dict) -> tuple[float, float]:
    if fvg["d"] == 1:
        return float(fvg["c1_high"]), float(fvg["c3_low"])
    return float(fvg["c3_high"]), float(fvg["c1_low"])


def c1_stop(fvg: dict) -> float:
    d = fvg["d"]
    raw = fvg["c1_low"] if d == 1 else fvg["c1_high"]
    return raw - d * TICK


def touches_gap(bar_high: float, bar_low: float, gap_lo: float, gap_hi: float) -> bool:
    return (bar_low <= gap_hi + 1e-12) and (bar_high >= gap_lo - 1e-12)


def traded_stop(d: int, bar_high: float, bar_low: float, stop: float) -> bool:
    if d == 1:
        return bar_low <= stop + 1e-12
    return bar_high >= stop - 1e-12


def is_engulf_wick(d: int, t_open: float, t_close: float, r_high: float, r_low: float) -> bool:
    if d == 1:
        return (t_close > r_high + 1e-12) and (t_open <= r_low + 1e-12)
    return (t_close < r_low - 1e-12) and (t_open >= r_high - 1e-12)


def is_engulf_body(
    d: int,
    t_open: float,
    t_close: float,
    r_open: float,
    r_close: float,
) -> bool:
    t_lo, t_hi = min(t_open, t_close), max(t_open, t_close)
    r_lo, r_hi = min(r_open, r_close), max(r_open, r_close)
    if d == 1:
        if not (t_close > t_open + 1e-12):
            return False
        return (t_lo <= r_lo + 1e-12) and (t_hi >= r_hi - 1e-12)
    if not (t_close < t_open - 1e-12):
        return False
    return (t_lo <= r_lo + 1e-12) and (t_hi >= r_hi - 1e-12)


def trigger_cutoff(window: str) -> dtime:
    return WINDOW_1100 if window == "1100" else dtime(15, 55)


def first_fvg(day: pd.DataFrame, window: str):
    rng = V1.opening_range(day)
    if rng is None:
        return None, None, None
    orh, orl = rng
    fvgs = V1.find_fvgs(day, orh, orl, window)
    if not fvgs:
        return orh, orl, None
    return orh, orl, fvgs[0]


def _rec(day, inst, fvg, plan, entry_time, exit_time, exitp, reason, entry_kind, r_mult, window, extra=None):
    rec = V1._trade_record(
        day, inst, fvg, plan, entry_time, exit_time, exitp, reason, entry_kind, r_mult, "C1", window,
    )
    if extra:
        rec.update(extra)
    return rec


def simulate_engulf(day, inst, trigger: str, r_mult: int, slip: float, window: str) -> list[dict]:
    orh, orl, fvg = first_fvg(day, window)
    if fvg is None:
        return []
    d = fvg["d"]
    stop = c1_stop(fvg)
    gap_lo, gap_hi = gap_bounds(fvg)
    o, h, l, c = day.open.values, day.high.values, day.low.values, day.close.values
    tm = day.index.time
    n = len(day)
    first_watch = fvg["i3"] + 1
    if first_watch >= n:
        return []
    cutoff = trigger_cutoff(window)
    for j in range(first_watch, n):
        if tm[j] >= cutoff:
            return []
        # invalidation on this bar before considering it a trigger
        if traded_stop(d, float(h[j]), float(l[j]), stop):
            return []
        # trigger requires j-1 to have touched the gap, and j-1 must be at or after first_watch
        if j - 1 < first_watch:
            continue
        if not touches_gap(float(h[j - 1]), float(l[j - 1]), gap_lo, gap_hi):
            continue
        if trigger == "ENGW":
            ok = is_engulf_wick(d, float(o[j]), float(c[j]), float(h[j - 1]), float(l[j - 1]))
        elif trigger == "ENGB":
            ok = is_engulf_body(d, float(o[j]), float(c[j]), float(o[j - 1]), float(c[j - 1]))
        else:
            raise ValueError(trigger)
        if not ok:
            continue
        entry = float(c[j] + d * slip)
        plan = V1.plan_from_entry(entry, stop, d, r_mult, inst, slip)
        if plan is None:
            return []  # risk cap / nonpositive risk: consume the day
        if j + 1 >= n:
            return []
        exitp, reason, k = V1.manage_trade(
            day, d, plan["entry"], plan["stop"], plan["target"], slip,
            manage_from=j + 1, entry_bar_i=None,
        )
        return [_rec(
            day, inst, fvg, plan, day.index[j], day.index[k], exitp, reason, trigger, r_mult, window,
            extra={"retest_time": day.index[j - 1], "trigger_time": day.index[j], "gap_lo": gap_lo, "gap_hi": gap_hi},
        )]
    return []


def simulate_noeng(day, inst, r_mult: int, slip: float, window: str) -> list[dict]:
    orh, orl, fvg = first_fvg(day, window)
    if fvg is None:
        return []
    d = fvg["d"]
    stop = c1_stop(fvg)
    gap_lo, gap_hi = gap_bounds(fvg)
    h, l, c = day.high.values, day.low.values, day.close.values
    tm = day.index.time
    n = len(day)
    first_watch = fvg["i3"] + 1
    if first_watch >= n:
        return []
    cutoff = trigger_cutoff(window)
    for j in range(first_watch, n):
        if tm[j] >= cutoff:
            return []
        if traded_stop(d, float(h[j]), float(l[j]), stop):
            return []
        if not touches_gap(float(h[j]), float(l[j]), gap_lo, gap_hi):
            continue
        entry = float(c[j] + d * slip)
        plan = V1.plan_from_entry(entry, stop, d, r_mult, inst, slip)
        if plan is None:
            return []
        if j + 1 >= n:
            return []
        exitp, reason, k = V1.manage_trade(
            day, d, plan["entry"], plan["stop"], plan["target"], slip,
            manage_from=j + 1, entry_bar_i=None,
        )
        return [_rec(
            day, inst, fvg, plan, day.index[j], day.index[k], exitp, reason, "NOENG", r_mult, window,
            extra={"retest_time": day.index[j], "gap_lo": gap_lo, "gap_hi": gap_hi},
        )]
    return []


def _session_rng(inst: str, dt) -> np.random.Generator:
    key = f"{SEED}|V2|{inst}|{pd.Timestamp(dt).date().isoformat()}"
    seed_int = int(hashlib.sha256(key.encode()).hexdigest()[:16], 16)
    return np.random.default_rng(seed_int)


def simulate_rnd(day, inst, slip: float) -> list[dict]:
    # Match primary ENGW 3R 1100 at this slip
    trades = simulate_engulf(day, inst, "ENGW", 3, slip, "1100")
    if not trades:
        return []
    primary = trades[0]
    d = int(primary["dir"])
    r_pts = float(primary["risk_pts"])
    tm = day.index.time
    last = V1._flat_index(day)
    eligible = [k for k, t in enumerate(tm) if (t >= OR_END) and (t < WINDOW_1100) and k < last and k < len(day)]
    if not eligible:
        return []
    rng = _session_rng(inst, day.index[0])
    k = int(eligible[int(rng.integers(0, len(eligible)))])
    entry = float(day.open.values[k] + d * slip)
    stop = entry - d * r_pts
    plan = V1.plan_from_entry(entry, stop, d, 3, inst, slip)
    if plan is None:
        return []
    exitp, reason, j = V1.manage_trade(
        day, d, plan["entry"], plan["stop"], plan["target"], slip,
        manage_from=k, entry_bar_i=k,
    )
    rec = _rec(
        day, inst, None, plan, day.index[k], day.index[j], exitp, reason, "RND", 3, "1100",
        extra={"matched_entry_time": primary["entry_time"], "primary_risk_pts": r_pts},
    )
    rec["dir"] = d
    rec["orh"] = primary.get("orh")
    rec["orl"] = primary.get("orl")
    return [rec]


def simulate_day(day: pd.DataFrame, cfg: dict, slip: float) -> list[dict]:
    inst = cfg["inst"]
    window = cfg["window"]
    kind = cfg["kind"]
    if kind == "ENG":
        return simulate_engulf(day, inst, cfg["trigger"], cfg["R"], slip, window)
    if kind == "NOENG":
        return simulate_noeng(day, inst, cfg["R"], slip, window)
    if kind == "RND":
        return simulate_rnd(day, inst, slip)
    raise ValueError(kind)


def run_trial(df: pd.DataFrame, cfg: dict, slip_ticks: int = 1) -> pd.DataFrame:
    slip = TICK * slip_ticks
    rows = []
    for dt, day in df.groupby("date", sort=True):
        if len(day) < 6:
            continue
        for tr in simulate_day(day, cfg, slip):
            tr["date"] = dt
            tr["trial"] = cfg["id"]
            tr["inst"] = cfg["inst"]
            rows.append(tr)
    return pd.DataFrame(rows)
