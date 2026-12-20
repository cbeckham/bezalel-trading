"""ONH/ONL day-trading engine. Rules frozen in PREREG_ADDENDUM_ONH.md and PREREG_ADDENDUM_ONH_BRANDON.md."""
from __future__ import annotations

from dataclasses import dataclass, field, asdict
from datetime import time as dtime

import numpy as np
import pandas as pd

SPEC = {"MES": {"pv": 5.0}, "MNQ": {"pv": 2.0}}
TICK = 0.25
COMM_RT = 1.30
COMM_STRESS = 2.60
RISK_CAP = 150.0
TZ = "America/New_York"
MAX_FILLS = 2
RNG_SEED = 20261121
FLAT_ENTRY_CUTOFF = dtime(15, 55)
TIME_EXIT = dtime(15, 59)


def add_atr(df: pd.DataFrame, n: int = 14) -> pd.DataFrame:
    df = df.copy()
    high, low, close = df.high.to_numpy(float), df.low.to_numpy(float), df.close.to_numpy(float)
    m = len(df)
    tr = np.empty(m, dtype=float)
    tr[0] = high[0] - low[0] if m else 0.0
    for i in range(1, m):
        tr[i] = max(high[i] - low[i], abs(high[i] - close[i - 1]), abs(low[i] - close[i - 1]))
    atr = np.full(m, np.nan)
    if m >= n:
        atr[n - 1] = tr[:n].mean()
        for i in range(n, m):
            atr[i] = (atr[i - 1] * (n - 1) + tr[i]) / n
    df["atr"] = atr
    df["vol_ma20"] = df.volume.shift(1).rolling(20, min_periods=20).mean()
    return df


def tol_at(atr_b: float) -> float:
    if not np.isfinite(atr_b) or atr_b <= 0:
        return 2 * TICK
    return max(2 * TICK, 0.10 * float(atr_b))


def bar_end(ts: pd.Timestamp, tf_minutes: int) -> pd.Timestamp:
    return ts + pd.Timedelta(minutes=tf_minutes)


def _t(ts) -> dtime:
    if isinstance(ts, pd.Timestamp):
        return ts.tz_convert(TZ).time() if ts.tzinfo is not None else ts.tz_localize(TZ).time()
    return pd.Timestamp(ts).time()


def wick_parts(o, h, l, c):
    body = abs(c - o)
    lower = min(o, c) - l
    upper = h - max(o, c)
    rng = h - l
    return body, lower, upper, rng


def is_bullish_rejection(o, h, l, c, onh, tol) -> bool:
    if not (l <= onh + tol):
        return False
    if not (c > onh):
        return False
    body, lower, upper, rng = wick_parts(o, h, l, c)
    if lower < upper:
        return False
    if not (lower >= 0.40 * rng or lower >= 2 * max(body, TICK)):
        return False
    if rng <= 0 or c < l + 0.40 * rng:
        return False
    return True


def is_bearish_rejection(o, h, l, c, onl, tol) -> bool:
    if not (h >= onl - tol):
        return False
    if not (c < onl):
        return False
    body, lower, upper, rng = wick_parts(o, h, l, c)
    if upper < lower:
        return False
    if not (upper >= 0.40 * rng or upper >= 2 * max(body, TICK)):
        return False
    if rng <= 0 or c > h - 0.40 * rng:
        return False
    return True


@dataclass
class Setup:
    inst: str
    date: object
    tf: str
    family: str  # VOL, NF, REJ, BO
    kind: str  # CONT, FAIL, REJ, BO
    direction: int
    level: float
    side: str  # ONH or ONL
    onh: float
    onl: float
    break_i: int
    signal_i: int  # retest or confirmation or breakout close bar
    break_time: pd.Timestamp
    signal_time: pd.Timestamp
    entry_ts: pd.Timestamp  # first 1m bar used for VOL entry, or first management 1m for REJ/BO
    entry_mode: str  # "next_open" or "signal_close"
    v_brk: float
    v_ret: float
    brk_o: float
    brk_h: float
    brk_l: float
    brk_c: float
    sig_o: float
    sig_h: float
    sig_l: float
    sig_c: float
    atr_b: float
    hard_stop_level: float  # level +/- 1 tick (planned_hard_level)
    retest_stop: float  # 1 tick beyond retest extreme (VOL family)


