import json, numpy as np, pandas as pd
from engine import *
D = Data(); out = {}
# Corroboration vs Yahoo (front-month settlement-ish closes; Databento = UTC-day last trade)
cor = []
for m, y in [("ES","ES"),("GC","GC"),("CL","CL"),("6E","6E")]:
    j = json.load(open(f"data/external/yahoo_{y}.json"))["chart"]["result"][0]
    ys = pd.Series(j["indicators"]["quote"][0]["close"], index=pd.to_datetime(j["timestamp"], unit="s").normalize())
    h = D.df[m]
    for d in h.index[-6:-1]:
        yy = ys[ys.index.normalize() == d]
        if len(yy): cor.append(dict(mkt=m, date=str(d.date()), databento_close=h.loc[d, "c"], contract=h.loc[d, "sym"], yahoo_close=round(float(yy.iloc[0]), 4), diff_pct=round((h.loc[d, "c"] / yy.iloc[0] - 1) * 100, 3)))
pd.DataFrame(cor).to_csv("results/corroboration.csv", index=False)
print(pd.DataFrame(cor).to_string())
def stats(eq, dates):
    eq = np.asarray(eq); yrs = (dates[-1] - dates[0]).days / 365.25
    r = np.diff(eq) / eq[:-1]; dd = (eq / np.maximum.accumulate(eq) - 1).min()
    return dict(cagr=(eq[-1] / eq[0]) ** (1 / yrs) - 1, maxdd=dd, sharpe=r.mean() / r.std() * np.sqrt(252))
h = D.df["ES"]; c = h.c.values; o = h.o.values; oo = h.old_open.values; rl = h.roll.values
ret = np.r_[0, [ (oo[i] / c[i-1]) * (c[i] / o[i]) - 1 if rl[i] else c[i] / c[i-1] - 1 for i in range(1, len(c))]]
es = pd.Series(ret, index=h.index)
cash = pd.Series(D.cash, index=D.cal).reindex(h.index).fillna(0)
sp = D.spy; spy_r = sp.simple_ret.fillna(0); sma = sp.adj_close.rolling(200).mean()
inn = (sp.adj_close > sma).shift(1).fillna(False).astype(bool)
sw = inn.astype(int).diff().abs().fillna(0)
r200 = np.where(inn, spy_r, sp.cash_ret) - sw * 0.0005
r200 = pd.Series(r200, index=sp.index)
# independent re-implementation of the 200-day rule with an explicit loop (reconciliation)
ac = sp.adj_close.values; rr = []; state = False
for i in range(len(ac)):
    st = state; 
    rr.append((spy_r.iloc[i] if st else sp.cash_ret.iloc[i]) - (0.0005 if i > 0 and st != prev else 0) if i > 0 else 0); prev = st
    state = (i >= 199) and ac[i] > ac[i-199:i+1].mean()
rr = pd.Series(rr, index=sp.index)
for per, (a, b) in {"IS": ("2010-06-07", "2023-12-31"), "OOS": ("2024-01-01", "2026-11-30")}.items():
    def eqof(rs): rs = rs.loc[a:b]; return np.r_[1, np.cumprod(1 + rs.values)], rs.index
    res = {}
    for name, rs in [("BH_MES_1x_excess", es), ("BH_MES_1x_plus_tbill", es + cash), ("SPY_buyhold_TR", spy_r),
                     ("SPY_200d_rule", r200), ("SPY_200d_rule_loop_recon", rr), ("Tbill_IRX", sp.cash_ret)]:
        e_, d_ = eqof(rs); res[name] = {k: round(float(v), 4) for k, v in stats(e_, d_).items()}
    out[per] = res
json.dump(out, open("results/benchmarks.json", "w"), indent=1); print(json.dumps(out, indent=1))
