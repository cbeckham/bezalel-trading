"""Supply/demand zone engine, rules frozen in PREREG_ADDENDUM_ZONES.md.

Does not import or call Databento.
"""
from __future__ import annotations

from datetime import time as dtime
from datetime import timedelta

import numpy as np
import pandas as pd

TICK = 0.25
PV = {"MES": 5.0, "MNQ": 2.0}
T40_PTS = {"MES": 8.0, "MNQ": 20.0}
MAX_RISK = 150.0
ENTRY_CUTOFF = dtime(15, 55)
TF_MIN = {"5m": 5, "15m": 15}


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


def _impulse_ok(d, i0, conf, base_high, base_low, a, o, h, l, c) -> bool:
    for j in range(i0, conf + 1):
        rng = h[j] - l[j]
        body = abs(c[j] - o[j])
        if rng <= 0 or body / rng < 0.50 - 1e-12:
            return False
        if d == 1:
            if not (c[j] > o[j] and c[j] >= base_high - 1e-12):
                return False
        else:
            if not (c[j] < o[j] and c[j] <= base_low + 1e-12):
                return False
    if d == 1:
        return (c[conf] - base_high) >= 2.0 * a - 1e-12
    return (base_low - c[conf]) >= 2.0 * a - 1e-12


def find_zones_day(day: pd.DataFrame, tf: str) -> list[dict]:
    """day must contain open, high, low, close, atr and a DatetimeIndex in ET."""
    o, h, l, c = day.open.values, day.high.values, day.low.values, day.close.values
    atr = day.atr.values
    idx = day.index
    n = len(day)
    minutes = TF_MIN[tf]
    zones = []
    start_min = 0
    while start_min <= n - 3:
        best = None
        best_key = None
        for s in range(start_min, n - 2):
            for L in range(2, 7):
                e = s + L - 1
                if e >= n - 1:
                    break
                a = atr[e]
                if not np.isfinite(a) or a <= 0:
                    continue
                base_high = float(h[s : e + 1].max())
                base_low = float(l[s : e + 1].min())
                if (base_high - base_low) > 0.8 * a + 1e-12:
                    continue
                if np.any((h[s : e + 1] - l[s : e + 1]) > 0.5 * a + 1e-12):
                    continue
                for K in range(1, 4):
                    conf = e + K
                    if conf >= n:
                        break
                    for d in (1, -1):
                        if not _impulse_ok(d, e + 1, conf, base_high, base_low, a, o, h, l, c):
                            continue
                        key = (conf, L, K, s)
                        if best_key is None or key < best_key:
                            imp_ext = float(h[e + 1 : conf + 1].max()) if d == 1 else float(l[e + 1 : conf + 1].min())
                            prox = base_high if d == 1 else base_low
                            dist = base_low if d == 1 else base_high
                            best_key = key
                            best = {
                                "s": s,
                                "L": L,
                                "K": K,
                                "e": e,
                                "conf": conf,
                                "d": d,
                                "proximal": prox,
                                "distal": dist,
                                "impulse_extreme": imp_ext,
                                "atr": float(a),
                                "base_high": base_high,
                                "base_low": base_low,
                                "confirm_time": idx[conf],
                                "base_start_time": idx[s],
                                "impulse_start_time": idx[e + 1],
                                "first_watch_time": idx[conf] + pd.Timedelta(minutes=minutes),
                            }
        if best is None:
            break
        zones.append(best)
        start_min = best["conf"] + 1
    return zones


def _target_and_risk(d, prox, dist, imp_ext, inst, slip, tgt_kind):
    stop = dist - d * TICK
    planned_entry = prox + d * slip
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
    elif tgt_kind == "R2":
        tgt_dist = 2.0 * risk_pts
    elif tgt_kind == "IMP":
        tgt_dist = d * (imp_ext - planned_entry)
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


def _bar_times(index: pd.DatetimeIndex):
    return index.time


