import yfinance as yf, pandas as pd, numpy as np, json
from backtest import df, stats
T=["IEF","EFA","AGG","VNQ","DBC","VUG","VXUS","TLT","FXAIX"]
ex=yf.download(T,start="2005-01-01",end="2026-10-31",auto_adjust=False,progress=False)
for t in T: s=ex["Close"][t].dropna(); print(t,s.index[0].date())
def assets(start,schd_only=False):
    x=df[df.index>=start].copy(); use=(x.index>="2012-01-03")|schd_only
    R=pd.DataFrame(index=x.index); I=pd.DataFrame(index=x.index); P=pd.DataFrame(index=x.index)
    R["core"]=np.where(use,x.schdA.pct_change(),x.dvyA.pct_change()); I["core"]=R.core-np.where(use,x.schd.pct_change(),x.dvy.pct_change())
    P["core"]=(1+R.core.fillna(0)).cumprod()
    R["spy"]=x.spyA.pct_change(); I["spy"]=R.spy-x.spy.pct_change(); P["spy"]=x.spy
    for t in T:
        a=ex["Adj Close"][t].reindex(x.index).ffill(); p=ex["Close"][t].reindex(x.index).ffill()
        R[t]=a.pct_change(); I[t]=R[t]-p.pct_change(); P[t]=p
    # proxies: VXUS<-EFA before VXUS exists
    m=R.VXUS.isna()|(P.VXUS.isna()); R.loc[m,"VXUS"]=R.loc[m,"EFA"]; I.loc[m,"VXUS"]=I.loc[m,"EFA"]
    R["cash"]=x.irx.shift(1)/100/252; I["cash"]=R.cash
    return x,R.fillna(0),I.fillna(0),P
def sim(R,I,W,cost=0.0002):
    W=W.reindex(R.index).ffill().fillna(0); W=W.reindex(columns=R.columns,fill_value=0)
    Wl=W.shift(1).fillna(0); turn=(W-Wl).abs().sum(axis=1)
    v=8000.0;eq=[];inc=[]
    Rv=R.values;Iv=I.values;Ws=Wl.values;tv=turn.shift(1).fillna(0).values  # trade at close, cost next day
    for i in range(len(R)):
        w=Ws[i]; inc.append(v*(w*Iv[i]).sum()); v*=1+(w*Rv[i]).sum()-tv[i]*cost; eq.append(v)
    trades=(turn>1e-9).sum()/((R.index[-1]-R.index[0]).days/365.25)
    return pd.Series(eq,R.index),pd.Series(inc,R.index),trades
def sched(x,daily):
    me=x.index.to_series().groupby([x.index.year,x.index.month]).transform("max")==x.index.to_series()
    return pd.Series(True,x.index) if daily else me
def build(x,R,P,daily=False,filt="200d"):
    chk=sched(x,daily)
    mclose=x.spy.resample("ME").last(); sma10=mclose.rolling(10).mean().reindex(x.index,method="ffill")
    up={"200d":x.spy>x.sma200,"10m":x.spy>sma10}[filt]
    mom12=x.spyA/x.spyA.shift(252)-1
    def W0(): W=pd.DataFrame(np.nan,index=x.index,columns=R.columns); return W
    S={}
    def setw(name,fn):
        W=W0()
        for t in x.index[chk.values]:
            W.loc[t,:]=0
            for k,v in fn(t).items(): W.loc[t,k]=W.loc[t,k]+v
        S[name]=W
    setw("R2 winner: Trend SCHD",lambda t:{"core":1} if up[t] else {"cash":1})
    setw("1 Trend 50/50 SCHD+S&P",lambda t:{"core":.5,"spy":.5} if up[t] else {"cash":1})
    gt={}
    for k in ["spy","EFA","IEF","VNQ","DBC"]:
        mc=P[k].resample("ME").last(); gt[k]=(P[k]>mc.rolling(10).mean().reindex(x.index,method="ffill"))
    def g(t):
        w={}
        for k in gt:
            if gt[k][t] and not np.isnan(P[k][t]): w[k]=w.get(k,0)+.2
            else: w["cash"]=w.get("cash",0)+.2
        return w
    setw("2 Faber GTAA-5",g)
    setw("3a Dual filter AND",lambda t:{"core":1} if up[t] and mom12[t]>0 else {"cash":1})
    setw("3b Dual filter EITHER",lambda t:{"core":1} if up[t] or mom12[t]>0 else {"cash":1})
    setw("4a Trend SCHD, IEF leg",lambda t:{"core":1} if up[t] else {"IEF":1})
    iefup=P.IEF>P.IEF.rolling(200).mean()
    setw("4b Trend SCHD, IEF if uptrend",lambda t:{"core":1} if up[t] else ({"IEF":1} if iefup[t] else {"cash":1}))
    rv=R.core.rolling(63).std()*np.sqrt(252)
    setw("5 Vol-target SCHD 10% + trend",lambda t:({"core":min(1,.10/rv[t]),"cash":1-min(1,.10/rv[t])} if up[t] and rv[t]>0 else {"cash":1}))
    mix={"core":.46/.97,"spy":.25/.97,"VUG":.15/.97,"VXUS":.11/.97}
    setw("Roth mix + trend filter",lambda t:mix if up[t] else {"cash":1})
    W=W0(); W.iloc[0]=0
    for k,v in mix.items(): W.iloc[0,W.columns.get_loc(k)]=v
    S["Roth mix buy-and-hold"]=W  # constant weights (rebalanced)
    for k,c in (("SPY buy-and-hold","spy"),("SCHD buy-and-hold","core")):
        W=W0(); W.iloc[0]=0; W.iloc[0,W.columns.get_loc(c)]=1; S[k]=W
    return S
def yr(e,y):
    p=e[:str(y-1)]; b=p.iloc[-1] if len(p) else e.iloc[0]; return round((e[str(y)].iloc[-1]/b-1)*100,1)
def run(start,schd_only=False,**kw):
    x,R,I,P=assets(start,schd_only); out={}; eqs={}
    for k,W in build(x,R,P,**kw).items():
        e,ic,tr=sim(R,I,W); s=stats(e); s["inc"]=round(ic.resample("ME").sum().mean(),1); s["tpy"]=round(tr,1)
        for y in (2008,2020,2022):
            if y>=int(start[:4])+1 or start[:4]=="2007": s[y]=yr(e,y)
        s["mar"]=round(s["cagr"]/abs(s["maxdd"]),2); out[k]=s; eqs[k]=e
    return out,eqs
if __name__=="__main__":
    allr={}
    for tag,kw in {"full":dict(start="2007-01-03"),"2012":dict(start="2012-01-03",schd_only=True),"10m":dict(start="2007-01-03",filt="10m"),
                   "daily":dict(start="2007-01-03",daily=True),"H1":dict(start="2007-01-03"),"H2":dict(start="2017-01-03")}.items():
        o,e=run(**kw)
        if tag=="H1":
            o={}
            for k,s in e.items():
                s2=s[:"2016-12-31"]; st=stats(s2); o[k]={"cagr":st["cagr"],"maxdd":st["maxdd"]}
        if tag=="full": pd.DataFrame(e).resample("QE").last().round(0).to_csv("r3_equity_quarterly.csv")
        allr[tag]=o
        print("==",tag); [print(k,{kk:o[k][kk] for kk in o[k] if kk in("final","cagr","maxdd","worst_month","inc","tpy",2008,2020,2022,"mar")}) for k in o]
    json.dump(allr,open("r3_results.json","w"),default=float,indent=1)
