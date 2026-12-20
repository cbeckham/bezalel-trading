import pandas as pd, numpy as np, json, sys
from scipy.stats import norm
d=pd.read_pickle("raw.pkl")
C=d["Close"];A=d["Adj Close"]
df=pd.DataFrame({"spy":C["SPY"],"spyA":A["SPY"],"vix":C["^VIX"],"irx":C["^IRX"],"put":C["^PUT"],
 "schd":C["SCHD"],"schdA":A["SCHD"],"dvy":C["DVY"],"dvyA":A["DVY"]}).ffill().dropna(subset=["spy","vix","dvy"])
df["sma200"]=df.spy.rolling(200).mean(); df["hi252"]=df.spy.rolling(252,min_periods=1).max()
def bs_put(S,K,T,v,r):
    if T<=0: return max(K-S,0)
    d1=(np.log(S/K)+(r+v*v/2)*T)/(v*np.sqrt(T)); d2=d1-v*np.sqrt(T)
    return K*np.exp(-r*T)*norm.cdf(-d2)-S*norm.cdf(-d1)
def bs_call(S,K,T,v,r):
    if T<=0: return max(S-K,0)
    d1=(np.log(S/K)+(r+v*v/2)*T)/(v*np.sqrt(T)); d2=d1-v*np.sqrt(T)
    return S*norm.cdf(d1)-K*np.exp(-r*T)*norm.cdf(d2)
