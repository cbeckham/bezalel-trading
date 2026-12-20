import yfinance as yf, pandas as pd, numpy as np
from scipy.stats import norm
T=['XLK','XLF','XLE','XLV','XLI','XLY','XLP','XLU','XLB','XLRE','XLC','SMH','SPY','QQQ','IWM']
d=yf.download(T,start='2009-01-01',end='2026-10-24',auto_adjust=True,progress=False)
C,H,L=d['Close'],d['High'],d['Low']
raw=yf.download(T,start='2009-01-01',end='2026-10-24',auto_adjust=False,progress=False)['Close']
v=pd.read_csv('data/VIX.csv');v['DATE']=pd.to_datetime(v['DATE']);vix=v.set_index('DATE').iloc[:,-1].astype(float).reindex(C.index).ffill()
CAP=974.;COST=0.0005;START='2010-01-01'
def rsi(s,n=2):
    x=s.diff();u=x.clip(lower=0).ewm(alpha=1/n).mean();l=(-x.clip(upper=0)).ewm(alpha=1/n).mean();return 100-100/(1+u/l)
def pos_daily(s,inpos):  # daily $ pnl from position mask (held from close t to t+1), cost on changes
    r=s.pct_change().fillna(0); p=inpos.shift(1).fillna(0)
    ch=inpos.astype(float).diff().abs().fillna(0)
    return CAP*(p*r-ch*COST)
def trades_from(s,inpos):
    tr=[];e=None
    for t,x in inpos.items():
        if x and e is None:e=s[t]
        elif not x and e is not None: tr.append((t,CAP*(s[t]/e-1-2*COST)));e=None
    return tr
def rsi2(tk):
    s=C[tk].dropna();r=rsi(s);m200=s.rolling(200).mean();m5=s.rolling(5).mean();ip=pd.Series(0,index=s.index);on=False;k=0
    for i in range(len(s)):
        if not on and s.iloc[i]>m200.iloc[i] and r.iloc[i]<10: on=True;k=0
        elif on:
            k+=1
            if s.iloc[i]>m5.iloc[i] or k>=10: on=False
        ip.iloc[i]=int(on)
    return s,ip
def brk(tk):
    s=C[tk].dropna();h=H[tk].reindex(s.index);l=L[tk].reindex(s.index)
    tr_=pd.concat([h-l,(h-s.shift()).abs(),(l-s.shift()).abs()],axis=1).max(axis=1);atr=tr_.rolling(14).mean()
    hi20=s.rolling(20).max().shift(1);ip=pd.Series(0,index=s.index);on=False;stop=0
    for i in range(20,len(s)):
        if not on and s.iloc[i]>hi20.iloc[i]: on=True;stop=s.iloc[i]-2*atr.iloc[i]
        elif on:
            stop=max(stop,s.iloc[i]-2*atr.iloc[i])
            if s.iloc[i]<stop: on=False
        ip.iloc[i]=int(on)
    return s,ip
def trend(tk):
    s=C[tk].dropna();return s,(s>s.rolling(200).mean()).astype(int)
def bh(tk):
    s=C[tk].dropna();return s,pd.Series(1,index=s.index)
r_=0.03
def bs(S,K,Tt,sg):
    Tt=max(Tt,1/365);d1=(np.log(S/K)+(r_+sg*sg/2)*Tt)/(sg*np.sqrt(Tt));d2=d1-sg*np.sqrt(Tt)
    return K*np.exp(-r_*Tt)*norm.cdf(-d2)-S*norm.cdf(-d1)
