"""Video 4: order block + FVG limit entry. Frozen in PREREG_ADDENDUM_ORB5OB.md.

Most operational choices are our assumptions. Does not import or call Databento.
"""
from __future__ import annotations

import sys
from datetime import time as dtime

import pandas as pd

import orb5fvg_engine as V1
import orb5swp_engine as S

assert "databento" not in sys.modules, "Databento must not be imported"

TICK = V1.TICK
PV = V1.PV
MAX_FILLS = 2
EXPIRY_BARS = 30
TF_MIN = S.TF_MIN
FILL_CUTOFF = S.FILL_CUTOFF
K = S.K

TRIALS = [
    {"id": "ORB5OB_MES_5m_OB_SWING", "inst": "MES", "tf": "5m", "kind": "OB", "stop": "OB", "tgt": "SWING"},
    {"id": "ORB5OB_MNQ_5m_OB_SWING", "inst": "MNQ", "tf": "5m", "kind": "OB", "stop": "OB", "tgt": "SWING"},
    {"id": "ORB5OB_MES_5m_OB_2R", "inst": "MES", "tf": "5m", "kind": "OB", "stop": "OB", "tgt": "2R"},
    {"id": "ORB5OB_MNQ_5m_OB_2R", "inst": "MNQ", "tf": "5m", "kind": "OB", "stop": "OB", "tgt": "2R"},
    {"id": "ORB5OB_MES_5m_NOOB_SWING", "inst": "MES", "tf": "5m", "kind": "NOOB", "stop": "C1", "tgt": "SWING"},
    {"id": "ORB5OB_MNQ_5m_NOOB_SWING", "inst": "MNQ", "tf": "5m", "kind": "NOOB", "stop": "C1", "tgt": "SWING"},
]
assert len(TRIALS) == 6

EXPLORATORY = [
    {"id": "ORB5OB_MES_5m_OB_C1_SWING", "inst": "MES", "tf": "5m", "kind": "OB", "stop": "C1", "tgt": "SWING"},
    {"id": "ORB5OB_MNQ_5m_OB_C1_SWING", "inst": "MNQ", "tf": "5m", "kind": "OB", "stop": "C1", "tgt": "SWING"},
    {"id": "ORB5OB_MES_1m_OB_SWING", "inst": "MES", "tf": "1m", "kind": "OB", "stop": "OB", "tgt": "SWING"},
    {"id": "ORB5OB_MNQ_1m_OB_SWING", "inst": "MNQ", "tf": "1m", "kind": "OB", "stop": "OB", "tgt": "SWING"},
]


def _clock_ok(times, a, b) -> bool:
    minutes = int(round((times[b] - times[a]).total_seconds() / 60.0))
    return minutes == int(round((b - a) * ((times[1] - times[0]).total_seconds() / 60.0))) if b > a and len(times) > 1 else False


def _adjacent_run(times, i_from, i_to) -> bool:
    """Bars i_from..i_to inclusive are pairwise clock-consecutive by the series step."""
    if i_from < 0:
        return False
    for i in range(i_from, i_to):
        if (times[i + 1] - times[i]) != (times[1] - times[0]) and i + 1 < len(times):
            # use exact one-bar step from first two bars if regular, else require constant median step
            pass
    # Require each successive pair to be exactly one expected bar length.
    if i_to <= i_from:
        return True
    step = times[1] - times[0] if len(times) > 1 else pd.Timedelta(minutes=5)
    for i in range(i_from, i_to):
        if times[i + 1] - times[i] != step:
            return False
    return True


def all_pivots(h, l) -> list:
    """All confirmed pivots on this session: (confirm, pivot, typ, price)."""
    n = len(h)
    out = []
    for i in range(n):
        for typ, p, price in S.confirm_pivots_at(h, l, i):
            out.append((i, p, typ, price))
    return out


def most_recent_swing_above_or_below(pivots, typ, entry, confirm_le):
    """Most recent confirmed swing of typ with price on the target side of entry."""
    best = None
    for conf, p, t, price in pivots:
        if t != typ or conf > confirm_le:
            continue
        if typ == "H" and not (price > entry + 1e-12):
            continue
        if typ == "L" and not (price < entry - 1e-12):
            continue
        if best is None or p > best[1]:
            best = (conf, p, t, price)
    return best


