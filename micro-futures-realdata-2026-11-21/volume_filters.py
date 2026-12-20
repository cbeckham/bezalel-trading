"""Volume filters on frozen zone+Fibonacci signals.

Rules frozen in PREREG_ADDENDUM_ZONES_FIB_VOLUME.md.
Does not import or call Databento. Never reads the API key.
"""
from __future__ import annotations

from datetime import time as dtime

import numpy as np
import pandas as pd

import fib_engine as F

PB_THRESH = 0.70
IMP_REL_THRESH = 1.5
REJ_REL_THRESH = 1.5
WICK_THRESH = 0.50
VOL_LOOKBACK = 20

FILTER_NAMES = ("PB", "IMP", "REJ", "VWAP")
PAIR_NAMES = ("PB+IMP", "PB+REJ", "PB+VWAP", "IMP+REJ", "IMP+VWAP", "REJ+VWAP")
CANDIDATES = FILTER_NAMES + PAIR_NAMES


def parse_combo(name: str) -> frozenset[str]:
    return frozenset(name.split("+"))


def uses_rej(filters: frozenset[str]) -> bool:
    return "REJ" in filters


FILT_KEYS = ("filt_pb_ratio", "filt_imp_rel", "filt_vwap", "filt_wick", "filt_entry_rel")


def _copy_filt(tr: dict, pos: dict) -> None:
    for k in FILT_KEYS:
        if k in pos:
            tr[k] = pos[k]


def add_prior_vol_sma(sig: pd.DataFrame, n: int = VOL_LOOKBACK) -> pd.DataFrame:
    out = sig.copy()
    out["vol_sma20_prior"] = out["volume"].shift(1).rolling(n, min_periods=n).mean()
    return out


def session_vwap_prior(day_1m: pd.DataFrame) -> np.ndarray:
    """VWAP at bar i using bars strictly before i. NaN if undefined."""
    n = len(day_1m)
    out = np.full(n, np.nan, dtype=float)
    if n == 0:
        return out
    typ = (day_1m.high.values + day_1m.low.values + day_1m.close.values) / 3.0
    vol = day_1m.volume.values.astype(float)
    cpv = np.cumsum(typ * vol)
    cv = np.cumsum(vol)
    if n > 1:
        prev_v = cv[:-1]
        ok = prev_v > 0
        out[1:][ok] = cpv[:-1][ok] / prev_v[ok]
    return out


