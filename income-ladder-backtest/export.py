from backtest import *
import pickle,json
res,out,core_bh=pickle.load(open("results.pkl","rb"))
S0="2007-01-03"; spy=bh("spyA",S0)
ser={"ladder":res["base"][0],"tight":res["slip_low"][0],"noopt":res["nooptions"][0],"spy":spy,"core":core_bh}
q=pd.DataFrame({k:v.resample("QE").last() for k,v in ser.items()}).round(0)
print("Q",json.dumps([[str(i.date())[:7]]+list(map(int,r)) for i,r in q.iterrows()]))
y=pd.DataFrame({k:v.resample("YE").last() for k,v in ser.items()}); y0=pd.DataFrame({k:[v.iloc[0]] for k,v in ser.items()},index=[pd.Timestamp("2006-12-31")])
yr=(pd.concat([y0,y]).pct_change().dropna()*100).round(1); print("Y",json.dumps([[i.year]+list(r) for i,r in yr.iterrows()]))
m=res["base"][1]; m["y"]=m.m.str[:4]; inc=m.groupby("y")[["div","cc","sp","int"]].sum().round(0); print("INC",json.dumps([[k]+list(map(int,r)) for k,r in inc.iterrows()]))
for nm,a,b in (("GFC","2007-10-09","2009-03-09"),("COVID","2020-02-19","2020-03-23"),("2022","2022-01-03","2022-10-12"),("2018Q4","2018-09-20","2018-12-24"),("2025 tariff","2025-02-19","2025-04-08")):
    print("S",nm,{k:round((v[:b].iloc[-1]/v[a:].iloc[0]-1)*100,1) for k,v in ser.items()})
pd.DataFrame(out).T.to_csv("summary.csv"); res["base"][1].to_csv("monthly_income_base.csv")
pd.DataFrame(res["base"][2],columns=["date","exit","n","gross_credit","net_pnl"]).to_csv("spread_log_base.csv",index=False)
q.to_csv("equity_quarterly.csv"); yr.to_csv("yearly_returns.csv")