def collect_setups(day_sig: pd.DataFrame, kind: str, stop_kind: str, tgt_kind: str, inst: str, slip: float) -> list[dict]:
    n = len(day_sig)
    if n < 6:
        return []
    o, h, l, c = day_sig.open.values, day_sig.high.values, day_sig.low.values, day_sig.close.values
    times = day_sig.index
    step = times[1] - times[0]
    pivots = all_pivots(h, l)
    out = []
    for i3 in range(2, n):
        i1, i2 = i3 - 2, i3 - 1
        if (times[i2] - times[i1] != step) or (times[i3] - times[i2] != step):
            continue
        # long FVG
        if l[i3] > h[i1] + 1e-12:
            d = 1
            level = float(h[i1])
            ok_ob = True
            ob_lo = ob_hi = None
            if kind == "OB":
                b0 = i1 - 3
                if b0 < 0 or not all(times[b0 + j + 1] - times[b0 + j] == step for j in range(3)):
                    ok_ob = False
                else:
                    downs = all(c[b0 + j] < o[b0 + j] - 1e-12 for j in range(3))
                    ob_hi = float(max(h[b0:b0 + 3]))
                    ob_lo = float(min(l[b0:b0 + 3]))
                    inside = (ob_lo - 1e-12) <= level <= (ob_hi + 1e-12)
                    ok_ob = bool(downs and inside)
            if ok_ob:
                if kind == "NOOB" or stop_kind == "C1":
                    stop = float(l[i1]) - TICK
                else:
                    stop = float(ob_lo) - TICK
                entry = level + d * slip
                plan = _plan_target(d, entry, stop, tgt_kind, inst, slip, pivots, i3, "H")
                if plan is not None:
                    out.append({"d": d, "i3": i3, "c3_time": times[i3], "level": level, "stop": stop, "plan": plan, "ob_lo": ob_lo, "ob_hi": ob_hi})
        # short FVG
        if h[i3] < l[i1] - 1e-12:
            d = -1
            level = float(l[i1])
            ok_ob = True
            ob_lo = ob_hi = None
            if kind == "OB":
                b0 = i1 - 3
                if b0 < 0 or not all(times[b0 + j + 1] - times[b0 + j] == step for j in range(3)):
                    ok_ob = False
                else:
                    ups = all(c[b0 + j] > o[b0 + j] + 1e-12 for j in range(3))
                    ob_hi = float(max(h[b0:b0 + 3]))
                    ob_lo = float(min(l[b0:b0 + 3]))
                    inside = (ob_lo - 1e-12) <= level <= (ob_hi + 1e-12)
                    ok_ob = bool(ups and inside)
            if ok_ob:
                if kind == "NOOB" or stop_kind == "C1":
                    stop = float(h[i1]) + TICK
                else:
                    stop = float(ob_hi) + TICK
                entry = level + d * slip
                plan = _plan_target(d, entry, stop, tgt_kind, inst, slip, pivots, i3, "L")
                if plan is not None:
                    out.append({"d": d, "i3": i3, "c3_time": times[i3], "level": level, "stop": stop, "plan": plan, "ob_lo": ob_lo, "ob_hi": ob_hi})
    out.sort(key=lambda s: s["i3"])
    return out


def _plan_target(d, entry, stop, tgt_kind, inst, slip, pivots, confirm_le, typ):
    base = V1.plan_from_entry(entry, stop, d, 1, inst, slip)
    if base is None:
        return None
    r_pts = base["risk_pts"]
    if tgt_kind == "2R":
        target = entry + d * (2 * r_pts)
        base["target"] = float(target)
        base["tgt_kind"] = "2R"
        return base
    if tgt_kind == "SWING":
        sw = most_recent_swing_above_or_below(pivots, typ, entry, confirm_le)
        if sw is None:
            return None
        tgt_dist = d * (sw[3] - entry)
        if tgt_dist + 1e-12 < r_pts:
            return None
        base["target"] = float(sw[3])
        base["tgt_kind"] = "SWING"
        base["swing_price"] = float(sw[3])
        return base
    raise ValueError(tgt_kind)


