import json, numpy as np, pandas as pd, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from data import load; from engine import *; from strategies import REG
R='../results'; C='../charts'
P,F=load(); P=P.loc['2001-01-01':]
rets=P.pct_change(); rf=(F['DTB3'].reindex(P.index.union(F['DTB3'].index)).ffill().reindex(P.index).shift(1)/100/252).fillna(0)
rets['CASH']=rf
win=lambda s,a,b: s.loc[a:b]
rows=[];grid_rows=[];sig={};summ={}
for name,(fn,dp,grid,under) in REG.items():
    series={}
    for p in grid+[dp]:
        k=json.dumps(p,sort_keys=True)
        if k in series: continue
        w=fn(p,P,F); n,t,h=backtest(w,rets); series[k]=(n.loc[START:],t,h,w)
        mi=metrics(win(n,START,IS_END),rf); mo=metrics(win(n,OOS_START,None),rf)
        grid_rows.append(dict(strategy=name,params=k,IS_Sharpe=mi['Sharpe'],OOS_Sharpe=mo['Sharpe'],OOS_CAGR=mo['CAGR'],OOS_MaxDD=mo['MaxDD']))
    # walk-forward: each Jan from 2010, pick best Sharpe on START..prior Dec, hold for year
    wf=[];picks={}
    for y in range(2010,int(P.index[-1].year)+1):
        best=max(series,key=lambda k: metrics(win(series[k][0],START,f'{y-1}-12-31'),rf)['Sharpe'])
        picks[y]=best; wf.append(series[best][0].loc[str(y)])
    wf=pd.concat(wf); wf_trade=pd.concat([series[picks[y]][1].loc[str(y)] for y in picks])
    n,t,h,w=series[json.dumps(dp,sort_keys=True)]
    n3,_,_=backtest(w,rets,cost_bp=30); n3=n3.loc[START:]
    spy=rets['SPY'].loc[START:]; und=rets[under].loc[START:]
    for lab,a,b in [('FULL',START,None),('IS',START,IS_END),('OOS',OOS_START,None),('WF','2010-01-04',None),('2020',"2020-01-01","2020-12-31"),('2022',"2022-01-01","2022-12-31")]:
        src = wf if lab=='WF' else n
        rows.append(dict(strategy=name,window=lab,series='strategy',**metrics(win(src,a,b),rf,wf_trade if lab=='WF' else t,None if lab=='WF' else h)))
        rows.append(dict(strategy=name,window=lab,series='SPY_buyhold',**metrics(win(spy,a,b),rf)))
        if under!='SPY': rows.append(dict(strategy=name,window=lab,series=f'{under}_buyhold',**metrics(win(und,a,b),rf)))
    rows.append(dict(strategy=name,window='FULL',series='strategy_cost_x3',**metrics(n3,rf)))
    g=pd.DataFrame([r for r in grid_rows if r['strategy']==name])
    summ[name]=dict(default=dp,n_variants=len(series),grid_frac_OOS_beats_SPY=float((g.OOS_Sharpe>metrics(win(spy,OOS_START,None),rf)['Sharpe']).mean()),
        IS_OOS_rank_corr=float(g.IS_Sharpe.rank().corr(g.OOS_Sharpe.rank())) if len(g)>2 else None,
        t_active_vs_SPY_OOS=float(active_t(win(n,OOS_START,None),win(spy,OOS_START,None))),
        t_active_vs_SPY_WF=float(active_t(wf,win(spy,'2010-01-04',None))),
        wf_picks={str(k):v for k,v in picks.items()})
    last=w.dropna(how='all').iloc[-1]; prev_change=(w.fillna(0).diff().abs().sum(axis=1)>1e-9)
    sig[name]=dict(as_of_close=str(w.index[-1].date()),target_weights={k:round(float(v),3) for k,v in last.items() if abs(v)>1e-9},
        last_flip=str(prev_change[prev_change].index[-1].date()) if prev_change.any() else None)
    # chart
    fig,ax=plt.subplots(2,1,figsize=(10,7),sharex=True,gridspec_kw={'height_ratios':[3,1]})
    for s,lab in [(n,'Strategy (fixed default params)'),(spy,'SPY buy & hold')]+([(und,f'{under} buy & hold')] if under!='SPY' else []):
        eq=(1+s).cumprod(); ax[0].plot(eq,label=lab); ax[1].plot(eq/eq.cummax()-1)
    ewf=(1+wf).cumprod()*(1+n).cumprod().loc[:'2009-12-31'].iloc[-1]; ax[0].plot(ewf,'--',label='Walk-forward (from 2010)')
    ax[0].set_yscale('log'); ax[0].axvline(pd.Timestamp(OOS_START),color='k',ls=':'); ax[0].legend(); ax[0].set_title(f'{name}  net of 10bp/side costs  {START}..{P.index[-1].date()}  (Yahoo/FRED)')
    ax[1].set_ylabel('Drawdown'); fig.tight_layout(); fig.savefig(f'{C}/{name}.png',dpi=110); plt.close(fig)
pd.DataFrame(rows).to_csv(f'{R}/metrics_all.csv',index=False); pd.DataFrame(grid_rows).to_csv(f'{R}/grid_all.csv',index=False)
json.dump(summ,open(f'{R}/robustness.json','w'),indent=1); json.dump(sig,open(f'{R}/current_signals.json','w'),indent=1)
print(json.dumps(sig,indent=0)); print(json.dumps({k:{a:b for a,b in v.items() if a!='wf_picks'} for k,v in summ.items()},indent=0))
