"""Loose-zone + Fibonacci engine, rules frozen in PREREG_ADDENDUM_ZONES_FIB.md.

Does not import or call Databento. Never reads the API key.
"""
from __future__ import annotations

from datetime import time as dtime

import numpy as np
import pandas as pd

TICK = 0.25
PV = {"MES": 5.0, "MNQ": 2.0}
T40_PTS = {"MES": 8.0, "MNQ": 20.0}
MAX_RISK = 150.0
ENTRY_CUTOFF = dtime(15, 55)
TF_MIN = {"5m": 5, "15m": 15}
FIB50 = 0.50
FIB618 = 0.618
FIB786 = 0.786
BASE_LOOKBACK = 3  # plus origin bar => L in 1..4
DEFAULT_K = 2
DEFAULT_M = 1.5
DEFAULT_ADJ = 0.25


def wilder_atr(high: np.ndarray, low: np.ndarray, close: np.ndarray, n: int = 14) -> np.ndarray:
    tr = np.empty(len(close), dtype=float)
    tr[0] = high[0] - low[0]
    if len(close) > 1:
        prev = close[:-1]
        tr[1:] = np.maximum(high[1:] - low[1:], np.maximum(np.abs(high[1:] - prev), np.abs(low[1:] - prev)))
    atr = np.full(len(close), np.nan, dtype=float)
    if len(close) < n:
        return atr
    atr[n - 1] = tr[:n].mean()
    for i in range(n, len(close)):
        atr[i] = (atr[i - 1] * (n - 1) + tr[i]) / n
    return atr


def fib_price(extreme: float, origin: float, d: int, r: float) -> float:
    """Retracement from extreme (0%) toward origin (100%).

    Uses length = d * (extreme - origin) >= 0 for a well-formed leg, then
    fib(r) = extreme - d * r * length, which equals extreme - r * (extreme - origin).
    The addendum's compact formula omitted that length is the signed span
    times d; this is that intended measurement, not a different rule.
    """
    length = d * (extreme - origin)
    return float(extreme - d * r * length)


def traded_level(high: float, low: float, level: float) -> bool:
    """True iff the bar range includes the level (a gap beyond it does not)."""
    return (low <= level + 1e-12) and (high >= level - 1e-12)


def swing_high(h: np.ndarray, i: int, k: int) -> bool:

    for j in range(1, k + 1):
        if not (h[i] > h[i - j] and h[i] >= h[i + j]):
            return False
    return True


def swing_low(l: np.ndarray, i: int, k: int) -> bool:
    for j in range(1, k + 1):
        if not (l[i] < l[i - j] and l[i] <= l[i + j]):
            return False
    return True


def find_fractal_pivots(h: np.ndarray, l: np.ndarray, k: int) -> list[tuple]:
    """Return (confirm_idx, pivot_idx, typ, price) sorted by (confirm, pivot, typ).

    typ = +1 swing high, typ = -1 swing low. A bar may contribute both.
    When the same bar is both, typ ascending puts the low first.
    """
    n = len(h)
    out = []
    if n < 2 * k + 1:
        return out
    for i in range(k, n - k):
        conf = i + k
        if swing_high(h, i, k):
            out.append((conf, i, 1, float(h[i])))
        if swing_low(l, i, k):
            out.append((conf, i, -1, float(l[i])))
    out.sort(key=lambda t: (t[0], t[1], t[2]))
    return out


def _base_box(h, l, p: int) -> tuple[float, float, int, int]:
    s = max(0, p - BASE_LOOKBACK)
    return float(h[s : p + 1].max()), float(l[s : p + 1].min()), s, p


def _qualifies(origin: float, extreme: float, d: int, atr_q: float, M: float) -> bool:
    if not np.isfinite(atr_q) or atr_q <= 0:
        return False
    return (extreme - origin) * d >= M * atr_q - 1e-12


