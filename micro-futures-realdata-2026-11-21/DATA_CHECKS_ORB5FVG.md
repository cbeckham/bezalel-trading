# DATA CHECKS — ORB5FVG / ORB5FVG2

Written before any official P&L. Local processed files only. No Databento client.
- Video 1 prereg sha256 `47035398a4ca44dbb3a7d41923349b62b12f60414a27afbe6e5c1e81302d78b1`
- Bonferroni amendment sha256 `41edb4e11aebc998bc7e997a713cb323918a18c91ca2489d533801ec7877ae5e`
- Video 2 prereg sha256 `8a92418bb88db961e20d1ae2b90be33047214d603bd83f91bbf07fb4661c89e4`
- 1-minute bars reused from existing `MES_1m_rth.parquet` / `MNQ_1m_rth.parquet` (same cached DBN, parent keep-dates).

## MES
- 1-minute rows: 733,545
- 1-minute sessions: 1,881
- Parent 5-minute keep sessions: 1,881
- Sessions in 5m keep but missing from 1m: 0
- Extra 1m sessions not in 5m keep: 0
- IS sessions: 1162; OOS sessions: 719
- Coverage: 2019-05-06 09:30:00-04:00 to 2026-11-20 15:59:00-05:00

## MNQ
- 1-minute rows: 734,303
- 1-minute sessions: 1,883
- Parent 5-minute keep sessions: 1,883
- Sessions in 5m keep but missing from 1m: 0
- Extra 1m sessions not in 5m keep: 0
- IS sessions: 1163; OOS sessions: 720
- Coverage: 2019-05-06 09:30:00-04:00 to 2026-11-20 15:59:00-05:00

Session dates match the parent keep-set. No trade P&L was computed in this check.
