"""BOS leg Fixed-Range Volume Profile POC pullback engine.

Rules frozen in PREREG_ADDENDUM_POC.md.
Every operational choice not stated in Facebook reel 1779474144182202 is our assumption.
Testing on MES/MNQ is a SUBSTITUTE test.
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

TICK = 0.25
PV = {"MES": 5.0, "MNQ": 2.0}
MAX_RISK = 150.0
FLAT = dtime(15, 55)
FILL_CUTOFF = dtime(15, 55)
SEED = 20261121
K = 3
TF_MIN = {"5m": 5, "15m": 15}

TRIALS = [
    {"id": "POC_MES_5m_HL", "inst": "MES", "tf": "5m", "stop_kind": "HL", "kind": "POC"},
    {"id": "POC_MNQ_5m_HL", "inst": "MNQ", "tf": "5m", "stop_kind": "HL", "kind": "POC"},
    {"id": "POC_MES_15m_HL", "inst": "MES", "tf": "15m", "stop_kind": "HL", "kind": "POC"},
    {"id": "POC_MNQ_15m_HL", "inst": "MNQ", "tf": "15m", "stop_kind": "HL", "kind": "POC"},
    {"id": "POC_MES_5m_PB", "inst": "MES", "tf": "5m", "stop_kind": "PB", "kind": "POC"},
    {"id": "POC_MNQ_5m_PB", "inst": "MNQ", "tf": "5m", "stop_kind": "PB", "kind": "POC"},
    {"id": "POC_MES_15m_PB", "inst": "MES", "tf": "15m", "stop_kind": "PB", "kind": "POC"},
    {"id": "POC_MNQ_15m_PB", "inst": "MNQ", "tf": "15m", "stop_kind": "PB", "kind": "POC"},
]
assert len(TRIALS) == 8

CONTROLS = [
    {"id": f"{t['id']}_RND", "inst": t["inst"], "tf": t["tf"], "stop_kind": t["stop_kind"], "kind": "RND", "parent_id": t["id"]}
    for t in TRIALS
]
assert len(CONTROLS) == 8


def confirm_pivots_at(h: np.ndarray, l: np.ndarray, i: int, k: int = K) -> list[tuple[str, int, float]]:
    """Return pivots confirmed at bar i (pivot at p = i - k). Zero look-ahead."""
    p = i - k
    if p - k < 0:
        return []
    out = []
    if all(h[p] > h[p - j] and h[p] > h[p + j] for j in range(1, k + 1)):
        out.append(("H", p, float(h[p])))
    if all(l[p] < l[p - j] and l[p] < l[p + j] for j in range(1, k + 1)):
        out.append(("L", p, float(l[p])))
    return out


def latest_pivot_before(pivots: list[tuple[int, int, str, float]], typ: str, before_idx: int) -> tuple[int, int, str, float] | None:
    best = None
    for conf, p, t, price in pivots:
        if t == typ and p < before_idx:
            if best is None or p > best[1]:
                best = (conf, p, t, price)
    return best


def compute_poc_1m(l_1m: np.ndarray, h_1m: np.ndarray, v_1m: np.ndarray, leg_low: float, leg_high: float) -> float | None:
    """Fixed-range volume profile POC over 1m bars in a leg.

    Each 1m bar's volume is distributed uniformly across integer tick bins
    from round(low/0.25) to round(high/0.25) inclusive.
    Tie-breaker: closest to leg midpoint, then lower tick.
    """
    if len(v_1m) == 0:
        return None
    total_v = float(np.sum(v_1m))
    if not np.isfinite(total_v) or total_v <= 0.0:
        return None

    k_lows = np.rint(l_1m / TICK).astype(np.int64)
    k_highs = np.rint(h_1m / TICK).astype(np.int64)
    k_min = int(k_lows.min())
    k_max = int(k_highs.max())
    if k_max < k_min:
        return None

    bins = np.zeros(k_max - k_min + 1, dtype=np.float64)
    for kl, kh, vol in zip(k_lows, k_highs, v_1m):
        if vol <= 0:
            continue
        if kh < kl:
            kl, kh = kh, kl
        cnt = kh - kl + 1
        bins[kl - k_min : kh - k_min + 1] += float(vol) / float(cnt)

    max_v = float(bins.max())
    if max_v <= 0.0:
        return None
    # Allow tiny float tolerance for exact ties
    candidates = np.where(bins >= max_v - 1e-12 * max(1.0, max_v))[0] + k_min
    if len(candidates) == 1:
        return float(candidates[0] * TICK)
    mid = 0.5 * (leg_low + leg_high)
    best_k = min(candidates, key=lambda k: (abs(k * TICK - mid), int(k)))
    return float(best_k * TICK)


def collect_poc_setups(day_sig: pd.DataFrame, day_1m: pd.DataFrame, tf: str) -> list[dict]:
    """Identify valid BOS-leg POC pullback setups on signal TF, zero look-ahead."""
    n = len(day_sig)
    if n < 2 * K + 1 or len(day_1m) == 0:
        return []
    minutes = TF_MIN[tf]
    tf_delta = pd.Timedelta(minutes=minutes)

    h = day_sig.high.values
    l = day_sig.low.values
    c = day_sig.close.values
    times = day_sig.index

    times_1m = day_1m.index
    l_1m = day_1m.low.values
    h_1m = day_1m.high.values
    v_1m = day_1m.volume.values

    pivots: list[tuple[int, int, str, float]] = []
    setups: list[dict] = []

    for i in range(n):
        new_pivs = confirm_pivots_at(h, l, i, K)
        for typ, p, price in new_pivs:
            pivots.append((i, p, typ, price))

        first_watch = times[i] + tf_delta

        for typ, p_end, end_price in new_pivs:
            if typ == "H":
                # Bullish BOS leg: SL_prev -> SH_prev -> HL -> (BOS) -> HH
                hh_idx, hh_price = p_end, end_price
                hl = latest_pivot_before(pivots, "L", hh_idx)
                if hl is None:
                    continue
                _, hl_idx, _, hl_price = hl
                sh1 = latest_pivot_before(pivots, "H", hl_idx)
                if sh1 is None:
                    continue
                _, sh1_idx, _, sh1_price = sh1
                sl1 = latest_pivot_before(pivots, "L", sh1_idx)
                if sl1 is None:
                    continue
                _, sl1_idx, _, sl1_price = sl1

                # Uptrend: higher low & higher high
                if not (hl_price > sl1_price + 1e-12 and hh_price > sh1_price + 1e-12):
                    continue

                # BOS: first signal bar in (hl_idx, hh_idx] closing > sh1_price
                i_bos = None
                for b in range(hl_idx + 1, hh_idx + 1):
                    if c[b] > sh1_price + 1e-12:
                        i_bos = b
                        break
                if i_bos is None:
                    continue

                # Structure intact through confirmation end: no bar after hl_idx breaks below HL
                # Check 1m bars in [times[hl_idx] + tf_delta, first_watch)
                s_chk = int(times_1m.searchsorted(times[hl_idx] + tf_delta, side="left"))
                e_chk = int(times_1m.searchsorted(first_watch, side="left"))
                if s_chk < e_chk and l_1m[s_chk:e_chk].min() <= hl_price - TICK + 1e-12:
                    continue

                # Volume profile over leg [times[hl_idx], times[hh_idx] + tf_delta)
                t_leg_start = times[hl_idx]
                t_leg_end = times[hh_idx] + tf_delta
                s_vp = int(times_1m.searchsorted(t_leg_start, side="left"))
                e_vp = int(times_1m.searchsorted(t_leg_end, side="left"))
                poc = compute_poc_1m(l_1m[s_vp:e_vp], h_1m[s_vp:e_vp], v_1m[s_vp:e_vp], hl_price, hh_price)
                if poc is None:
                    continue

                t_bos = times[i_bos]
                bos_1m_idx = int(times_1m.searchsorted(t_bos, side="left"))
                fw_1m_idx = int(times_1m.searchsorted(first_watch, side="left"))
                setups.append({
                    "d": 1,
                    "hl_idx": hl_idx,
                    "hh_idx": hh_idx,
                    "sh1_idx": sh1_idx,
                    "sl1_idx": sl1_idx,
                    "hl_price": hl_price,
                    "hh_price": hh_price,
                    "sh1_price": sh1_price,
                    "sl1_price": sl1_price,
                    "inval_level": hl_price,
                    "target_level": hh_price,
                    "poc": poc,
                    "t_bos": t_bos,
                    "bos_1m_idx": bos_1m_idx,
                    "confirm_sig_idx": i,
                    "first_watch": first_watch,
                    "fw_1m_idx": fw_1m_idx,
                    "leg_start": t_leg_start,
                    "leg_end": t_leg_end,
                })

            else:
                # Bearish BOS leg: SH_prev -> SL_prev -> LH -> (BOS) -> LL
                ll_idx, ll_price = p_end, end_price
                lh = latest_pivot_before(pivots, "H", ll_idx)
                if lh is None:
                    continue
                _, lh_idx, _, lh_price = lh
                sl1 = latest_pivot_before(pivots, "L", lh_idx)
                if sl1 is None:
                    continue
                _, sl1_idx, _, sl1_price = sl1
                sh1 = latest_pivot_before(pivots, "H", sl1_idx)
                if sh1 is None:
                    continue
                _, sh1_idx, _, sh1_price = sh1

                # Downtrend: lower high & lower low
                if not (lh_price < sh1_price - 1e-12 and ll_price < sl1_price - 1e-12):
                    continue

                # BOS: first signal bar in (lh_idx, ll_idx] closing < sl1_price
                i_bos = None
                for b in range(lh_idx + 1, ll_idx + 1):
                    if c[b] < sl1_price - 1e-12:
                        i_bos = b
                        break
                if i_bos is None:
                    continue

                # Structure intact through confirmation end
                s_chk = int(times_1m.searchsorted(times[lh_idx] + tf_delta, side="left"))
                e_chk = int(times_1m.searchsorted(first_watch, side="left"))
                if s_chk < e_chk and h_1m[s_chk:e_chk].max() >= lh_price + TICK - 1e-12:
                    continue

                t_leg_start = times[lh_idx]
                t_leg_end = times[ll_idx] + tf_delta
                s_vp = int(times_1m.searchsorted(t_leg_start, side="left"))
                e_vp = int(times_1m.searchsorted(t_leg_end, side="left"))
                poc = compute_poc_1m(l_1m[s_vp:e_vp], h_1m[s_vp:e_vp], v_1m[s_vp:e_vp], ll_price, lh_price)
                if poc is None:
                    continue

                t_bos = times[i_bos]
                bos_1m_idx = int(times_1m.searchsorted(t_bos, side="left"))
                fw_1m_idx = int(times_1m.searchsorted(first_watch, side="left"))
                setups.append({
                    "d": -1,
                    "hl_idx": lh_idx,
                    "hh_idx": ll_idx,
                    "sh1_idx": sl1_idx,
                    "sl1_idx": sh1_idx,
                    "hl_price": lh_price,
                    "hh_price": ll_price,
                    "sh1_price": sl1_price,
                    "sl1_price": sh1_price,
                    "inval_level": lh_price,
                    "target_level": ll_price,
                    "poc": poc,
                    "t_bos": t_bos,
                    "bos_1m_idx": bos_1m_idx,
                    "confirm_sig_idx": i,
                    "first_watch": first_watch,
                    "fw_1m_idx": fw_1m_idx,
                    "leg_start": t_leg_start,
                    "leg_end": t_leg_end,
                })

    return setups


def _exit_stop(d: int, o: float, stop: float, slip: float, entry_bar: bool) -> float:
    if entry_bar:
        return stop - d * slip
    if d == 1:
        return min(o, stop) - slip
    return max(o, stop) + slip


def _make_plan(entry: float, stop: float, target: float, poc: float, d: int, inst: str) -> dict | None:
    if d * (poc - stop) <= 1e-12:
        return None
    risk_pts = d * (entry - stop)
    if risk_pts <= 1e-12:
        return None
    risk_usd = risk_pts * PV[inst]
    if risk_usd > MAX_RISK + 1e-12:
        return None
    reward_pts = d * (target - entry)
    if reward_pts <= 1e-12:
        return None
    rr = reward_pts / risk_pts
    if rr < 1.0 - 1e-12:
        return None
    return {
        "entry": float(entry),
        "stop": float(stop),
        "target": float(target),
        "d": int(d),
        "risk_pts": float(risk_pts),
        "reward_pts": float(reward_pts),
        "risk_usd": float(risk_usd),
        "rr": float(rr),
    }


def simulate_poc_day(day_sig: pd.DataFrame, day_1m: pd.DataFrame, cfg: dict, slip: float) -> list[dict]:
    """Simulate one RTH session on 1m bars for a POC trial."""
    setups = collect_poc_setups(day_sig, day_1m, cfg["tf"])
    if not setups or len(day_1m) == 0:
        return []

    inst = cfg["inst"]
    stop_kind = cfg["stop_kind"]
    o = day_1m.open.values
    h = day_1m.high.values
    l = day_1m.low.values
    c = day_1m.close.values
    times = day_1m.index
    tm = times.time
    n = len(day_1m)
    flat_idx = V1._flat_index(day_1m)

    # Index setups by fw_1m_idx
    by_idx: dict[int, list[dict]] = {}
    for s in setups:
        fw = s["fw_1m_idx"]
        if fw < flat_idx:
            by_idx.setdefault(fw, []).append(s)

    trades: list[dict] = []
    pending: dict | None = None
    pos: dict | None = None

    for i in range(flat_idx + 1):
        was_flat = pos is None

        # 1. Manage existing open position (from prior bar)
        if pos is not None:
            d = pos["d"]
            stopped = (d == 1 and l[i] <= pos["stop"] + 1e-12) or (d == -1 and h[i] >= pos["stop"] - 1e-12)
            targeted = (d == 1 and h[i] >= pos["target"] - 1e-12) or (d == -1 and l[i] <= pos["target"] + 1e-12)
            exitp = reason = None
            if stopped:
                exitp = _exit_stop(d, float(o[i]), pos["stop"], slip, entry_bar=False)
                reason = "stop"
            elif targeted:
                exitp = float(pos["target"])
                reason = "target"
            elif i == flat_idx:
                exitp = float(c[i] - d * slip)
                reason = "time"
            if exitp is not None:
                trades.append(_build_trade_record(pos, times[i], exitp, reason, inst, cfg))
                pos = None

        # 2. Activate any setups confirming at bar i ("last BOS" replaces older pending)
        if i in by_idx:
            # If two confirm on the exact same signal bar, take the last one in list
            pending = by_idx[i][-1]

        if pending is None:
            continue

        # 3. Check session cutoff
        if tm[i] >= FILL_CUTOFF or i >= flat_idx:
            pending = None
            continue

        d = pending["d"]
        poc = pending["poc"]
        inval = pending["inval_level"]
        tgt = pending["target_level"]

        # Pre-touch open invalidation (already broken HL or already at/beyond target at open)
        open_broken = (d == 1 and o[i] <= inval - TICK + 1e-12) or (d == -1 and o[i] >= inval + TICK - 1e-12)
        open_target = (d == 1 and o[i] >= tgt - 1e-12) or (d == -1 and o[i] <= tgt + 1e-12)
        if open_broken or open_target:
            pending = None
            continue

        # Check conservative touch through POC by >= 1 tick
        if d == 1:
            touched = (h[i] >= poc - 1e-12) and (l[i] <= poc - TICK + 1e-12)
        else:
            touched = (l[i] <= poc + 1e-12) and (h[i] >= poc + TICK - 1e-12)

        if not touched:
            # Did structure break or target get reached before touch?
            bar_broken = (d == 1 and l[i] <= inval - TICK + 1e-12) or (d == -1 and h[i] >= inval + TICK - 1e-12)
            bar_target = (d == 1 and h[i] >= tgt - 1e-12) or (d == -1 and l[i] <= tgt + 1e-12)
            if bar_broken or bar_target:
                pending = None
            continue

        # First touch occurred on bar i: consume setup
        cur = pending
        pending = None

        if not was_flat:
            # Missed first touch while already in a position
            continue

        # Determine stop
        if stop_kind == "HL":
            stop = inval - d * TICK
        elif stop_kind == "PB":
            b0 = cur["bos_1m_idx"]
            if b0 >= i:
                continue
            if d == 1:
                pb_ext = float(l[b0:i].min())
                stop = pb_ext - TICK
            else:
                pb_ext = float(h[b0:i].max())
                stop = pb_ext + TICK
        else:
            raise ValueError(stop_kind)

        # Gap open past stop -> skip
        if (d == 1 and o[i] <= stop + 1e-12) or (d == -1 and o[i] >= stop - 1e-12):
            continue

        entry = poc + d * slip
        plan = _make_plan(entry, stop, tgt, poc, d, inst)
        if plan is None:
            continue

        # Enter position and immediately manage entry bar i (stop-first)
        pos_new = {
            "d": d,
            "entry": plan["entry"],
            "stop": plan["stop"],
            "target": plan["target"],
            "risk_pts": plan["risk_pts"],
            "reward_pts": plan["reward_pts"],
            "risk_usd": plan["risk_usd"],
            "rr": plan["rr"],
            "entry_i": i,
            "entry_time": times[i],
            "setup": cur,
        }
        stopped_now = (d == 1 and l[i] <= pos_new["stop"] + 1e-12) or (d == -1 and h[i] >= pos_new["stop"] - 1e-12)
        targeted_now = (d == 1 and h[i] >= pos_new["target"] - 1e-12) or (d == -1 and l[i] <= pos_new["target"] + 1e-12)
        if stopped_now:
            exitp = _exit_stop(d, float(o[i]), pos_new["stop"], slip, entry_bar=True)
            trades.append(_build_trade_record(pos_new, times[i], exitp, "stop", inst, cfg))
            pos = None
        elif targeted_now:
            trades.append(_build_trade_record(pos_new, times[i], float(pos_new["target"]), "target", inst, cfg))
            pos = None
        else:
            pos = pos_new

    return trades


def _build_trade_record(pos: dict, exit_time, exitp: float, reason: str, inst: str, cfg: dict) -> dict:
    d = pos["d"]
    pts = d * (exitp - pos["entry"])
    s = pos["setup"]
    return {
        "entry_time": pos["entry_time"],
        "exit_time": exit_time,
        "dir": d,
        "entry": pos["entry"],
        "exit": float(exitp),
        "pts": float(pts),
        "usd_gross_slip": float(pts * PV[inst]),
        "reason": reason,
        "risk_usd": pos["risk_usd"],
        "risk_pts": pos["risk_pts"],
        "reward_pts": pos["reward_pts"],
        "rr_planned": pos["rr"],
        "stop": pos["stop"],
        "target": pos["target"],
        "poc": s["poc"],
        "inval_level": s["inval_level"],
        "leg_start": s["leg_start"],
        "leg_end": s["leg_end"],
        "t_bos": s["t_bos"],
        "first_watch": s["first_watch"],
        "fw_1m_idx": s["fw_1m_idx"],
        "stop_kind": cfg["stop_kind"],
        "tf": cfg["tf"],
    }


def _session_rng(trial_id: str, dt, k: int) -> np.random.Generator:
    key = f"{SEED}|POC_RND|{trial_id}|{pd.Timestamp(dt).date().isoformat()}|{k}"
    seed_int = int(hashlib.sha256(key.encode()).hexdigest()[:16], 16)
    return np.random.default_rng(seed_int)


def simulate_rnd_day(day_sig: pd.DataFrame, day_1m: pd.DataFrame, cfg: dict, slip: float, official_trades: list[dict]) -> list[dict]:
    """Matched random-entry control: same direction, risk/reward distances, and post-confirmation timing."""
    if not official_trades or len(day_1m) == 0:
        return []
    o = day_1m.open.values
    h = day_1m.high.values
    l = day_1m.low.values
    c = day_1m.close.values
    times = day_1m.index
    tm = times.time
    flat_idx = V1._flat_index(day_1m)
    inst = cfg["inst"]
    dt = times[0]

    trades: list[dict] = []
    busy_until_i = -1

    for k, src in enumerate(official_trades):
        fw_idx = int(src["fw_1m_idx"])
        eligible = [
            idx for idx in range(max(fw_idx, busy_until_i + 1), flat_idx)
            if tm[idx] < FILL_CUTOFF
        ]
        if not eligible:
            continue
        rng = _session_rng(cfg["id"], dt, k)
        i = int(eligible[int(rng.integers(0, len(eligible)))])
        d = int(src["dir"])
        r_pts = float(src["risk_pts"])
        rw_pts = float(src["reward_pts"])
        entry = float(o[i] + d * slip)
        stop = entry - d * r_pts
        target = entry + d * rw_pts

        exitp, reason, j = V1.manage_trade(
            day_1m, d, entry, stop, target, slip,
            manage_from=i, entry_bar_i=i,
        )
        pts = d * (exitp - entry)
        trades.append({
            "entry_time": times[i],
            "exit_time": times[j],
            "dir": d,
            "entry": entry,
            "exit": float(exitp),
            "pts": float(pts),
            "usd_gross_slip": float(pts * PV[inst]),
            "reason": reason,
            "risk_usd": float(r_pts * PV[inst]),
            "risk_pts": r_pts,
            "reward_pts": rw_pts,
            "rr_planned": float(rw_pts / r_pts),
            "stop": float(stop),
            "target": float(target),
            "matched_entry_time": src["entry_time"],
            "first_watch": src["first_watch"],
            "stop_kind": cfg["stop_kind"],
            "tf": cfg["tf"],
        })
        busy_until_i = j
    return trades


def run_trial(sig_df: pd.DataFrame, df_1m: pd.DataFrame, cfg: dict, slip_ticks: int = 1, parent_cfg: dict | None = None) -> pd.DataFrame:
    slip = TICK * slip_ticks
    rows = []
    sig_groups = dict(tuple(sig_df.groupby("date", sort=True)))
    m1_groups = dict(tuple(df_1m.groupby("date", sort=True)))
    for dt, day_sig in sig_groups.items():
        day_1m = m1_groups.get(dt)
        if day_1m is None or len(day_sig) < 2 * K + 1 or len(day_1m) < 6:
            continue
        if cfg["kind"] == "POC":
            trs = simulate_poc_day(day_sig, day_1m, cfg, slip)
        elif cfg["kind"] == "RND":
            assert parent_cfg is not None
            off_trs = simulate_poc_day(day_sig, day_1m, parent_cfg, slip)
            trs = simulate_rnd_day(day_sig, day_1m, cfg, slip, off_trs)
        else:
            raise ValueError(cfg["kind"])
        for tr in trs:
            tr["date"] = dt
            tr["trial"] = cfg["id"]
            tr["inst"] = cfg["inst"]
            rows.append(tr)
    return pd.DataFrame(rows)
