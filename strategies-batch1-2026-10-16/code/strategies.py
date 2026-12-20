"""Five candidates. Each fn(params, P, F) -> target weight DataFrame (decided at close)."""
import numpy as np, pandas as pd
from engine import monthly
SECT = ['XLB','XLE','XLF','XLI','XLK','XLP','XLU','XLV','XLY']
def _fred(F, k, idx):  # FRED value for date t is published next business day -> lag 1 extra day
    return F[k].reindex(idx.union(F[k].index)).ffill().reindex(idx).shift(1)
def real_yield_switch(p, P, F):
    """Hold QQQ; month-end: if DFII10 rose > thr pts over L months -> T-bills next month."""
    idx=P.index; ry=_fred(F,'DFII10',idx); chg=ry-ry.shift(21*p['L'])
    out = chg > p['thr']
    w = pd.DataFrame({'QQQ':(~out).astype(float),'CASH':out.astype(float)}, index=idx)
    w[chg.isna()] = np.nan; return monthly(w)
def vol_target(p, P, F):
    """QQQ weight = min(1, tv / realised vol(win)); rest T-bills. Rebalance weekly (Fri) if |dw|>0.10."""
    r=P['QQQ'].pct_change(); vol=r.rolling(p['win']).std()*np.sqrt(252)
    tgt=(p['tv']/vol).clip(upper=1.0); fri = tgt.index.dayofweek==4
    w=[]; cur=np.nan
    for d,v in tgt.items():
        if np.isnan(v): w.append(np.nan); continue
        if np.isnan(cur) or (fri[len(w)] and abs(v-cur)>0.10): cur=v
        w.append(cur)
    w=pd.Series(w,index=tgt.index); return pd.DataFrame({'QQQ':w,'CASH':1-w})
def trend(p, P, F):
    """Hold XLK when close > n-day SMA at month-end, else IEF."""
    a=P[p.get('asset','XLK')]; on=(a>a.rolling(p['n']).mean())
    w=pd.DataFrame({p.get('asset','XLK'):on.astype(float),'IEF':(~on).astype(float)},index=P.index)
    w[a.rolling(p['n']).mean().isna()]=np.nan; return monthly(w)
def sector_momentum(p, P, F):
    """Month-end: rank 9 SPDR sectors by L-month return, hold top N equal weight; if SPY < 200d SMA -> IEF."""
    S=P[SECT]; mom=S/S.shift(21*p['L'])-1; spy=P['SPY']; ok=spy>spy.rolling(200).mean()
    rk=mom.rank(axis=1,ascending=False); w=(rk<=p['N']).astype(float)/p['N']
    w=w.mul(ok.astype(float),axis=0); w['IEF']=(~ok).astype(float)
    w[mom.isna().any(axis=1)|spy.rolling(200).mean().isna()]=np.nan; return monthly(w)
def rate_tilt(p, P, F):
    """Month-end: if 10y nominal yield (DGS10) rose > thr pts over L months hold XLF, else SPY."""
    y=_fred(F,'DGS10',P.index); chg=y-y.shift(21*p['L']); on=chg>p['thr']
    w=pd.DataFrame({'XLF':on.astype(float),'SPY':(~on).astype(float)},index=P.index); w[chg.isna()]=np.nan; return monthly(w)
def dual_momentum(p, P, F):
    """NEW. Antonacci-style GEM: month-end, if SPY L-month return > T-bill return: hold the better of SPY/EFA; else IEF."""
    mom=P[['SPY','EFA']]/P[['SPY','EFA']].shift(21*p['L'])-1
    rf=(1+_fred(F,'DTB3',P.index)/100/252).cumprod(); rfm=rf/rf.shift(21*p['L'])-1
    risk=mom['SPY']>rfm; best_spy=mom['SPY']>=mom['EFA']
    w=pd.DataFrame({'SPY':(risk&best_spy).astype(float),'EFA':(risk&~best_spy).astype(float),'IEF':(~risk).astype(float)},index=P.index)
    w[mom.isna().any(axis=1)|rfm.isna()]=np.nan; return monthly(w)
REG = {
 'S1_real_yield_switch': (real_yield_switch, {'L':3,'thr':0.25}, [{'L':L,'thr':t} for L in (1,3,6) for t in (0.15,0.25,0.5)], 'QQQ'),
 'S2_vol_target_qqq':    (vol_target, {'tv':0.20,'win':60}, [{'tv':a,'win':b} for a in (0.15,0.2,0.25) for b in (20,60,120)], 'QQQ'),
 'S3_xlk_trend':         (trend, {'n':250}, [{'n':n} for n in (100,150,200,250,300)], 'XLK'),
 'S4_sector_momentum':   (sector_momentum, {'L':12,'N':4}, [{'L':L,'N':N} for L in (3,6,12) for N in (2,3,4)], 'SPY'),
 'S5_xlf_rate_tilt':     (rate_tilt, {'L':3,'thr':0.25}, [{'L':L,'thr':t} for L in (1,3,6) for t in (0.0,0.25,0.5)], 'SPY'),
 'S6_dual_momentum':     (dual_momentum, {'L':12}, [{'L':L} for L in (3,6,9,12)], 'SPY'),
}
