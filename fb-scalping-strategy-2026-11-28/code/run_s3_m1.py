"""S3 post-hoc: resolve intrabar stop/target order with HistData M1 (EURUSD, SPX, NDX proxies). Logged in TRIAL_LEDGER."""
import os, sys, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(__file__))
from engine import stats, bootstrap_ci, random_control
from engine_m1 import backtest_m1
from prep_data import load_m1, rth as rthf
BASE='fb-scalping-strategy-2026-11-28'; RES=f'{BASE}/results'; SPLIT=pd.Timestamp('2023-12-01',tz='UTC')
rows=[]; rnd=[]
for name, pair, stem, rth, cost, mult in [('EURUSD','EURUSD','EURUSD',False,0.00019,100000),('SPX_proxy','SPXUSD','SPX',True,0.60,50),('NDX_proxy','NSXUSD','NDX',True,1.10,20)]:
    m1 = load_m1(pair)
    if rth: m1 = rthf(m1).drop(columns='session')
    d = pd.read_csv(f'{BASE}/data/processed/{stem}_5min'+('_rth' if rth else '')+'.csv', index_col=0); d.index=pd.to_datetime(d.index,utc=True)
    tr = backtest_m1(d, m1, 5, rth); tr.to_csv(f'{RES}/trades/{name}_S3_5m_touch_M1resolved.csv', index=False)
    print(name, len(tr), 'unresolved', tr.attrs['unresolved'], tr.why.value_counts().to_dict())
    for split, sub in [('IS', tr[tr.entry_time<SPLIT]), ('OOS', tr[tr.entry_time>=SPLIT]), ('ALL', tr)]:
        for cl, cm in [('zero',0.0),('base',1.0),('stress2x',2.0)]:
            s = stats(sub, cost*cm, mult); lo, hi = bootstrap_ci(sub.gross-cost*cm)
            rows.append(dict(market=name, trial='S3_5m_touch_M1resolved', split=split, costs=cl, **s, ci95_exp_px_lo=lo, ci95_exp_px_hi=hi))
        if split != 'ALL':
            dsub = d[d.index<SPLIT] if split=='IS' else d[d.index>=SPLIT]
            rc = random_control(dsub, sub, cost, 1000, rth=rth); a=(sub.gross-cost).mean()
            rnd.append(dict(market=name, split=split, strat_exp_px=a, rand_p50=np.percentile(rc,50), rand_p95=np.percentile(rc,95), strat_percentile=(rc<a).mean()*100))
pd.DataFrame(rows).to_csv(f'{RES}/metrics_S3_M1resolved.csv', index=False)
pd.DataFrame(rnd).to_csv(f'{RES}/random_control_S3.csv', index=False)
print(pd.DataFrame(rnd).to_string())