def iv_put(S,K,vix): return vix/100*(1+2.0*max(0,1-K/S))   # skew: +2% rel vol per 1% OTM
def run(start,core="splice",slip=0.05,comm=0.65,filt=True,options=True,label="",tp=True):
    x=df[df.index>=start].copy()
    if core=="splice":
        use=x.schd.notna()&(x.index>="2012-01-01")
        cp=np.where(use,x.schd,x.dvy); cA=np.where(use,x.schdA,x.dvyA)
    else:
        use=pd.Series(True,index=x.index); cp=x.schd.values; cA=x.schdA.values
    x["cp"]=cp; x["cA"]=cA
    # daily core price & total return; switch day: return computed within same series
    pr=pd.Series(np.where(use if core=="splice" else True, x.schd.pct_change(), x.dvy.pct_change()) if core=="splice" else x.schd.pct_change(),index=x.index).fillna(0)
    tr=pd.Series(np.where(use, x.schdA.pct_change(), x.dvyA.pct_change()) if core=="splice" else x.schdA.pct_change(),index=x.index).fillna(0)
    rv=pr.rolling(21).std()*np.sqrt(252)
    dates=x.index; core_v=5000.0; cash=3000.0  # cash incl. $1000 spread collateral
    eq=[];inc=[];  dep={"10":False,"15":False}; yr=dates[0].year
    months=pd.Series(dates).groupby([dates.year,dates.month]).agg(["first","last"])
    first_days=set(months["first"]); 
    cc=None; sp=None; log=[]
    mi={"div":0,"cc":0,"sp":0,"int":0}
    monthly=[]
    for i,t in enumerate(dates):
        r=x.irx.iloc[i]/100
        if i>0:
            core_v*=1+pr.iloc[i]; dv=core_v/(1+pr.iloc[i])*(tr.iloc[i]-pr.iloc[i]); cash+=dv; mi["div"]+=dv
            it=cash*r/252; cash+=it; mi["int"]+=it
        S=x.spy.iloc[i]; vix=x.vix.iloc[i]
        # annual rebalance
        if t.year!=yr:
            yr=t.year; tot=core_v+cash; core_v=tot*0.625; cash=tot*0.375; dep={"10":False,"15":False}
        # dip deploy
        dd=S/x.hi252.iloc[i]-1
        for lvl,th in (("10",-.10),("15",-.15)):
            if dd<=th and not dep[lvl]:
                amt=min(cash-1000*(core_v+cash)/8000*0 -1000, cash/3) if cash>1000 else 0
                amt=max(0,min(cash-1000,(cash)/3)); core_v+=amt; cash-=amt; dep[lvl]=True
        # manage spread daily
        if sp is not None:
            T=max((sp["exp"]-t).days,0)/365
            val=(bs_put(S,sp["Ks"],T,iv_put(S,sp["Ks"],vix),r)-bs_put(S,sp["Kl"],T,iv_put(S,sp["Kl"],vix),r))
            close=None
            if T==0: close=("exp",val,False)
            elif tp and val<=0.5*sp["cr"]: close=("tp",val,True)
            elif val>=3*sp["cr"]: close=("stop",val,True)
            if close:
                v=min(close[1],sp["w"])
                cost= (v+ (2*slip if close[2] else 0))*100*sp["n"] + (2*comm*sp["n"] if close[2] else 0)
                pnl=-cost; cash+=pnl; mi["sp"]+=pnl; log.append((str(t.date()),close[0],sp["n"],round(sp["cr"]*100*sp["n"],2),round(pnl+sp["open"],2))); sp=None
        if cc is not None and (t>=cc["exp"] or t==dates[-1] ):
            pay=max(x.cp.iloc[i]-cc["K"],0)/cc["S0"]*cc["notional"]
            cash-=pay; mi["cc"]-=pay; cc=None
        if t in first_days:
            if i>0: monthly.append(dict(m=t.strftime("%Y-%m"),**{k:round(v,2) for k,v in mi.items()})); mi={k:0 for k in mi}
            ok = options and (not filt or (S>x.sma200.iloc[i] and vix<25))
            if ok and cc is None and not np.isnan(rv.iloc[i]):
                exp=t+pd.Timedelta(days=35); Sc=x.cp.iloc[i]; K=Sc*1.05
                v=max(rv.iloc[i]*1.1,0.10); prem=bs_call(Sc,K,35/365,v,r)
                net=max(prem-slip,0)/Sc*core_v - comm*core_v/(Sc*100)
                cash+=net; mi["cc"]+=net; cc=dict(exp=exp,K=K,S0=Sc,notional=core_v)
            if ok and sp is None:
                exp=t+pd.Timedelta(days=35); T=35/365
                # find strike ~0.16 delta
                for k in np.arange(np.floor(S),S*0.7,-1.0):
                    v=iv_put(S,k,vix); d1=(np.log(S/k)+(r+v*v/2)*T)/(v*np.sqrt(T))
                    if norm.cdf(-d1)<=0.16: Ks=k;break
                Kl=Ks-2; cr=bs_put(S,Ks,T,iv_put(S,Ks,vix),r)-bs_put(S,Kl,T,iv_put(S,Kl,vix),r)
                crn=cr-2*slip
                if crn>0.05:
                    n=2; cash+= crn*100*n-2*comm*n; mi["sp"]+=crn*100*n-2*comm*n
                    sp=dict(exp=exp,Ks=Ks,Kl=Kl,cr=cr,w=2,n=n,open=crn*100*n-2*comm*n)
        eq.append(core_v+cash - (0 if sp is None else 0))
    monthly.append(dict(m=dates[-1].strftime("%Y-%m"),**{k:round(v,2) for k,v in mi.items()}))
    e=pd.Series(eq,index=dates)
    return e,pd.DataFrame(monthly),log
def stats(e):
    yrs=(e.index[-1]-e.index[0]).days/365.25; m=e.resample("ME").last(); mr=m.pct_change().dropna()
    return dict(final=round(e.iloc[-1]),cagr=round(((e.iloc[-1]/e.iloc[0])**(1/yrs)-1)*100,2),
      maxdd=round((e/e.cummax()-1).min()*100,1),worst_month=round(mr.min()*100,1),worst_month_date=str(mr.idxmin().date())[:7],
      vol=round(mr.std()*np.sqrt(12)*100,1))
def bh(col,start):
    s=df[df.index>=start][col]; return 8000*s/s.iloc[0]