def _day_arrays(day: pd.DataFrame):
    return (
        day.index,
        day.open.to_numpy(float),
        day.high.to_numpy(float),
        day.low.to_numpy(float),
        day.close.to_numpy(float),
        day.volume.to_numpy(float),
        day.atr.to_numpy(float) if "atr" in day.columns else np.full(len(day), np.nan),
    )


def volume_setups(day: pd.DataFrame, inst: str, d, tf: str, tf_min: int, onh: float, onl: float, family: str) -> list[Setup]:
    """First retest after each side's first break. Classification stored on the setup; caller filters kind."""
    idx, o, h, l, c, v, atr = _day_arrays(day)
    n = len(day)
    up_brk = dn_brk = None
    up_done = dn_done = False
    out: list[Setup] = []

    def make(kind, direction, side, level, brk, sig_i, retest_stop):
        hard = (level - TICK) if direction == 1 else (level + TICK)
        # For FAIL, direction is opposite the break. planned_hard_level in Brandon file is for REJ/BO continuation.
        # VOL family uses retest-bar extreme as the actual stop; hard_stop_level still stored for features.
        if direction == 1:
            hard = (onh - TICK) if side == "ONH" else (onl - TICK)
        else:
            hard = (onh + TICK) if side == "ONH" else (onl + TICK)
        end = bar_end(idx[sig_i], tf_min)
        return Setup(
            inst=inst, date=d, tf=tf, family=family, kind=kind, direction=direction,
            level=level, side=side, onh=onh, onl=onl, break_i=brk, signal_i=sig_i,
            break_time=idx[brk], signal_time=idx[sig_i], entry_ts=end, entry_mode="next_open",
            v_brk=float(v[brk]), v_ret=float(v[sig_i]),
            brk_o=float(o[brk]), brk_h=float(h[brk]), brk_l=float(l[brk]), brk_c=float(c[brk]),
            sig_o=float(o[sig_i]), sig_h=float(h[sig_i]), sig_l=float(l[sig_i]), sig_c=float(c[sig_i]),
            atr_b=float(atr[brk]) if np.isfinite(atr[brk]) else float("nan"),
            hard_stop_level=float(hard), retest_stop=float(retest_stop),
        )

    for i in range(n):
        if up_brk is None and h[i] > onh:
            up_brk = i
        if dn_brk is None and l[i] < onl:
            dn_brk = i
        if up_brk is not None and not up_done and i > up_brk:
            tol = tol_at(atr[up_brk])
            if l[i] <= onh + tol:
                inside = c[i] < onh
                if inside or v[i] > v[up_brk]:
                    kind, direction = "FAIL", -1
                elif v[i] < v[up_brk] and c[i] > onh:
                    kind, direction = "CONT", 1
                else:
                    kind, direction = "NONE", 0
                if family == "NF":
                    if c[i] < onh:
                        kind, direction = "FAIL", -1
                    else:
                        kind, direction = "CONT", 1
                if direction == 1:
                    rstop = l[i] - TICK
                elif direction == -1:
                    rstop = h[i] + TICK
                else:
                    rstop = np.nan
                if kind != "NONE":
                    out.append(make(kind, direction, "ONH", onh, up_brk, i, rstop))
                up_done = True
        if dn_brk is not None and not dn_done and i > dn_brk:
            tol = tol_at(atr[dn_brk])
            if h[i] >= onl - tol:
                inside = c[i] > onl
                if inside or v[i] > v[dn_brk]:
                    kind, direction = "FAIL", 1
                elif v[i] < v[dn_brk] and c[i] < onl:
                    kind, direction = "CONT", -1
                else:
                    kind, direction = "NONE", 0
                if family == "NF":
                    if c[i] > onl:
                        kind, direction = "FAIL", 1
                    else:
                        kind, direction = "CONT", -1
                if direction == 1:
                    rstop = l[i] - TICK
                elif direction == -1:
                    rstop = h[i] + TICK
                else:
                    rstop = np.nan
                if kind != "NONE":
                    out.append(make(kind, direction, "ONL", onl, dn_brk, i, rstop))
                dn_done = True
    out.sort(key=lambda s: (s.signal_time, s.side))
    return out


