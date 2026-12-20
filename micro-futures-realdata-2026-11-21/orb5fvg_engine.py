"""5-minute opening candle + 1-minute FVG breakout engine.

Rules frozen in PREREG_ADDENDUM_ORB5FVG.md.
Does not import or call Databento. Never reads the API key.
"""
from __future__ import annotations

import hashlib
import sys
from datetime import time as dtime

import numpy as np
import pandas as pd

assert "databento" not in sys.modules, "Databento must not be imported"

TICK = 0.25
PV = {"MES": 5.0, "MNQ": 2.0}
MAX_RISK = 150.0
FLAT = dtime(15, 55)
OR_START = dtime(9, 30)
OR_END = dtime(9, 35)
WINDOW_1100 = dtime(11, 0)
LMT_FULL_CUTOFF = dtime(15, 50)
RTH_END = dtime(16, 0)
SEED = 20261121
ONE_MIN = pd.Timedelta(minutes=1)

# Official trial specs (N=20).
TRIALS = [
    {"id": "ORB5FVG_MES_MKT_BO_2R_1100", "inst": "MES", "entry": "MKT", "stop": "BO", "R": 2, "window": "1100", "kind": "FVG"},
    {"id": "ORB5FVG_MNQ_MKT_BO_2R_1100", "inst": "MNQ", "entry": "MKT", "stop": "BO", "R": 2, "window": "1100", "kind": "FVG"},
    {"id": "ORB5FVG_MES_MKT_BO_1R_1100", "inst": "MES", "entry": "MKT", "stop": "BO", "R": 1, "window": "1100", "kind": "FVG"},
    {"id": "ORB5FVG_MNQ_MKT_BO_1R_1100", "inst": "MNQ", "entry": "MKT", "stop": "BO", "R": 1, "window": "1100", "kind": "FVG"},
    {"id": "ORB5FVG_MES_MKT_BO_3R_1100", "inst": "MES", "entry": "MKT", "stop": "BO", "R": 3, "window": "1100", "kind": "FVG"},
    {"id": "ORB5FVG_MNQ_MKT_BO_3R_1100", "inst": "MNQ", "entry": "MKT", "stop": "BO", "R": 3, "window": "1100", "kind": "FVG"},
    {"id": "ORB5FVG_MES_LMT_BO_2R_1100", "inst": "MES", "entry": "LMT", "stop": "BO", "R": 2, "window": "1100", "kind": "FVG"},
    {"id": "ORB5FVG_MNQ_LMT_BO_2R_1100", "inst": "MNQ", "entry": "LMT", "stop": "BO", "R": 2, "window": "1100", "kind": "FVG"},
    {"id": "ORB5FVG_MES_MKT_C1_2R_1100", "inst": "MES", "entry": "MKT", "stop": "C1", "R": 2, "window": "1100", "kind": "FVG"},
    {"id": "ORB5FVG_MNQ_MKT_C1_2R_1100", "inst": "MNQ", "entry": "MKT", "stop": "C1", "R": 2, "window": "1100", "kind": "FVG"},
    {"id": "ORB5FVG_MES_MKT_BO_2R_FULL", "inst": "MES", "entry": "MKT", "stop": "BO", "R": 2, "window": "FULL", "kind": "FVG"},
    {"id": "ORB5FVG_MNQ_MKT_BO_2R_FULL", "inst": "MNQ", "entry": "MKT", "stop": "BO", "R": 2, "window": "FULL", "kind": "FVG"},
    {"id": "ORB5FVG_MES_LMT_BO_2R_FULL", "inst": "MES", "entry": "LMT", "stop": "BO", "R": 2, "window": "FULL", "kind": "FVG"},
    {"id": "ORB5FVG_MNQ_LMT_BO_2R_FULL", "inst": "MNQ", "entry": "LMT", "stop": "BO", "R": 2, "window": "FULL", "kind": "FVG"},
    {"id": "ORB5FVG_MES_CLS_BO_2R_1100", "inst": "MES", "entry": "CLS", "stop": "BO", "R": 2, "window": "1100", "kind": "CLS"},
    {"id": "ORB5FVG_MNQ_CLS_BO_2R_1100", "inst": "MNQ", "entry": "CLS", "stop": "BO", "R": 2, "window": "1100", "kind": "CLS"},
    {"id": "ORB5FVG_MES_CLS_BO_2R_FULL", "inst": "MES", "entry": "CLS", "stop": "BO", "R": 2, "window": "FULL", "kind": "CLS"},
    {"id": "ORB5FVG_MNQ_CLS_BO_2R_FULL", "inst": "MNQ", "entry": "CLS", "stop": "BO", "R": 2, "window": "FULL", "kind": "CLS"},
    {"id": "ORB5FVG_MES_RND_BO_2R_1100", "inst": "MES", "entry": "RND", "stop": "BO", "R": 2, "window": "1100", "kind": "RND"},
    {"id": "ORB5FVG_MNQ_RND_BO_2R_1100", "inst": "MNQ", "entry": "RND", "stop": "BO", "R": 2, "window": "1100", "kind": "RND"},
]
assert len(TRIALS) == 20
assert len({t["id"] for t in TRIALS}) == 20

