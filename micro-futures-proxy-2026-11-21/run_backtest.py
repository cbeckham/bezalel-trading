"""Stage 1 (IS all 33 trials -> ledger + frozen selection) then Stage 2 (OOS for all, selected flagged)."""
import json, sys, numpy as np, pandas as pd
from scipy import stats
import engine as E
IS_END = pd.Timestamp("2025-06-30").date(); OOS_START = pd.Timestamp("2025-07-01").date()
def load(name):
    d = pd.read_csv(f"data/{name}_5m_rth.csv", index_col=0)
    d.index = pd.DatetimeIndex(pd.to_datetime(d.index, utc=True)).tz_convert("America/New_York")
    return E.add_indicators(d)
DATA = {"MES": load("SPX_dk"), "MNQ": load("NDX_dk")}
def split(df, period):
    m = pd.Index(df.date) <= IS_END if period == "IS" else pd.Index(df.date) >= OOS_START
    return df[m]
def net(tr, comm):
    if not len(tr): return pd.Series(dtype=float)
    ncon = tr["contracts"] if "contracts" in tr else 1
    return tr.usd_gross_slip - comm * ncon
def metrics(tr, comm, alldays):
    p = net(tr, comm)
    if len(p) == 0: return {"trades": 0}
    w, ls = p[p > 0], p[p <= 0]
    daily = p.groupby(tr.date).sum().reindex(alldays, fill_value=0.0)
    eq = daily.cumsum(); dd = (eq - eq.cummax()).min()
    sr_d = daily.mean() / daily.std() if daily.std() > 0 else 0
    return {"trades": int(len(p)), "win_rate": round(len(w) / len(p), 3), "avg_win": round(w.mean(), 2) if len(w) else 0,
            "avg_loss": round(ls.mean(), 2) if len(ls) else 0, "pf": round(w.sum() / -ls.sum(), 3) if ls.sum() < 0 else np.inf,
            "net_usd": round(p.sum(), 2), "avg_trade": round(p.mean(), 2),
            "t_stat": round(p.mean() / (p.std(ddof=1) / np.sqrt(len(p))), 2) if len(p) > 2 else 0,
            "max_dd_usd": round(dd, 2), "sharpe_ann": round(sr_d * np.sqrt(252), 2), "sr_daily": sr_d,
            "skew": float(stats.skew(daily)), "kurt": float(stats.kurtosis(daily, fisher=False)), "ndays": len(daily)}
def run_trial(rule, inst, var, period, stress=False):
    slip = 2 if stress else 1; comm = 2.80 if stress else 1.40
    if rule == "R6":
        z = {"V0": 2.0, "V1": 1.5, "V2": 2.5}[var]
        tr = E.run_spread(split(DATA["MES"], period), split(DATA["MNQ"], period), z, slip)
        days = sorted(set(split(DATA["MES"], period).date))
    else:
        sm = {"V0": 1.0, "V1": 0.6, "V2": 1.6}[var]
        df = split(DATA[inst], period); tr = E.run_rule(df, rule, inst, sm, slip); days = sorted(set(df.date))
    return tr, metrics(tr, comm, days)
TRIALS = [(r, i, v) for r in ["R1", "R2", "R3", "R4", "R5"] for i in ["MES", "MNQ"] for v in ["V0", "V1", "V2"]] + [("R6", "SPRD", v) for v in ["V0", "V1", "V2"]]
assert len(TRIALS) == 33
stage = sys.argv[1]
if stage == "IS":
    rows = []
    for (r, i, v) in TRIALS:
        tr, m = run_trial(r, i, v, "IS"); _, ms = run_trial(r, i, v, "IS", True)
        tr.to_csv(f"trades/IS_{r}_{i}_{v}.csv", index=False)
        rows.append({"trial": f"{r}_{i}_{v}", "rule": r, "inst": i, "var": v, **{k: m.get(k) for k in ["trades","win_rate","avg_win","avg_loss","pf","net_usd","avg_trade","t_stat","max_dd_usd","sharpe_ann","sr_daily"]}, "net_usd_2x": ms.get("net_usd")})
        print(rows[-1]["trial"], rows[-1]["trades"], rows[-1]["net_usd"], rows[-1]["pf"], flush=True)
    R = pd.DataFrame(rows); R.to_csv("results_IS.csv", index=False)
    sel = {}
    for (r, i), g in R.groupby(["rule", "inst"]):
        g2 = g[g.trades >= 100]
        if len(g2) == 0: sel[f"{r}_{i}"] = None; continue
        b = g2.sort_values("net_usd", ascending=False).iloc[0]
        ispass = bool(b.trades >= 100 and b.pf >= 1.15 and b.net_usd_2x > 0)
        sel[f"{r}_{i}"] = {"trial": b.trial, "is_pass": ispass}
    json.dump({"frozen_at": pd.Timestamp.now(tz="America/Los_Angeles").isoformat(), "selection": sel}, open("SELECTION_FROZEN.json", "w"), indent=1)
    print(json.dumps(sel, indent=1))
elif stage == "OOS":
    sel = json.load(open("SELECTION_FROZEN.json"))["selection"]; chosen = {v["trial"] for v in sel.values() if v}
    isr = pd.read_csv("results_IS.csv").set_index("trial")
    rows = []
    for (r, i, v) in TRIALS:
        tr, m = run_trial(r, i, v, "OOS"); _, ms = run_trial(r, i, v, "OOS", True)
        tr.to_csv(f"trades/OOS_{r}_{i}_{v}.csv", index=False)
        rows.append({"trial": f"{r}_{i}_{v}", "selected": f"{r}_{i}_{v}" in chosen, **{k: m.get(k) for k in ["trades","win_rate","avg_win","avg_loss","pf","net_usd","avg_trade","t_stat","max_dd_usd","sharpe_ann","sr_daily","skew","kurt","ndays"]}, "net_usd_2x": ms.get("net_usd"), "pf_2x": ms.get("pf")})
    R = pd.DataFrame(rows)
    # Deflated Sharpe (Bailey & Lopez de Prado 2014): N=33, variance of trial SRs from IS
    srs = isr.sr_daily.dropna().values; N = 33; vs = np.var(srs, ddof=1); g = 0.5772156649
    sr0 = np.sqrt(vs) * ((1 - g) * stats.norm.ppf(1 - 1 / N) + g * stats.norm.ppf(1 - 1 / (N * np.e)))
    def dsr(row):
        if not row.trades: return np.nan
        sr = row.sr_daily; T = row.ndays
        den = np.sqrt(max(1 - row["skew"] * sr + (row["kurt"] - 1) / 4 * sr ** 2, 1e-9))
        return stats.norm.cdf((sr - sr0) * np.sqrt(T - 1) / den)
    R["dsr_prob"] = R.apply(dsr, axis=1).round(3)
    def verdict(row):
        r, i, v = row.trial.split("_")
        s = sel.get(f"{r}_{i}")
        if not row.selected: return "not selected (logged)"
        if not s["is_pass"]: return "REJECT (failed IS)"
        ok = row.trades >= 50 and row.pf >= 1.10 and row.net_usd_2x > 0 and row.t_stat >= 2.0
        if ok: return "SURVIVES -> review only"
        return "MARGINAL (OOS net>0 base, failed other test)" if row.net_usd > 0 else "REJECT (failed OOS)"
    R["verdict"] = R.apply(verdict, axis=1); R.to_csv("results_OOS.csv", index=False)
    json.dump({"sr0_daily_threshold": sr0, "N": N}, open("dsr_params.json", "w"))
    print(R.drop(columns=["sr_daily","skew","kurt","ndays"]).to_string())
