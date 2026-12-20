"""Daily Donchian 55/20 + 3xATR(20) micro-futures portfolio engine (PREREG.md v1.2)."""
import numpy as np, pandas as pd
MKTS = ["ES","NQ","RTY","GC","CL","6E"]           # signal parents
MICRO = {"ES":"MES","NQ":"MNQ","RTY":"M2K","GC":"MGC","CL":"MCL","6E":"M6E"}
PV = {"ES":5.0,"NQ":2.0,"RTY":5.0,"GC":10.0,"CL":100.0,"6E":12500.0}
TICK_USD = {"ES":1.25,"NQ":0.50,"RTY":0.50,"GC":1.00,"CL":1.00,"6E":1.25}
MARGIN = {"ES":.07,"NQ":.07,"RTY":.07,"GC":.06,"CL":.10,"6E":.03}
CLUSTER = {"ES","NQ","RTY"}
COMM = 0.85; RISK = 0.005; CLUSTER_RISK = 0.01; NOTIONAL_CAP = 2.0
VARIANTS = {"LS_F":(True,True),"LS_noF":(True,False),"LO_F":(False,True),"LO_noF":(False,False)}
IS_END = pd.Timestamp("2023-12-31"); OOS_START = pd.Timestamp("2024-01-01"); END = pd.Timestamp("2026-11-30")

def wilder_atr(h, l, c, n=20):
    pc = np.r_[np.nan, c[:-1]]
    tr = np.nanmax(np.vstack([h - l, np.abs(h - pc), np.abs(l - pc)]), axis=0)
    atr = np.full(len(c), np.nan)
    if len(c) > n:
        atr[n] = np.nanmean(tr[1:n+1])
        for i in range(n+1, len(c)): atr[i] = (atr[i-1]*(n-1) + tr[i]) / n
    return atr

class Data:
    def __init__(self):
        self.df = {m: pd.read_parquet(f"data/processed/{m}_held.parquet") for m in MKTS}
        cal = sorted(set().union(*[set(d.index) for d in self.df.values()]))
        self.cal = pd.DatetimeIndex(cal); T = len(cal)
        self.has = {}; self.o = {}; self.c = {}; self.roll = {}; self.oo = {}; self.calidx = {}; self.atr = {}
        self.mdf = {}
        for m, d in self.df.items():
            ci = self.cal.get_indexer(d.index); self.calidx[m] = ci
            h = np.zeros(T, bool); h[ci] = True; self.has[m] = h
            for name, col in (("o","o"),("c","c"),("oo","old_open")):
                a = np.full(T, np.nan); a[ci] = d[col].values; getattr(self, name)[m] = a
            r = np.zeros(T, bool); r[ci] = d.roll.values; self.roll[m] = r
            self.cf = getattr(self, "cf", {}); self.cf[m] = pd.Series(self.c[m]).ffill().values
            ac, ah, al = d.ac.values, d.ah.values, d.al.values
            atr = wilder_atr(ah, al, ac, 20)
            self.mdf[m] = dict(ac=ac, atr=atr, sma=pd.Series(ac).rolling(200).mean().values,
                               hi55=pd.Series(ac).shift(1).rolling(55).max().values,
                               lo55=pd.Series(ac).shift(1).rolling(55).min().values,
                               hi20=pd.Series(ac).shift(1).rolling(20).max().values,
                               lo20=pd.Series(ac).shift(1).rolling(20).min().values)
            a = np.full(T, np.nan); a[ci] = atr; self.atr[m] = a
        sp = pd.read_csv("hmm-spy-2026-11-30/data/processed/spy_panel.csv", parse_dates=["date"]).set_index("date")
        self.spy = sp
        self.cash = sp.cash_ret.reindex(self.cal, method="ffill").fillna(0).values

    def episodes(self, m, ls, filt):
        """Sizing-independent signal episodes in MARKET-day index (C1)."""
        x = self.mdf[m]; ac = x["ac"]; n = len(ac); eps = []; t = 200; pos = 0
        while t < n:
            if pos == 0:
                d = 0
                if ac[t] > x["hi55"][t] and (not filt or ac[t] > x["sma"][t]): d = 1
                elif ls and ac[t] < x["lo55"][t] and (not filt or ac[t] < x["sma"][t]): d = -1
                if d != 0 and not np.isnan(x["atr"][t]):
                    pos = d; a = t; best = ac[t]
                t += 1; continue
            best = max(best, ac[t]) if pos > 0 else min(best, ac[t])
            stop = (ac[t] < best - 3*x["atr"][t]) if pos > 0 else (ac[t] > best + 3*x["atr"][t])
            chan = (ac[t] < x["lo20"][t]) if pos > 0 else (ac[t] > x["hi20"][t])
            if stop or chan:
                eps.append((a, t, pos, "stop" if stop else "chan")); pos = 0
            t += 1
        if pos != 0: eps.append((a, n, pos, "open"))   # exit index n = beyond data
        return eps

