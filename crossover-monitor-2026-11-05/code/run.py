import sys, json; sys.path.insert(0,'mike-investing-2026-11-05/quant/code')
import numpy as np, pandas as pd
from run_final import load, CASH, CUT, flat6_ret
OUT='crossover-monitor-2026-11-05/results/'
V0=10000.0
def sig(px, pol):
    c=px.raw_Close; s={n:c.rolling(n).mean() for n in (20,50,100,200)}
    a200=c>s[200]
    if pol=='P1': w=pd.Series(1.0,c.index)
    elif pol=='P2': w=a200*1.0
    elif pol=='P2c':
        st=[];cur=None;run=0;prev=None
        for v in a200:
            run = run+1 if v==prev else 1; prev=v
            if cur is None: cur=v
            elif v!=cur and run>=3: cur=v
            st.append(1.0 if cur else 0.0)
        w=pd.Series(st,c.index)
    elif pol=='P3': w=(s[50]>s[200])*1.0
    elif pol=='P4': w=(s[20]>s[50])*1.0
    elif pol=='P5': w=(c>s[50])*1.0
    elif pol=='P6': w=(c>s[100])*1.0
    elif pol=='P7': w=np.where(~a200,0.0,np.where(s[20]<s[50],0.5,1.0)); w=pd.Series(w,c.index)
    elif pol=='P8': w=(a200&(s[50]>s[200]))*1.0
    return w, s[200].first_valid_index()
def run(px, w, bps):
    o=px.Open.values; cl=px.Close.values; cr=CASH.reindex(px.index).fillna(0).values; wv=w.values
    cash=V0; sh=0.0; last=None; n=0; eq=np.empty(len(px)); ex=np.empty(len(px)); turn=0.0
    for i in range(len(px)):
        if i>0:
            tw=wv[i-1]
            if tw!=last:
                tot=cash+sh*o[i]; d=tw*tot-sh*o[i]
                if d>0: b=min(d,cash/(1+bps/1e4)); sh+=b/o[i]; cash-=b*(1+bps/1e4); turn+=b/tot
                elif d<0: s_=-d/o[i]; sh-=s_; cash+=s_*o[i]*(1-bps/1e4); turn+=-d/tot
                if abs(d)>1e-9: n+=1
                last=tw
        cash*=1+cr[i]; eq[i]=cash+sh*cl[i]; ex[i]=sh*cl[i]/eq[i]
    return pd.Series(eq,px.index), n, float(ex.mean()), turn
def met(e, n=None, exp=None, turn=None):
    e=e/e.iloc[0]*V0; r=e.pct_change().dropna(); yrs=(e.index[-1]-e.index[0]).days/365.25
    cr=CASH.reindex(r.index).fillna(0); exr=r-cr
    dd=e/e.cummax()-1; cagr=(e.iloc[-1]/V0)**(1/yrs)-1 if yrs>0.9 else None
    ye=e.resample('YE').last(); yr=ye.pct_change().dropna()
    return dict(start=str(e.index[0].date()), end=str(e.index[-1].date()), end_per_10k=round(e.iloc[-1],0), total=round(e.iloc[-1]/V0-1,4),
        cagr=None if cagr is None else round(cagr,4), maxdd=round(dd.min(),4), sharpe=round(exr.mean()/exr.std()*252**.5,2) if exr.std()>0 else None,
        calmar=round(cagr/-dd.min(),2) if cagr and dd.min()<0 else None, worst_year=round(yr.min(),4) if len(yr) else None,
        trades=n, pct_invested=None if exp is None else round(exp,3), turnover_per_yr=None if turn is None else round(turn/yrs,2))
POLS=['P1','P2','P2c','P3','P4','P5','P6','P7','P8']
WIN={'full':None,'common_1999_12':'QQQ','2000-2016':('2000-01-01','2016-12-31'),'2017-cutoff':('2017-01-01',None),
     'dotcom':('2000-03-24','2002-10-09'),'GFC':('2007-10-09','2009-03-09'),'GFC_to_2010':('2007-10-09','2010-12-31'),'COVID':('2020-02-19','2020-12-31'),'2022':('2022-01-03','2023-06-30')}
R={}; EQ={}
data={t:load(t) for t in ['SPY','QQQ']}
qstart=None
for t,px in data.items():
    for p in POLS:
        w,s0=sig(px,p); st=px.index[px.index.get_loc(s0)]
        if t=='QQQ': qstart=st
        for bps in (10,25):
            e,n,ex,tu=run(px.loc[st:], w.loc[st:], bps); EQ[(t,p,bps)]=(e,n,ex,tu)
