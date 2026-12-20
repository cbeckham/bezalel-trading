import numpy as np, pandas as pd, json
from engine import *
from run_all import D, EPS, PER, to_cal
out = []
# 1. capital conservation
for v in ["LS_F", "LO_noF"]:
    for sz in [100000, 1000000]:
        for p, (s, e) in PER.items():
            ec = {m: to_cal(D, m, EPS[v][m], s, e) for m in MKTS}
            r = run(D, ec, s, e, sz)
            out.append(f"conservation {v} {sz} {p}: final-E0={r['eq'][-1]-sz:.4f} sum(trade pnl)={sum(t['pnl'] for t in r['trades']):.4f}")
# 2. representative trades, recomputed by hand from held-contract prices
s, e = PER["OOS"]; ec = {m: to_cal(D, m, EPS["LS_F"][m], s, e) for m in MKTS}
r = run(D, ec, s, e, 100000)
for t in r["trades"][:4]:
    m = t["m"]; a, b = t["entry_cal"], t["exit_cal"]
    seg = D.df[m].loc[D.cal[a]:D.cal[b]]
    # manual: entry at open a, exit at open b (or close if final), roll legs
    pv = PV[m]; n = t["n"] * t["dir"]; px = seg.o.iloc[0]; g = 0; rolls = 0
    for d, row in seg.iloc[1:].iterrows():
        if row.roll: g += n * (row.old_open - px) * pv; px = row.o; rolls += 1
    endpx = seg.o.iloc[-1] if b != e else seg.c.iloc[-1]
    g += n * (endpx - px) * pv
    cost = abs(n) * (COMM + TICK_USD[m]) * (2 + 2 * rolls)
    sig = D.cal[t["sig_cal"]]; x = D.mdf[m]; mi = D.calidx[m].tolist().index(t["sig_cal"])
    out.append(f"trade {MICRO[m]} dir={t['dir']} n={t['n']} signal {sig.date()} adjclose={x['ac'][mi]:.2f} prior55hi={x['hi55'][mi]:.2f} prior55lo={x['lo55'][mi]:.2f} sma200={x['sma'][mi]:.2f} 3ATR={3*x['atr'][mi]:.2f} | entry {D.cal[a].date()} @ {seg.o.iloc[0]} {seg.sym.iloc[0]} exit {D.cal[b].date()} @ {endpx} {seg.sym.iloc[-1]} rolls={rolls} | manual net={g-cost:.2f} engine={t['pnl']:.2f}")
# 3. roll sample
rl = json.load(open("data/processed/roll_log.json"))
for m in ["ES", "CL", "GC"]:
    for x in rl[m]["rolls"][-2:]: out.append(f"roll {m} {x}")
open("AUDIT.md", "w").write("# Audit samples\n\n```\n" + "\n".join(out) + "\n```\n")
print("\n".join(out))