PRIMARY_ID = {
    "MES": "ORB5FVG_MES_MKT_BO_2R_1100",
    "MNQ": "ORB5FVG_MNQ_MKT_BO_2R_1100",
}


def t_of(ts) -> dtime:
    if hasattr(ts, "time"):
        return ts.time()
    return ts


def opening_range(day: pd.DataFrame) -> tuple[float, float] | None:
    """ORH/ORL from 09:30–09:35 ET 1-minute bars, wicks included. Need >= 4 bars."""
    tm = day.index.time
    mask = (tm >= OR_START) & (tm < OR_END)
    n = int(mask.sum())
    if n < 4:
        return None
    orh = float(day.high.values[mask].max())
    orl = float(day.low.values[mask].min())
    if not (np.isfinite(orh) and np.isfinite(orl)) or orh < orl:
        return None
    return orh, orl


def _clock_consecutive(t0, t1) -> bool:
    return (t1 - t0) == ONE_MIN


def _flat_index(day: pd.DataFrame) -> int:
    tm = day.index.time
    hits = np.where(np.array([x == FLAT for x in tm]))[0]
    if len(hits):
        return int(hits[0])
    # last bar starting before 16:00
    before = np.where(np.array([x < RTH_END for x in tm]))[0]
    return int(before[-1]) if len(before) else len(day) - 1


def find_fvgs(day: pd.DataFrame, orh: float, orl: float, window: str) -> list[dict]:
    """All valid FVG-defined breaks in clock order. Known at candle3 close. No lookahead."""
    n = len(day)
    if n < 3:
        return []
    o, h, l, c = day.open.values, day.high.values, day.low.values, day.close.values
    times = day.index
    tm = times.time
    c3_deadline = WINDOW_1100 if window == "1100" else dtime(15, 55)
    out = []
    for i in range(1, n - 1):
        # candle2 index = i, must start >= 09:35; candle3 start must be < deadline
        if tm[i] < OR_END:
            continue
        if tm[i + 1] >= c3_deadline:
            continue
        if not (_clock_consecutive(times[i - 1], times[i]) and _clock_consecutive(times[i], times[i + 1])):
            continue
        # long
        if (h[i - 1] <= orh + 1e-12) and (h[i] > orh + 1e-12) and (l[i + 1] > h[i - 1] + 1e-12) and (l[i + 1] > orh + 1e-12):
            out.append({
                "i1": i - 1, "i2": i, "i3": i + 1, "d": 1,
                "c1_high": float(h[i - 1]), "c1_low": float(l[i - 1]),
                "c2_high": float(h[i]), "c2_low": float(l[i]),
                "c3_high": float(h[i + 1]), "c3_low": float(l[i + 1]),
                "c3_close": float(c[i + 1]),
                "c3_time": times[i + 1],
                "orh": orh, "orl": orl,
            })
        # short (extrapolation)
        if (l[i - 1] >= orl - 1e-12) and (l[i] < orl - 1e-12) and (h[i + 1] < l[i - 1] - 1e-12) and (h[i + 1] < orl - 1e-12):
            out.append({
                "i1": i - 1, "i2": i, "i3": i + 1, "d": -1,
                "c1_high": float(h[i - 1]), "c1_low": float(l[i - 1]),
                "c2_high": float(h[i]), "c2_low": float(l[i]),
                "c3_high": float(h[i + 1]), "c3_low": float(l[i + 1]),
                "c3_close": float(c[i + 1]),
                "c3_time": times[i + 1],
                "orh": orh, "orl": orl,
            })
    # If somehow both fired on the same candle2 (shouldn't with a proper range), keep clock order as appended.
    return out


