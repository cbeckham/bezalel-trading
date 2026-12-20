import os
"""Databento FREE metadata.get_cost quotes only. Never downloads data. Key read from file, never printed."""
import os
import requests, json, datetime
KEY = os.environ['DATABENTO_KEY'].strip()  # set your own key in the environment
URL = 'https://hist.databento.com/v0/metadata.get_cost'
Q = [
 ('ES_NQ_full_10y', 'ES.v.0,NQ.v.0', '2016-12-01', '2026-11-28'),
 ('ES_NQ_gap_pre_micro', 'ES.v.0,NQ.v.0', '2016-12-01', '2019-05-06'),
 ('ES_only_gap', 'ES.v.0', '2016-12-01', '2019-05-06'),
 ('NQ_only_gap', 'NQ.v.0', '2016-12-01', '2019-05-06'),
 ('MES_MNQ_tail_after_cache', 'MES.v.0,MNQ.v.0', '2026-11-21', '2026-11-28'),
 ('6E_full_10y', '6E.v.0', '2016-12-01', '2026-11-28'),
]
out = []
for name, sym, s, e in Q:
    r = requests.post(URL, auth=(KEY, ''), data=dict(dataset='GLBX.MDP3', symbols=sym, stype_in='continuous', schema='ohlcv-1m', start=s, end=e, mode='historical-streaming'), timeout=60)
    cost = r.json() if r.ok else f'HTTP {r.status_code}: {r.text[:200]}'
    out.append(dict(id=name, dataset='GLBX.MDP3', schema='ohlcv-1m', symbols=sym, start=s, end=e, cost_usd=cost))
    print(name, sym, s, e, cost)
json.dump(dict(quoted_at=datetime.datetime.now().astimezone().isoformat(), note='metadata.get_cost only; $0 spent', quotes=out), open('../databento_cost_estimates.json', 'w'), indent=1)