def simulate_day(
    day_1m: pd.DataFrame,
    zones: list[dict],
    inst: str,
    slip: float,
    tgt_kind: str,
    control_idx: dict | None = None,
) -> list[dict]:
    """Simulate one session. control_idx maps id(zone) or zone serial to 1m integer index."""
    if not len(day_1m):
        return []
    o, h, l, c = day_1m.open.values, day_1m.high.values, day_1m.low.values, day_1m.close.values
    times = day_1m.index
    clocks = _bar_times(times)
    n = len(day_1m)
    trades = []

    # Map first-watch times to 1m indices
    prepared = []
    for z in zones:
        watch = z["first_watch_time"]
        # first 1m bar with start >= watch
        loc = times.searchsorted(watch)
        prepared.append((z, int(loc)))

    if control_idx is not None:
        return _simulate_control(o, h, l, c, times, clocks, prepared, inst, slip, tgt_kind, control_idx)

    fresh = [(z, wi) for (z, wi) in prepared]
    pos = None
    last = n - 1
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
            d = z["d"]
            prox, dist = z["proximal"], z["distal"]
            touched = (d == 1 and l[i] <= prox) or (d == -1 and h[i] >= prox)
            if not touched:
                invalidated = (d == 1 and c[i] < dist) or (d == -1 and c[i] > dist)
                if not invalidated:
                    still.append((z, wi))
                continue
            # first touch — zone is consumed
            if (not was_flat) or entered_here or clocks[i] >= ENTRY_CUTOFF:
                continue
            plan = _target_and_risk(d, prox, dist, z["impulse_extreme"], inst, slip, tgt_kind)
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
                "proximal": prox,
                "distal": dist,
            }
            # manage entry bar immediately
            d = pos["d"]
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
    # list of (z, entry_i) with entry_i not None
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
            plan = _target_and_risk(d, z["proximal"], z["distal"], z["impulse_extreme"], inst, slip, tgt_kind)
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
                "proximal": z["proximal"],
                "distal": z["distal"],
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
        # skip any pending with ei already passed (shouldn't happen if we walk in order)
        while p < len(pending) and pending[p][1] < i:
            p += 1
    return trades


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
        "proximal": pos["proximal"],
        "distal": pos["distal"],
        "stop": pos["stop"],
        "target": pos["target"],
    }


def assign_control_indices(zones_by_date: dict, data_1m_by_date: dict, rng: np.random.Generator) -> dict:
    """Assign a random 1m entry index per zone id, calendar order, one RNG for the trial."""
    assigned = {}
    dates = sorted(zones_by_date)
    for dt in dates:
        zones = zones_by_date[dt]
        day = data_1m_by_date.get(dt)
        if day is None or not len(zones) or not len(day):
            continue
        times = day.index
        clocks = _bar_times(times)
        for z in zones:
            watch = z["first_watch_time"]
            wi = int(times.searchsorted(watch))
            eligible = [i for i in range(wi + 1, len(times)) if clocks[i] < ENTRY_CUTOFF]
            if not eligible:
                assigned[z["zid"]] = None
            else:
                assigned[z["zid"]] = int(eligible[int(rng.integers(0, len(eligible)))])
    return assigned


def overnight_gap_ok(prev_close: float, next_open: float) -> bool:
    if prev_close == 0 or not np.isfinite(prev_close) or not np.isfinite(next_open):
        return False
    return abs(next_open / prev_close - 1.0) <= 0.01 + 1e-15


