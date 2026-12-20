from backtest import *
out={}
S0="2007-01-03"
runs={"base":dict(start=S0),"nofilter":dict(start=S0,filt=False),"slip2x":dict(start=S0,slip=0.10),
 "slip_low":dict(start=S0,slip=0.01),"noTP":dict(start=S0,tp=False),"nooptions":dict(start=S0,options=False),"schd2012":dict(start="2012-01-03",core="schd")}
res={}
for k,kw in runs.items():
    e,m,log=run(**kw); res[k]=(e,m,log); s=stats(e)
    s["avg_month_income"]=round(m[["div","cc","sp","int"]].sum(axis=1).mean(),2)
    for c in ["div","cc","sp","int"]: s["avg_"+c]=round(m[c].mean(),2)
    if log: L=pd.DataFrame(log,columns=["d","how","n","cr","pnl"]); s["spreads"]=len(L); s["win%"]=round((L.pnl>0).mean()*100,1); s["sp_total"]=round(L.pnl.sum()); s["stops"]=int((L.how=="stop").sum())
    out[k]=s; print(k,s)
for c,nm in (("spyA","SPY"),("dvyA","DVY"),("put","PUT index")):
    print(nm,stats(bh(c,S0)))
print("SCHD2012",stats(bh("schdA","2012-01-03")),"SPY2012",stats(bh("spyA","2012-01-03")))
# splice core benchmark
e=res["base"][0]; x=df[df.index>=S0]
tr=pd.Series(np.where(x.index>="2012-01-03",x.schdA.pct_change(),x.dvyA.pct_change()),index=x.index).fillna(0)
core_bh=8000*(1+tr).cumprod(); print("SCHD/DVY splice",stats(core_bh))
import pickle; pickle.dump((res,out,core_bh),open("results.pkl","wb"))