def to_cal(D, m, eps, s, e):
    """Convert market-day episodes to calendar index; keep those with entry signal in [s, e)."""
    ci = D.calidx[m]; out = []
    for a, b, d, why in eps:
        ca = ci[a]
        if ca < s or ca >= e: continue
        cb = ci[b] if b < len(ci) else 10**9
        out.append((ca, cb, d))
    return out

def run(D, eps_cal, s, e, E0, cost_mult=1.0, keep=False):
    """eps_cal: {m: [(entry_sig_cal, exit_sig_cal, dir)]}. Period calendar indices [s, e] inclusive."""
    start = {}; 
    for m, L in eps_cal.items():
        for ca, cb, d in L: start.setdefault(ca, []).append((m, cb, d))
    pos = {m: 0 for m in MKTS}; last = {m: 0.0 for m in MKTS}; ep = {m: None for m in MKTS}
    pend_entry = {}; pend_exit = set(); E = E0; eq = np.empty(e - s + 1); eqi = np.empty(e - s + 1)
    interest = 0.0; trades = []; skips = {"zero":0, "cluster":0, "notional":0}; n_eps = 0
    conc = np.zeros(e - s + 1, int); marg = np.zeros(e - s + 1); cost_tot = 0.0; roll_cost = 0.0; blown = False
    cpc = {m: (COMM + TICK_USD[m]) * cost_mult for m in MKTS}
    for k, t in enumerate(range(s, e + 1)):
        pnl = 0.0
        for m in MKTS:
            if not D.has[m][t]: continue
            pv = PV[m]; o = D.o[m][t]; c = D.c[m][t]
            if pos[m] != 0 and D.roll[m][t]:
                pnl += pos[m] * (D.oo[m][t] - last[m]) * pv; last[m] = o
                cc = 2 * abs(pos[m]) * cpc[m]; pnl -= cc; cost_tot += cc; roll_cost += cc; ep[m]["pnl"] -= cc
                ep[m]["pnl"] += pos[m] * (D.oo[m][t] - ep[m]["ref"]) * pv; ep[m]["ref"] = o
            if m in pend_exit:
                g = pos[m] * (o - last[m]) * pv; cc = abs(pos[m]) * cpc[m]
                pnl += g - cc; cost_tot += cc
                ep[m]["pnl"] += pos[m] * (o - ep[m]["ref"]) * pv - cc
                tr = ep[m]; tr["exit_cal"] = t; trades.append(tr); ep[m] = None; pos[m] = 0; pend_exit.discard(m)
            if m in pend_entry:
                n, d, D_ = pend_entry.pop(m); pos[m] = n * d; last[m] = o; cc = n * cpc[m]
                pnl -= cc; cost_tot += cc; ep[m]["pnl"] = -cc; ep[m]["ref"] = o; ep[m]["entry_cal"] = t; ep[m]["entry_px"] = o
            if pos[m] != 0:
                pnl += pos[m] * (c - last[m]) * pv; last[m] = c
        it = E * D.cash[t] if k > 0 else 0.0; interest += it
        E += pnl; eq[k] = E; eqi[k] = E + interest
        if E <= 0: blown = True; eq[k:] = E; eqi[k:] = E + interest; break
        # mark episode refs to close for per-trade pnl
        for m in MKTS:
            if ep[m] is not None and pos[m] != 0 and D.has[m][t]:
                ep[m]["pnl"] += pos[m] * (D.c[m][t] - ep[m]["ref"]) * PV[m]; ep[m]["ref"] = D.c[m][t]
        nh = 0; mg = 0.0
        for m in MKTS:
            if pos[m] != 0:
                nh += 1; mg += abs(pos[m]) * D.cf[m][t] * PV[m] * MARGIN[m]
        conc[k] = nh; marg[k] = mg / E
        if t == e:  # C4 close all at final close
            for m in MKTS:
                if pos[m] != 0:
                    cc = abs(pos[m]) * cpc[m]; E -= cc; cost_tot += cc; ep[m]["pnl"] -= cc
                    ep[m]["exit_cal"] = t; trades.append(ep[m]); pos[m] = 0
            eq[k] = E; eqi[k] = E + interest; break
        # exits
        for m in MKTS:
            if ep[m] is not None and ep[m]["exit_sig"] == t and m not in pend_exit and D.has[m][t]:
                if m in pend_entry: pend_entry.pop(m); ep[m] = None
                else: pend_exit.add(m)
        # entries
        for m, cb, d in start.get(t, []):
            n_eps += 1
            if ep[m] is not None: skips.setdefault("busy", 0); skips["busy"] += 1; continue
            Dd = 3 * D.atr[m][t]; pv = PV[m]; c = D.c[m][t]
            n = int(np.floor(RISK * E / (Dd * pv)))
            if n <= 0: skips["zero"] += 1; continue
            if m in CLUSTER:
                cr = sum(ep[x]["risk"] for x in CLUSTER if ep[x] is not None and x not in pend_exit)
                n = min(n, int(np.floor((CLUSTER_RISK * E - cr) / (Dd * pv) + 1e-9)))
                if n <= 0: skips["cluster"] += 1; continue
            on = sum(abs(pos[x]) * D.cf[x][t] * PV[x] for x in MKTS if pos[x] != 0 and x not in pend_exit)
            on += sum(nn * D.cf[x][t] * PV[x] for x, (nn, _, _) in pend_entry.items())
            n = min(n, int(np.floor((NOTIONAL_CAP * E - on) / (c * pv) + 1e-9)))
            if n <= 0: skips["notional"] += 1; continue
            pend_entry[m] = (n, d, Dd)
            ep[m] = dict(m=m, dir=d, n=n, sig_cal=t, exit_sig=cb, risk=n * Dd * pv, pnl=0.0, ref=np.nan)
    kk = k + 1; eq = eq[:kk]; eqi = eqi[:kk]
    out = dict(E0=E0, eq=eq, eqi=eqi, trades=trades, skips=skips, n_eps=n_eps, conc=conc[:kk], marg=marg[:kk],
               cost=cost_tot, roll_cost=roll_cost, blown=blown, dates=D.cal[s:s+kk])
    return out