def _impulse_record(
    day: pd.DataFrame,
    tf: str,
    d: int,
    p: int,
    q: int,
    origin: float,
    extreme: float,
    atr_q: float,
    adj_mult: float,
    replace_of: dict | None = None,
) -> dict:
    minutes = TF_MIN[tf]
    idx = day.index
    base_high, base_low, s, e = _base_box(day.high.values, day.low.values, p)
    if d == 1:
        prox, dist = base_high, base_low
    else:
        prox, dist = base_low, base_high
    anchor = min(origin, dist) if d == 1 else max(origin, dist)
    buf = max(TICK, adj_mult * atr_q)
    zlo, zhi = min(prox, dist), max(prox, dist)
    f618 = fib_price(extreme, origin, d, FIB618)
    in_or_adj = (f618 >= zlo - buf - 1e-12) and (f618 <= zhi + buf + 1e-12)
    rec = {
        "d": d,
        "p": p,
        "q": q,
        "s": s,
        "e": e,
        "L": e - s + 1,
        "origin": float(origin),
        "impulse_extreme": float(extreme),
        "atr": float(atr_q),
        "proximal": float(prox),
        "distal": float(dist),
        "anchor": float(anchor),
        "base_high": float(base_high),
        "base_low": float(base_low),
        "fib50": fib_price(extreme, origin, d, FIB50),
        "fib618": f618,
        "fib786": fib_price(extreme, origin, d, FIB786),
        "gp_confluence": bool(in_or_adj),
        "adj_buf": float(buf),
        "expire_replace_time": None,
    }
    return rec


def find_impulses_day(day: pd.DataFrame, tf: str, k: int, M: float, adj_mult: float) -> list[dict]:
    """Point-in-time zigzag impulses for one session. day must have atr, OHLC, DatetimeIndex ET."""
    o, h, l, c = day.open.values, day.high.values, day.low.values, day.close.values
    atr = day.atr.values
    idx = day.index
    minutes = TF_MIN[tf]
    pivots = find_fractal_pivots(h, l, k)
    zig = []  # dicts: idx, typ, price, confirm
    impulses = []
    live = None  # last emitted impulse for the current same-direction end, or None

    def emit_from_leg(a, b) -> dict | None:
        d = 1 if b["typ"] == 1 else -1
        # origin is the earlier zigzag point, end is b
        if a["typ"] == b["typ"]:
            return None
        if d == 1:
            origin, extreme = a["price"], b["price"]
        else:
            origin, extreme = a["price"], b["price"]
        # For up leg, origin should be a low and end a high
        if d == 1 and not (a["typ"] == -1 and b["typ"] == 1):
            return None
        if d == -1 and not (a["typ"] == 1 and b["typ"] == -1):
            return None
        p, q = a["idx"], b["idx"]
        if q <= p:
            return None
        atr_q = float(atr[q])
        if not _qualifies(origin, extreme, d, atr_q, M):
            rec = None
        else:
            rec = _impulse_record(day, tf, d, p, q, origin, extreme, atr_q, adj_mult)
            rec["confirm_idx"] = b["confirm"]
            rec["confirm_time"] = idx[b["confirm"]]
            rec["first_watch_time"] = idx[b["confirm"]] + pd.Timedelta(minutes=minutes)
            rec["origin_time"] = idx[p]
            rec["extreme_time"] = idx[q]
        return rec

    for conf, i, typ, price in pivots:
        node = {"idx": i, "typ": typ, "price": price, "confirm": conf}
        if not zig:
            zig.append(node)
            continue
        last = zig[-1]
        if typ == last["typ"]:
            more = (typ == 1 and price > last["price"]) or (typ == -1 and price < last["price"])
            if more and len(zig) >= 2:
                # extend current leg; cancel unfilled prior setup at this confirmation
                if live is not None and live["q"] == last["idx"] and live["d"] == typ:
                    live["expire_replace_time"] = idx[conf] + pd.Timedelta(minutes=minutes)
                zig[-1] = node
                rec = emit_from_leg(zig[-2], zig[-1])
                if rec is not None:
                    impulses.append(rec)
                    live = rec
                else:
                    live = None
            elif more:
                # only one zigzag point so far; just replace it with the more extreme same type
                zig[-1] = node
            # else ignore less-extreme same-type pivot
        else:
            zig.append(node)
            rec = emit_from_leg(zig[-2], zig[-1])
            if rec is not None:
                impulses.append(rec)
                live = rec
            else:
                live = None
    return impulses


