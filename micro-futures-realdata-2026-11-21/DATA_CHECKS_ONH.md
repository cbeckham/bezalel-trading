# DATA CHECKS — overnight ranges for ONH/ONL study

Written: 2026-11-21T18:15:32.351039-08:00
Source files are cached; this script does not call the Databento API and does not read the API key.
- 1-minute DBN: `micro-futures-realdata-2026-11-21/data/raw/mes_mnq_ohlcv-1m.dbn.zst` sha256 `0187ba8115b439992688592698f6d332023259543a7a1ea878c9d9d089f0b56e` (89203683 bytes)
- Overnight window: latest 18:00 ET before 09:30 ET on session date D, requiring at least 60 one-minute bars; walk back up to 5 calendar days for weekends/holidays.
- Session universe inherited from parent kept RTH sessions. Overnight jump drop uses the parent 2%/3% close-to-close threshold, applied inside the overnight window only (roll gaps).
- No trade P&L is computed here.

## MES

- Inherited kept RTH sessions: 1881 (IS 1162, OOS 719)
- Rebuilt 5-minute bars matched existing processed OHLC on 146,713 common stamps (max abs diff 0 on OHLC).
- 2-minute RTH bars written: 366,777 to `micro-futures-realdata-2026-11-21/data/processed/MES_2m_rth_ONH.parquet`
- Valid overnight ranges ( >= 60 bars, no roll/jump): 1877
- Sessions with overnight jump > 2%: 4
- Sessions with fewer than 60 overnight 1-minute bars: 0
- Overnight range (valid): min 5.00, median 34.00, max 265.25 points
- Median overnight 1-minute bars (all kept sessions): 930
- Session table: `micro-futures-realdata-2026-11-21/data/processed/MES_sessions_ONH.parquet`

## MNQ

- Inherited kept RTH sessions: 1883 (IS 1163, OOS 720)
- Rebuilt 5-minute bars matched existing processed OHLC on 146,869 common stamps (max abs diff 0 on OHLC).
- 2-minute RTH bars written: 367,165 to `micro-futures-realdata-2026-11-21/data/processed/MNQ_2m_rth_ONH.parquet`
- Valid overnight ranges ( >= 60 bars, no roll/jump): 1881
- Sessions with overnight jump > 3%: 2
- Sessions with fewer than 60 overnight 1-minute bars: 0
- Overnight range (valid): min 22.00, median 151.75, max 1050.50 points
- Median overnight 1-minute bars (all kept sessions): 930
- Session table: `micro-futures-realdata-2026-11-21/data/processed/MNQ_sessions_ONH.parquet`

## Conclusion

Overnight highs/lows were built from the cached all-session 1-minute file. RTH session membership is inherited. Rebuilt 5-minute OHLC matched the parent processed file. No Databento request was made. No trade P&L was computed.

