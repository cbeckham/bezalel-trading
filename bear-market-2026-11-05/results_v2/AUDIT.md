# Audit notes (v2)

## Fixes vs v1
1. **Common calendar**: all strategies 2008-01-11 → 2026-11-04 (4734 sessions). Warmups use earlier history; equity curves share identical dates.
2. **flat6 worst month**: exclude incomplete terminal month (Nov 2026 through Nov 4). Complete-month worst ≈ **+0.45%** (Feb-length), median ≈ **+0.50%**.
3. **Trend-core**: replaced equal-weight-among-survivors (v1 ~39 trades/yr, 2022 segment ~−32%) with **independent 1/3 sleeves** (v2 ~18 trades/yr, 2022 calendar **−23.4%**). Still an approximation of live $150/1-sh rules; RSI dip not modeled.
4. **peak_dollar_dd**: defined as min(equity − running peak). Can exceed initial $930 after equity grows (e.g. −$2274 on C is ~26% off a ~$8.6k peak, not a loss of 2.4× initial from day 1).
5. **Dropped** 40% terminal haircut (not a tax simulation).
6. **Chronological split** TRAIN 2008–2015 / TEST 2016–2026 = retrospective validation only — **not** true out-of-sample.

## Timing / data checks
- Signal close → next open: verified (first QQQ buy fill = that day’s adjusted open).
- Nov 4 2026 Yahoo raw closes match Robinhood official prior closes (abs diff < $0.02).
- Nov 5 excluded (live/incomplete).
- Cash bridge: SHV until day before BIL inception 2007-05-30; no backfilled BIL.
- SH stops: stop checked before TP same bar; gap-through uses Open.
- Costs: one-way bps on each buy/sell notional only.

## Sources
Yahoo Finance via yfinance; Robinhood MCP get_equity_quotes for Nov 4 cross-check.
