"""Video 3: sweep, structure break, retest. Rules frozen in PREREG_ADDENDUM_ORB5SWP.md.

All operational choices are our assumptions. Does not import or call Databento.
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
FLAT = V1.FLAT
OR_END = V1.OR_END  # 09:35, used only for RND earliest bar
FILL_CUTOFF = dtime(15, 55)
SEED = V1.SEED
K = 3
MAX_FILLS = 2
EXPIRY_BARS = 30

TRIALS = [
    {"id": "ORB5SWP_MES_5m_SWP_3R", "inst": "MES", "tf": "5m", "kind": "SWP", "R": 3},
    {"id": "ORB5SWP_MNQ_5m_SWP_3R", "inst": "MNQ", "tf": "5m", "kind": "SWP", "R": 3},
    {"id": "ORB5SWP_MES_5m_SWP_2R", "inst": "MES", "tf": "5m", "kind": "SWP", "R": 2},
    {"id": "ORB5SWP_MNQ_5m_SWP_2R", "inst": "MNQ", "tf": "5m", "kind": "SWP", "R": 2},
    {"id": "ORB5SWP_MES_5m_NOSWEEP_3R", "inst": "MES", "tf": "5m", "kind": "NOSWEEP", "R": 3},
    {"id": "ORB5SWP_MNQ_5m_NOSWEEP_3R", "inst": "MNQ", "tf": "5m", "kind": "NOSWEEP", "R": 3},
    {"id": "ORB5SWP_MES_5m_RND_3R", "inst": "MES", "tf": "5m", "kind": "RND", "R": 3},
    {"id": "ORB5SWP_MNQ_5m_RND_3R", "inst": "MNQ", "tf": "5m", "kind": "RND", "R": 3},
]
assert len(TRIALS) == 8

EXPLORATORY = [
    {"id": "ORB5SWP_MES_1m_SWP_3R", "inst": "MES", "tf": "1m", "kind": "SWP", "R": 3},
    {"id": "ORB5SWP_MNQ_1m_SWP_3R", "inst": "MNQ", "tf": "1m", "kind": "SWP", "R": 3},
]

TF_MIN = {"1m": 1, "5m": 5}


def confirm_pivots_at(h, l, i, k=K):
    """If bar i confirms a pivot at i-k, return ('H'|'L', pivot_idx, price) or None.

    Known only at i = pivot + k. No lookahead.
    """
    p = i - k
    if p - k < 0:
        return []
    out = []
    # swing high: strictly greater than all 6 neighbors
    if all(h[p] > h[p - j] and h[p] > h[p + j] for j in range(1, k + 1)):
        out.append(("H", p, float(h[p])))
    if all(l[p] < l[p - j] and l[p] < l[p + j] for j in range(1, k + 1)):
        out.append(("L", p, float(l[p])))
    return out


def latest_before(pivots, typ, before_idx, confirm_le):
    """Most recent (latest pivot) of typ with pivot < before_idx and confirm <= confirm_le."""
    best = None
    for conf, p, t, price in pivots:
        if t == typ and p < before_idx and conf <= confirm_le:
            if best is None or p > best[1]:
                best = (conf, p, t, price)
    return best


def latest_confirmed(pivots, typ, confirm_le):
    best = None
    for conf, p, t, price in pivots:
        if t == typ and conf <= confirm_le:
            if best is None or p > best[1]:
                best = (conf, p, t, price)
    return best


def _watch_index(day_fill, start_time):
    times = day_fill.index
    i = int(times.searchsorted(start_time))
    return i


def try_limit(
    day_fill: pd.DataFrame,
    first_watch_time,
    expire_time,
    d: int,
    level: float,
    stop: float,
    r_mult: int,
    inst: str,
    slip: float,
) -> dict | None:
    """First touch of level on fill bars, stop-first if both; cancel if stop tagged first."""
    if first_watch_time is None:
        return None
    o, h, l, c = day_fill.open.values, day_fill.high.values, day_fill.low.values, day_fill.close.values
    times = day_fill.index
    tm = times.time
    n = len(day_fill)
    i0 = _watch_index(day_fill, first_watch_time)
    for i in range(i0, n):
        if times[i] >= expire_time or tm[i] >= FILL_CUTOFF:
            return None
        stopped = (d == 1 and l[i] <= stop + 1e-12) or (d == -1 and h[i] >= stop - 1e-12)
        touched = (l[i] <= level + 1e-12) and (h[i] >= level - 1e-12)
        if stopped and (not touched):
            return None
        if stopped and touched:
            # stop first: no fill
            return None
        if not touched:
            continue
        if (d == 1 and o[i] <= stop + 1e-12) or (d == -1 and o[i] >= stop - 1e-12):
            return None
        entry = float(level + d * slip)
        plan = V1.plan_from_entry(entry, stop, d, r_mult, inst, slip)
        if plan is None:
            return None
        exitp, reason, j = V1.manage_trade(
            day_fill, d, plan["entry"], plan["stop"], plan["target"], slip,
            manage_from=i, entry_bar_i=i,
        )
        return {
            "plan": plan,
            "entry_time": times[i],
            "exit_time": day_fill.index[j],
            "exit": exitp,
            "reason": reason,
            "entry_i": i,
            "exit_i": j,
        }
    return None


def _bar_end(ts, minutes: int):
    return ts + pd.Timedelta(minutes=minutes)


def collect_swp_setups(day_sig: pd.DataFrame, kind: str) -> list[dict]:
    """Walk the signal timeframe and return armed setups in clock order (no fills)."""
    n = len(day_sig)
    if n < 2 * K + 1:
        return []
    h, l, c = day_sig.high.values, day_sig.low.values, day_sig.close.values
    times = day_sig.index
    pivots = []  # (confirm, pivot, typ, price)
    pending = None  # unarmed SWP or None
    used_sh = set()  # for NOSWEEP, SH/SL pivot indexes already used as break levels
    armed = []

    def add_pivot(i):
        for typ, p, price in confirm_pivots_at(h, l, i):
            pivots.append((i, p, typ, price))

    for i in range(n):
        add_pivot(i)
        if kind == "SWP":
            if pending is None:
                # long sweep of most recent confirmed SL
                sl = latest_confirmed(pivots, "L", i)
                if sl is not None and (l[i] < sl[3] - 1e-12) and (c[i] > sl[3] + 1e-12):
                    pending = {"d": 1, "sweep_i": i, "sweep_time": times[i], "sweep_ext": float(l[i]), "swept": sl}
                else:
                    sh = latest_confirmed(pivots, "H", i)
                    if sh is not None and (h[i] > sh[3] + 1e-12) and (c[i] < sh[3] - 1e-12):
                        pending = {"d": -1, "sweep_i": i, "sweep_time": times[i], "sweep_ext": float(h[i]), "swept": sh}
            else:
                # look for BOS after the sweep bar
                if i <= pending["sweep_i"]:
                    continue
                if pending["d"] == 1:
                    sh = latest_before(pivots, "H", pending["sweep_i"], i)
                    if sh is not None and c[i] > sh[3] + 1e-12:
                        pending["break_level"] = sh[3]
                        pending["break_i"] = i
                        pending["break_time"] = times[i]
                        pending["opp"] = sh
                        armed.append(pending)
                        pending = None
                else:
                    sl = latest_before(pivots, "L", pending["sweep_i"], i)
                    if sl is not None and c[i] < sl[3] - 1e-12:
                        pending["break_level"] = sl[3]
                        pending["break_i"] = i
                        pending["break_time"] = times[i]
                        pending["opp"] = sl
                        armed.append(pending)
                        pending = None
                # a newer sweep can replace an unarmed pending if this bar also sweeps
                if pending is not None:
                    sl = latest_confirmed(pivots, "L", i)
                    if sl is not None and (l[i] < sl[3] - 1e-12) and (c[i] > sl[3] + 1e-12):
                        pending = {"d": 1, "sweep_i": i, "sweep_time": times[i], "sweep_ext": float(l[i]), "swept": sl}
                    else:
                        sh = latest_confirmed(pivots, "H", i)
                        if sh is not None and (h[i] > sh[3] + 1e-12) and (c[i] < sh[3] - 1e-12):
                            pending = {"d": -1, "sweep_i": i, "sweep_time": times[i], "sweep_ext": float(h[i]), "swept": sh}
        elif kind == "NOSWEEP":
            sh = latest_confirmed(pivots, "H", i)
            sl = latest_confirmed(pivots, "L", i)
            if sh is not None and sh[1] not in used_sh and c[i] > sh[3] + 1e-12 and sl is not None:
                used_sh.add(sh[1])
                armed.append({
                    "d": 1,
                    "sweep_i": None,
                    "sweep_time": None,
                    "sweep_ext": sl[3],  # stop basis = opposite swing
                    "break_level": sh[3],
                    "break_i": i,
                    "break_time": times[i],
                    "swept": sl,
                    "opp": sh,
                    "nosweep": True,
                })
            elif sl is not None and sl[1] not in used_sh and c[i] < sl[3] - 1e-12 and sh is not None:
                used_sh.add(sl[1])
                armed.append({
                    "d": -1,
                    "sweep_i": None,
                    "sweep_time": None,
                    "sweep_ext": sh[3],
                    "break_level": sl[3],
                    "break_i": i,
                    "break_time": times[i],
                    "swept": sh,
                    "opp": sl,
                    "nosweep": True,
                })
        else:
            raise ValueError(kind)
    return armed


def setups_to_trades(day_sig, day_fill, inst, setups, r_mult, slip, tf: str) -> list[dict]:
    minutes = TF_MIN[tf]
    trades = []
    busy_until_time = None
    for setup in setups:
        if len(trades) >= MAX_FILLS:
            break
        d = setup["d"]
        level = float(setup["break_level"])
        if setup.get("nosweep"):
            stop = setup["sweep_ext"] - d * TICK
        else:
            stop = setup["sweep_ext"] - d * TICK
        first_watch = _bar_end(setup["break_time"], minutes)
        if busy_until_time is not None and first_watch < busy_until_time:
            # one position at a time: cannot arm while still in a trade
            # if the previous trade is still open, skip until after exit; if first_watch is during the trade, wait?
            # Frozen: work setups in order; if first_watch is before prior exit, start watching at prior exit time (same expiry from original first_watch).
            first_watch_eff = max(first_watch, busy_until_time)
        else:
            first_watch_eff = first_watch
        expire = first_watch + pd.Timedelta(minutes=minutes * EXPIRY_BARS)
        fill = try_limit(day_fill, first_watch_eff, expire, d, level, stop, r_mult, inst, slip)
        if fill is None:
            continue
        plan = fill["plan"]
        rec = V1._trade_record(
            day_fill, inst, None, plan, fill["entry_time"], fill["exit_time"],
            fill["exit"], fill["reason"], "LMT", r_mult, "C1" if setup.get("nosweep") else "SWP",
            "RTH",
        )
        rec.update({
            "break_time": setup["break_time"],
            "break_level": level,
            "sweep_time": setup.get("sweep_time"),
            "sweep_ext": setup["sweep_ext"],
            "dir": d,
        })
        trades.append(rec)
        busy_until_time = pd.Timestamp(fill["exit_time"])
        # exit_time is a bar start; position is flat after that bar, so next watch can start at the next bar
        busy_until_time = busy_until_time + pd.Timedelta(minutes=1)
    return trades


def simulate_swp(day_sig, day_fill, inst, r_mult, slip, tf) -> list[dict]:
    setups = collect_swp_setups(day_sig, "SWP")
    return setups_to_trades(day_sig, day_fill, inst, setups, r_mult, slip, tf)


def simulate_nosweep(day_sig, day_fill, inst, r_mult, slip, tf) -> list[dict]:
    setups = collect_swp_setups(day_sig, "NOSWEEP")
    return setups_to_trades(day_sig, day_fill, inst, setups, r_mult, slip, tf)


def official_filled_plans(day_sig, day_fill, inst, slip, tf="5m", r_mult=3) -> list[dict]:
    trades = simulate_swp(day_sig, day_fill, inst, r_mult, slip, tf)
    return trades


def _session_rng(inst: str, dt, k: int) -> np.random.Generator:
    key = f"{SEED}|V3|{inst}|5m|{pd.Timestamp(dt).date().isoformat()}|{k}"
    seed_int = int(hashlib.sha256(key.encode()).hexdigest()[:16], 16)
    return np.random.default_rng(seed_int)


def simulate_rnd(day_sig, day_fill, inst, slip) -> list[dict]:
    official = official_filled_plans(day_sig, day_fill, inst, slip, "5m", 3)
    if not official:
        return []
    tm = day_fill.index.time
    last = V1._flat_index(day_fill)
    eligible = [
        k for k, t in enumerate(tm)
        if (t >= OR_END) and (t < FILL_CUTOFF) and k < last and k < len(day_fill)
    ]
    if not eligible:
        return []
    trades = []
    busy_until_i = -1
    dt = day_fill.index[0]
    for k, src in enumerate(official[:MAX_FILLS]):
        rng = _session_rng(inst, dt, k)
        # second trade cannot start during the first
        pool = [i for i in eligible if i > busy_until_i]
        if not pool:
            continue
        i = int(pool[int(rng.integers(0, len(pool)))])
        d = int(src["dir"])
        r_pts = float(src["risk_pts"])
        entry = float(day_fill.open.values[i] + d * slip)
        stop = entry - d * r_pts
        plan = V1.plan_from_entry(entry, stop, d, 3, inst, slip)
        if plan is None:
            continue
        exitp, reason, j = V1.manage_trade(
            day_fill, d, plan["entry"], plan["stop"], plan["target"], slip,
            manage_from=i, entry_bar_i=i,
        )
        rec = V1._trade_record(
            day_fill, inst, None, plan, day_fill.index[i], day_fill.index[j],
            exitp, reason, "RND", 3, "SWP", "RTH",
        )
        rec["dir"] = d
        rec["matched_entry_time"] = src["entry_time"]
        rec["primary_risk_pts"] = r_pts
        trades.append(rec)
        busy_until_i = j
    return trades


def simulate_day(day_sig, day_fill, cfg, slip) -> list[dict]:
    inst = cfg["inst"]
    kind = cfg["kind"]
    tf = cfg["tf"]
    r_mult = cfg["R"]
    if kind == "SWP":
        return simulate_swp(day_sig, day_fill, inst, r_mult, slip, tf)
    if kind == "NOSWEEP":
        return simulate_nosweep(day_sig, day_fill, inst, r_mult, slip, tf)
    if kind == "RND":
        return simulate_rnd(day_sig, day_fill, inst, slip)
    raise ValueError(kind)


def run_trial(sig_df: pd.DataFrame, fill_df: pd.DataFrame, cfg: dict, slip_ticks: int = 1) -> pd.DataFrame:
    slip = TICK * slip_ticks
    rows = []
    sig_groups = dict(tuple(sig_df.groupby("date", sort=True)))
    fill_groups = dict(tuple(fill_df.groupby("date", sort=True)))
    for dt, day_sig in sig_groups.items():
        day_fill = fill_groups.get(dt)
        if day_fill is None or len(day_sig) < 2 * K + 1 or len(day_fill) < 6:
            continue
        for tr in simulate_day(day_sig, day_fill, cfg, slip):
            tr["date"] = dt
            tr["trial"] = cfg["id"]
            tr["inst"] = cfg["inst"]
            rows.append(tr)
    return pd.DataFrame(rows)
