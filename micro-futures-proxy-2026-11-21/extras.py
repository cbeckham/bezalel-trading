"""Benchmarks, yfinance real-futures cross-check, account + risk-of-ruin illustration."""
import json, numpy as np, pandas as pd, engine as E
IS_END = pd.Timestamp("2025-06-30").date()
def load(name):
    d = pd.read_csv(f"data/{name}_5m_rth.csv", index_col=0)
    d.index = pd.DatetimeIndex(pd.to_datetime(d.index, utc=True)).tz_convert("America/New_York")
    return E.add_indicators(d)
def summ(tr, comm=1.40):
    if not len(tr): return {"trades": 0}
    p = tr.usd_gross_slip - comm * (tr["contracts"] if "contracts" in tr else 1)
    w = p[p > 0]; l = p[p <= 0]
    return {"trades": len(p), "net_usd": round(p.sum(), 2), "avg_trade": round(p.mean(), 2),
            "pf": round(w.sum() / -l.sum(), 3) if l.sum() < 0 else None, "win_rate": round(len(w) / len(p), 3)}
out = {}
spx, ndx = load("SPX_dk"), load("NDX_dk")
for inst, df in [("MES", spx), ("MNQ", ndx)]:
    for per in ["IS", "OOS"]:
        m = pd.Index(df.date) <= IS_END if per == "IS" else pd.Index(df.date) > IS_END
        out[f"bench_intraday_long_{inst}_{per}"] = summ(E.benchmark(df[m], inst))
# real futures cross-check (Yahoo ES=F/NQ=F, 50 sessions, overlaps OOS)
es, nq = load("ES_yf"), load("NQ_yf")
for rule, inst, sm, df in [("R2", "MES", 1.0, es), ("R5", "MES", 0.6, es), ("R2", "MNQ", 1.0, nq), ("R3", "MNQ", 1.6, nq)]:
    out[f"yf_{rule}_{inst}_sm{sm}"] = summ(E.run_rule(df, rule, inst, sm))
    dk = spx if inst == "MES" else ndx
    dk = dk[pd.Index(dk.date) >= es.date.min()]
    out[f"dk_same_window_{rule}_{inst}_sm{sm}"] = summ(E.run_rule(dk, rule, inst, sm))
out["bench_intraday_long_MES_yf"] = summ(E.benchmark(es, "MES"))
# ---- account + ruin illustration (best selected MES trial by OOS net: R2_MES_V0) ----
tr = pd.read_csv("trades/OOS_R2_MES_V0.csv"); tr["net"] = tr.usd_gross_slip - 1.40
oos_days = sorted(set(spx[pd.Index(spx.date) > IS_END].date)); nd = len(oos_days)
daily = tr.groupby("date").net.sum().reindex([str(d) for d in oos_days], fill_value=0.0).values
for start in [2000, 5000]:
    eq = start + np.cumsum(daily); dd = (eq - np.maximum.accumulate(np.r_[start, eq])[1:]).min()
    out[f"fixed1_MES_{start}"] = {"end_equity": round(eq[-1], 2), "return_pct": round(100 * (eq[-1] / start - 1), 1),
        "max_dd_usd": round(dd, 2), "max_dd_pct_of_start": round(100 * dd / start, 1), "sessions": nd}
rng = np.random.default_rng(20261121)
def mc(per_contract_daily, f, start, n_paths=10000, sessions=40, stop=50.0, margin=50.0):
    ruin = hit = 0; ends = []
    for _ in range(n_paths):
        eq = start
        for d in rng.choice(per_contract_daily, sessions):
            n = int(min(eq * f / stop, eq / margin))
            if n < 1: break
            eq += n * d
            if eq < 500: break
        ruin += eq < 500; hit += eq >= 6 * start; ends.append(eq)
    return {"P_ruin_lt500": round(ruin / n_paths, 3), "P_plus500pct": round(hit / n_paths, 4), "median_end": round(float(np.median(ends)), 0)}
zero = daily - daily[daily != 0].mean() * (daily != 0)  # de-meaned trade days, zero edge
for label, series in [("R2_MES_V0_OOS_empirical", daily), ("zero_edge", zero)]:
    for f in [0.02, 0.10, 0.25, 0.50]:
        for start in [2000, 5000]:
            out[f"mc_{label}_f{f}_{start}"] = mc(series, f, start)
# post-hoc illustration (NOT preregistered, labeled): zero-edge, 2 trades every session, f=25%/50%
zt = (tr.net - tr.net.mean()).values
busy = np.array([zt[rng.integers(0, len(zt), 2)].sum() for _ in range(5000)])
for f in [0.25, 0.50]:
    out[f"posthoc_mc_zero_edge_2trades_per_day_f{f}_2000"] = mc(busy, f, 2000)
json.dump(out, open("extras_results.json", "w"), indent=1, default=str)
for k, v in out.items(): print(k, v)
