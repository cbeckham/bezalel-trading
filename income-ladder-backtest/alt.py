import yfinance as yf, pandas as pd, numpy as np, pickle, json
from backtest import df, bs_call, stats, bh
ex=yf.download(["IEF","EFA","AGG"],start="2005-01-01",end="2026-10-31",auto_adjust=False,progress=False)
S0="2007-01-03"
def assets(start,schd_only=False):
    x=df[df.index>=start].copy()
    use=(x.index>="2012-01-03") if not schd_only else np.ones(len(x),bool)
    R=pd.DataFrame(index=x.index); I=pd.DataFrame(index=x.index)
    cpr=np.where(use,x.schd.pct_change(),x.dvy.pct_change()); ctr=np.where(use,x.schdA.pct_change(),x.dvyA.pct_change())
    R["core"]=ctr; I["core"]=ctr-cpr
    R["spy"]=x.spyA.pct_change(); I["spy"]=R.spy-x.spy.pct_change()
    for t in ["IEF","EFA","AGG"]:
        a=ex["Adj Close"][t].reindex(x.index).ffill(); p=ex["Close"][t].reindex(x.index).ffill()
        R[t]=a.pct_change(); I[t]=R[t]-p.pct_change()
    R["cash"]=x.irx.shift(1)/100/252; I["cash"]=R["cash"]
    return x,R.fillna(0),I.fillna(0)
def sim(x,R,I,W):  # W: daily weights (decided at prior close), dataframe
    W=W.reindex(R.index).ffill().fillna(0).shift(1).fillna(0); W["cash"]=W.get("cash",0)
    W=W.reindex(columns=R.columns,fill_value=0)
    v=8000.0; eq=[]; inc=[]
    for i in range(len(R)):
        w=W.iloc[i]; inc.append(v*(w*I.iloc[i]).sum()); v*=1+(w*R.iloc[i]).sum(); eq.append(v)
    return pd.Series(eq,R.index),pd.Series(inc,R.index)