def rej_setups(day: pd.DataFrame, inst: str, d, tf: str, tf_min: int, onh: float, onl: float) -> list[Setup]:
    idx, o, h, l, c, v, atr = _day_arrays(day)
    n = len(day)
    up_brk = dn_brk = None
    up_done = dn_done = False
    out: list[Setup] = []

    def make(direction, side, level, brk, sig_i):
        hard = (level - TICK) if direction == 1 else (level + TICK)
        end = bar_end(idx[sig_i], tf_min)
        rstop = (l[sig_i] - TICK) if direction == 1 else (h[sig_i] + TICK)
        return Setup(
            inst=inst, date=d, tf=tf, family="REJ", kind="REJ", direction=direction,
            level=level, side=side, onh=onh, onl=onl, break_i=brk, signal_i=sig_i,
            break_time=idx[brk], signal_time=idx[sig_i], entry_ts=end, entry_mode="signal_close",
            v_brk=float(v[brk]), v_ret=float(v[sig_i]),
            brk_o=float(o[brk]), brk_h=float(h[brk]), brk_l=float(l[brk]), brk_c=float(c[brk]),
            sig_o=float(o[sig_i]), sig_h=float(h[sig_i]), sig_l=float(l[sig_i]), sig_c=float(c[sig_i]),
            atr_b=float(atr[brk]) if np.isfinite(atr[brk]) else float("nan"),
            hard_stop_level=float(hard), retest_stop=float(rstop),
        )

    for i in range(n):
        if up_brk is None and h[i] > onh:
            up_brk = i
        if dn_brk is None and l[i] < onl:
            dn_brk = i
        if up_brk is not None and not up_done and i > up_brk:
            tol = tol_at(atr[up_brk])
            if is_bullish_rejection(o[i], h[i], l[i], c[i], onh, tol):
                out.append(make(1, "ONH", onh, up_brk, i))
                up_done = True
        if dn_brk is not None and not dn_done and i > dn_brk:
            tol = tol_at(atr[dn_brk])
            if is_bearish_rejection(o[i], h[i], l[i], c[i], onl, tol):
                out.append(make(-1, "ONL", onl, dn_brk, i))
                dn_done = True
    out.sort(key=lambda s: (s.signal_time, s.side))
    return out


def bo_setups(day: pd.DataFrame, inst: str, d, tf: str, tf_min: int, onh: float, onl: float) -> list[Setup]:
    idx, o, h, l, c, v, atr = _day_arrays(day)
    n = len(day)
    up_done = dn_done = False
    out: list[Setup] = []

    def make(direction, side, level, i):
        hard = (level - TICK) if direction == 1 else (level + TICK)
        end = bar_end(idx[i], tf_min)
        rstop = (l[i] - TICK) if direction == 1 else (h[i] + TICK)
        return Setup(
            inst=inst, date=d, tf=tf, family="BO", kind="BO", direction=direction,
            level=level, side=side, onh=onh, onl=onl, break_i=i, signal_i=i,
            break_time=idx[i], signal_time=idx[i], entry_ts=end, entry_mode="signal_close",
            v_brk=float(v[i]), v_ret=float("nan"),
            brk_o=float(o[i]), brk_h=float(h[i]), brk_l=float(l[i]), brk_c=float(c[i]),
            sig_o=float(o[i]), sig_h=float(h[i]), sig_l=float(l[i]), sig_c=float(c[i]),
            atr_b=float(atr[i]) if np.isfinite(atr[i]) else float("nan"),
            hard_stop_level=float(hard), retest_stop=float(rstop),
        )

    for i in range(n):
        if not up_done and c[i] > onh:
            out.append(make(1, "ONH", onh, i))
            up_done = True
        if not dn_done and c[i] < onl:
            out.append(make(-1, "ONL", onl, i))
            dn_done = True
    out.sort(key=lambda s: (s.signal_time, s.side))
    return out