def metrics(r):
    eq = r["eq"]; E0 = r["E0"]; dates = r["dates"]
    yrs = max((dates[-1] - dates[0]).days / 365.25, 1e-9)
    def cg(x): return (x[-1] / E0) ** (1 / yrs) - 1 if x[-1] > 0 else -1.0
    full = np.r_[E0, eq]; ret = np.diff(full) / full[:-1]
    dd = (full / np.maximum.accumulate(full) - 1).min()
    sh = ret.mean() / ret.std() * np.sqrt(252) if ret.std() > 0 else 0.0
    tp = np.array([t["pnl"] for t in r["trades"]]) if r["trades"] else np.array([])
    pf = tp[tp > 0].sum() / -tp[tp < 0].sum() if (tp < 0).any() else (np.inf if (tp > 0).any() else np.nan)
    ne = r["n_eps"]; sk = r["skips"]
    return dict(net_pnl=eq[-1] - E0, cagr=cg(eq), cagr_tbill=cg(r["eqi"]), maxdd=dd, sharpe=sh, pf=pf,
                trades=len(tp), win=(tp > 0).mean() if len(tp) else np.nan, signals=ne,
                skip_zero_pct=sk["zero"] / ne if ne else np.nan, skip_cluster_pct=sk["cluster"] / ne if ne else np.nan,
                skip_notional_pct=sk["notional"] / ne if ne else np.nan,
                avg_held=r["conc"].mean(), max_held=int(r["conc"].max()), avg_margin=r["marg"].mean(),
                peak_margin=r["marg"].max(), costs=r["cost"], roll_costs=r["roll_cost"], blown=r["blown"])

def random_eps(D, m, eps_cal, s, e, rng):
    """C5: same count/dir/length episodes, random non-overlapping placement in market days within [s, e)."""
    if not eps_cal: return []
    ci = D.calidx[m]; md = ci[(ci >= s) & (ci <= e)]
    if len(md) < 2: return []
    pos_of = {c: i for i, c in enumerate(md)}
    Ls = []
    for ca, cb, d in eps_cal:
        a = pos_of[ca]; b = pos_of.get(cb, len(md) - 1) if cb <= e else len(md) - 1
        Ls.append((max(b - a, 1), d))
    N = len(md) - 1; tot = sum(L + 1 for L, _ in Ls)
    G = N - tot
    if G < 0: return []
    order = rng.permutation(len(Ls)); n = len(Ls)
    cuts = np.sort(rng.choice(G + n, n, replace=False)) - np.arange(n)   # stars and bars
    gaps = np.diff(np.r_[0, cuts]); out = []; p = 0
    for j, oi in enumerate(order):
        p += gaps[j]; L, d = Ls[oi]
        a = p; b = p + L
        if not np.isnan(D.atr[m][md[a]]):
            out.append((md[a], md[b] if b < len(md) else 10**9, d))
        p = b + 1
    return out
