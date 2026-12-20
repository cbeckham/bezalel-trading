import pandas as pd, numpy as np, json
g = pd.read_csv("results/grid.csv"); P = g[~g.exploratory_size]
SIZES = sorted(P["size"].unique()); rows = []
for v in P.variant.unique():
    for s in sorted(g["size"].unique()):
        i = g[(g.variant == v) & (g["size"] == s) & (g.period == "IS")].iloc[0]; o = g[(g.variant == v) & (g["size"] == s) & (g.period == "OOS")].iloc[0]
        isg = (i.cagr > 0) and (i.pf > 1.2) and (i.sharpe > 0.4) and (i.rand_p < 0.0125)
        oos_all = (o.net_pnl > 0) and (o.pf > 1.1) and (o.rand_p < 0.10) and (o.net_pnl_2x > 0) and (o.maxdd >= -0.25)
        verdict = "PAPER CANDIDATE" if isg and oos_all and o.net_ex_best_mkt > 0 else ("MARGINAL" if isg and o.net_pnl > 0 else "REJECTED")
        robust_pt = (i.net_pnl > 0) and (o.net_pnl > 0) and (o.rand_p < 0.10) and (o.net_pnl_2x > 0) and (o.peak_margin <= 0.5)
        rows.append(dict(variant=v, size=s, exploratory=s not in SIZES, IS_gate=isg, IS_rand_p=i.rand_p, IS_sharpe=round(i.sharpe, 3),
                         OOS_net=round(o.net_pnl), OOS_gate=oos_all, OOS_rand_p=o.rand_p, verdict=verdict, be_point=o.net_pnl > 0, robust_point=robust_pt))
G = pd.DataFrame(rows); G.to_csv("results/gates.csv", index=False); print(G.to_string())
mins = {}
for v in G.variant.unique():
    x = G[(G.variant == v) & (~G.exploratory)].sort_values("size")
    def smallest(col):
        for k in range(len(x)):
            if x[col].iloc[k:].all(): return int(x["size"].iloc[k])
        return None
    mins[v] = dict(break_even_min=smallest("be_point"), robust_min=smallest("robust_point"))
print(mins); json.dump(mins, open("results/min_account.json", "w"), indent=1)