def stop_price(fvg: dict, stop_kind: str) -> float:
    d = fvg["d"]
    if stop_kind == "BO":
        raw = fvg["c2_low"] if d == 1 else fvg["c2_high"]
    elif stop_kind == "C1":
        raw = fvg["c1_low"] if d == 1 else fvg["c1_high"]
    else:
        raise ValueError(stop_kind)
    return raw - d * TICK


def plan_from_entry(entry: float, stop: float, d: int, r_mult: int, inst: str, slip: float) -> dict | None:
    risk_pts = d * (entry - stop)
    if risk_pts <= 0:
        return None
    risk_usd = risk_pts * PV[inst]
    if risk_usd > MAX_RISK + 1e-12:
        return None
    target = entry + d * (r_mult * risk_pts)
    return {
        "entry": float(entry),
        "stop": float(stop),
        "target": float(target),
        "d": int(d),
        "risk_pts": float(risk_pts),
        "risk_usd": float(risk_usd),
    }


def market_plan(fvg: dict, stop_kind: str, r_mult: int, inst: str, slip: float) -> dict | None:
    d = fvg["d"]
    entry = fvg["c3_close"] + d * slip
    stop = stop_price(fvg, stop_kind)
    return plan_from_entry(entry, stop, d, r_mult, inst, slip)


def first_valid_market_fvg(fvgs: list[dict], stop_kind: str, r_mult: int, inst: str, slip: float) -> tuple[dict, dict] | None:
    for fvg in fvgs:
        plan = market_plan(fvg, stop_kind, r_mult, inst, slip)
        if plan is not None:
            return fvg, plan
    return None


def _exit_stop(d: int, o: float, stop: float, slip: float, entry_bar: bool) -> float:
    if entry_bar:
        return stop - d * slip
    if d == 1:
        return min(o, stop) - slip
    return max(o, stop) + slip


def manage_trade(
    day: pd.DataFrame,
    d: int,
    entry: float,
    stop: float,
    target: float,
    slip: float,
    manage_from: int,
    entry_bar_i: int | None,
) -> tuple[float, str, int]:
    o, h, l, c = day.open.values, day.high.values, day.low.values, day.close.values
    n = len(day)
    last = _flat_index(day)
    for j in range(manage_from, n):
        if j > last:
            break
        stopped = (d == 1 and l[j] <= stop + 1e-12) or (d == -1 and h[j] >= stop - 1e-12)
        targeted = (d == 1 and h[j] >= target - 1e-12) or (d == -1 and l[j] <= target + 1e-12)
        is_entry = entry_bar_i is not None and j == entry_bar_i
        if stopped:
            return _exit_stop(d, float(o[j]), stop, slip, is_entry), "stop", j
        if targeted:
            return float(target), "target", j
        if j == last:
            return float(c[j] - d * slip), "time", j
    # ran off the end
    j = min(last, n - 1)
    return float(c[j] - d * slip), "time", j


def _trade_record(day, inst, fvg, plan, entry_time, exit_time, exitp, reason, entry_kind, r_mult, stop_kind, window):
    d = plan["d"]
    pts = d * (exitp - plan["entry"])
    rec = {
        "entry_time": entry_time,
        "exit_time": exit_time,
        "dir": d,
        "entry": plan["entry"],
        "exit": exitp,
        "pts": pts,
        "usd_gross_slip": pts * PV[inst],
        "reason": reason,
        "risk_usd": plan["risk_usd"],
        "risk_pts": plan["risk_pts"],
        "stop": plan["stop"],
        "target": plan["target"],
        "entry_kind": entry_kind,
        "stop_kind": stop_kind,
        "r_mult": r_mult,
        "window": window,
    }
    if fvg is not None:
        rec.update({
            "c3_time": fvg["c3_time"],
            "orh": fvg["orh"],
            "orl": fvg["orl"],
            "c1_high": fvg["c1_high"],
            "c1_low": fvg["c1_low"],
            "c2_high": fvg["c2_high"],
            "c2_low": fvg["c2_low"],
            "c3_high": fvg["c3_high"],
            "c3_low": fvg["c3_low"],
            "c3_close": fvg["c3_close"],
        })
    return rec


