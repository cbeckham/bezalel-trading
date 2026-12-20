import yfinance as yf, pandas as pd, numpy as np
from scipy.stats import norm
d='data/'
def cb(n):
    x=pd.read_csv(d+n+'.csv'); x['DATE']=pd.to_datetime(x['DATE']); return x.set_index('DATE').iloc[:,-1].astype(float)
px=yf.download(['SPY','QQQ','IWM'],start='2009-10-01',end='2026-10-24',auto_adjust=False,progress=False)['Close']
vix=cb('VIX').reindex(px.index).ffill(); vxn=cb('VXN').reindex(px.index).ffill()
r=0.03
def bs(S,K,T,s,c):
    T=max(T,1/365); d1=(np.log(S/K)+(r+s*s/2)*T)/(s*np.sqrt(T)); d2=d1-s*np.sqrt(T)
    return S*norm.cdf(d1)-K*np.exp(-r*T)*norm.cdf(d2) if c else K*np.exp(-r*T)*norm.cdf(-d2)-S*norm.cdf(-d1)
def iv(v,S,K,put):  # VIX->ATM*0.88, linear skew in log-moneyness
    a=v/100*0.88; m=np.log(K/S); return max(0.06,a*(1-2.0*m)) if True else a
def pdelta(S,K,T,s): d1=(np.log(S/K)+(r+s*s/2)*T)/(s*np.sqrt(T)); return norm.cdf(d1)-1
SLIP=0.05; FEE=0.03  # per leg per side ($/share slippage), $/contract fee
def credit_spread(sym,V,delta=0.20,width=2,dte=35,tp=0.5,exit_dte=21,stop=None,ic=False):
    S=px[sym].dropna(); V=V.reindex(S.index).ffill(); dates=S.index; trades=[]; open_=[]
    for i,t in enumerate(dates):
        s=S.iloc[i]; v=V.iloc[i]; still=[]
        for p in open_:
            T=(p['exp']-t).days/365; val=0
            for K,c,sg in p['legs']: val+=sg*bs(s,K,T,iv(v,s,K,not c),c)
            val=max(0,val)  # cost to close (short value)
            done=None
            if T*365<=0: val=sum(sg*max(0,(s-K) if c else (K-s)) for K,c,sg in p['legs']); done=1
            elif val<=p['cr']*(1-tp) or T*365<=exit_dte or (stop and val>=p['cr']*stop): done=1
            if done:
                cost=val+(SLIP*len(p['legs']) if T*365>0 and val>0.05 else 0)
                pnl=(p['cr']-cost)*100-FEE*2*len(p['legs'])
                trades.append((p['open'],t,pnl,p['risk']))
            else: still.append(p)
        open_=still
        if t.weekday()==4 and len(open_)<2 and i>0:
            T=dte/365; Ks=[]
            for side in (['p','c'] if ic else ['p']):
                for K in np.arange(round(s*0.6),round(s*1.4)):
                    put=side=='p'; sig=iv(v,s,K,put)
                    dl=pdelta(s,K,T,sig)
                    if put and -dl<=delta: Kp=K
                    if not put and (dl+1)<=delta: Kc=K; break
                Ks.append(side)
            legs=[]
            if 'p' in Ks: legs+= [(Kp,False,1),(Kp-width,False,-1)]
            if 'c' in Ks: legs+= [(Kc,True,1),(Kc+width,True,-1)]
            cr=sum(sg*bs(s,K,T,iv(v,s,K,not c),c) for K,c,sg in legs)-SLIP*len(legs)
            if cr<=0.05: continue
            open_.append(dict(open=t,exp=t+pd.Timedelta(days=dte),legs=legs,cr=cr,risk=(width-cr)*100))
    return pd.DataFrame(trades,columns=['open','close','pnl','risk'])
def rsi2(c):
    d=c.diff(); u=d.clip(lower=0).ewm(alpha=.5).mean(); dn=(-d.clip(upper=0)).ewm(alpha=.5).mean(); return 100-100/(1+u/dn)