def arm_setups(impulses: list[dict], entry_kind: str) -> list[dict]:
    """Attach entry_level for F50 / F618 / GP. GP keeps only confluence impulses."""
    out = []
    for z in impulses:
        z = dict(z)
        if entry_kind == "F50":
            z["entry_level"] = z["fib50"]
            z["entry_kind"] = "F50"
        elif entry_kind == "F618":
            z["entry_level"] = z["fib618"]
            z["entry_kind"] = "F618"
        elif entry_kind == "GP":
            if not z["gp_confluence"]:
                continue
            z["entry_level"] = z["fib618"]
            z["entry_kind"] = "GP"
        else:
            raise ValueError(entry_kind)
        out.append(z)
    return out


def _target_and_risk(z: dict, inst: str, slip: float, tgt_kind: str):
    d = z["d"]
    stop = z["anchor"] - d * TICK
    planned_entry = z["entry_level"] + d * slip
    risk_pts = d * (planned_entry - stop)
    if risk_pts <= 0:
        return None
    risk_usd = risk_pts * PV[inst]
    if risk_usd > MAX_RISK:
        return None
    if tgt_kind == "T40":
        tgt_dist = T40_PTS[inst]
    elif tgt_kind == "R1":
        tgt_dist = risk_pts
    elif tgt_kind == "IMP":
        tgt_dist = d * (z["impulse_extreme"] - planned_entry)
        if tgt_dist < TICK - 1e-12:
            return None
    else:
        raise ValueError(tgt_kind)
    target = planned_entry + d * tgt_dist
    return {
        "planned_entry": planned_entry,
        "stop": stop,
        "target": target,
        "tgt_dist": tgt_dist,
        "risk_pts": risk_pts,
        "risk_usd": risk_usd,
    }


def _exit_stop(d, o, stop, slip, entry_bar: bool):
    if entry_bar:
        return stop - d * slip
    if d == 1:
        return min(o, stop) - slip
    return max(o, stop) + slip


def _trade(pos, exit_time, exitp, reason, inst):
    d = pos["d"]
    pts = d * (exitp - pos["entry"])
    return {
        "entry_time": pos["entry_time"],
        "exit_time": exit_time,
        "dir": d,
        "entry": pos["entry"],
        "exit": exitp,
        "pts": pts,
        "usd_gross_slip": pts * PV[inst],
        "reason": reason,
        "risk_usd": pos["risk_usd"],
        "tgt_kind": pos["tgt_kind"],
        "confirm_time": pos["confirm_time"],
        "entry_level": pos["entry_level"],
        "proximal": pos["proximal"],
        "distal": pos["distal"],
        "anchor": pos["anchor"],
        "stop": pos["stop"],
        "target": pos["target"],
        "impulse_extreme": pos["impulse_extreme"],
        "entry_kind": pos["entry_kind"],
    }


def _replaced_at(z, t) -> bool:
    exp = z.get("expire_replace_time")
    if exp is None:
        return False
    return t >= exp


def first_touch_bar(day_1m: pd.DataFrame, z: dict) -> int | None:
    """Return 1m index of first touch of entry_level, or None. No P&L.

    Applies 78.6% pre-touch breach, 100% close-through, and replacement cancellation.
    Does not apply the 15:55 entry cutoff (caller may). Used for frequency counts
    and tests. A gap through the entry that also trades the entry is a touch.
    """
    if not len(day_1m):
        return None
    h, l, c = day_1m.high.values, day_1m.low.values, day_1m.close.values
    times = day_1m.index
    wi = int(times.searchsorted(z["first_watch_time"]))
    d = z["d"]
    entry = z["entry_level"]
    fib786 = z["fib786"]
    anchor = z["anchor"]
    for i in range(wi, len(times)):
        if _replaced_at(z, times[i]):
            return None
        touched = traded_level(h[i], l[i], entry)
        if touched:
            return i
        breached_786 = (d == 1 and l[i] <= fib786 + 1e-12) or (d == -1 and h[i] >= fib786 - 1e-12)
        if breached_786:
            return None
        close_thru = (d == 1 and c[i] < anchor - 1e-12) or (d == -1 and c[i] > anchor + 1e-12)
        if close_thru:
            return None
    return None


