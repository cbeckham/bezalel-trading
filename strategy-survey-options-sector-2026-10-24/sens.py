import opt_bt as o, pandas as pd
out=[]
for sl in [0.0,0.01,0.02,0.03]:
    o.SLIP=sl
    for nm,f in [('SPY put 20d $2w TP50/21',lambda:o.credit_spread('SPY',o.vix)),
                 ('SPY put 20d $5w TP50/21',lambda:o.credit_spread('SPY',o.vix,width=5)),
                 ('SPY put 30d $2w 45DTE hold-to-7',lambda:o.credit_spread('SPY',o.vix,delta=0.30,dte=45,exit_dte=7)),
                 ('SPY IC 16d $2w TP50/21',lambda:o.credit_spread('SPY',o.vix,delta=0.16,ic=True)),
                 ('QQQ put 20d $2w TP50/21',lambda:o.credit_spread('QQQ',o.vxn)),
                 ('QQQ RSI2 call debit $5w',lambda:o.debit('QQQ',o.vxn))]:
        d=o.report(nm,f()); d['slip']=sl; out.append(d)
df=pd.DataFrame(out); df.to_csv('options_sensitivity.csv',index=False); print(df.to_string())