def _locate_1m(m1: pd.DataFrame, ts: pd.Timestamp):
    if ts in m1.index:
        return m1.index.get_loc(ts)
    # next bar at or after ts
    pos = m1.index.searchsorted(ts)
    if pos >= len(m1):
        return None
    return int(pos)


def _signal_close_times(day_sig: pd.DataFrame, tf_min: int):
    """Map each signal bar to its close timestamp (= bar end)."""
    return [(bar_end(ts, tf_min), float(row.close), ts) for ts, row in day_sig.iterrows()]


def official_plan(m1: pd.DataFrame, setup: Setup, slip: float, pv: float):
    """Official entry price, timestamp, planned R, and stop. None if untradeable."""
    d = setup.direction
    stop0 = setup.retest_stop if setup.family in ("VOL", "NF") else setup.hard_stop_level
    if setup.entry_mode == "next_open":
        pos = _locate_1m(m1, setup.entry_ts)
        if pos is None:
            return None
        entry_ts = m1.index[pos]
        entry = float(m1.open.iloc[pos]) + d * slip
        manage_pos = pos
    else:
        entry = float(setup.sig_c) + d * slip
        entry_ts = setup.entry_ts
        manage_pos = _locate_1m(m1, setup.entry_ts)
        if manage_pos is None:
            return None
    if _t(entry_ts) >= FLAT_ENTRY_CUTOFF:
        return None
    planned_r = (entry - stop0) * d
    if planned_r <= 0 or planned_r * pv > RISK_CAP:
        return None
    return {"entry": entry, "entry_ts": entry_ts, "manage_pos": manage_pos, "planned_r": planned_r, "stop0": stop0}


