"""Run all preregistered trials. Outputs results/*.csv, results/summary.json, trades/*.csv"""
import json, os, sys, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(__file__)); from engine import backtest, stats, bootstrap_ci, random_control
BASE = 'fb-scalping-strategy-2026-11-28'; P = f'{BASE}/data/processed'
RES = f'{BASE}/results'; os.makedirs(RES, exist_ok=True); os.makedirs(f'{RES}/trades', exist_ok=True)
SPLIT = pd.Timestamp('2023-12-01', tz='UTC')
MK = {  # name: (file stem, rth, base cost price units RT, $ multiplier, label)
 'EURUSD': ('EURUSD', False, 0.00019, 100000, 'HistData M1 bid (free)'),
 'SPX_proxy': ('SPX', True, 0.60, 50, 'HistData SPXUSD M1 (free CFD-style PROXY), $ at ES $50/pt'),
 'NDX_proxy': ('NDX', True, 1.10, 20, 'HistData NSXUSD M1 (free CFD-style PROXY), $ at NQ $20/pt'),
 'MES_fut': ('MES', True, 0.60, 50, 'Databento MES 1m cached (real futures, 2019-05+), $ at ES $50/pt (MES = 1/10)'),
 'MNQ_fut': ('MNQ', True, 1.10, 20, 'Databento MNQ 1m cached (real futures, 2019-05+), $ at NQ $20/pt (MNQ = 1/10)'),
}
def load(stem, tf, rth):
    f = f'{P}/{stem}_{tf}' + ('_rth' if rth else '') + '.csv'
    d = pd.read_csv(f, index_col=0); d.index = pd.to_datetime(d.index, utc=True)
    return d
def bh(d, mult):
    if len(d) == 0: return {}
    c = d.close; pts = c.iloc[-1] - d.open.iloc[0]; eq = c - d.open.iloc[0]
    dd = (eq.cummax().clip(lower=0) - eq).max()
    return dict(bh_first=str(d.index[0]), bh_last=str(d.index[-1]), bh_pts=pts, bh_usd=pts * mult, bh_maxdd_pts=dd, bh_maxdd_usd=dd * mult, bh_pct=pts / d.open.iloc[0] * 100)
rows, yearly, rnd = [], [], []
summary = {}
for name, (stem, rth, cost, mult, label) in MK.items():
    for tf, mode, trial in [('5min', 'touch', 'T1_main_5m_touch'), ('5min', 'close', 'S1_5m_close_through'), ('15min', 'touch', 'S2_15m_touch')]:
        d = load(stem, tf, rth)
        tr = backtest(d, exit_mode=mode, rth=rth)
        tr.to_csv(f'{RES}/trades/{name}_{trial}.csv', index=False)
        for split, sub in [('IS', tr[tr.entry_time < SPLIT]), ('OOS', tr[tr.entry_time >= SPLIT]), ('ALL', tr)]:
            dsub = d[d.index < SPLIT] if split == 'IS' else d[d.index >= SPLIT] if split == 'OOS' else d
            for cl, cm in [('zero', 0.0), ('base', 1.0), ('stress2x', 2.0)]:
                s = stats(sub, cost * cm, mult)
                lo, hi = bootstrap_ci(sub.gross - cost * cm) if len(sub) else (np.nan, np.nan)
                row = dict(market=name, trial=trial, split=split, costs=cl, data_first=str(dsub.index[0]) if len(dsub) else '', data_last=str(dsub.index[-1]) if len(dsub) else '', **s, ci95_exp_px_lo=lo, ci95_exp_px_hi=hi)
                if trial == 'T1_main_5m_touch' and cl == 'base' and rth: row.update(bh(dsub, mult))
                rows.append(row)
        if trial == 'T1_main_5m_touch':
            for y, g in tr.groupby(tr.entry_time.dt.year):
                for cl, cm in [('zero', 0.0), ('base', 1.0)]:
                    s = stats(g, cost * cm, mult); yearly.append(dict(market=name, year=y, costs=cl, **{k: s[k] for k in ['trades', 'win_rate', 'profit_factor', 'exp_R', 'total_px', 'total_usd', 'max_dd_usd']}))
            dy = d.groupby(d.index.year)
            if rth:
                for y, g in dy: yearly.append(dict(market=name, year=y, costs='buy_and_hold', total_px=g.close.iloc[-1] - g.open.iloc[0], total_usd=(g.close.iloc[-1] - g.open.iloc[0]) * mult))
            for split, sub, dsub in [('IS', tr[tr.entry_time < SPLIT], d[d.index < SPLIT]), ('OOS', tr[tr.entry_time >= SPLIT], d[d.index >= SPLIT])]:
                if len(sub) < 5 or len(dsub) == 0: continue
                sub = sub.copy(); dd_ = dsub.copy()
                rc = random_control(dd_, sub, cost, reps=1000, rth=rth)
                actual = (sub.gross - cost).mean()
                rnd.append(dict(market=name, split=split, costs='base', strat_exp_px=actual, rand_mean=rc.mean(), rand_p05=np.percentile(rc, 5), rand_p50=np.percentile(rc, 50), rand_p95=np.percentile(rc, 95), strat_percentile=(rc < actual).mean() * 100))
                print('random', name, split, rnd[-1])
        print('done', name, trial, len(tr))
pd.DataFrame(rows).to_csv(f'{RES}/metrics_all.csv', index=False)
pd.DataFrame(yearly).to_csv(f'{RES}/yearly.csv', index=False)
pd.DataFrame(rnd).to_csv(f'{RES}/random_control.csv', index=False)
