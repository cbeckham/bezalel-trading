"""Benchmarks, $2,000 equity-curve stats, and +500% / ruin bootstraps for the frozen primary trial."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

import engine as E

ROOT = Path("micro-futures-realdata-2026-11-21")
PROC = ROOT / "data" / "processed"
TRADES = ROOT / "trades"
IS_END = pd.Timestamp("2023-12-29").date()
OOS_START = pd.Timestamp("2024-01-02").date()
SEED = 20261121
PRIMARY = "R2_MNQ_NF"
STOP_DOLLARS = 80.0  # MNQ R2 base stop 40 pts * $2
COMM = E.COMM_RT


def load(inst):
    d = pd.read_parquet(PROC / f"{inst}_5m_rth.parquet")
    d.index = pd.DatetimeIndex(pd.to_datetime(d.index, utc=True)).tz_convert("America/New_York")
    d["date"] = d.index.date
    return d


def split(df, period):
    return df[pd.Index(df.date) <= IS_END] if period == "IS" else df[pd.Index(df.date) >= OOS_START]


def summ(tr, comm=COMM):
    if tr is None or not len(tr):
        return {"trades": 0, "net_usd": 0.0}
    p = tr.usd_gross_slip - comm
    w, l = p[p > 0], p[p <= 0]
    return {
        "trades": int(len(p)),
        "net_usd": round(float(p.sum()), 2),
        "avg_trade": round(float(p.mean()), 2),
        "pf": (round(float(w.sum() / -l.sum()), 3) if l.sum() < 0 else None),
        "win_rate": round(float((p > 0).mean()), 3),
    }


def daily_pnl(tr, alldays, comm=COMM):
    tr = tr.copy()
    tr["date"] = pd.to_datetime(tr["date"]).dt.date
    p = tr.usd_gross_slip - comm
    days = [pd.Timestamp(d).date() for d in alldays]
    return p.groupby(tr.date).sum().reindex(days, fill_value=0.0)


def equity_stats(daily, start):
    eq = start + np.cumsum(daily)
    peak = np.maximum.accumulate(np.r_[start, eq])[1:]
    dd = eq - peak
    min_eq = float(eq.min())
    ruin = bool(np.any(eq < 500))
    wipe = bool(np.any(eq <= 0))
    return {
        "start": start,
        "end_equity": round(float(eq[-1]), 2),
        "return_pct": round(100 * (eq[-1] / start - 1), 1),
        "max_dd_usd": round(float(dd.min()), 2),
        "max_dd_pct_of_start": round(100 * dd.min() / start, 1),
        "min_equity": round(min_eq, 2),
        "hit_ruin_lt500": ruin,
        "hit_zero_or_below": wipe,
        "sessions": int(len(daily)),
    }


def mc_fixed(daily, start, n_paths=10000, sessions=40, seed=SEED):
    rng = np.random.default_rng(seed)
    ends = np.empty(n_paths)
    ruin = hit = 0
    for i in range(n_paths):
        eq = start + rng.choice(daily, sessions).sum()
        ends[i] = eq
        ruin += eq < 500
        hit += eq >= 6 * start
    return {
        "P_ruin_lt500": round(ruin / n_paths, 4),
        "P_plus500pct": round(hit / n_paths, 4),
        "median_end": round(float(np.median(ends)), 0),
        "p05_end": round(float(np.quantile(ends, 0.05)), 0),
        "p95_end": round(float(np.quantile(ends, 0.95)), 0),
    }


def mc_sized(daily, f, start, n_paths=10000, sessions=40, stop=STOP_DOLLARS, margin=None, seed=SEED):
    """contracts = floor(equity * f / stop), at least 0. Ruin if equity < 500."""
    if margin is None:
        margin = stop
    rng = np.random.default_rng(seed)
    ruin = hit = 0
    ends = np.empty(n_paths)
    for i in range(n_paths):
        eq = float(start)
        path = rng.choice(daily, sessions)
        for d in path:
            n = int(min(eq * f / stop, eq / margin))
            if n < 1:
                break
            eq += n * d
            if eq < 500:
                break
        ruin += eq < 500
        hit += eq >= 6 * start
        ends[i] = eq
    return {
        "P_ruin_lt500": round(ruin / n_paths, 4),
        "P_plus500pct": round(hit / n_paths, 4),
        "median_end": round(float(np.median(ends)), 0),
    }


def main():
    out = {}
    mes, mnq = load("MES"), load("MNQ")
    for inst, df in [("MES", mes), ("MNQ", mnq)]:
        for per in ["IS", "OOS"]:
            d = split(df, per)
            # add_indicators not needed for benchmark
            tr = E.benchmark(E.add_indicators(d), inst)
            out[f"bench_intraday_long_{inst}_{per}"] = summ(tr)

    tr_oos = pd.read_csv(TRADES / f"OOS_{PRIMARY}.csv")
    tr_is = pd.read_csv(TRADES / f"IS_{PRIMARY}.csv")
    for name, tr in [("IS", tr_is), ("OOS", tr_oos), ("ALL", pd.concat([tr_is, tr_oos], ignore_index=True))]:
        p = tr.usd_gross_slip - COMM
        wins = p[p > 0]
        out[f"{PRIMARY}_{name}_under100"] = {
            "trades": int(len(p)),
            "frac_winning_trades_profit_lt_100": (round(float((wins < 100).mean()), 3) if len(wins) else None),
            "frac_all_trades_abs_pnl_lt_100": round(float((p.abs() < 100).mean()), 3),
            "frac_all_trades_profit_lt_100": round(float((p < 100).mean()), 3),
            "net_usd": round(float(p.sum()), 2),
            "avg_trade": round(float(p.mean()), 2),
        }

    oos_days = sorted(set(split(mnq, "OOS").date))
    daily = daily_pnl(tr_oos, oos_days).values
    out["primary_trial"] = PRIMARY
    out["oos_sessions"] = len(oos_days)
    out["oos_trade_days"] = int((daily != 0).sum())
    for start in [2000, 5000]:
        out[f"fixed1_{PRIMARY}_{start}"] = equity_stats(daily, start)

    zero = daily.copy()
    nz = daily != 0
    if nz.any():
        zero[nz] = daily[nz] - daily[nz].mean()

    for label, series in [(f"{PRIMARY}_OOS_empirical", daily), ("zero_edge", zero)]:
        out[f"mc_fixed1_{label}_2000_40sess"] = mc_fixed(series, 2000)
        for f in [0.02, 0.10, 0.25, 0.50]:
            out[f"mc_sized_{label}_f{f}_2000"] = mc_sized(series, f, 2000)

    (ROOT / "extras_results.json").write_text(json.dumps(out, indent=1, default=str))
    for k, v in out.items():
        print(k, v, flush=True)


if __name__ == "__main__":
    main()