def simulate_market_fvg(day, inst, fvgs, stop_kind, r_mult, slip, window) -> list[dict]:
    found = first_valid_market_fvg(fvgs, stop_kind, r_mult, inst, slip)
    if found is None:
        return []
    fvg, plan = found
    i3 = fvg["i3"]
    if i3 + 1 >= len(day):
        # enter at close but no subsequent bar to manage: flatten immediately at slipped close (0 path) — skip
        return []
    exitp, reason, j = manage_trade(
        day, plan["d"], plan["entry"], plan["stop"], plan["target"], slip,
        manage_from=i3 + 1, entry_bar_i=None,
    )
    return [_trade_record(day, inst, fvg, plan, day.index[i3], day.index[j], exitp, reason, "MKT", r_mult, stop_kind, window)]


def _fill_cutoff(window: str, is_limit: bool) -> dtime:
    if window == "1100":
        return WINDOW_1100
    return LMT_FULL_CUTOFF if is_limit else dtime(15, 55)


def simulate_limit_fvg(day, inst, fvgs, stop_kind, r_mult, slip, window) -> list[dict]:
    """First valid FVG arms the only order of the day, even if the limit expires unfilled."""
    if not fvgs:
        return []
    # First FVG that can form a valid *limit* plan? Risk depends on fill price = limit+slip.
    # Arm the first FVG whose planned limit entry would pass the risk cap (known at c3 close).
    armed = None
    for fvg in fvgs:
        d = fvg["d"]
        limit = fvg["c3_low"] if d == 1 else fvg["c3_high"]
        stop = stop_price(fvg, stop_kind)
        plan = plan_from_entry(limit + d * slip, stop, d, r_mult, inst, slip)
        if plan is not None:
            armed = (fvg, plan, limit)
            break
    if armed is None:
        return []
    fvg, plan, limit = armed
    o, h, l = day.open.values, day.high.values, day.low.values
    times = day.index
    tm = times.time
    n = len(day)
    first_watch = fvg["i3"] + 1
    if first_watch >= n:
        return []
    cutoff = _fill_cutoff(window, is_limit=True)
    last_watch = min(n - 1, first_watch + 30 - 1)  # 30 live bars inclusive
    for i in range(first_watch, last_watch + 1):
        if tm[i] >= cutoff:
            break
        d = plan["d"]
        touched = (l[i] <= limit + 1e-12) and (h[i] >= limit - 1e-12)
        if not touched:
            continue
        # open through stop: skip fill, consume setup
        if (d == 1 and o[i] <= plan["stop"] + 1e-12) or (d == -1 and o[i] >= plan["stop"] - 1e-12):
            return []
        exitp, reason, j = manage_trade(
            day, d, plan["entry"], plan["stop"], plan["target"], slip,
            manage_from=i, entry_bar_i=i,
        )
        return [_trade_record(day, inst, fvg, plan, times[i], times[j], exitp, reason, "LMT", r_mult, stop_kind, window)]
    return []


def find_cls_signal(day: pd.DataFrame, orh: float, orl: float, window: str) -> dict | None:
    """First 1m close beyond the range. Entry is the next bar, which must start before the fill cutoff."""
    n = len(day)
    if n < 2:
        return None
    h, l, c = day.high.values, day.low.values, day.close.values
    times = day.index
    tm = times.time
    fill_cutoff = _fill_cutoff(window, is_limit=False)
    for i in range(n - 1):
        if tm[i] < OR_END:
            continue
        # entry bar is i+1; must start before fill cutoff
        if tm[i + 1] >= fill_cutoff:
            break
        if c[i] > orh + 1e-12:
            return {"i": i, "d": 1, "c2_high": float(h[i]), "c2_low": float(l[i]), "orh": orh, "orl": orl}
        if c[i] < orl - 1e-12:
            return {"i": i, "d": -1, "c2_high": float(h[i]), "c2_low": float(l[i]), "orh": orh, "orl": orl}
    return None