def signal_bar_start(ts: pd.Timestamp, tf_minutes: int) -> pd.Timestamp:
    """Start time of the RTH signal bar containing ts (09:30-aligned)."""
    ts = pd.Timestamp(ts)
    base = ts.replace(hour=9, minute=30, second=0, microsecond=0)
    offset = int((ts - base).total_seconds() // 60)
    floored = (offset // tf_minutes) * tf_minutes
    return base + pd.Timedelta(minutes=floored)


def rejection_wick_fraction(open_, high, low, close, d: int) -> float:
    rng = float(high) - float(low)
    if rng <= 0:
        return float("nan")
    if d == 1:
        wick = min(float(open_), float(close)) - float(low)
    else:
        wick = float(high) - max(float(open_), float(close))
    return wick / rng


def attach_static_volume(z: dict, sig: pd.DataFrame, day_sig: pd.DataFrame) -> dict:
    """Attach impulse-leg volume and IMP pass flag (known at confirmation)."""
    z = dict(z)
    vols = day_sig["volume"].values.astype(float)
    p, q = int(z["p"]), int(z["q"])
    z["imp_vol"] = float(vols[p : q + 1].mean()) if q >= p else float("nan")
    ct = pd.Timestamp(z["confirm_time"])
    if ct.tzinfo is None:
        ct = ct.tz_localize(sig.index.tz)
    else:
        ct = ct.tz_convert(sig.index.tz)
    if ct not in sig.index:
        z["imp_vol_base"] = float("nan")
        z["imp_rel"] = float("nan")
        z["imp_pass"] = False
        return z
    base = float(sig.loc[ct, "vol_sma20_prior"])
    z["imp_vol_base"] = base
    if np.isfinite(base) and base > 0 and np.isfinite(z["imp_vol"]):
        z["imp_rel"] = z["imp_vol"] / base
        z["imp_pass"] = bool(z["imp_rel"] >= IMP_REL_THRESH)
    else:
        z["imp_rel"] = float("nan")
        z["imp_pass"] = False
    return z


def pullback_ratio(z: dict, day_sig: pd.DataFrame, touch_ts: pd.Timestamp, tf_minutes: int) -> float:
    times = day_sig.index
    q_time = times[int(z["q"])]
    start = signal_bar_start(touch_ts, tf_minutes)
    mask = (times > q_time) & (times <= start)
    imp = z.get("imp_vol", float("nan"))
    if int(mask.sum()) == 0 or not (np.isfinite(imp) and imp > 0):
        return float("nan")
    pb = float(day_sig["volume"].values[mask].mean())
    return pb / float(imp)


def _close_index(times: pd.DatetimeIndex, sig_start: pd.Timestamp, tf_minutes: int) -> int | None:
    close_ts = sig_start + pd.Timedelta(minutes=tf_minutes - 1)
    j = int(times.searchsorted(close_ts, side="right")) - 1
    if j < 0:
        return None
    if times[j] < sig_start or times[j] > close_ts:
        return None
    return j


def _invalidated(d, h, l, c, z, i) -> bool:
    breached_786 = (d == 1 and l[i] <= z["fib786"] + 1e-12) or (d == -1 and h[i] >= z["fib786"] - 1e-12)
    close_thru = (d == 1 and c[i] < z["anchor"] - 1e-12) or (d == -1 and c[i] > z["anchor"] + 1e-12)
    return bool(breached_786 or close_thru)


def _features_at_limit_touch(
    z, day_sig, tf_minutes, touch_ts, vwap_i, filters: frozenset[str]
) -> dict:
    feat = {
        "pb_ratio": float("nan"),
        "imp_rel": z.get("imp_rel", float("nan")),
        "vwap": float(vwap_i) if np.isfinite(vwap_i) else float("nan"),
        "wick_frac": float("nan"),
        "entry_rel_vol": float("nan"),
        "pb_pass": True,
        "imp_pass": True,
        "vwap_pass": True,
        "rej_pass": True,
    }
    if "IMP" in filters:
        feat["imp_pass"] = bool(z.get("imp_pass", False))
    if "PB" in filters:
        ratio = pullback_ratio(z, day_sig, touch_ts, tf_minutes)
        feat["pb_ratio"] = ratio
        feat["pb_pass"] = bool(np.isfinite(ratio) and ratio < PB_THRESH)
    if "VWAP" in filters:
        el = float(z["entry_level"])
        ok = np.isfinite(vwap_i)
        if not ok:
            feat["vwap_pass"] = False
        elif z["d"] == 1:
            feat["vwap_pass"] = bool(el > vwap_i)
        else:
            feat["vwap_pass"] = bool(el < vwap_i)
    return feat


def _rej_features(z, sig_bar, sig, vwap_i, filters: frozenset[str], day_sig, tf_minutes, touch_ts) -> dict:
    feat = _features_at_limit_touch(z, day_sig, tf_minutes, touch_ts, vwap_i, filters)
    vol = float(sig_bar["volume"])
    i_time = sig_bar.name
    if i_time not in sig.index:
        base = float("nan")
    else:
        base = float(sig.loc[i_time, "vol_sma20_prior"])
    rel = vol / base if np.isfinite(base) and base > 0 else float("nan")
    wick = rejection_wick_fraction(sig_bar["open"], sig_bar["high"], sig_bar["low"], sig_bar["close"], z["d"])
    feat["entry_rel_vol"] = rel
    feat["wick_frac"] = wick
    feat["rej_pass"] = bool(np.isfinite(rel) and rel >= REJ_REL_THRESH and np.isfinite(wick) and wick >= WICK_THRESH)
    return feat


def _passes(feat: dict, filters: frozenset[str]) -> bool:
    if "PB" in filters and not feat["pb_pass"]:
        return False
    if "IMP" in filters and not feat["imp_pass"]:
        return False
    if "VWAP" in filters and not feat["vwap_pass"]:
        return False
    if "REJ" in filters and not feat["rej_pass"]:
        return False
    return True


def _plan_rej(z, inst, slip, close_px, tgt_kind: str):
    """Risk/target from a close-entry, same stop as the frozen rule."""
    d = z["d"]
    entry = float(close_px) + d * slip
    stop = z["anchor"] - d * F.TICK
    risk_pts = d * (entry - stop)
    if risk_pts <= 0:
        return None
    risk_usd = risk_pts * F.PV[inst]
    if risk_usd > F.MAX_RISK:
        return None
    if tgt_kind != "T40":
        raise ValueError(tgt_kind)
    tgt_dist = F.T40_PTS[inst]
    target = entry + d * tgt_dist
    if d * (target - entry) <= 0:
        return None
    return {
        "planned_entry": entry,
        "stop": stop,
        "target": target,
        "tgt_dist": tgt_dist,
        "risk_pts": risk_pts,
        "risk_usd": risk_usd,
    }


def simulate_day_filtered(
    day_1m: pd.DataFrame,
    setups: list[dict],
    inst: str,
    slip: float,
    tgt_kind: str,
    filters: frozenset[str],
    day_sig: pd.DataFrame,
    sig: pd.DataFrame,
    tf: str,
) -> list[dict]:
    """Walk one session, applying volume filters to frozen first-touch signals."""
    if not len(day_1m):
        return []
    o, h, l, c = day_1m.open.values, day_1m.high.values, day_1m.low.values, day_1m.close.values
    times = day_1m.index
    clocks = times.time
    n = len(day_1m)
    last = n - 1
    tf_minutes = F.TF_MIN[tf]
    vwap = session_vwap_prior(day_1m)
    rej = uses_rej(filters)
    trades = []

    fresh = []
    for z in setups:
        loc = int(times.searchsorted(z["first_watch_time"]))
        fresh.append((z, loc))

    waiting = []  # (z, close_i, touch_ts, touch_i)
    pos = None
    for i in range(n):
        was_flat = pos is None
        if pos is not None:
            d = pos["d"]
            stopped = (d == 1 and l[i] <= pos["stop"]) or (d == -1 and h[i] >= pos["stop"])
            targeted = (d == 1 and h[i] >= pos["target"]) or (d == -1 and l[i] <= pos["target"])
            exitp = reason = None
            if stopped:
                exitp = F._exit_stop(d, o[i], pos["stop"], slip, i == pos["entry_i"])
                reason = "stop"
            elif targeted:
                exitp = pos["target"]
                reason = "target"
            elif i == last:
                exitp = c[i] - d * slip
                reason = "time"
            if exitp is not None:
                tr = F._trade(pos, times[i], exitp, reason, inst)
                _copy_filt(tr, pos)
                trades.append(tr)
                pos = None

        still_wait = []
        entered_here = False
        for z, close_i, touch_ts, touch_i in waiting:
            if F._replaced_at(z, times[i]):
                continue
            d = z["d"]
            # Remainder-bar invalidation starts on the bar after the touch.
            if i > touch_i and _invalidated(d, h, l, c, z, i):
                continue
            if i < close_i:
                still_wait.append((z, close_i, touch_ts, touch_i))
                continue
            if i != close_i:
                continue
            sig_start = signal_bar_start(touch_ts, tf_minutes)
            if sig_start not in day_sig.index:
                continue
            sig_bar = day_sig.loc[sig_start]
            if isinstance(sig_bar, pd.DataFrame):
                sig_bar = sig_bar.iloc[0]
            feat = _rej_features(z, sig_bar, sig, vwap[i], filters, day_sig, tf_minutes, touch_ts)
            if not _passes(feat, filters):
                continue
            if (not was_flat) or entered_here or pos is not None or clocks[i] >= F.ENTRY_CUTOFF:
                continue
            if (d == 1 and c[i] <= (z["anchor"] - d * F.TICK)) or (d == -1 and c[i] >= (z["anchor"] - d * F.TICK)):
                continue
            plan = _plan_rej(z, inst, slip, c[i], tgt_kind)
            if plan is None:
                continue
            pos = {
                "d": d,
                "entry": plan["planned_entry"],
                "stop": plan["stop"],
                "target": plan["target"],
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
                "filt_pb_ratio": feat.get("pb_ratio"),
                "filt_imp_rel": feat.get("imp_rel"),
                "filt_vwap": feat.get("vwap"),
                "filt_wick": feat.get("wick_frac"),
                "filt_entry_rel": feat.get("entry_rel_vol"),
            }
            # No same-bar exit after a close entry.
            if i == last:
                tr = F._trade(pos, times[i], c[i] - d * slip, "time", inst); _copy_filt(tr, pos); trades.append(tr)
                pos = None
            entered_here = True
        waiting = still_wait

        still = []
        for z, wi in fresh:
            if wi > i:
                still.append((z, wi))
                continue
            if F._replaced_at(z, times[i]):
                continue
            d = z["d"]
            entry_level = z["entry_level"]
            touched = F.traded_level(h[i], l[i], entry_level)
            if not touched:
                if not _invalidated(d, h, l, c, z, i):
                    still.append((z, wi))
                continue
            # first touch — setup consumed (or moved to REJ wait)
            if rej:
                sig_start = signal_bar_start(times[i], tf_minutes)
                close_i = _close_index(times, sig_start, tf_minutes)
                if close_i is None:
                    continue
                waiting.append((z, close_i, times[i], i))
                continue
            feat = _features_at_limit_touch(z, day_sig, tf_minutes, times[i], vwap[i], filters)
            if not _passes(feat, filters):
                continue
            if (not was_flat) or entered_here or pos is not None or clocks[i] >= F.ENTRY_CUTOFF:
                continue
            plan = F._target_and_risk(z, inst, slip, tgt_kind)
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
                "filt_pb_ratio": feat.get("pb_ratio"),
                "filt_imp_rel": feat.get("imp_rel"),
                "filt_vwap": feat.get("vwap"),
                "filt_wick": feat.get("wick_frac"),
                "filt_entry_rel": feat.get("entry_rel_vol"),
            }
            stopped = (d == 1 and l[i] <= pos["stop"]) or (d == -1 and h[i] >= pos["stop"])
            targeted = (d == 1 and h[i] >= pos["target"]) or (d == -1 and l[i] <= pos["target"])
            if stopped:
                exitp = F._exit_stop(d, o[i], pos["stop"], slip, True)
                tr = F._trade(pos, times[i], exitp, "stop", inst); _copy_filt(tr, pos); trades.append(tr)
                pos = None
            elif targeted:
                tr = F._trade(pos, times[i], pos["target"], "target", inst); _copy_filt(tr, pos); trades.append(tr)
                pos = None
            elif i == last:
                tr = F._trade(pos, times[i], c[i] - d * slip, "time", inst); _copy_filt(tr, pos); trades.append(tr)
                pos = None
            entered_here = True
        fresh = still
    return trades
