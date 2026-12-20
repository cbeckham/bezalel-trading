# Data manifest — HMM SPY study

Processed: 2026-11-30 17:21:58 PST
Raw downloads stamped: 2026-11-30 17:16:38 PST

## SPY (primary price series)

- Source: Yahoo Finance chart API v8 (`https://query1.finance.yahoo.com/v8/finance/chart/SPY?period1=0&period2=<epoch>&interval=1d&events=div,split&includeAdjustedClose=true`)
- Method: `curl` with `User-Agent: Mozilla/5.0`
- File: `data/raw/spy_yahoo_chart.json`
- SHA-256: `16d7ae93e6f1d6d56fb2437c6092a3050804718cf90f83895e5ce95ebf82d3d4`
- Raw bars: 8517; clean rows: 8517
- Date range (New York session dates): 1993-01-29 through 2026-11-30
- Last unadjusted close: 732.92
- Last adjusted close: 732.92
- Dividend events: 136
- Split events: 0 (none)
- Incomplete last bar: Filled 2026-11-30 close/adj_close from meta.regularMarketPrice=732.92 because the chart bar was incomplete (open/high/low/volume already present).

Processed panel: `data/processed/spy_panel.csv` (SHA-256 `5e91c22ae053e3866942dd4736cda86d5c9a4fd3b7b9bbd0a40f05f669d73189`).

## Cash yield (fallback)

- Primary source attempted: FRED DTB3 (`https://fred.stlouisfed.org/graph/fredgraph.csv?id=DTB3` and `https://fred.stlouisfed.org/data/DTB3.txt`). Downloads failed from this environment (TLS/HTTP timeout, 0 bytes; WebFetch returned HTTP 500). No DTB3 file was saved.
- Source used (preregistered fallback): Yahoo Finance `^IRX` (13-week Treasury bill), chart API v8, same User-Agent.
- File: `data/raw/irx_yahoo_chart.json`
- SHA-256: `b8e03e7fab70e5cb4e0488fe40918367a066a793e5c26c82ee6d8fbe98952d79`
- Last ^IRX close in the file: 2026-11-30 at 4.147000312805176
- Missing ^IRX prints on SPY dates before forward-fill: 21
- After forward-fill (no backward fill): 0 remaining
- Daily cash return = `(rate_percent / 100) / 252`. Hypothetical discount-rate accrual, not an investable share class.
- FRED/H.15 DTB3 was last published at 4.17% on 2026-11-27 (not downloaded; noted from a public FRED/H.15 page). Yahoo ^IRX on 2026-11-27 was 4.153 and on 2026-11-30 was 4.147. The two series differ by a couple of basis points; the fallback is labeled.

^IRX printed slightly negative on 2020-03-19 through 2020-03-27 (lowest -0.105 on 2020-03-26). Those quotes are used as-is. Isolated missing ^IRX days since 1993 are typically bond-market holidays (e.g. Veterans Day, Columbus Day) while equities were open; they are forward-filled.

## Corroboration

Stooq (`stooq.com` and `stooq.pl`) returned a JavaScript bot-check page (796 bytes). It was not used. Independent checks used other public sources instead:

| Date | Yahoo unadjusted close (this snapshot) | Independent unadjusted close | Source |
|------|----------------------------------------|------------------------------|--------|
| 2026-11-30 | 732.92 (filled from chart meta; open 731.83, high 735.74, low 728.83, volume 58,759,452) | 732.92 (open 731.83, high 735.74, low 728.83) | Morningstar historical table; StockAnalysis (S&P Global); Optionistics; Yahoo history page |
| 2008-10-15 | 90.0199966430664 | 90.02 | Independent daily print (as-traded) |
| 2020-03-23 | 222.9499969482422 | 222.95 | Independent daily print (as-traded) |
| 2022-10-12 | 356.55999755859375 | 356.56 | Independent daily print (as-traded; open 358.17 also matches) |

No material discrepancy on these unadjusted closes (rounding to the cent). Adjusted closes cannot be compared to as-traded prints. Volume for 2026-11-30 differs slightly across vendors (about 57.97M–58.76M); the close does not. Unresolved-discrepancy promotion block is not triggered.

Yahoo `events.splits` is empty: SPY did not split in this sample. Backward-adjusted close is still a residual look-ahead risk for a historical 200-day SMA, as preregistered.

## Packages

See `code/requirements.txt`. Runtime: Python 3.13 venv at `.venv/` with hmmlearn 0.3.3, scikit-learn 1.9.1, numpy 2.5.5, pandas 3.1.2, matplotlib 3.11.2, scipy 1.18.1.
