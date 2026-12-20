import pandas as pd, numpy as np
P='fb-scalping-strategy-2026-11-28/data/processed'
def L(f):
    d=pd.read_csv(f'{P}/{f}.csv',index_col=0); d.index=pd.to_datetime(d.index,utc=True); return d
out=[]
for f in ['EURUSD_5min','SPX_5min_rth','NDX_5min_rth','MES_5min_rth','MNQ_5min_rth']:
    d=L(f); y=d.groupby(d.index.year).size()
    bad=((d.high<d[['open','close']].max(axis=1))|(d.low>d[['open','close']].min(axis=1))).sum()
    out.append(f"{f}: bars/year {y.to_dict()}; OHLC-inconsistent bars {bad}; doji share {(d.close==d.open).mean():.3f}")
    if 'n1m' in d: out.append(f"  5m bars built from <5 M1 bars: {(d.n1m<5).mean():.3%}")
for a,b in [('SPX_5min_rth','MES_5min_rth'),('NDX_5min_rth','MNQ_5min_rth')]:
    x=L(a).close; z=L(b).close; j=pd.concat([x,z],axis=1,keys=['proxy','fut']).dropna()
    r=j.diff().dropna(); r=r[r.index.to_series().diff()==pd.Timedelta('5min')]
    out.append(f"{a} vs {b}: overlap bars {len(j)}, corr of 5m returns {r.proxy.corr(r.fut):.4f}, median |basis| pts {(j.proxy-j.fut).abs().median():.2f}")
    # agreement of 'fully outside band' events
open('fb-scalping-strategy-2026-11-28/DATA_CHECKS.md','w').write('# Data checks\n\n'+'\n'.join('- '+o for o in out)+'\n')
print('\n'.join(out))