def simulate_trade(
    m1: pd.DataFrame,
    setup: Setup,
    *,
    pv: float,
    slip: float,
    target_kind: str,
    stop_style: str,
    scale: bool,
    day_sig: pd.DataFrame | None,
    tf_min: int,
    random_entry_ts: pd.Timestamp | None = None,
):
    """Return a trade dict or None if skipped (risk cap / no bar / late entry)."""
    d = setup.direction
    plan = official_plan(m1, setup, slip, pv)
    if plan is None:
        return None
    planned_r = plan["planned_r"]
    stop0 = plan["stop0"]
    if random_entry_ts is not None:
        pos = _locate_1m(m1, random_entry_ts)
        if pos is None:
            return None
        entry_ts = m1.index[pos]
        if _t(entry_ts) >= FLAT_ENTRY_CUTOFF:
            return None
        entry = float(m1.open.iloc[pos]) + d * slip
        manage_pos = pos
        # same planned risk/target distances, placed from the random fill
        stop0 = entry - d * planned_r
    else:
        entry = plan["entry"]
        entry_ts = plan["entry_ts"]
        manage_pos = plan["manage_pos"]

    if target_kind == "R1":
        target = entry + d * planned_r
    elif target_kind == "R3":
        target = entry + d * 3 * planned_r
    elif target_kind == "T40":
        tgt_pts = 8.0 if setup.inst == "MES" else 20.0
        target = entry + d * tgt_pts
    elif target_kind is None and scale:
        target = entry + d * planned_r  # 1R scale-out
    else:
        raise ValueError(target_kind)

    # 1m arrays from manage_pos
    idx = m1.index
    o = m1.open.to_numpy(float)
    h = m1.high.to_numpy(float)
    l = m1.low.to_numpy(float)
    c = m1.close.to_numpy(float)
    n = len(m1)

    # signal-bar close events for CLOSE stops: list of (close_ts, close_px)
    close_events = []
    if stop_style == "CLOSE" and day_sig is not None:
        for ts, row in day_sig.iterrows():
            ct = bar_end(ts, tf_min)
            if ct > setup.entry_ts or (setup.entry_mode == "next_open" and ct > entry_ts):
                close_events.append((ct, float(row.close)))
        close_events.sort(key=lambda x: x[0])

    def hit_stop(px_h, px_l, stop, direction):
        return (direction == 1 and px_l <= stop) or (direction == -1 and px_h >= stop)

    def hit_tgt(px_h, px_l, tgt, direction):
        return (direction == 1 and px_h >= tgt) or (direction == -1 and px_l <= tgt)

    def stop_fill_px(j, stop, direction, on_entry_bar):
        if on_entry_bar and setup.entry_mode == "next_open" and random_entry_ts is None:
            return stop - direction * slip
        # worse of open and stop + adverse slip
        if direction == 1:
            return min(o[j], stop) - slip
        return max(o[j], stop) + slip

    def time_exit_px(j, direction):
        return c[j] - direction * slip

    def mental_stop_at(close_ts, close_px):
        if d == 1:
            return close_px < setup.level
        return close_px > setup.level

    # SCALE path
    if scale:
        # two units share stop until 1R
        stop = stop0
        unit1 = None
        max_ext = entry  # favorable extreme
        j = manage_pos
        scaled = False
        be = entry
        trail_dist = planned_r
        last_reason = "time"
        exit_j = j
        runner_stop = stop
        ce_i = 0
        while j < n:
            ts = idx[j]
            if _t(ts) > TIME_EXIT:
                break
            on_entry = (j == manage_pos) and (setup.entry_mode == "next_open")
            # 1) hard / trail stop on this 1m bar (if HARD, or after scale for trail/BE which is a hard stop)
            active_hard = None
            if not scaled and stop_style == "HARD":
                active_hard = stop
            elif scaled:
                active_hard = runner_stop
            if active_hard is not None and hit_stop(h[j], l[j], active_hard, d):
                px = stop_fill_px(j, active_hard, d, on_entry and not scaled)
                if not scaled:
                    unit1 = unit2 = {"exit_time": ts, "exit": px, "reason": "stop"}
                    exit_j = j
                    last_reason = "stop"
                    break
                else:
                    unit2 = {"exit_time": ts, "exit": px, "reason": "trail_or_be"}
                    exit_j = j
                    last_reason = "trail_or_be"
                    break
            # 2) 1R target for unit 1 if not yet scaled
            if not scaled and hit_tgt(h[j], l[j], target, d):
                unit1 = {"exit_time": ts, "exit": target, "reason": "1R"}
                scaled = True
                runner_stop = be
                # update extreme including this bar after target (trail updates at close)
                if d == 1:
                    max_ext = max(max_ext, h[j])
                    runner_stop = max(be, max_ext - trail_dist)
                else:
                    max_ext = min(max_ext, l[j])
                    runner_stop = min(be, max_ext + trail_dist)
                # no same-bar runner stop after scale
            # 3) mental close-through at signal-bar closes that fall at the end of this 1m bar
            # A signal close at bar_end equals the next 1m start. The close is the close of the last 1m
            # inside the signal bar, i.e. the 1m bar starting at bar_end - 1 minute.
            if stop_style == "CLOSE":
                # check events whose close_ts is the end of this 1m bar (ts + 1min) or equal to ts+1min
                bar_close_ts = ts + pd.Timedelta(minutes=1)
                while ce_i < len(close_events) and close_events[ce_i][0] <= bar_close_ts:
                    cts, cpx = close_events[ce_i]
                    ce_i += 1
                    if cts < bar_close_ts - pd.Timedelta(seconds=1):
                        continue
                    if mental_stop_at(cts, cpx):
                        px = cpx - d * slip
                        if not scaled:
                            unit1 = unit2 = {"exit_time": ts, "exit": px, "reason": "close_through"}
                            exit_j = j
                            last_reason = "close_through"
                            break
                        else:
                            unit2 = {"exit_time": ts, "exit": px, "reason": "close_through"}
                            exit_j = j
                            last_reason = "close_through"
                            break
                if last_reason in ("close_through",) and (
                    (not scaled and unit1 is not None) or (scaled and "unit2" in locals() and unit2 is not None and unit2.get("reason") == "close_through")
                ):
                    # need to break outer if we just closed
                    if (not scaled) or (unit2.get("reason") == "close_through"):
                        if not scaled:
                            break
                        if unit2.get("reason") == "close_through":
                            break
            # 4) time exit on 15:59 bar
            if _t(ts) == TIME_EXIT:
                px = time_exit_px(j, d)
                if not scaled:
                    unit1 = unit2 = {"exit_time": ts, "exit": px, "reason": "time"}
                else:
                    unit2 = {"exit_time": ts, "exit": px, "reason": "time"}
                exit_j = j
                last_reason = "time"
                break
            # 5) update trail at close if already scaled
            if scaled:
                if d == 1:
                    max_ext = max(max_ext, h[j])
                    runner_stop = max(be, max_ext - trail_dist)
                else:
                    max_ext = min(max_ext, l[j])
                    runner_stop = min(be, max_ext + trail_dist)
            elif stop_style == "HARD":
                if d == 1:
                    max_ext = max(max_ext, h[j])
                else:
                    max_ext = min(max_ext, l[j])
            j += 1
        else:
            # fell off
            j = n - 1
            px = time_exit_px(j, d)
            if not scaled:
                unit1 = unit2 = {"exit_time": idx[j], "exit": px, "reason": "time"}
            else:
                if "unit2" not in locals() or unit2 is None:
                    unit2 = {"exit_time": idx[j], "exit": px, "reason": "time"}
            exit_j = j
            last_reason = "time"

        if "unit2" not in locals() or unit2 is None:
            # scaled but runner never assigned — flatten
            unit2 = {"exit_time": idx[exit_j], "exit": time_exit_px(exit_j, d), "reason": "time"}
        pts1 = d * (unit1["exit"] - entry)
        pts2 = d * (unit2["exit"] - entry)
        usd = (pts1 + pts2) * pv
        overshoot = 0.0
        if unit1["reason"] == "close_through":
            planned_loss = planned_r
            actual_loss = -pts1
            overshoot = max(0.0, actual_loss - planned_loss)
        return {
            "entry_time": entry_ts,
            "exit_time": unit2["exit_time"],
            "dir": d,
            "entry": entry,
            "exit": unit2["exit"],
            "exit_u1": unit1["exit"],
            "reason_u1": unit1["reason"],
            "reason_u2": unit2["reason"],
            "pts": pts1 + pts2,
            "pts_u1": pts1,
            "pts_u2": pts2,
            "stop_pts": planned_r,
            "target_pts": planned_r,
            "usd_gross_slip": usd,
            "n_units": 2,
            "reason": f"{unit1['reason']}+{unit2['reason']}",
            "mental_overshoot_pts": overshoot,
            "busy_until": unit2["exit_time"],
        }

    # Full-size 1-contract path
    stop = stop0
    j = manage_pos
    reason = "time"
    exit_px = None
    exit_ts = None
    ce_i = 0
    overshoot = 0.0
    while j < n:
        ts = idx[j]
        if _t(ts) > TIME_EXIT:
            break
        on_entry = (j == manage_pos) and (setup.entry_mode == "next_open")
        if stop_style == "HARD" and hit_stop(h[j], l[j], stop, d):
            exit_px = stop_fill_px(j, stop, d, on_entry)
            exit_ts = ts
            reason = "stop"
            break
        if target is not None and hit_tgt(h[j], l[j], target, d):
            exit_px = target
            exit_ts = ts
            reason = "target"
            break
        if stop_style == "CLOSE":
            bar_close_ts = ts + pd.Timedelta(minutes=1)
            fired = False
            while ce_i < len(close_events) and close_events[ce_i][0] <= bar_close_ts:
                cts, cpx = close_events[ce_i]
                ce_i += 1
                if cts < bar_close_ts - pd.Timedelta(seconds=1):
                    continue
                if mental_stop_at(cts, cpx):
                    exit_px = cpx - d * slip
                    exit_ts = ts
                    reason = "close_through"
                    actual_loss = -d * (exit_px - entry)
                    overshoot = max(0.0, actual_loss - planned_r)
                    fired = True
                    break
            if fired:
                break
        if _t(ts) == TIME_EXIT:
            exit_px = time_exit_px(j, d)
            exit_ts = ts
            reason = "time"
            break
        j += 1
    if exit_px is None:
        j = min(j, n - 1)
        exit_px = time_exit_px(j, d)
        exit_ts = idx[j]
        reason = "time"
    pts = d * (exit_px - entry)
    return {
        "entry_time": entry_ts,
        "exit_time": exit_ts,
        "dir": d,
        "entry": entry,
        "exit": exit_px,
        "pts": pts,
        "stop_pts": planned_r,
        "target_pts": (None if target is None else abs(target - entry)),
        "usd_gross_slip": pts * pv,
        "n_units": 1,
        "reason": reason,
        "mental_overshoot_pts": overshoot,
        "busy_until": exit_ts,
    }