def setups_to_trades(day_sig, day_fill, inst, setups, slip, tf: str, entry_kind: str) -> list[dict]:
    minutes = TF_MIN[tf]
    trades = []
    busy_until_time = None
    armed = False
    for setup in setups:
        if len(trades) >= MAX_FILLS:
            break
        # do not replace a working limit; if a prior setup is still working (not yet expired and not filled), skip later
        first_watch = S._bar_end(setup["c3_time"], minutes)
        if busy_until_time is not None and first_watch < busy_until_time:
            first_watch_eff = max(first_watch, busy_until_time)
        else:
            first_watch_eff = first_watch
        expire = first_watch + pd.Timedelta(minutes=minutes * EXPIRY_BARS)
        plan = setup["plan"]
        fill = S.try_limit(
            day_fill, first_watch_eff, expire, plan["d"], setup["level"], setup["stop"],
            1, inst, slip,  # r_mult unused inside try_limit except plan_from_entry; we'll override plan
        )
        # try_limit recomputes plan at 1R. We must fill with our plan target instead.
        # Re-run manage if touch found: implement via a thin wrapper below if fill exists.
        fill = _try_limit_with_plan(day_fill, first_watch_eff, expire, setup, slip, inst)
        if fill is None:
            continue
        rec = V1._trade_record(
            day_fill, inst, None, fill["plan"], fill["entry_time"], fill["exit_time"],
            fill["exit"], fill["reason"], entry_kind, 1 if setup["plan"]["tgt_kind"] == "SWING" else 2,
            "OB" if setup.get("ob_lo") is not None else "C1", "RTH",
        )
        rec.update({
            "c3_time": setup["c3_time"],
            "level": setup["level"],
            "ob_lo": setup.get("ob_lo"),
            "ob_hi": setup.get("ob_hi"),
            "tgt_kind": setup["plan"]["tgt_kind"],
            "dir": setup["d"],
        })
        trades.append(rec)
        busy_until_time = pd.Timestamp(fill["exit_time"]) + pd.Timedelta(minutes=1)
    return trades


def _try_limit_with_plan(day_fill, first_watch_time, expire_time, setup, slip, inst):
    d = setup["d"]
    level = setup["level"]
    stop = setup["stop"]
    plan = setup["plan"]
    o, h, l, c = day_fill.open.values, day_fill.high.values, day_fill.low.values, day_fill.close.values
    times = day_fill.index
    tm = times.time
    n = len(day_fill)
    i0 = S._watch_index(day_fill, first_watch_time)
    for i in range(i0, n):
        if times[i] >= expire_time or tm[i] >= FILL_CUTOFF:
            return None
        stopped = (d == 1 and l[i] <= stop + 1e-12) or (d == -1 and h[i] >= stop - 1e-12)
        touched = (l[i] <= level + 1e-12) and (h[i] >= level - 1e-12)
        if stopped:
            return None
        if not touched:
            continue
        if (d == 1 and o[i] <= stop + 1e-12) or (d == -1 and o[i] >= stop - 1e-12):
            return None
        # planned fill already in plan (limit + slip)
        exitp, reason, j = V1.manage_trade(
            day_fill, d, plan["entry"], plan["stop"], plan["target"], slip,
            manage_from=i, entry_bar_i=i,
        )
        return {"plan": plan, "entry_time": times[i], "exit_time": day_fill.index[j], "exit": exitp, "reason": reason}
    return None


def simulate_day(day_sig, day_fill, cfg, slip) -> list[dict]:
    setups = collect_setups(day_sig, cfg["kind"], cfg["stop"], cfg["tgt"], cfg["inst"], slip)
    kind = "OB" if cfg["kind"] == "OB" else "NOOB"
    return setups_to_trades(day_sig, day_fill, cfg["inst"], setups, slip, cfg["tf"], kind)


def run_trial(sig_df: pd.DataFrame, fill_df: pd.DataFrame, cfg: dict, slip_ticks: int = 1) -> pd.DataFrame:
    slip = TICK * slip_ticks
    rows = []
    sig_groups = dict(tuple(sig_df.groupby("date", sort=True)))
    fill_groups = dict(tuple(fill_df.groupby("date", sort=True)))
    for dt, day_sig in sig_groups.items():
        day_fill = fill_groups.get(dt)
        if day_fill is None or len(day_sig) < 6 or len(day_fill) < 6:
            continue
        for tr in simulate_day(day_sig, day_fill, cfg, slip):
            tr["date"] = dt
            tr["trial"] = cfg["id"]
            tr["inst"] = cfg["inst"]
            rows.append(tr)
    return pd.DataFrame(rows)
