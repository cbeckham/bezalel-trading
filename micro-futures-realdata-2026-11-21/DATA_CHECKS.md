# DATA CHECKS — real CME MES/MNQ, Databento GLBX.MDP3

Written: 2026-11-21T10:57:37.844243-08:00
Source files are cached; this script does not call the Databento API.
- 1-minute DBN: `micro-futures-realdata-2026-11-21/data/raw/mes_mnq_ohlcv-1m.dbn.zst` sha256 `0187ba8115b439992688592698f6d332023259543a7a1ea878c9d9d089f0b56e` (89203683 bytes)
- Daily DBN: `micro-futures-realdata-2026-11-21/data/raw/mes_mnq_ohlcv-1d.dbn.zst` sha256 `04ebbc30d383a4ab7ba5f687b3120d0df0073ee4e08ab6ea0cfa0f681be6cf0c` (174051 bytes)
- Continuous symbols: `MES.v.0`, `MNQ.v.0` (volume-rank front month, unadjusted prices).
- Timestamps converted from UTC `ts_event` to America/New_York. Bar time = bar start.
- RTH filter: 09:30 inclusive to 16:00 exclusive ET, then resampled to 5-minute bars (OHLCV).
- Drop rule (preregistered): sessions with <70 RTH 5-minute bars, or an intra-session 1-minute close-to-close jump >2% (MES) or >3% (MNQ).

## Dataset condition (metadata.get_dataset_condition)

2414 calendar days in the request range; 21 marked degraded, 0 missing/pending.
Degraded days (not automatically dropped; they are only dropped if they fail the preregistered short-day or jump rule):
2020-02-27, 2020-02-28, 2020-05-05, 2020-06-30, 2020-07-01, 2021-12-05, 2022-01-02, 2022-11-06, 2024-09-18, 2025-09-17, 2025-09-24, 2025-11-28, 2026-01-31, 2026-03-15, 2026-03-16, 2026-03-21, 2026-04-10, 2026-05-24, 2026-11-01, 2026-11-08, 2026-11-15

## MES

- Raw 1-minute rows (all sessions): 2,661,177
- RTH 1-minute rows: 748,527
- Price range (RTH 1m close): 2181.50 to 7897.00
- 5-minute bars before drops: 149,720 across 1949 sessions
- Short sessions (<70 5m bars): 65 — 2019-05-27, 2019-07-03, 2019-07-04, 2019-09-02, 2019-11-28, 2019-11-29, 2019-12-24, 2020-01-20, 2020-02-17, 2020-05-25, 2020-07-03, 2020-09-07, 2020-11-26, 2020-11-27, 2020-12-24, 2021-01-18, 2021-02-15, 2021-05-31, 2021-07-05, 2021-09-06, 2021-11-25, 2021-11-26, 2022-01-17, 2022-02-21, 2022-05-30, 2022-06-20, 2022-07-04, 2022-09-05, 2022-11-24, 2022-11-25, 2023-01-16, 2023-02-20, 2023-05-29, 2023-06-19, 2023-07-03, 2023-07-04, 2023-09-04, 2023-11-23, 2023-11-24, 2024-01-15, 2024-02-19, 2024-05-27, 2024-06-19, 2024-07-03, 2024-07-04, 2024-09-02, 2024-11-28, 2024-11-29, 2024-12-24, 2025-01-20, 2025-02-17, 2025-05-26, 2025-06-19, 2025-07-03, 2025-07-04, 2025-09-01, 2025-11-27, 2025-11-28, 2025-12-24, 2026-01-19, 2026-02-16, 2026-05-25, 2026-06-19, 2026-07-03, 2026-09-07
- Intra-session jump sessions: 3 — 2020-03-03, 2020-03-16, 2025-04-09
- Sessions kept: 1,881 5-minute bars 146,713
- Coverage (kept): 2019-05-06 09:30:00-04:00 to 2026-11-20 15:55:00-05:00
- IS sessions (through 2023-12-29): 1162
- OOS sessions (from 2024-01-02): 719
- 5-minute bars per kept session: min 76, median 78, max 78, full-78 share 99.8%
- RTH 1-minute missing bars vs a full 390-minute session: median 0, p95 0, max 196
- Volume reconciliation vs ohlcv-1d (UTC-date summed 1m volume vs daily volume): exact-match 100.0% of 2352 days, correlation 1.000000, median relative abs diff 0.000000%
- RTH last 5m close vs 1d close (ETH included in 1d): correlation 0.999956, median abs diff 4.50 pts, max 198.25 pts — difference is expected.
- Continuous roll mappings: 31 segments. Roll-date overnight gaps observed: 30. Max overnight gap on a roll date: 7.52%. Max overnight gap any day: 7.52%. Overnight gaps are not held (flat by close).
- Degraded days kept (passed drop rules): 10 — 2020-02-27, 2020-02-28, 2020-05-05, 2020-06-30, 2020-07-01, 2024-09-18, 2025-09-17, 2025-09-24, 2026-03-16, 2026-04-10
- Degraded days dropped or not in RTH sample: 11