def ivf(a,S,K): return max(0.06,a*(1-2.0*np.log(K/S)))
def pcs(tk,delta=0.27,w=2,dte=45,tp=0.5,exit_dte=21,SL=0.02,FEE=0.03):
    S=raw[tk].dropna();rv=np.log(S).diff().rolling(60).std();rvs=np.log(raw['SPY']).diff().rolling(60).std()
    ratio=(rv/rvs.reindex(S.index)).clip(0.5,3).fillna(1);A=vix.reindex(S.index).ffill()/100*0.88*ratio
    daily=pd.Series(0.,index=S.index);tr=[];p=None
    for i,t in enumerate(S.index):
        s=S.iloc[i];a=A.iloc[i]
        if p:
            dl=(p['exp']-t).days;Tt=dl/365
            val=bs(s,p['K'],Tt,ivf(a,s,p['K']))-bs(s,p['K']-w,Tt,ivf(a,s,p['K']-w)) if dl>0 else max(0,p['K']-s)-max(0,p['K']-w-s)
            val=min(max(val,0),w)
            if dl<=0 or val<=p['cr']*(1-tp) or dl<=exit_dte:
                cost=val+(2*SL if dl>0 and val>0.05 else 0);pnl=(p['cr']-cost)*100-FEE*4
                tr.append((t,pnl));daily[t]+=pnl;p=None
        if p is None and t.weekday()==4 and t>=pd.Timestamp(START) and not np.isnan(a):
            Tt=dte/365;K=None
            for k in np.arange(np.floor(s),np.floor(s*0.6),-1.0):
                sg=ivf(a,s,k);d1=(np.log(s/k)+(r_+sg*sg/2)*Tt)/(sg*np.sqrt(Tt))
                if 1-norm.cdf(d1)<=delta: K=k;break
            if K is None:continue
            cr=bs(s,K,Tt,ivf(a,s,K))-bs(s,K-w,Tt,ivf(a,s,K-w))-2*SL
            if cr>0.05: p=dict(K=K,exp=t+pd.Timedelta(days=dte),cr=cr)
    return daily,tr
def stats(daily,tr,lo=START,hi='2026-10-24'):
    dd_=daily[lo:hi];
    if len(dd_)<50: return None
    tr=[x for x in tr if pd.Timestamp(lo)<=x[0]<=pd.Timestamp(hi)]
    eq=CAP+dd_.cumsum();yrs=len(dd_)/252;m=dd_.resample('ME').sum()
    cagr=((eq.iloc[-1]/CAP)**(1/yrs)-1)*100 if eq.iloc[-1]>0 else -100
    sh=dd_.mean()/dd_.std()*np.sqrt(252) if dd_.std()>0 else 0
    return dict(cagr=round(cagr,1),avg_mo=round(m.mean(),1),pct_mo160=round((m>=160).mean()*100,1),win=round(np.mean([p>0 for _,p in tr])*100,1) if tr else np.nan,
      maxdd=round(((eq/eq.cummax())-1).min()*100,1),tpy=round(len(tr)/yrs,1),sharpe=round(sh,2),start=str(dd_.index[0].date()))
rows=[];DAILY={}
for tk in T:
    for nm,f in [('RSI2',rsi2),('Breakout20_ATR',brk),('Trend200',trend),('BuyHold',bh)]:
        s,ip=f(tk);ip=ip.copy();ip[ip.index<START]=0 if nm!='BuyHold' else ip[ip.index<START]
        if nm=='BuyHold': s=s[START:];ip=ip[START:]
        dl=pos_daily(s,ip);tr=trades_from(s,ip) if nm!='BuyHold' else [(s.index[-1],CAP*(s.iloc[-1]/s.iloc[0]-1))]
        DAILY[(tk,nm)]=dl[START:]
        for per,lo,hi in [('full',START,'2026-10-24'),('2010-17',START,'2017-12-31'),('2018-26','2018-01-01','2026-10-24')]:
            st=stats(dl,tr,lo,hi)
            if st: rows.append(dict(ticker=tk,strategy=nm,period=per,**st))
    dl,tr=pcs(tk);DAILY[(tk,'PCS45_modeled')]=dl[START:]
    for per,lo,hi in [('full',START,'2026-10-24'),('2010-17',START,'2017-12-31'),('2018-26','2018-01-01','2026-10-24')]:
        st=stats(dl,tr,lo,hi)
        if st: rows.append(dict(ticker=tk,strategy='PCS45_modeled',period=per,**st))
    print(tk,flush=True)
df=pd.DataFrame(rows);df.to_csv('sector_backtest_2026-10-24.csv',index=False)
pd.to_pickle(DAILY,'sector_daily.pkl')