def simulate_instrument(
    sig: pd.DataFrame,
    df1m: pd.DataFrame,
    inst: str,
    tf: str,
    tgt_kind: str,
    slip_ticks: int,
    control: bool = False,
    rng_seed: int = 20261121,
    carry: bool = False,
):
    """Return (trades_df, zone_records_df). ATR must already be on sig as 'atr'."""
    slip = TICK * slip_ticks
    sig = sig.copy()
    sig["date"] = sig.index.date
    df1m = df1m.copy()
    df1m["date"] = df1m.index.date

    days_sig = {dt: g.drop(columns=["date"]) if "date" in g.columns else g for dt, g in sig.groupby(sig["date"], sort=True)}
    days_1m = {dt: g.drop(columns=["date"]) if "date" in g.columns else g for dt, g in df1m.groupby(df1m["date"], sort=True)}

    zones_by_date = {}
    records = []
    zid = 0
    for dt, day in days_sig.items():
        zs = find_zones_day(day, tf)
        for z in zs:
            z["zid"] = zid
            z["date"] = dt
            zid += 1
            records.append({
                "zid": z["zid"], "date": dt, "d": z["d"], "L": z["L"], "K": z["K"],
                "proximal": z["proximal"], "distal": z["distal"],
                "impulse_extreme": z["impulse_extreme"], "atr": z["atr"],
                "confirm_time": z["confirm_time"], "first_watch_time": z["first_watch_time"],
            })
        zones_by_date[dt] = zs

    control_idx = None
    if control:
        rng = np.random.default_rng(rng_seed)
        control_idx = assign_control_indices(zones_by_date, days_1m, rng)

    trades = []
    skipped_cap = 0
    skipped_imp = 0
    carried_used = 0
    pending_carry = []
    dates = sorted(set(days_1m) | set(zones_by_date))
    prev_close = None
    prev_dt = None
    for dt in dates:
        day1 = days_1m.get(dt)
        if day1 is None or not len(day1):
            pending_carry = []
            prev_close = None
            prev_dt = dt
            continue
        today_zones = list(zones_by_date.get(dt, []))
        if carry and pending_carry:
            nxt_open = float(day1.open.iloc[0])
            if prev_close is not None and overnight_gap_ok(prev_close, nxt_open):
                for z in pending_carry:
                    z = dict(z)
                    z["first_watch_time"] = day1.index[0]
                    z["carried"] = True
                    today_zones = [z] + today_zones
                    carried_used += 1
            pending_carry = []
        elif carry:
            pending_carry = []

        # count official-plan skips for reporting (base geometry, using this slip)
        for z in today_zones:
            plan = _target_and_risk(z["d"], z["proximal"], z["distal"], z["impulse_extreme"], inst, slip, tgt_kind)
            if plan is None:
                # distinguish IMP vs cap: cap is risk; IMP is target distance
                stop = z["distal"] - z["d"] * TICK
                planned_entry = z["proximal"] + z["d"] * slip
                risk_pts = z["d"] * (planned_entry - stop)
                risk_usd = risk_pts * PV[inst] if risk_pts > 0 else 0.0
                if risk_pts <= 0 or risk_usd > MAX_RISK:
                    skipped_cap += 1
                else:
                    skipped_imp += 1

        day_trades = simulate_day(day1, today_zones, inst, slip, tgt_kind, control_idx=control_idx)
        for tr in day_trades:
            tr["date"] = dt
            tr["carried"] = bool(tr.get("carried", False))
        trades.extend(day_trades)

        if carry and not control:
            # Rebuild which official zones remained unused: those never first-touched
            # or close-invalidated. Re-walk 1m freshness, ignoring position state.
            pending_carry = _unused_fresh_end_of_day(day1, today_zones)

        prev_close = float(day1.close.iloc[-1])
        prev_dt = dt

    tdf = pd.DataFrame(trades)
    rdf = pd.DataFrame(records)
    meta = {
        "zones_formed": int(len(records)),
        "skipped_cap": int(skipped_cap),
        "skipped_imp": int(skipped_imp),
        "carried_activated": int(carried_used) if carry else 0,
    }
    return tdf, rdf, meta


def _unused_fresh_end_of_day(day_1m: pd.DataFrame, zones: list[dict]) -> list[dict]:
    """Return zones that were never first-touched and never close-invalidated today."""
    if not len(day_1m) or not zones:
        return []
    h, l, c = day_1m.high.values, day_1m.low.values, day_1m.close.values
    times = day_1m.index
    leftover = []
    for z in zones:
        # only carry zones formed today (not already-carried ones): a carried zone
        # that survives would be a third day, but official robustness is one-session carry.
        if z.get("carried"):
            continue
        wi = int(times.searchsorted(z["first_watch_time"]))
        d, prox, dist = z["d"], z["proximal"], z["distal"]
        consumed = False
        for i in range(wi, len(times)):
            touched = (d == 1 and l[i] <= prox) or (d == -1 and h[i] >= prox)
            if touched:
                consumed = True
                break
            invalidated = (d == 1 and c[i] < dist) or (d == -1 and c[i] > dist)
            if invalidated:
                consumed = True
                break
        if not consumed:
            leftover.append(z)
    return leftover
