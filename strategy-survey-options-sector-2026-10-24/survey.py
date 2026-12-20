import yfinance as yf, pandas as pd, numpy as np
T=['SPY','QQQ','XLK','XLE','XLF','XLV','XLI','XLY','XLP','XLU','XLB','TLT','GLD','BTC-USD']
d=yf.download(T,start='2018-01-01',end='2026-10-24',auto_adjust=True,progress=False)
C,O,H=d['Close'],d['Open'],d['High']
CAP=974.0
def stats(name,tr):  # tr: DataFrame with exit date, pnl $
    tr=pd.DataFrame(tr,columns=['date','pnl'])
    if tr.empty: print(name,'no trades');return
    tr['date']=pd.to_datetime(tr.date)
    m=tr.set_index('date').pnl.resample('ME').sum()
    eq=CAP+tr.pnl.cumsum(); dd=(eq/eq.cummax()-1).min()
    yrs=(tr.date.max()-tr.date.min()).days/365.25
    cagr=(eq.iloc[-1]/CAP)**(1/yrs)-1 if eq.iloc[-1]>0 else -1
    r=dict(strat=name,trades=len(tr),tpm=round(len(tr)/len(m),2),win=round((tr.pnl>0).mean()*100,1),
      cagr=round(cagr*100,1),mavg=round(m.mean(),1),mmed=round(m.median(),1),maxdd=round(dd*100,1),
      pct160=round((m>=160).mean()*100,1),start=str(tr.date.min().date()))
    print(r); return r
res=[]
# 1 RSI(2) Connors on SPY/QQQ: close>SMA200, RSI2<10 buy close; exit close>SMA5; full $ sized 50% each name
def rsi(s,n=2):
    d=s.diff();u=d.clip(lower=0).ewm(alpha=1/n).mean();l=(-d.clip(upper=0)).ewm(alpha=1/n).mean();return 100-100/(1+u/l)
def rsi2(tk,alloc,cost=0.0005):
    s=C[tk].dropna();r=rsi(s);sma200=s.rolling(200).mean();sma5=s.rolling(5).mean();tr=[];pos=None
    for i in range(200,len(s)):
        if pos is None and s.iloc[i]>sma200.iloc[i] and r.iloc[i]<10: pos=s.iloc[i]
        elif pos is not None and s.iloc[i]>sma5.iloc[i]:
            tr.append((s.index[i],alloc*(s.iloc[i]/pos-1-cost)));pos=None
    return tr
res.append(stats('RSI2 SPY+QQQ (50% each)',rsi2('SPY',487)+rsi2('QQQ',487)))
# 1b: RSI2 via 2x leverage proxy (approximates call debit spread delta ~ 3-4x?) skip; use 100% QQQ
res.append(stats('RSI2 QQQ 100%',rsi2('QQQ',974)))
# 2 Sector momentum rotation: monthly, top2 of sectors by 3m return if > SMA200 of SPY else cash
sec=['XLK','XLE','XLF','XLV','XLI','XLY','XLP','XLU','XLB']
me=C[sec].resample('ME').last();spy=C['SPY'].resample('ME').last();spys=C['SPY'].rolling(200).mean().resample('ME').last()
tr=[]
for i in range(3,len(me)-1):
    if spy.iloc[i]<spys.iloc[i]: continue
    top=(me.iloc[i]/me.iloc[i-3]-1).nlargest(2).index
    for t in top: tr.append((me.index[i+1],487*(me[t].iloc[i+1]/me[t].iloc[i]-1-0.001)))
res.append(stats('Sector momentum top2 monthly',tr))
# 3 Dual momentum SPY/QQQ/GLD/TLT top1 12m else cash
a=['QQQ','SPY','GLD','TLT'];me2=C[a].resample('ME').last();tr=[]
for i in range(12,len(me2)-1):
    m12=(me2.iloc[i]/me2.iloc[i-12]-1);t=m12.idxmax()
    if m12[t]>0: tr.append((me2.index[i+1],974*(me2[t].iloc[i+1]/me2[t].iloc[i]-1-0.001)))
res.append(stats('Dual momentum 100%',tr))
# 4 Turn of month: buy SPY close day -1 before month end, sell close day +3
s=C['SPY'].dropna();tr=[];idx=s.index
mends=[i for i in range(len(idx)-1) if idx[i].month!=idx[i+1].month]
for i in mends:
    if i-1>=0 and i+3<len(s): tr.append((idx[i+3],974*(s.iloc[i+3]/s.iloc[i-1]-1-0.0005)))
res.append(stats('Turn-of-month SPY 100%',tr))
# 5 Overnight SPY close->open (each night; counts as no day trade) 
o=O['SPY'].dropna();tr=[(o.index[i],974*(o.iloc[i]/s.iloc[i-1]-1-0.0003)) for i in range(1,len(s))]
res.append(stats('Overnight SPY 100%',tr))
# 6 BTC trend: close>SMA50 long, exit close<SMA50; 1.9% roundtrip
b=C['BTC-USD'].dropna();sm=b.rolling(50).mean();tr=[];pos=None
for i in range(50,len(b)):
    if pos is None and b.iloc[i]>sm.iloc[i]: pos=b.iloc[i]
    elif pos and b.iloc[i]<sm.iloc[i]: tr.append((b.index[i],487*(b.iloc[i]/pos-1-0.019)));pos=None
res.append(stats('BTC SMA50 trend 50%',tr))
# 6b SMA20/100 cross
f,sl=b.rolling(20).mean(),b.rolling(100).mean();tr=[];pos=None
for i in range(100,len(b)):
    if pos is None and f.iloc[i]>sl.iloc[i]: pos=b.iloc[i]
    elif pos and f.iloc[i]<sl.iloc[i]: tr.append((b.index[i],487*(b.iloc[i]/pos-1-0.019)));pos=None
res.append(stats('BTC 20/100 cross 50%',tr))
# 7 Gap fade SPY: open < prev low? use gap down >0.5% buy open sell close (day trade)
tr=[(s.index[i],974*(s.iloc[i]/o.iloc[i]-1-0.0005)) for i in range(1,len(s)) if o.iloc[i]/s.iloc[i-1]-1<-0.005]
res.append(stats('Gap-down fade SPY 100% (day trade)',tr))
# 8 RSI2 QQQ via 30-DTE ATM call debit spread approx: model as 4x leverage on underlying move capped +-100% of premium, premium=20% of acct
tr=[]
for dte,p in rsi2('QQQ',1.0):
    ret=max(-1,min(1.5,p*1/0.012*0.5))  # spread ~1.2% of underlying debit, delta 0.5 -> crude
    tr.append((dte,195*(ret-0.03)))
res.append(stats('RSI2 QQQ call-spread PROXY (20% risk)',tr))
pd.DataFrame([r for r in res if r]).to_csv('survey_results.csv',index=False)