def simulate_day(
    day_1m: pd.DataFrame,
    setups: list[dict],
    inst: str,
    slip: float,
    tgt_kind: str,
    control_idx: dict | None = None,
) -> list[dict]:
    if not len(day_1m):
        return []
    o, h, l, c = day_1m.open.values, day_1m.high.values, day_1m.low.values, day_1m.close.values
    times = day_1m.index
    clocks = times.time
    n = len(day_1m)
    last = n - 1
    trades = []

    prepared = []
    for z in setups:
        loc = int(times.searchsorted(z["first_watch_time"]))
        prepared.append((z, loc))

    if control_idx is not None:
        return _simulate_control(o, h, l, c, times, clocks, prepared, inst, slip, tgt_kind, control_idx)

    fresh = list(prepared)
    pos = None
    for i in range(n):
        was_flat = pos is None
        if pos is not None:
            d = pos["d"]
            stopped = (d == 1 and l[i] <= pos["stop"]) or (d == -1 and h[i] >= pos["stop"])
            targeted = (d == 1 and h[i] >= pos["target"]) or (d == -1 and l[i] <= pos["target"])
            exitp = reason = None
            if stopped:
                exitp = _exit_stop(d, o[i], pos["stop"], slip, i == pos["entry_i"])
                reason = "stop"
            elif targeted:
                exitp = pos["target"]
                reason = "target"
            elif i == last:
                exitp = c[i] - d * slip
                reason = "time"
            if exitp is not None:
                trades.append(_trade(pos, times[i], exitp, reason, inst))
                pos = None

        still = []
        entered_here = False
        for z, wi in fresh:
            if wi > i:
                still.append((z, wi))
                continue
            if _replaced_at(z, times[i]):
                continue
            d = z["d"]
            entry_level = z["entry_level"]
            touched = traded_level(h[i], l[i], entry_level)
            if not touched:
                breached_786 = (d == 1 and l[i] <= z["fib786"] + 1e-12) or (d == -1 and h[i] >= z["fib786"] - 1e-12)
                close_thru = (d == 1 and c[i] < z["anchor"] - 1e-12) or (d == -1 and c[i] > z["anchor"] + 1e-12)
                if not (breached_786 or close_thru):
                    still.append((z, wi))
                continue
            # first touch — setup consumed
            if (not was_flat) or entered_here or clocks[i] >= ENTRY_CUTOFF:
                continue
            plan = _target_and_risk(z, inst, slip, tgt_kind)
            if plan is None:
                continue
            stop = plan["stop"]
            if (d == 1 and o[i] <= stop) or (d == -1 and o[i] >= stop):
                continue
            pos = {
                "d": d,
                "entry": plan["planned_entry"],
                "stop": stop,
                "target": plan["target"],
                "entry_i": i,
                "entry_time": times[i],
                "risk_usd": plan["risk_usd"],
                "tgt_kind": tgt_kind,
                "confirm_time": z["confirm_time"],
                "entry_level": entry_level,
                "proximal": z["proximal"],
                "distal": z["distal"],
                "anchor": z["anchor"],
                "impulse_extreme": z["impulse_extreme"],
                "entry_kind": z["entry_kind"],
            }
            stopped = (d == 1 and l[i] <= pos["stop"]) or (d == -1 and h[i] >= pos["stop"])
            targeted = (d == 1 and h[i] >= pos["target"]) or (d == -1 and l[i] <= pos["target"])
            if stopped:
                exitp = _exit_stop(d, o[i], pos["stop"], slip, True)
                trades.append(_trade(pos, times[i], exitp, "stop", inst))
                pos = None
            elif targeted:
                trades.append(_trade(pos, times[i], pos["target"], "target", inst))
                pos = None
            elif i == last:
                trades.append(_trade(pos, times[i], c[i] - d * slip, "time", inst))
                pos = None
            entered_here = True
        fresh = still
    return trades


