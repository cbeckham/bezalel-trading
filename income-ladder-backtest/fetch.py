import yfinance as yf, pandas as pd
t=["SPY","^VIX","SCHD","DVY","^IRX","^PUT","^BXM","^BXMD"]
d=yf.download(t,start="2005-01-01",end="2026-10-31",auto_adjust=False,progress=False)
d.to_pickle("raw.pkl")
for x in t: s=d["Close"][x].dropna(); print(x,len(s),s.index[0].date() if len(s) else None,s.index[-1].date() if len(s) else None)
