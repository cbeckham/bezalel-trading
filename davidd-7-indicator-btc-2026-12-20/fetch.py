import requests, pandas as pd, time, datetime as dt, json
URL='https://api.exchange.coinbase.com/products/BTC-USD/candles'
def fetch(gran, start, end):
    rows=[]; s=start; step=dt.timedelta(seconds=gran*300)
    while s<end:
        e=min(s+step,end)
        for a in range(5):
            r=requests.get(URL,params={'granularity':gran,'start':s.isoformat(),'end':e.isoformat()},headers={'User-Agent':'research'},timeout=30)
            if r.status_code==200: break
            time.sleep(1+a)
        r.raise_for_status(); rows+=r.json(); s=e; time.sleep(0.25)
    df=pd.DataFrame(rows,columns=['time','low','high','open','close','volume']).drop_duplicates('time')
    df['time']=pd.to_datetime(df['time'],unit='s',utc=True)
    return df.sort_values('time').reset_index(drop=True)
end=dt.datetime(2026,12,20,tzinfo=dt.timezone.utc)
d=fetch(86400, dt.datetime(2017,6,1,tzinfo=dt.timezone.utc), end)
h=fetch(3600, dt.datetime(2020,10,1,tzinfo=dt.timezone.utc), end)
d.to_csv('data/coinbase_btc_usd_daily.csv',index=False); h.to_csv('data/coinbase_btc_usd_1h.csv',index=False)
print(len(d), d.time.min(), d.time.max()); print(len(h), h.time.min(), h.time.max())
try:
    import yfinance as yf
    y=yf.download('BTC-USD',start='2017-06-01',end='2026-12-20',interval='1d',auto_adjust=False,progress=False)
    if isinstance(y.columns,pd.MultiIndex): y.columns=y.columns.get_level_values(0)
    y.index=pd.to_datetime(y.index,utc=True); y.index.name='time'
    y.to_csv('data/yahoo_btc_usd_daily.csv'); print('yahoo',len(y),y.index.min(),y.index.max())
except Exception as ex: print('yahoo error',ex)
