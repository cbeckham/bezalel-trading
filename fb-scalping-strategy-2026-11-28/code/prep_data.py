"""Build 5m/15m bars from HistData M1 (EST fixed UTC-5) and cached Databento MES/MNQ 5m RTH. Writes data/processed/*.csv and DATA_MANIFEST.json"""
import zipfile, glob, io, json, hashlib, os
import pandas as pd, numpy as np
BASE = 'fb-scalping-strategy-2026-11-28'
RAW = f'{BASE}/data/raw_histdata'; OUT = f'{BASE}/data/processed'; os.makedirs(OUT, exist_ok=True)
START, END = pd.Timestamp('2016-12-01', tz='UTC'), pd.Timestamp('2026-11-28', tz='UTC')
def load_m1(pair):
    dfs = []
    for z in sorted(glob.glob(f'{RAW}/HISTDATA_{pair}_M1_*.zip')):
        with zipfile.ZipFile(z) as zf:
            n = [x for x in zf.namelist() if x.endswith('.csv')][0]
            d = pd.read_csv(zf.open(n), sep=';', header=None, names=['t','open','high','low','close','v'])
        dfs.append(d)
    d = pd.concat(dfs)
    # Empirically (vs Databento MES), HistData stamps = UTC-5 with EUROPEAN DST, i.e. Europe/London local minus 5h.
    ts = (pd.to_datetime(d.t, format='%Y%m%d %H%M%S') + pd.Timedelta(hours=5)).dt.tz_localize('Europe/London', ambiguous='NaT', nonexistent='NaT').dt.tz_convert('UTC')
    d.index = ts; d = d[d.index.notna()]; d = d[~d.index.duplicated()].sort_index()
    return d[['open','high','low','close']][(d.index >= START) & (d.index < END)]
def resample(d, rule, origin='epoch'):
    g = d.resample(rule, label='left', closed='left', origin=origin)
    r = pd.DataFrame({'open': g.open.first(), 'high': g.high.max(), 'low': g.low.min(), 'close': g.close.last(), 'n1m': g.close.count()})
    return r.dropna()
def rth(d):
    ny = d.index.tz_convert('America/New_York')
    mins = ny.hour*60 + ny.minute
    x = d[(mins >= 570) & (mins < 960) & (ny.dayofweek < 5)].copy()
    x['session'] = x.index.tz_convert('America/New_York').date
    return x
def main():
    global man
    man.clear()
    def save(name, df, src, notes=''):
        f = f'{OUT}/{name}.csv'; df.to_csv(f, index_label='ts_utc')
        man[name] = dict(source=src, file=f, sha256=hashlib.sha256(open(f,'rb').read()).hexdigest(), first=str(df.index[0]), last=str(df.index[-1]), bars=len(df), notes=notes)
        print(name, man[name]['first'], man[name]['last'], len(df))
    eu = load_m1('EURUSD')
    for tf in ['5min','15min']:
        save(f'EURUSD_{tf}', resample(eu, tf), 'HistData.com free ASCII M1 bid, stamps = Europe/London local - 5h, converted to UTC', 'all sessions; bid-only, spread charged as cost')
    for p, nm in [('SPXUSD','SPX'), ('NSXUSD','NDX')]:
        m = rth(load_m1(p)).drop(columns='session')
        for tf in ['5min','15min']:
            r = resample(m, tf); r['session'] = r.index.tz_convert('America/New_York').date
            save(f'{nm}_{tf}_rth', r, f'HistData.com free ASCII M1 {p} (index CFD-style quote, PROXY for futures)', 'RTH 09:30-16:00 NY')
    for s in ['MES','MNQ']:
        d = pd.read_csv(f'micro-futures-realdata-2026-11-21/data/processed/{s}_5m_rth.csv', index_col=0, parse_dates=True)
        d = d[['open','high','low','close']]; d['session'] = d.index.tz_convert('America/New_York').date
        save(f'{s}_5min_rth', d, 'Databento GLBX.MDP3 ohlcv-1m continuous volume-rank, CACHED from 2026-11-21 study (no new spend), 5m RTH as processed there', 'real futures; shorter window')
        g = d.drop(columns='session').resample('15min', label='left', closed='left')
        r = pd.DataFrame({'open': g.open.first(), 'high': g.high.max(), 'low': g.low.min(), 'close': g.close.last()}).dropna(); r['session'] = r.index.tz_convert('America/New_York').date
        save(f'{s}_15min_rth', r, man[f'{s}_5min_rth']['source'], 'real futures; shorter window')
    json.dump(man, open(f'{BASE}/DATA_MANIFEST.json','w'), indent=1)
man = {}
if __name__ == '__main__':
    main()