def _simulate_control(o, h, l, c, times, clocks, prepared, inst, slip, tgt_kind, control_idx):
    n = len(o)
    last = n - 1
    pending = []
    for z, wi in prepared:
        ei = control_idx.get(z["zid"])
        if ei is None:
            continue
        pending.append((z, int(ei)))
    pending.sort(key=lambda t: t[1])
    p = 0
    pos = None
    trades = []
    for i in range(n):
        was_flat = pos is None
        if pos is not None:
            d = pos["d"]
            stopped = (d == 1 and l[i] <= pos["stop"]) or (d == -1 and h[i] >= pos["stop"])
            targeted = (d == 1 and h[i] >= pos["target"]) or (d == -1 and l[i] <= pos["target"])
            exitp = reason = None
            if stopped:
                exitp = _exit_stop(d, o[i], pos["stop"], slip, i == pos["entry_i"])
                reason = "stop"
            elif targeted:
                exitp = pos["target"]
                reason = "target"
            elif i == last:
                exitp = c[i] - d * slip
                reason = "time"
            if exitp is not None:
                trades.append(_trade(pos, times[i], exitp, reason, inst))
                pos = None
        while p < len(pending) and pending[p][1] == i:
            z, ei = pending[p]
            p += 1
            if (not was_flat) or pos is not None or clocks[i] >= ENTRY_CUTOFF:
                continue
            d = z["d"]
            plan = _target_and_risk(z, inst, slip, tgt_kind)
            if plan is None:
                continue
            entry = float(o[i]) + d * slip
            stop = entry - d * plan["risk_pts"]
            target = entry + d * plan["tgt_dist"]
            pos = {
                "d": d,
                "entry": entry,
                "stop": stop,
                "target": target,
                "entry_i": i,
                "entry_time": times[i],
                "risk_usd": plan["risk_usd"],
                "tgt_kind": tgt_kind,
                "confirm_time": z["confirm_time"],
                "entry_level": z["entry_level"],
                "proximal": z["proximal"],
                "distal": z["distal"],
                "anchor": z["anchor"],
                "impulse_extreme": z["impulse_extreme"],
                "entry_kind": z["entry_kind"],
            }
            stopped = (d == 1 and l[i] <= stop) or (d == -1 and h[i] >= stop)
            targeted = (d == 1 and h[i] >= target) or (d == -1 and l[i] <= target)
            if stopped:
                trades.append(_trade(pos, times[i], _exit_stop(d, o[i], stop, slip, True), "stop", inst))
                pos = None
            elif targeted:
                trades.append(_trade(pos, times[i], target, "target", inst))
                pos = None
            elif i == last:
                trades.append(_trade(pos, times[i], c[i] - d * slip, "time", inst))
                pos = None
        while p < len(pending) and pending[p][1] < i:
            p += 1
    return trades


def assign_control_indices(setups_by_date: dict, data_1m_by_date: dict, rng: np.random.Generator) -> dict:
    assigned = {}
    for dt in sorted(setups_by_date):
        setups = setups_by_date[dt]
        day = data_1m_by_date.get(dt)
        if day is None or not len(setups) or not len(day):
            continue
        times = day.index
        clocks = times.time
        for z in setups:
            wi = int(times.searchsorted(z["first_watch_time"]))
            eligible = [i for i in range(wi + 1, len(times)) if clocks[i] < ENTRY_CUTOFF]
            assigned[z["zid"]] = None if not eligible else int(eligible[int(rng.integers(0, len(eligible)))])
    return assigned
