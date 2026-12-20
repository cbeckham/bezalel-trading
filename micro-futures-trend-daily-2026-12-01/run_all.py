"""Run the full preregistered grid + random controls + benchmarks. Writes results/*.csv/json."""
import json, sys, numpy as np, pandas as pd
from multiprocessing import Pool
from engine import *
SIZES = [5000, 10000, 15000, 25000, 35000, 50000, 75000, 100000]
EXPL = [250000, 500000, 1000000]   # exploratory only, labeled, not used for verdict
NSEED = 200
D = Data()
s_is = 0; e_is = int(D.cal.searchsorted(IS_END, "right")) - 1
s_oos = int(D.cal.searchsorted(OOS_START)); e_oos = len(D.cal) - 1
PER = {"IS": (s_is, e_is), "OOS": (s_oos, e_oos)}
EPS = {v: {m: D.episodes(m, *VARIANTS[v]) for m in MKTS} for v in VARIANTS}

def job(args):
    v, size, per = args; s, e = PER[per]
    ec = {m: to_cal(D, m, EPS[v][m], s, e) for m in MKTS}
    r = run(D, ec, s, e, size); mt = metrics(r)
    mt.update(variant=v, size=size, period=per)
    mt["net_pnl_2x"] = run(D, ec, s, e, size, cost_mult=2.0)["eq"][-1] - size
    bym = {}
    for t in r["trades"]: bym[t["m"]] = bym.get(t["m"], 0) + t["pnl"]
    mt["pnl_by_mkt"] = json.dumps({MICRO[k]: round(x, 2) for k, x in bym.items()})
    mt["net_ex_best_mkt"] = mt["net_pnl"] - (max(bym.values()) if bym and max(bym.values()) > 0 else 0)
    rng = np.random.default_rng(abs(hash((v, size, per))) % 2**32 if False else (SIZES + EXPL).index(size) * 1000 + list(VARIANTS).index(v) * 10 + (per == "OOS"))
    rn = []
    for k in range(NSEED):
        er = {m: random_eps(D, m, ec[m], s, e, rng) for m in MKTS}
        rr = run(D, er, s, e, size); rn.append(rr["eq"][-1] - size)
    rn = np.array(rn)
    mt.update(rand_median=float(np.median(rn)), rand_p90=float(np.percentile(rn, 90)),
              rand_p=float((rn >= mt["net_pnl"]).mean()), rand_mean=float(rn.mean()))
    trades = [dict(variant=v, size=size, period=per, market=MICRO[t["m"]], dir=t["dir"], n=t["n"],
                   signal=str(D.cal[t["sig_cal"]].date()), entry=str(D.cal[t["entry_cal"]].date()),
                   exit=str(D.cal[t["exit_cal"]].date()), entry_px=t["entry_px"], pnl=round(t["pnl"], 2)) for t in r["trades"]]
    return mt, trades, pd.Series(r["eq"], index=r["dates"]).rename(f"{v}_{size}_{per}")

if __name__ == "__main__":
    jobs = [(v, sz, p) for v in VARIANTS for sz in SIZES + EXPL for p in PER]
    with Pool(8) as pool: res = pool.map(job, jobs)
    import os; os.makedirs("results", exist_ok=True)
    rows = [r[0] for r in res]; tr = sum([r[1] for r in res], [])
    df = pd.DataFrame(rows); df["exploratory_size"] = df["size"].isin(EXPL)
    df.to_csv("results/grid.csv", index=False); pd.DataFrame(tr).to_csv("results/trades.csv", index=False)
    pd.concat([r[2] for r in res], axis=1).to_csv("results/equity_curves.csv")
    # signal episode counts (sizing-independent)
    ep = []
    for v in VARIANTS:
        for p, (s, e) in PER.items():
            for m in MKTS: ep.append(dict(variant=v, period=p, market=MICRO[m], episodes=len(to_cal(D, m, EPS[v][m], s, e))))
    pd.DataFrame(ep).to_csv("results/episode_counts.csv", index=False)
    # risk per 1 micro contract at each signal (why round-down happens)
    rk = []
    for m in MKTS:
        for a, b, d, why in EPS["LS_F"][m]:
            t = D.calidx[m][a]; rk.append(dict(market=MICRO[m], date=D.cal[t], risk_1ct=3 * D.atr[m][t] * PV[m]))
    rk = pd.DataFrame(rk); rk["period"] = np.where(rk.date <= IS_END, "IS", "OOS")
    rk.groupby(["market", "period"]).risk_1ct.describe()[["count", "min", "50%", "max"]].round(0).to_csv("results/risk_per_contract.csv")
    print("done", len(df))