def apply_session_trades(setups, m1, day_sig, tf_min, pv, slip, target_kind, stop_style, scale, kind_filter=None, rng=None, randomize=False):
    """Time-ordered fills, max 2, one position at a time."""
    trades = []
    busy_until = None
    for s in setups:
        if kind_filter is not None and s.kind != kind_filter:
            continue
        rand_ts = None
        if randomize:
            # official entry reference
            if s.entry_mode == "next_open":
                start = s.entry_ts
            else:
                start = s.entry_ts  # first 1m after close
            # 1m bars strictly after official entry bar and before 15:55
            mask_times = m1.index[(m1.index > start) & (np.array([_t(t) < FLAT_ENTRY_CUTOFF for t in m1.index]))]
            if len(mask_times) == 0:
                continue
            rand_ts = mask_times[int(rng.integers(0, len(mask_times)))]
        # skip if entry would fall while busy
        entry_ref = rand_ts if rand_ts is not None else (s.entry_ts if s.entry_mode == "next_open" else s.entry_ts)
        if busy_until is not None and entry_ref <= busy_until:
            continue
        tr = simulate_trade(
            m1, s, pv=pv, slip=slip, target_kind=("R1" if scale else target_kind),
            stop_style=stop_style, scale=scale, day_sig=day_sig, tf_min=tf_min,
            random_entry_ts=rand_ts,
        )
        if tr is None:
            continue
        tr["date"] = s.date
        tr["inst"] = s.inst
        tr["tf"] = s.tf
        tr["family"] = s.family
        tr["kind"] = s.kind
        tr["side"] = s.side
        tr["onh"] = s.onh
        tr["onl"] = s.onl
        tr["break_time"] = s.break_time
        tr["signal_time"] = s.signal_time
        tr["v_brk"] = s.v_brk
        tr["v_ret"] = s.v_ret
        tr["sig_o"] = s.sig_o
        tr["sig_h"] = s.sig_h
        tr["sig_l"] = s.sig_l
        tr["sig_c"] = s.sig_c
        tr["brk_o"] = s.brk_o
        tr["brk_h"] = s.brk_h
        tr["brk_l"] = s.brk_l
        tr["brk_c"] = s.brk_c
        tr["atr_b"] = s.atr_b
        tr["hard_stop_level"] = s.hard_stop_level
        trades.append(tr)
        busy_until = tr["busy_until"]
        if len(trades) >= MAX_FILLS:
            break
    return trades
