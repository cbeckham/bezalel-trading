"""Stage IS: all 16 trials, freeze selection. Stage OOS: all 16 trials, no re-tuning."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

import engine as E

ROOT = Path("micro-futures-realdata-2026-11-21")
PROC = ROOT / "data" / "processed"
TRADES = ROOT / "trades"
TRADES.mkdir(exist_ok=True)

IS_END = pd.Timestamp("2023-12-29").date()
OOS_START = pd.Timestamp("2024-01-02").date()
N_TRIALS = 16
BONFERRONI = 0.05 / N_TRIALS
RNG_SEED = 20261121


def load(inst: str) -> pd.DataFrame:
    path = PROC / f"{inst}_5m_rth.parquet"
    d = pd.read_parquet(path)
    d.index = pd.DatetimeIndex(pd.to_datetime(d.index, utc=True)).tz_convert("America/New_York")
    return E.add_indicators(d)


print("loading processed bars...", flush=True)
DATA = {"MES": load("MES"), "MNQ": load("MNQ")}
print("MES", DATA["MES"].index.min(), DATA["MES"].index.max(), "days", DATA["MES"].date.nunique(), flush=True)
print("MNQ", DATA["MNQ"].index.min(), DATA["MNQ"].index.max(), "days", DATA["MNQ"].date.nunique(), flush=True)


def split(df, period):
    if period == "IS":
        return df[pd.Index(df.date) <= IS_END]
    return df[pd.Index(df.date) >= OOS_START]


def net_series(tr, comm):
    if tr is None or len(tr) == 0:
        return pd.Series(dtype=float)
    return tr.usd_gross_slip - comm


def metrics(tr, comm, alldays):
    p = net_series(tr, comm)
    empty = {
        "trades": 0, "win_rate": None, "avg_win": None, "avg_loss": None, "pf": None,
        "net_usd": 0.0, "avg_trade": None, "t_stat": None, "max_dd_usd": 0.0,
        "sharpe_ann": None, "sr_daily": 0.0, "skew": 0.0, "kurt": 3.0, "ndays": len(alldays),
        "frac_profit_lt_100": None, "frac_abs_pnl_lt_100": None,
    }
    if len(p) == 0:
        return empty
    w, ls = p[p > 0], p[p <= 0]
    daily = p.groupby(tr.date).sum().reindex(alldays, fill_value=0.0)
    eq = daily.cumsum()
    dd = (eq - eq.cummax()).min()
    sr_d = float(daily.mean() / daily.std()) if daily.std() > 0 else 0.0
    pf = float(w.sum() / -ls.sum()) if ls.sum() < 0 else (np.inf if w.sum() > 0 else None)
    t_stat = float(p.mean() / (p.std(ddof=1) / np.sqrt(len(p)))) if len(p) > 2 and p.std(ddof=1) > 0 else 0.0
    return {
        "trades": int(len(p)),
        "win_rate": round(float(len(w) / len(p)), 3),
        "avg_win": round(float(w.mean()), 2) if len(w) else 0.0,
        "avg_loss": round(float(ls.mean()), 2) if len(ls) else 0.0,
        "pf": None if pf is None else (round(pf, 3) if np.isfinite(pf) else "inf"),
        "net_usd": round(float(p.sum()), 2),
        "avg_trade": round(float(p.mean()), 2),
        "t_stat": round(t_stat, 2),
        "max_dd_usd": round(float(dd), 2),
        "sharpe_ann": round(sr_d * np.sqrt(252), 2),
        "sr_daily": sr_d,
        "skew": float(stats.skew(daily)),
        "kurt": float(stats.kurtosis(daily, fisher=False)),
        "ndays": int(len(daily)),
        "frac_profit_lt_100": (round(float((p[p > 0] < 100).mean()), 3) if (p > 0).any() else None),
        "frac_abs_pnl_lt_100": round(float((p.abs() < 100).mean()), 3),
    }


def bootstrap_pvalue(tr, comm, n=20000, seed=RNG_SEED):
    p = net_series(tr, comm)
    if len(p) == 0:
        return 1.0
    m = float(p.mean())
    if m <= 0:
        return 1.0
    z = p.values - m
    rng = np.random.default_rng(seed)
    means = np.array([rng.choice(z, size=len(z), replace=True).mean() for _ in range(n)])
    return float((1 + np.sum(means >= m)) / (n + 1))


def run_one(cfg, period, stress=False):
    slip = 2 if stress else 1
    comm = E.COMM_STRESS if stress else E.COMM_RT
    df = split(DATA[cfg["inst"]], period)
    # indicators already computed on the full series (includes pre-period warmup for OOS)
    tr = E.run_trial_cfg(df, cfg, slip_ticks=slip)
    days = sorted(set(df.date))
    return tr, metrics(tr, comm, days), comm


def select_primary(is_rows: pd.DataFrame):
    eligible = is_rows[(is_rows.trades >= 200) & (is_rows.net_usd > 0)]
    if len(eligible):
        b = eligible.sort_values("net_usd", ascending=False).iloc[0]
        return {"trial": b.trial, "reason": "highest IS net $ among IS trades>=200 and IS net>0", "eligible": True}
    have = is_rows[is_rows.trades >= 200]
    if len(have):
        b = have.sort_values("net_usd", ascending=False).iloc[0]
        return {"trial": b.trial, "reason": "no IS-eligible trial; highest IS net $ among trades>=200 (descriptive only)", "eligible": False}
    b = is_rows.sort_values("net_usd", ascending=False).iloc[0]
    return {"trial": b.trial, "reason": "no trial with 200 IS trades; highest IS net $ overall (descriptive only)", "eligible": False}


def audit_samples(period="IS"):
    """Print a few trades with surrounding 5-minute bars for the implementation audit."""
    lines = [f"# Implementation audit samples ({period})", ""]
    picks = [
        ("R2_MES_TOD", 0),
        ("R2_MES_TOD", 1),
        ("R5_MES_RV12", 0),
        ("R5_MES_RV12", 1),
        ("R7_MES_T30", 0),
        ("R7_MES_T30", 1),
    ]
    for trial_id, k in picks:
        path = TRADES / f"{period}_{trial_id}.csv"
        if not path.exists():
            lines.append(f"- {trial_id} trade {k}: no file")
            continue
        tr = pd.read_csv(path)
        if len(tr) <= k:
            lines.append(f"- {trial_id} trade {k}: only {len(tr)} trades")
            continue
        row = tr.iloc[k]
        inst = trial_id.split("_")[1]
        day = pd.Timestamp(row.date).date() if not isinstance(row.date, pd.Timestamp) else row.date
        # date may be a string
        day = pd.Timestamp(row["date"]).date()
        bars = DATA[inst][pd.Index(DATA[inst].date) == day]
        lines.append(f"## {trial_id} {period} trade #{k+1}")
        lines.append(f"dir={row.dir} entry={row.entry} exit={row['exit']} pts={row.pts} "
                     f"usd_gross_slip={row.usd_gross_slip} entry_time={row.entry_time} exit_time={row.exit_time}")
        # show a few bars around entry
        et = pd.Timestamp(row.entry_time)
        if et.tzinfo is None:
            et = et.tz_localize("America/New_York")
        else:
            et = et.tz_convert("America/New_York")
        window = bars[(bars.index >= et - pd.Timedelta(minutes=20)) & (bars.index <= et + pd.Timedelta(minutes=20))]
        if len(window):
            lines.append(window[["open", "high", "low", "close", "volume"]].to_string())
        lines.append("")
    (ROOT / "AUDIT_SAMPLES.md").write_text("\n".join(lines) + "\n")
    print("wrote AUDIT_SAMPLES.md", flush=True)


def dsr_prob(row, sr0):
    if not row.trades:
        return np.nan
    sr = row.sr_daily
    T = row.ndays
    den = np.sqrt(max(1 - row["skew"] * sr + (row["kurt"] - 1) / 4 * sr ** 2, 1e-9))
    return float(stats.norm.cdf((sr - sr0) * np.sqrt(max(T - 1, 1)) / den))


def verdict_row(row, is_row, primary):
    is_net = is_row.net_usd
    is_net2 = is_row.net_usd_2x
    p = row.boot_p
    pf = row.pf if row.pf != "inf" else 999
    try:
        pf = float(pf) if pf is not None and not (isinstance(pf, float) and np.isnan(pf)) else 0.0
    except (TypeError, ValueError):
        pf = 0.0
    gates = {
        "is_net_pos": is_net > 0,
        "is_net_2x_pos": is_net2 > 0,
        "oos_net_pos": row.net_usd > 0,
        "oos_net_2x_pos": row.net_usd_2x > 0,
        "oos_pf_gt_1_2": pf > 1.2,
        "oos_trades_ge_200": row.trades >= 200,
        "boot_bonferroni": p < BONFERRONI,
    }
    if all(gates.values()):
        return "SURVIVES -> review only", gates
    if is_net > 0 and row.net_usd > 0 and not all(gates.values()):
        return "MARGINAL (net>0 both periods at base, failed other gate)", gates
    return "REJECT", gates


if __name__ == "__main__":
    stage = sys.argv[1] if len(sys.argv) > 1 else "IS"
    if stage == "IS":
        rows = []
        for cfg in E.TRIALS:
            tr, m, _ = run_one(cfg, "IS", False)
            _, ms, _ = run_one(cfg, "IS", True)
            if len(tr):
                tr.to_csv(TRADES / f"IS_{cfg['id']}.csv", index=False)
            else:
                pd.DataFrame().to_csv(TRADES / f"IS_{cfg['id']}.csv", index=False)
            rows.append({
                "trial": cfg["id"], "rule": cfg["rule"], "inst": cfg["inst"], "variant": cfg["id"].split("_", 2)[-1],
                **{k: m.get(k) for k in [
                    "trades", "win_rate", "avg_win", "avg_loss", "pf", "net_usd", "avg_trade",
                    "t_stat", "max_dd_usd", "sharpe_ann", "sr_daily",
                    "frac_profit_lt_100", "frac_abs_pnl_lt_100", "ndays",
                ]},
                "net_usd_2x": ms.get("net_usd"),
                "pf_2x": ms.get("pf"),
            })
            print(cfg["id"], "IS trades", m["trades"], "net", m["net_usd"], "pf", m["pf"], "2x", ms.get("net_usd"), flush=True)
        R = pd.DataFrame(rows)
        R.to_csv(ROOT / "results_IS.csv", index=False)
        primary = select_primary(R)
        frozen = {
            "frozen_at": pd.Timestamp.now(tz="America/Los_Angeles").isoformat(),
            "n_trials": N_TRIALS,
            "bonferroni_alpha": BONFERRONI,
            "primary": primary,
            "is_net_ranked": R.sort_values("net_usd", ascending=False)[["trial", "trades", "net_usd", "pf", "net_usd_2x"]].to_dict(orient="records"),
        }
        (ROOT / "SELECTION_FROZEN.json").write_text(json.dumps(frozen, indent=1, default=str))
        print("FROZEN PRIMARY", json.dumps(primary), flush=True)
        audit_samples("IS")
    elif stage == "OOS":
        frozen = json.loads((ROOT / "SELECTION_FROZEN.json").read_text())
        isr = pd.read_csv(ROOT / "results_IS.csv").set_index("trial")
        rows = []
        boot = {}
        for cfg in E.TRIALS:
            tr, m, comm = run_one(cfg, "OOS", False)
            _, ms, _ = run_one(cfg, "OOS", True)
            if len(tr):
                tr.to_csv(TRADES / f"OOS_{cfg['id']}.csv", index=False)
            else:
                pd.DataFrame().to_csv(TRADES / f"OOS_{cfg['id']}.csv", index=False)
            pval = bootstrap_pvalue(tr, comm)
            boot[cfg["id"]] = pval
            rows.append({
                "trial": cfg["id"],
                "selected_primary": cfg["id"] == frozen["primary"]["trial"],
                **{k: m.get(k) for k in [
                    "trades", "win_rate", "avg_win", "avg_loss", "pf", "net_usd", "avg_trade",
                    "t_stat", "max_dd_usd", "sharpe_ann", "sr_daily", "skew", "kurt", "ndays",
                    "frac_profit_lt_100", "frac_abs_pnl_lt_100",
                ]},
                "net_usd_2x": ms.get("net_usd"),
                "pf_2x": ms.get("pf"),
                "boot_p": pval,
            })
            print(cfg["id"], "OOS trades", m["trades"], "net", m["net_usd"], "pf", m["pf"], "p", pval, flush=True)
        R = pd.DataFrame(rows)
        srs = isr.sr_daily.dropna().values
        vs = np.var(srs, ddof=1) if len(srs) > 1 else 0.0
        g = 0.5772156649
        N = N_TRIALS
        sr0 = float(np.sqrt(vs) * ((1 - g) * stats.norm.ppf(1 - 1 / N) + g * stats.norm.ppf(1 - 1 / (N * np.e)))) if vs > 0 else 0.0
        R["dsr_prob"] = R.apply(lambda r: round(dsr_prob(r, sr0), 3), axis=1)
        verdicts, all_gates = [], []
        for _, row in R.iterrows():
            v, gates = verdict_row(row, isr.loc[row.trial], frozen["primary"])
            verdicts.append(v)
            all_gates.append(gates)
        R["verdict"] = verdicts
        R.to_csv(ROOT / "results_OOS.csv", index=False)
        (ROOT / "dsr_params.json").write_text(json.dumps({"sr0_daily_threshold": sr0, "N": N, "boot_p": {k: float(v) for k,v in boot.items()}, "gates": {r["trial"]: {kk: bool(vv) for kk,vv in g.items()} for r, g in zip(rows, all_gates)}}, indent=1))
        print(R[["trial", "trades", "net_usd", "pf", "net_usd_2x", "boot_p", "dsr_prob", "verdict"]].to_string(), flush=True)
    else:
        raise SystemExit(f"unknown stage {stage}")