## MNQ

- Raw 1-minute rows (all sessions): 2,662,807
- RTH 1-minute rows: 748,517
- Price range (RTH 1m close): 6765.75 to 31613.00
- 5-minute bars before drops: 149,720 across 1949 sessions
- Short sessions (<70 5m bars): 65 — 2019-05-27, 2019-07-03, 2019-07-04, 2019-09-02, 2019-11-28, 2019-11-29, 2019-12-24, 2020-01-20, 2020-02-17, 2020-05-25, 2020-07-03, 2020-09-07, 2020-11-26, 2020-11-27, 2020-12-24, 2021-01-18, 2021-02-15, 2021-05-31, 2021-07-05, 2021-09-06, 2021-11-25, 2021-11-26, 2022-01-17, 2022-02-21, 2022-05-30, 2022-06-20, 2022-07-04, 2022-09-05, 2022-11-24, 2022-11-25, 2023-01-16, 2023-02-20, 2023-05-29, 2023-06-19, 2023-07-03, 2023-07-04, 2023-09-04, 2023-11-23, 2023-11-24, 2024-01-15, 2024-02-19, 2024-05-27, 2024-06-19, 2024-07-03, 2024-07-04, 2024-09-02, 2024-11-28, 2024-11-29, 2024-12-24, 2025-01-20, 2025-02-17, 2025-05-26, 2025-06-19, 2025-07-03, 2025-07-04, 2025-09-01, 2025-11-27, 2025-11-28, 2025-12-24, 2026-01-19, 2026-02-16, 2026-05-25, 2026-06-19, 2026-07-03, 2026-09-07
- Intra-session jump sessions: 1 — 2020-03-16
- Sessions kept: 1,883 5-minute bars 146,869
- Coverage (kept): 2019-05-06 09:30:00-04:00 to 2026-11-20 15:55:00-05:00
- IS sessions (through 2023-12-29): 1163
- OOS sessions (from 2024-01-02): 720
- 5-minute bars per kept session: min 76, median 78, max 78, full-78 share 99.8%
- RTH 1-minute missing bars vs a full 390-minute session: median 0, p95 0, max 205
- Volume reconciliation vs ohlcv-1d (UTC-date summed 1m volume vs daily volume): exact-match 100.0% of 2352 days, correlation 1.000000, median relative abs diff 0.000000%
- RTH last 5m close vs 1d close (ETH included in 1d): correlation 0.999945, median abs diff 19.50 pts, max 866.25 pts — difference is expected.
- Continuous roll mappings: 31 segments. Roll-date overnight gaps observed: 30. Max overnight gap on a roll date: 7.10%. Max overnight gap any day: 7.10%. Overnight gaps are not held (flat by close).
- Degraded days kept (passed drop rules): 10 — 2020-02-27, 2020-02-28, 2020-05-05, 2020-06-30, 2020-07-01, 2024-09-18, 2025-09-17, 2025-09-24, 2026-03-16, 2026-04-10
- Degraded days dropped or not in RTH sample: 11

## Cross-symbol alignment

MES-only sessions: 0 — none
MNQ-only sessions: 2 — 2020-03-03, 2025-04-09
Common sessions: 1881
Rules are run per instrument on that instrument's kept sessions; no forced intersection.

## Conclusion

Data are real CME front-month prices and exchange volume, timezone-converted, RTH-filtered, and resampled as preregistered. Roll gaps are unadjusted and are not held overnight. Degraded-quality days remain in the sample unless they failed the short-day or jump rule. No unresolved discrepancy blocks the test. Material limits: 21 provider-degraded days exist; volume on those days may be incomplete; 5-minute resampling cannot capture intra-bar path (stop-first assumption is conservative).

