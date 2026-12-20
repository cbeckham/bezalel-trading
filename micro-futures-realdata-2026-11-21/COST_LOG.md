# COST LOG — Databento historical requests

Hard cap: $40.00 cumulative. Free credit at signup: $125. Monthly limit: $130.
This file logs every `metadata.get_cost` quote and every actual download.
Log started: 2026-11-21T10:41:53.555655-08:00
API key: never written here.

## Dataset range (GLBX.MDP3)

```
{'start': '2010-06-06T00:00:00.000000000Z', 'end': '2026-11-21T10:41:53.981464000Z', 'schema': {'mbo': {'start': '2017-05-21T00:00:00.000000000Z', 'end': '2026-11-21T10:41:53.981464000Z'}, 'mbp-1': {'start': '2010-06-06T00:00:00.000000000Z', 'end': '2026-11-21T10:41:53.981464000Z'}, 'mbp-10': {'start': '2010-06-06T00:00:00.000000000Z', 'end': '2026-11-21T10:41:53.981464000Z'}, 'tbbo': {'start': '2010-06-06T00:00:00.000000000Z', 'end': '2026-11-21T10:41:53.981464000Z'}, 'trades': {'start': '2010-06-06T00:00:00.000000000Z', 'end': '2026-11-21T10:41:53.981464000Z'}, 'bbo-1s': {'start': '2010-06-06T00:00:00.000000000Z', 'end': '2026-11-21T10:41:53.981464000Z'}, 'bbo-1m': {'start': '2010-06-06T00:00:00.000000000Z', 'end': '2026-11-21T10:41:53.981464000Z'}, 'ohlcv-1s': {'start': '2010-06-06T00:00:00.000000000Z', 'end': '2026-11-21T10:41:53.981464000Z'}, 'ohlcv-1m': {'start': '2010-06-06T00:00:00.000000000Z', 'end': '2026-11-21T10:41:53.981464000Z'}, 'ohlcv-1h': {'start': '2010-06-06T00:00:00.000000000Z', 'end': '2026-11-21T10:41:53.981464000Z'}, 'ohlcv-1d': {'start': '2010-06-06T00:00:00.000000000Z', 'end': '2026-11-21T00:00:00.000000000Z'}, 'definition': {'start': '2010-06-06T00:00:00.000000000Z', 'end': '2026-11-21T10:41:53.981464000Z'}, 'statistics': {'start': '2010-06-06T00:00:00.000000000Z', 'end': '2026-11-21T10:41:53.981464000Z'}, 'status': {'start': '2010-06-06T00:00:00.000000000Z', 'end': '2026-11-21T10:41:53.981464000Z'}, 'cmbp-1': {'start': '2017-05-21T00:00:00.000000000Z', 'end': '2026-11-21T10:41:53.981464000Z'}, 'cbbo-1s': {'start': '2017-05-21T00:00:00.000000000Z', 'end': '2026-11-21T10:41:53.981464000Z'}, 'cbbo-1m': {'start': '2017-05-21T00:00:00.000000000Z', 'end': '2026-11-21T10:41:53.981464000Z'}}}
```

## Cost quotes (no download)

| ID | Description | Schema | Symbols | Start | End | Cost USD | Status |
|----|-------------|--------|---------|-------|-----|----------|--------|
| Q1_MES_MNQ_ohlcv1m_full | Full intended 1-minute range, both symbols | ohlcv-1m | MES.v.0,MNQ.v.0 | 2019-05-06T00:00 | 2026-11-21T00:00 | 19.436718 | quoted |
| Q2_MES_MNQ_ohlcv1d_full | Daily bars for validation, both symbols | ohlcv-1d | MES.v.0,MNQ.v.0 | 2019-05-06T00:00 | 2026-11-21T00:00 | 0.046613 | quoted |
| Q3_MES_ohlcv1m_full | MES 1-minute only, full range (fallback split) | ohlcv-1m | MES.v.0 | 2019-05-06T00:00 | 2026-11-21T00:00 | 9.715384 | quoted |
| Q4_MNQ_ohlcv1m_full | MNQ 1-minute only, full range (fallback split) | ohlcv-1m | MNQ.v.0 | 2019-05-06T00:00 | 2026-11-21T00:00 | 9.721335 | quoted |

## Running total

Quoted only so far. Cumulative actual spend: $0.00


## Actual downloads

Started: 2026-11-21T10:43:26.867210-08:00
- D1_MES_MNQ_ohlcv1m_full: DOWNLOADED micro-futures-realdata-2026-11-21/data/raw/mes_mnq_ohlcv-1m.dbn.zst (89203683 bytes). Quoted cost $19.436718. Running quoted spend $19.436718. Finished 2026-11-21T10:44:30.094894-08:00. Actual bill is based on bytes sent and may differ slightly from the quote.
- D2_MES_MNQ_ohlcv1d_full: DOWNLOADED micro-futures-realdata-2026-11-21/data/raw/mes_mnq_ohlcv-1d.dbn.zst (174051 bytes). Quoted cost $0.046613. Running quoted spend $19.483331. Finished 2026-11-21T10:45:06.198919-08:00. Actual bill is based on bytes sent and may differ slightly from the quote.

### Cumulative quoted spend after downloads: $19.483331

- META get_dataset_condition GLBX.MDP3 2019-05-06..2026-11-21 at 2026-11-21T10:45:25.367604-08:00: metadata only, not a billed timeseries request. Saved micro-futures-realdata-2026-11-21/data/raw/dataset_condition.json. Non-fully-available days: 21.

## Close

No further Databento requests were made after the two cached downloads (ohlcv-1m and ohlcv-1d) and the unbilled metadata.condition call.

- Cumulative quoted spend: **$19.483331**
- Hard cap: $40.00 (not reached)
- Signup credit at the start of this study: $125.00
- Estimated remaining credit: **$105.52** ($125.00 − $19.48), assuming the quoted costs match the eventual byte-based bill. The actual bill can differ slightly.
- Monthly spending limit on the account ($130, alerts at $65) was not approached.

Cached files (do not re-download):
- `data/raw/mes_mnq_ohlcv-1m.dbn.zst` (89,203,683 bytes)
- `data/raw/mes_mnq_ohlcv-1d.dbn.zst` (174,051 bytes)

## Wide-stop addendum (same day)

`run_widestop.py` used only cached `data/processed/*_5m_rth.parquet`. It does not import databento and asserts the module was never loaded. No `metadata.get_cost` or `timeseries.get_range` call was made.

- New quoted spend: **$0.00**
- Cumulative quoted spend remains **$19.483331**
- Estimated remaining credit remains **$105.52**