def me(x): return x.index.to_series().groupby([x.index.year,x.index.month]).transform("max")==x.index.to_series()
def strategies(start,schd_only=False):
    x,R,I=assets(start,schd_only); out={}; m=me(x)
    # 1 trend core
    W=pd.DataFrame(np.nan,index=x.index,columns=R.columns); on=(x.spy>x.sma200)
    W.loc[m,:]=0; W.loc[m&on,"core"]=1; W.loc[m&~on,"cash"]=1; out["Trend-filtered SCHD"]=sim(x,R,I,W)
    # 2a dual momentum GEM (12m)
    tb=(1+R.cash).rolling(252).apply(np.prod,raw=True)-1
    r12={k:(1+R[k]).rolling(252).apply(np.prod,raw=True)-1 for k in ["spy","EFA"]}
    W=pd.DataFrame(np.nan,index=x.index,columns=R.columns); W.loc[m,:]=0
    for t in x.index[m]:
        if np.isnan(r12["spy"][t]): W.loc[t,"spy"]=1; continue
        if r12["spy"][t]>tb[t]: W.loc[t,"spy" if r12["spy"][t]>=r12["EFA"][t] else "EFA"]=1
        else: W.loc[t,"AGG"]=1
    out["Dual momentum (SPY/EFA/AGG)"]=sim(x,R,I,W)
    # 2b 60/40 core/IEF, annual rebalance (approx monthly-drift ignored: rebalance in Jan)
    W=pd.DataFrame(np.nan,index=x.index,columns=R.columns); W.iloc[0]=0; W.iloc[0,[R.columns.get_loc("core"),R.columns.get_loc("IEF")]]=[.6,.4]
    # drift handled by sim? weights fixed daily = monthly rebalance approximation
    out["60/40 SCHD + IEF"]=sim(x,R,I,W)
    # 3 covered call on full core, tight fills, hold to expiry, filters
    v=8000.0; eq=[];inc=[]; cc=None
    cp=pd.Series(np.where((x.index>="2012-01-03")|schd_only,x.schd,x.dvy),x.index)
    pr=pd.Series(np.where((x.index>="2012-01-03")|schd_only,x.schd.pct_change(),x.dvy.pct_change()),x.index).fillna(0)
    rv=pr.rolling(21).std()*np.sqrt(252); first=x.index.to_series().groupby([x.index.year,x.index.month]).transform("min")==x.index.to_series()
    for i,t in enumerate(x.index):
        d=v*I.core.iloc[i]; v*=1+R.core.iloc[i]; inc_t=d
        if cc and t>=cc["exp"]:
            pay=max(cp.iloc[i]-cc["K"],0)/cc["S0"]*cc["n"]; v-=pay; inc_t-=pay; cc=None
        if first.iloc[i] and cc is None and x.spy.iloc[i]>x.sma200.iloc[i] and x.vix.iloc[i]<25 and not np.isnan(rv.iloc[i]):
            S=cp.iloc[i]; K=S*1.05; prem=bs_call(S,K,35/365,max(rv.iloc[i]*1.1,.10),x.irx.iloc[i]/100)
            net=max(prem-0.01,0)/S*v-0.65*v/(S*100); v+=net; inc_t+=net; cc=dict(exp=t+pd.Timedelta(days=35),K=K,S0=S,n=v)
        eq.append(v); inc.append(inc_t)
    out["Covered calls on SCHD (model)"]=(pd.Series(eq,x.index),pd.Series(inc,x.index))
    # 4 RSI(2) on SPY with 200d filter, else T-bills
    dlt=x.spy.diff(); up=dlt.clip(lower=0).ewm(alpha=.5).mean(); dn=(-dlt.clip(upper=0)).ewm(alpha=.5).mean(); rsi=100-100/(1+up/dn)
    ma5=x.spy.rolling(5).mean(); pos=0; P=[]
    for t in x.index:
        if pos==0 and rsi[t]<10 and x.spy[t]>x.sma200[t]: pos=1
        elif pos==1 and x.spy[t]>ma5[t]: pos=0
        P.append(pos)
    P=pd.Series(P,x.index); W=pd.DataFrame(0.0,index=x.index,columns=R.columns); W["spy"]=P; W["cash"]=1-P
    e,ic=sim(x,R,I,W); n=int((P.diff()==1).sum()); e=e*1; 
    # cost: $0.65 not applicable to ETFs; 0.02%/side slippage
    cost=(P.diff().abs().fillna(0)*0.0002); e=8000*((e.pct_change().fillna(0)-cost)+1).cumprod()
    out["RSI(2) SPY dip-buy"]=(e,ic)
    # 5 core + 6 benchmarks
    out["SPY buy-and-hold"]=(8000*(1+R.spy).cumprod(),8000*(1+R.spy).cumprod().shift(1).fillna(8000)*I.spy)
    ce=8000*(1+R.core).cumprod(); out["SCHD buy-and-hold"]=(ce,ce.shift(1).fillna(8000)*I.core)
    return out
def yr(e,y): s=e[str(y)]; p=e[:str(y-1)]; b=p.iloc[-1] if len(p) else e.iloc[0]; return round((s.iloc[-1]/b-1)*100,1)
res={}
for tag,st,so in (("full",S0,False),("2012",  "2012-01-03",True)):
    o=strategies(st,so); res[tag]={}
    for k,(e,ic) in o.items():
        s=stats(e); s["avg_inc"]=round(ic.resample("ME").sum().mean(),1)
        for y in (2008,2020,2022):
            if tag=="full" or y>2012: s[y]=yr(e,y)
        s["mar"]=round(s["cagr"]/abs(s["maxdd"]),2); res[tag][k]=s
        print(tag,k,s)
    if tag=="full": pickle.dump(o,open("alt_full.pkl","wb"))
json.dump(res,open("alt_results.json","w"),default=float,indent=1)