def debit(sym,V,width=5,dte=30,otm=0.0,tp=1.0,maxhold=10,longcall=False):
    S=px[sym].dropna(); V=V.reindex(S.index).ffill(); R=rsi2(S); M=S.rolling(200).mean(); trades=[]; pos=None
    for i,t in enumerate(S.index):
        s=S.iloc[i]; v=V.iloc[i]
        if pos:
            T=(pos['exp']-t).days/365; K1,K2=pos['K']
            val=bs(s,K1,T,iv(v,s,K1,0),1)-(0 if longcall else bs(s,K2,T,iv(v,s,K2,0),1))
            if val>=pos['db']*(1+tp) or i-pos['i']>=maxhold or s>S.rolling(5).mean().iloc[i] and i-pos['i']>=1:
                n=1 if longcall else 2
                pnl=(val-SLIP*n-pos['db'])*100-FEE*2*n; trades.append((pos['t'],t,pnl,pos['db']*100)); pos=None
        elif i>200 and R.iloc[i]<10 and s>M.iloc[i]:
            T=dte/365; K1=round(s*(1+otm)); K2=K1+width
            db=bs(s,K1,T,iv(v,s,K1,0),1)-(0 if longcall else bs(s,K2,T,iv(v,s,K2,0),1))+SLIP*(1 if longcall else 2)
            pos=dict(t=t,i=i,exp=t+pd.Timedelta(days=dte),K=(K1,K2),db=db)
    return pd.DataFrame(trades,columns=['open','close','pnl','risk'])
def report(name,tr,cap=974):
    tr=tr.copy(); tr['m']=tr['close'].dt.to_period('M')
    allm=pd.period_range(tr['m'].min(),'2026-10',freq='M')
    mo=tr.groupby('m').pnl.sum().reindex(allm,fill_value=0)
    eq=cap+mo.cumsum(); dd=(eq/eq.cummax()-1).min()
    # Monte Carlo: resample trades in sequence count per year, 12 months
    rng=np.random.default_rng(0); n_per=len(tr)/len(allm)*12; p500=p300=0; N=5000; P=tr.pnl.values
    for _ in range(N):
        path=cap+np.cumsum(rng.choice(P,int(round(n_per)))); 
        p500+=path.min()<=500; p300+=path.min()<=300
    yrs={y:round(mo[mo.index.year==y].sum()) for y in [2018,2020,2022,2025]}
    a25=mo.get(pd.Period('2025-04'),0)
    return dict(strategy=name,trades=len(tr),avg_mo=round(mo.mean(),1),med_mo=round(mo.median(),1),pct160=round((mo>=160).mean()*100,1),
      win=round((tr.pnl>0).mean()*100),maxrisk=round(tr.risk.max()),maxdd=f"{dd*100:.0f}%",worst_mo=round(mo.min()),apr25=round(a25),
      y2018=yrs[2018],y2020=yrs[2020],y2022=yrs[2022],y2025=yrs[2025],p500_12m=f"{p500/N*100:.0f}%",p300_12m=f"{p300/N*100:.0f}%")
if __name__=="__main__":
  res=[]
  res.append(report('SPY bull put 20d $2w 35DTE, TP50%/21DTE',credit_spread('SPY',vix)))
  res.append(report('SPY bull put 20d $2w 35DTE, TP50%, stop 2x, hold to 7DTE',credit_spread('SPY',vix,exit_dte=7,stop=3)))
  res.append(report('SPY iron condor 16d $2w 35DTE TP50%/21DTE',credit_spread('SPY',vix,delta=0.16,ic=True)))
  res.append(report('QQQ bull put 20d $2w 35DTE TP50%/21DTE (VXN)',credit_spread('QQQ',vxn)))
  res.append(report('QQQ RSI2 call debit $5w ATM 30DTE (VXN)',debit('QQQ',vxn)))
  res.append(report('QQQ RSI2 call debit $2w ATM 30DTE (VXN)',debit('QQQ',vxn,width=2)))
  res.append(report('IWM RSI2 long 5%OTM call 30DTE (VIX*1.25 proxy) [Level-2 OK]',debit('IWM',vix*1.25,otm=0.05,longcall=True)))
  df=pd.DataFrame(res); df.to_csv('options_results.csv',index=False); print(df.to_string())