def simulate_cls(day, inst, orh, orl, r_mult, slip, window) -> list[dict]:
    sig = find_cls_signal(day, orh, orl, window)
    if sig is None:
        return []
    i = sig["i"]
    d = sig["d"]
    entry_i = i + 1
    if entry_i >= len(day):
        return []
    entry = float(day.open.values[entry_i] + d * slip)
    stop = (sig["c2_low"] if d == 1 else sig["c2_high"]) - d * TICK
    plan = plan_from_entry(entry, stop, d, r_mult, inst, slip)
    if plan is None:
        # first close-beyond failed risk; continue to later close-beyond (first valid)
        n = len(day)
        h, l, c = day.high.values, day.low.values, day.close.values
        tm = day.index.time
        fill_cutoff = _fill_cutoff(window, is_limit=False)
        for k in range(i + 1, n - 1):
            if tm[k + 1] >= fill_cutoff:
                break
            if c[k] > orh + 1e-12:
                d, sh, sl_ = 1, float(h[k]), float(l[k])
            elif c[k] < orl - 1e-12:
                d, sh, sl_ = -1, float(h[k]), float(l[k])
            else:
                continue
            entry_i = k + 1
            entry = float(day.open.values[entry_i] + d * slip)
            stop = (sl_ if d == 1 else sh) - d * TICK
            plan = plan_from_entry(entry, stop, d, r_mult, inst, slip)
            if plan is None:
                continue
            sig = {"i": k, "d": d, "c2_high": sh, "c2_low": sl_, "orh": orh, "orl": orl}
            break
        else:
            return []
        i = sig["i"]
        d = sig["d"]
        entry_i = i + 1
    exitp, reason, j = manage_trade(
        day, plan["d"], plan["entry"], plan["stop"], plan["target"], slip,
        manage_from=entry_i, entry_bar_i=entry_i,
    )
    fvg_like = {
        "c3_time": day.index[i],
        "orh": orh, "orl": orl,
        "c1_high": np.nan, "c1_low": np.nan,
        "c2_high": sig["c2_high"], "c2_low": sig["c2_low"],
        "c3_high": np.nan, "c3_low": np.nan, "c3_close": float(day.close.values[i]),
    }
    return [_trade_record(day, inst, fvg_like, plan, day.index[entry_i], day.index[j], exitp, reason, "CLS", r_mult, "BO", window)]


def _session_rng(inst: str, dt) -> np.random.Generator:
    key = f"{SEED}|{inst}|{pd.Timestamp(dt).date().isoformat()}"
    seed_int = int(hashlib.sha256(key.encode()).hexdigest()[:16], 16)
    return np.random.default_rng(seed_int)


def simulate_rnd(day, inst, fvgs, slip, window="1100") -> list[dict]:
    """Matched to first valid primary MKT_BO_2R_1100 setup at this slip."""
    found = first_valid_market_fvg(fvgs, "BO", 2, inst, slip)
    if found is None:
        return []
    fvg, primary = found
    # eligible entry bars: start in [09:35, 10:59]
    tm = day.index.time
    eligible = [k for k, t in enumerate(tm) if (t >= OR_END) and (t < WINDOW_1100)]
    # skip if chosen bar is last of session
    last = _flat_index(day)
    eligible = [k for k in eligible if k < last and k < len(day)]
    if not eligible:
        return []
    dt = day.index[0]
    rng = _session_rng(inst, dt)
    k = int(eligible[int(rng.integers(0, len(eligible)))])
    d = primary["d"]
    r_pts = primary["risk_pts"]
    entry = float(day.open.values[k] + d * slip)
    stop = entry - d * r_pts
    plan = plan_from_entry(entry, stop, d, 2, inst, slip)
    if plan is None:
        return []
    exitp, reason, j = manage_trade(
        day, d, plan["entry"], plan["stop"], plan["target"], slip,
        manage_from=k, entry_bar_i=k,
    )
    rec = _trade_record(day, inst, fvg, plan, day.index[k], day.index[j], exitp, reason, "RND", 2, "BO", window)
    rec["matched_c3_time"] = fvg["c3_time"]
    rec["primary_risk_pts"] = primary["risk_pts"]
    return [rec]


def simulate_day(day: pd.DataFrame, cfg: dict, slip: float) -> list[dict]:
    rng = opening_range(day)
    if rng is None:
        return []
    orh, orl = rng
    inst = cfg["inst"]
    window = cfg["window"]
    kind = cfg["kind"]
    if kind == "FVG":
        # FVG list depends on window (c3 deadline)
        fvgs = find_fvgs(day, orh, orl, window)
        if cfg["entry"] == "MKT":
            return simulate_market_fvg(day, inst, fvgs, cfg["stop"], cfg["R"], slip, window)
        if cfg["entry"] == "LMT":
            return simulate_limit_fvg(day, inst, fvgs, cfg["stop"], cfg["R"], slip, window)
        raise ValueError(cfg["entry"])
    if kind == "CLS":
        return simulate_cls(day, inst, orh, orl, cfg["R"], slip, window)
    if kind == "RND":
        # RND is always matched to 1100 primary FVG list
        fvgs = find_fvgs(day, orh, orl, "1100")
        return simulate_rnd(day, inst, fvgs, slip, "1100")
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
