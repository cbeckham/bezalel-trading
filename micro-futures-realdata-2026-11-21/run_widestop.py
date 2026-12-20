"""Wide-stop addendum backtest. Cached processed bars only. Does not import or call Databento."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

import engine as E

assert "databento" not in sys.modules, "Databento must not be imported"

ROOT = Path("micro-futures-realdata-2026-11-21")
PROC = ROOT / "data" / "processed"
TRADES = ROOT / "trades"
TRADES.mkdir(exist_ok=True)

IS_END = pd.Timestamp("2023-12-29").date()
OOS_START = pd.Timestamp("2024-01-02").date()
N_TRIALS = 12
BONFERRONI = 0.05 / N_TRIALS
SEED = 20261121
COMM = E.COMM_RT
COMM_STRESS = E.COMM_STRESS

SIGMAP = {
    "ORB": {"rule": "R2", "vol": None, "maxper": 1},
    "PAT": {"rule": "R5", "vol": "rv_1.2", "maxper": 2},
    "ORBV": {"rule": "R2", "vol": "rv_1.0", "maxper": 1},
}
STOPS = {
    "MES": {"S100": 20.0, "S120": 24.0},
    "MNQ": {"S100": 50.0, "S120": 60.0},
}
TARGETS = {"MES": 8.0, "MNQ": 20.0}

TRIALS = []
for sig in ("ORB", "PAT", "ORBV"):
    for inst in ("MES", "MNQ"):
        for stop in ("S100", "S120"):
            TRIALS.append({
                "id": f"W_{sig}_{inst}_{stop}",
                "sig": sig,
                "inst": inst,
                "stop": stop,
                "stop_pts": STOPS[inst][stop],
                "target_pts": TARGETS[inst],
            })
assert len(TRIALS) == 12


def load(inst: str) -> pd.DataFrame:
    d = pd.read_parquet(PROC / f"{inst}_5m_rth.parquet")
    d.index = pd.DatetimeIndex(pd.to_datetime(d.index, utc=True)).tz_convert("America/New_York")
    return E.add_indicators(d)


print("loading cached processed bars (no Databento)...", flush=True)
DATA = {"MES": load("MES"), "MNQ": load("MNQ")}
print("MES", DATA["MES"].index.min(), DATA["MES"].index.max(), "days", DATA["MES"].date.nunique(), flush=True)
print("MNQ", DATA["MNQ"].index.min(), DATA["MNQ"].index.max(), "days", DATA["MNQ"].date.nunique(), flush=True)
assert "databento" not in sys.modules


def split(df, period):
    if period == "IS":
        return df[pd.Index(df.date) <= IS_END]
    if period == "OOS":
        return df[pd.Index(df.date) >= OOS_START]
    return df


def run_cfg(df, cfg, slip_ticks=1):
    meta = SIGMAP[cfg["sig"]]
    slip = 0.25 * slip_ticks
    sp, tg = cfg["stop_pts"], cfg["target_pts"]
    pv = E.SPEC[cfg["inst"]]["pv"]
    out = []
    for dt, day in df.groupby("date"):
        raw = E.rule_signals(meta["rule"], day, sp, vol_filter=meta["vol"], target_pts=tg)
        sigs = [(i, d, sp, tg) for (i, d, _, _) in raw]
        for tr in E.simulate(day, sigs, maxper=meta["maxper"], slip=slip):
            tr["date"] = dt
            tr["usd_gross_slip"] = tr["pts"] * pv
            out.append(tr)
    return pd.DataFrame(out)


def net_of(tr, comm):
    if tr is None or len(tr) == 0:
        return pd.Series(dtype=float)
    return (tr.usd_gross_slip - comm).astype(float)


def to_dates(s):
    return pd.to_datetime(s).dt.date if not hasattr(s.iloc[0] if len(s) else None, "year") or not isinstance(s.iloc[0], type(IS_END)) else s


def losing_streak(p: pd.Series) -> int:
    if len(p) == 0:
        return 0
    longest = cur = 0
    for x in p.values:
        if x <= 0:
            cur += 1
            longest = max(longest, cur)
        else:
            cur = 0
    return int(longest)


def metrics(tr, comm, alldays):
    p = net_of(tr, comm)
    empty = {
        "trades": 0, "win_rate": None, "avg_win": None, "avg_loss": None,
        "be_win_rate": None, "pf": None, "net_usd": 0.0, "avg_trade": None,
        "t_stat": None, "max_dd_usd": 0.0, "sharpe_ann": None, "sr_daily": 0.0,
        "skew": 0.0, "kurt": 3.0, "ndays": len(alldays),
        "longest_lose_streak": 0, "worst_day_usd": 0.0,
    }
    if len(p) == 0:
        return empty, pd.Series(0.0, index=alldays)
    w, ls = p[p > 0], p[p <= 0]
    dates = pd.to_datetime(tr["date"]).dt.date
    daily = p.groupby(dates).sum().reindex(alldays, fill_value=0.0)
    eq = daily.cumsum()
    dd = float((eq - eq.cummax()).min()) if len(eq) else 0.0
    sr_d = float(daily.mean() / daily.std()) if daily.std() > 0 else 0.0
    pf = float(w.sum() / -ls.sum()) if ls.sum() < 0 else (np.inf if w.sum() > 0 else None)
    t_stat = float(p.mean() / (p.std(ddof=1) / np.sqrt(len(p)))) if len(p) > 2 and p.std(ddof=1) > 0 else 0.0
    aw = float(w.mean()) if len(w) else 0.0
    al = float(ls.mean()) if len(ls) else 0.0
    be = abs(al) / (aw + abs(al)) if (aw + abs(al)) > 0 else None
    return {
        "trades": int(len(p)),
        "win_rate": round(float(len(w) / len(p)), 3),
        "avg_win": round(aw, 2),
        "avg_loss": round(al, 2),
        "be_win_rate": (round(be, 3) if be is not None else None),
        "pf": None if pf is None else (round(pf, 3) if np.isfinite(pf) else "inf"),
        "net_usd": round(float(p.sum()), 2),
        "avg_trade": round(float(p.mean()), 2),
        "t_stat": round(t_stat, 2),
        "max_dd_usd": round(dd, 2),
        "sharpe_ann": round(sr_d * np.sqrt(252), 2),
        "sr_daily": sr_d,
        "skew": float(stats.skew(daily)),
        "kurt": float(stats.kurtosis(daily, fisher=False)),
        "ndays": int(len(daily)),
        "longest_lose_streak": losing_streak(p),
        "worst_day_usd": round(float(daily.min()), 2),
    }, daily


def bootstrap_pvalue(p, n=20000, seed=SEED):
    if len(p) == 0:
        return 1.0
    m = float(p.mean())
    if m <= 0:
        return 1.0
    z = p.values - m
    rng = np.random.default_rng(seed)
    means = np.array([rng.choice(z, size=len(z), replace=True).mean() for _ in range(n)])
    return float((1 + np.sum(means >= m)) / (n + 1))


def lucky_windows(daily: pd.Series, tr: pd.DataFrame, comm=COMM, window=40, min_trades=10, wr=0.70):
    """daily indexed by date; return stats for rolling windows of `window` sessions."""
    if tr is None or len(tr) == 0 or len(daily) < window:
        return {"n_windows": 0, "n_with_min_trades": 0, "n_lucky": 0,
                "frac_all_windows": None, "frac_of_active": None}
    dates = list(daily.index)
    td = pd.to_datetime(tr["date"]).dt.date
    pnl = (tr.usd_gross_slip - comm).astype(float)
    recs = list(zip(td, pnl))
    lucky = active = 0
    n = len(dates) - window + 1
    for i in range(n):
        wdates = set(dates[i:i + window])
        trades = [x for x in recs if x[0] in wdates]
        if len(trades) < min_trades:
            continue
        active += 1
        wins = sum(1 for x in trades if x[1] > 0)
        net = sum(x[1] for x in trades)
        if wins / len(trades) >= wr and net > 0:
            lucky += 1
    return {
        "n_windows": int(n),
        "n_with_min_trades": int(active),
        "n_lucky": int(lucky),
        "frac_all_windows": (round(lucky / n, 4) if n else None),
        "frac_of_active": (round(lucky / active, 4) if active else None),
    }


def mc_fixed_n(daily, n_contracts, start=2000, n_paths=10000, sessions=40, seed=SEED):
    rng = np.random.default_rng(seed)
    arr = np.asarray(daily, dtype=float) * n_contracts
    ruin = hit = 0
    ends = np.empty(n_paths)
    for i in range(n_paths):
        eq = float(start)
        path = rng.choice(arr, sessions)
        for d in path:
            eq += d
            if eq < 500:
                break
        ruin += eq < 500
        hit += eq >= 6 * start
        ends[i] = eq
    return {
        "n_contracts": n_contracts,
        "P_ruin_lt500": round(ruin / n_paths, 4),
        "P_plus500pct": round(hit / n_paths, 4),
        "median_end": round(float(np.median(ends)), 0),
    }


def pf_num(x):
    try:
        v = float(x)
        return v if np.isfinite(v) else 0.0
    except (TypeError, ValueError):
        return 0.0


def verdict(is_row, oos_row, boot_p):
    gates = {
        "is_net_pos": bool(is_row["net_usd"] > 0),
        "is_net_2x_pos": bool(is_row["net_usd_2x"] > 0),
        "oos_net_pos": bool(oos_row["net_usd"] > 0),
        "oos_net_2x_pos": bool(oos_row["net_usd_2x"] > 0),
        "oos_pf_gt_1_2": bool(pf_num(oos_row["pf"]) > 1.2),
        "oos_trades_ge_200": bool(oos_row["trades"] >= 200),
        "boot_bonferroni": bool(boot_p < BONFERRONI),
    }
    if all(gates.values()):
        v = "SURVIVES -> review only"
    elif is_row["net_usd"] > 0 and oos_row["net_usd"] > 0:
        v = "MARGINAL (net>0 both periods at base, failed other gate)"
    else:
        v = "REJECT"
    return v, gates


def main():
    keys = ["trades", "win_rate", "avg_win", "avg_loss", "be_win_rate", "pf",
            "net_usd", "avg_trade", "t_stat", "max_dd_usd", "sharpe_ann",
            "longest_lose_streak", "worst_day_usd", "sr_daily", "skew", "kurt", "ndays"]

    # ---- IS first ----
    is_rows = []
    is_trades = {}
    is_daily = {}
    for cfg in TRIALS:
        df = split(DATA[cfg["inst"]], "IS")
        days = sorted(set(df.date))
        tr, m = (lambda t: (t, metrics(t, COMM, days)[0]))(run_cfg(df, cfg, 1))
        _, daily = metrics(tr, COMM, days)
        trs = run_cfg(df, cfg, 2)
        ms, _ = metrics(trs, COMM_STRESS, days)
        if len(tr):
            tr.to_csv(TRADES / f"IS_{cfg['id']}.csv", index=False)
        else:
            pd.DataFrame().to_csv(TRADES / f"IS_{cfg['id']}.csv", index=False)
        row = {"trial": cfg["id"], "sig": cfg["sig"], "inst": cfg["inst"], "stop": cfg["stop"],
               **{k: m.get(k) for k in keys}, "net_usd_2x": ms.get("net_usd"), "pf_2x": ms.get("pf")}
        is_rows.append(row)
        is_trades[cfg["id"]] = tr
        is_daily[cfg["id"]] = daily
        print(cfg["id"], "IS trades", m["trades"], "net", m["net_usd"], "wr", m["win_rate"],
              "be", m["be_win_rate"], "pf", m["pf"], "2x", ms.get("net_usd"), flush=True)
    IS = pd.DataFrame(is_rows)
    IS.to_csv(ROOT / "results_widestop_IS.csv", index=False)
    print("wrote results_widestop_IS.csv", flush=True)

    # ---- OOS after IS is saved ----
    oos_rows = []
    extras = {}
    all_gates = {}
    for cfg in TRIALS:
        tid = cfg["id"]
        df = split(DATA[cfg["inst"]], "OOS")
        days = sorted(set(df.date))
        tr = run_cfg(df, cfg, 1)
        m, daily = metrics(tr, COMM, days)
        trs = run_cfg(df, cfg, 2)
        ms, _ = metrics(trs, COMM_STRESS, days)
        if len(tr):
            tr.to_csv(TRADES / f"OOS_{tid}.csv", index=False)
        else:
            pd.DataFrame().to_csv(TRADES / f"OOS_{tid}.csv", index=False)
        p = net_of(tr, COMM)
        boot_p = bootstrap_pvalue(p)
        is_row = IS.set_index("trial").loc[tid]
        v, gates = verdict(is_row, {**m, "net_usd_2x": ms.get("net_usd")}, boot_p)

        # full-sample daily (IS then OOS, calendar)
        full_days = sorted(set(DATA[cfg["inst"]].date))
        full_tr = pd.concat([is_trades[tid], tr], ignore_index=True) if len(is_trades[tid]) or len(tr) else pd.DataFrame()
        # rebuild full daily from full_tr
        if len(full_tr):
            pfull = net_of(full_tr, COMM)
            dfull = pfull.groupby(pd.to_datetime(full_tr["date"]).dt.date).sum().reindex(full_days, fill_value=0.0)
        else:
            dfull = pd.Series(0.0, index=full_days)
        lucky_all = lucky_windows(dfull, full_tr)
        lucky_is = lucky_windows(is_daily[tid], is_trades[tid])
        lucky_oos = lucky_windows(daily, tr)

        mc = {f"n{n}": mc_fixed_n(daily.values if len(daily) else np.array([0.0]), n) for n in (1, 2, 3)}

        extras[tid] = {
            "lucky_full": lucky_all,
            "lucky_IS": lucky_is,
            "lucky_OOS": lucky_oos,
            "mc_40sess_2000": mc,
            "boot_p": boot_p,
            "gates": {k: bool(vv) for k, vv in gates.items()},
        }
        oos_rows.append({
            "trial": tid, "sig": cfg["sig"], "inst": cfg["inst"], "stop": cfg["stop"],
            **{k: m.get(k) for k in keys},
            "net_usd_2x": ms.get("net_usd"), "pf_2x": ms.get("pf"),
            "boot_p": boot_p, "verdict": v,
            "lucky_frac_all_windows": lucky_all["frac_all_windows"],
            "lucky_frac_of_active": lucky_all["frac_of_active"],
            "lucky_n": lucky_all["n_lucky"],
            "lucky_n_windows": lucky_all["n_windows"],
            "lucky_n_active": lucky_all["n_with_min_trades"],
            "P500_1ct": mc["n1"]["P_plus500pct"], "Pruin_1ct": mc["n1"]["P_ruin_lt500"],
            "P500_2ct": mc["n2"]["P_plus500pct"], "Pruin_2ct": mc["n2"]["P_ruin_lt500"],
            "P500_3ct": mc["n3"]["P_plus500pct"], "Pruin_3ct": mc["n3"]["P_ruin_lt500"],
        })
        print(tid, "OOS trades", m["trades"], "net", m["net_usd"], "wr", m["win_rate"],
              "be", m["be_win_rate"], "pf", m["pf"], "p", round(boot_p, 4), v, flush=True)

    OOS = pd.DataFrame(oos_rows)
    OOS.to_csv(ROOT / "results_widestop_OOS.csv", index=False)
    (ROOT / "extras_widestop.json").write_text(json.dumps(extras, indent=1, default=str))
    print("wrote results_widestop_OOS.csv and extras_widestop.json", flush=True)
    print(OOS[["trial", "trades", "win_rate", "be_win_rate", "net_usd", "pf", "boot_p",
               "lucky_frac_all_windows", "P500_1ct", "P500_2ct", "P500_3ct", "verdict"]].to_string(), flush=True)
    assert "databento" not in sys.modules
    print("CONFIRMED: databento was never imported. $0 new spend.", flush=True)


if __name__ == "__main__":
    main()
