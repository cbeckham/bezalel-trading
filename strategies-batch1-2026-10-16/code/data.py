"""Data loader. Sources: Yahoo Finance via yfinance (auto-adjusted closes, splits+dividends),
FRED fredgraph CSV (DFII10 10y TIPS real yield, DGS10 10y nominal, DTB3 3m T-bill)."""
import os, io, json, datetime as dt, pandas as pd, requests, yfinance as yf
D = os.path.join(os.path.dirname(__file__), '..', 'data')
TICKERS = ['SPY','QQQ','XLK','XLF','IEF','EFA','XLB','XLE','XLI','XLP','XLU','XLV','XLY','QQQM','VXUS','JPM','CVX','SGOV','BIL']
FRED = ['DFII10','DGS10','DTB3']
def fetch():
    os.makedirs(D, exist_ok=True); inv=[]
    px = yf.download(TICKERS, start='1998-01-01', auto_adjust=True, progress=False)['Close']
    px.to_csv(f'{D}/prices_yahoo_adjclose.csv')
    for t in TICKERS:
        s=px[t].dropna(); inv.append(dict(series=t,source='Yahoo Finance (yfinance auto_adjust)',first=str(s.index[0].date()),last=str(s.index[-1].date()),last_value=round(float(s.iloc[-1]),4)))
    for f in FRED:
        r = requests.get(f'https://fred.stlouisfed.org/graph/fredgraph.csv?id={f}', timeout=60); r.raise_for_status()
        s = pd.read_csv(io.StringIO(r.text), index_col=0, parse_dates=True).iloc[:,0]
        s = pd.to_numeric(s, errors='coerce').dropna(); s.to_csv(f'{D}/fred_{f}.csv')
        inv.append(dict(series=f,source=f'FRED fredgraph.csv?id={f}',first=str(s.index[0].date()),last=str(s.index[-1].date()),last_value=float(s.iloc[-1])))
    pd.DataFrame(inv).assign(fetched_at=dt.datetime.now().isoformat(timespec='minutes')+' America/Los_Angeles').to_csv(f'{D}/../results/data_inventory.csv', index=False)
def load():
    px = pd.read_csv(f'{D}/prices_yahoo_adjclose.csv', index_col=0, parse_dates=True)
    fr = {f: pd.read_csv(f'{D}/fred_{f}.csv', index_col=0, parse_dates=True).iloc[:,0] for f in FRED}
    return px, fr
if __name__=='__main__': fetch()
