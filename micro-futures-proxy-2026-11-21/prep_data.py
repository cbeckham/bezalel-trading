"""Build RTH 5-minute bars from Dukascopy 1m (proxy) and yfinance ES=F/NQ=F 5m (real futures)."""
import glob, hashlib, json, pandas as pd, numpy as np
TZ = "America/New_York"
def load_dk(inst):
    fs = sorted(glob.glob(f"data/dk_{inst}_*.csv"))
    df = pd.concat([pd.read_csv(f) for f in fs]).drop_duplicates("ts").sort_values("ts")
    df.index = pd.DatetimeIndex(pd.to_datetime(df.ts, unit="ms", utc=True)).tz_convert(TZ)
    return df[["open","high","low","close","volume"]], fs
def to_rth5(df1):
    df1 = df1.between_time("09:30", "15:59")
    agg = {"open":"first","high":"max","low":"min","close":"last","volume":"sum"}
    out = df1.groupby(df1.index.date).apply(lambda g: g.resample("5min", label="left", closed="left").agg(agg)).dropna()
    out.index = out.index.droplevel(0)
    return out
def finalize(df5):
    df5 = df5[(df5.index.time >= pd.Timestamp("09:30").time()) & (df5.index.time <= pd.Timestamp("15:55").time())]
    n = df5.groupby(df5.index.date).size()
    good = n[n >= 70].index
    df5 = df5[pd.Index(df5.index.date).isin(good)]
    df5 = df5[df5.index.dayofweek < 5]
    return df5
manifest = {}
for inst, name in [("usa500idxusd","SPX_dk"),("usatechidxusd","NDX_dk")]:
    d1, fs = load_dk(inst)
    d5 = finalize(to_rth5(d1))
    d5.to_csv(f"data/{name}_5m_rth.csv")
    manifest[name] = {"source":"Dukascopy m1 bid (free, dukascopy-node)", "files":len(fs),
        "first":str(d5.index.min()), "last":str(d5.index.max()), "sessions":int(len(set(d5.index.date))), "bars":len(d5),
        "sha256": hashlib.sha256(open(f"data/{name}_5m_rth.csv","rb").read()).hexdigest()}
for t, name in [("ESF","ES_yf"),("NQF","NQ_yf")]:
    d = pd.read_csv(f"data/yf_{t}_5m.csv", header=[0,1], index_col=0)
    d.columns = [c[0].lower() for c in d.columns]
    d.index = pd.to_datetime(d.index, utc=True).tz_convert(TZ)
    d = d[["open","high","low","close","volume"]].astype(float)
    d5 = finalize(d.between_time("09:30","15:55"))
    d5.to_csv(f"data/{name}_5m_rth.csv")
    manifest[name] = {"source":"Yahoo Finance via yfinance 1.8.0, continuous front month, 5m, pulled 2026-11-21",
        "first":str(d5.index.min()), "last":str(d5.index.max()), "sessions":int(len(set(d5.index.date))), "bars":len(d5),
        "sha256": hashlib.sha256(open(f"data/{name}_5m_rth.csv","rb").read()).hexdigest()}
json.dump(manifest, open("DATA_MANIFEST.json","w"), indent=1); print(json.dumps(manifest, indent=1))