for t,px in data.items():
    for p in POLS:
        for bps in (10,25):
            e,n,ex,tu=EQ[(t,p,bps)]
            for wn,wd in WIN.items():
                if wd is None: es=e
                elif wd=='QQQ': es=e.loc[qstart:]
                else: es=e.loc[wd[0]:wd[1]] if wd[1] else e.loc[wd[0]:]
                if len(es)<20: continue
                R[f'{t}|{wn}|{p}|{bps}']=met(es, n if wn=='full' else None, ex if wn=='full' else None, tu if wn=='full' else None)
    e=EQ[(t,'P1',10)][0]; R[f'{t}|full|flat6'] = round(V0*(1+flat6_ret(e.index[0],e.index[-1])),0)
# bootstrap
rng=np.random.default_rng(7); BS={}
for t in data:
    for a in ['P7','P8','P2c','P3','P4']:
        r1=EQ[(t,a,10)][0].pct_change().dropna(); r0=EQ[(t,'P2',10)][0].pct_change().dropna(); idx=r1.index.intersection(r0.index)
        x=np.vstack([r1.loc[idx].values,r0.loc[idx].values]).T; N=len(x); res=[]
        for _ in range(1000):
            ii=[];
            while len(ii)<N:
                s=rng.integers(N); ii.extend(range(s,min(s+63,N)))
            y=x[np.array(ii[:N])]; g=np.prod(1+y,axis=0)**(252/N)-1; res.append(g[0]-g[1])
        BS[f'{t}|{a}-P2_cagr_diff']=dict(point=round(float(np.prod(1+x[:,0])**(252/N)-np.prod(1+x[:,1])**(252/N)),4),ci90=[round(float(np.percentile(res,5)),4),round(float(np.percentile(res,95)),4)])
# events
EV={}
for t,px in data.items():
    c=px.raw_Close; s={n:c.rolling(n).mean() for n in (20,50,200)}; o=px.Open; cl=px.Close
    for nm,(a,b) in {'20/50_down':(20,50),'50/200_death':(50,200)}.items():
        rel=(s[a]>s[b]); valid=s[b].notna()
        dn=[i for i in range(1,len(c)) if valid.iat[i] and valid.iat[i-1] and rel.iat[i-1] and not rel.iat[i]]
        rows=[]
        for i in dn:
            if i+1>=len(c): continue
            r={'date':str(c.index[i].date()),'above200_at_signal':bool(c.iat[i]>s[200].iat[i])}
            for h in (20,60,126):
                j=i+h; r[f'fwd{h}']=float(cl.iat[j]/o.iat[i+1]-1) if j<len(c) else None
            up=[k for k in range(i+1,min(i+21,len(c))) if rel.iat[k]]
            r['recross_within20']=bool(up); r['false_alarm']=bool(up) and float(cl.iat[up[0]]/o.iat[i+1]-1)>=0
            br=[k for k in range(i,len(c)) if c.iat[k]<=s[200].iat[k]]
            r['days_to_price200_break']=(br[0]-i) if br else None
            r['price200_break_within20']=bool(br) and (br[0]-i)<=20
            rows.append(r)
        df=pd.DataFrame(rows); df.to_csv(OUT+f'events_{t}_{nm.replace("/","-")}.csv',index=False)
        m=df.dropna(subset=['fwd60'])
        EV[f'{t}|{nm}']=dict(n=len(df), n_mature60=len(m), median_fwd20=round(df.fwd20.median(),4), pct_pos20=round((df.fwd20>0).mean(),3),
            median_fwd60=round(m.fwd60.median(),4), pct_pos60=round((m.fwd60>0).mean(),3), median_fwd126=round(df.fwd126.dropna().median(),4),
            false_alarm_rate=round(df.false_alarm.mean(),3), recross20_rate=round(df.recross_within20.mean(),3),
            above200_at_signal=round(df.above200_at_signal.mean(),3),
            of_those_above200_break_within20=round(df[df.above200_at_signal].price200_break_within20.mean(),3) if df.above200_at_signal.any() else None,
            median_lead_days_when_above200=float(df[df.above200_at_signal].days_to_price200_break.median()) if df.above200_at_signal.any() else None,
            last=df.date.iloc[-1])
json.dump(dict(R=R,BS=BS,EV=EV),open(OUT+'results.json','w'),indent=1,default=str)
for t in data:
  for p in POLS:
    for bps in (10,):
      k=f'{t}|full|{p}|{bps}'; print(k,R[k])
  print(t,'flat6',R[f'{t}|full|flat6'])
print(json.dumps(BS,indent=0)); print(json.dumps(EV,indent=0))
