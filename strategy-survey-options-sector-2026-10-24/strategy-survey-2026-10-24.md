# Strategy survey — small-account (~$1,000) sleeve, 2026-10-24
Data: Yahoo daily (yfinance, adjusted), 2018-01 to 2026-10-23. Script: survey.py; raw: survey_results.csv. Non-compounded $ P&L on $974. Costs: 0.05% ETF round trip, 0.1% rotation, 1.9% BTC. No orders placed.

| Strategy (source) | Trades/mo | Win% | CAGR | Avg $/mo | Median $/mo | MaxDD | Months >= $160 |
|---|---|---|---|---|---|---|---|
| BTC 20/100 SMA cross, 50% size (trend-following, Moskowitz et al. TSMOM) | 0.16 | 37.5 | 17.5% | 26.5 | 0 | -12.7% | 4.1% |
| BTC close>SMA50, 50% | 0.81 | 20 | 16.9% | 26.4 | 0 | -32.9% | 4.8% |
| Dual momentum QQQ/SPY/GLD/TLT, 12m, 100% (Antonacci) | 0.91 | 58.8 | 11.7% | 14.0 | 8.3 | -16.7% | 0% |
| Sector momentum top-2 of 9 SPDRs, 3m, SPY>200d filter (Moskowitz-Grinblatt / Faber) | 2.0 | 58.3 | 10.9% | 13.3 | 16.0 | -15.5% | 1% |
| RSI(2)<10, close>200d, exit >5d SMA, SPY+QQQ (Connors) | 1.5 | 72 | 5.0% | 4.8 | 0 | -2.1% | 0% |
| RSI(2) QQQ via call debit spread, 20% risk — CRUDE PROXY, not option data | 0.73 | 71 | 22.8% | 39.3 | 0 | -31.3% | 14.4% |
| Turn-of-month SPY (Lakonishok-Smidt) | 1.0 | 58 | 2.8% | 2.5 | 3.6 | -7.5% | 0% |
| Overnight SPY close->open (Cooper/Cliff) | 21 | 54 | 2.7% | 2.5 | 3.4 | -29.7% | 0% |
| Gap-down >0.5% fade SPY (day trade, PDT-limited) | 3.0 | 52 | 0.1% | 0.1 | 0.2 | -24.2% | 0% |
Not backtested: PEAD (needs earnings-surprise data; documented edge has decayed in large caps).

## Verdict
None reaches $160/month. Best realistic: ~$15-40/mo average, with median months near $0. $160/mo = ~16%/mo = ~500%/yr; nothing documented does that on $974 without ruin-level risk.

## Recommended combo
1. Core (~50%): sector momentum top-2 (or dual momentum) monthly rebalance, last trading day.
2. BTC sleeve (~25-50%): long only when 20d SMA > 100d SMA; exit on cross down. Replaces range trading. Currently 20<100? check at signal time.
3. Opportunistic: RSI(2) dips in QQQ/SPY above 200d, optionally as 30-45 DTE call debit spread risking <=20%; exit on close > 5d SMA or 10 days.

Live check 10/24: BTC 20d SMA 82,527 > 100d SMA 75,285 (price 80,449) -> trend signal is LONG now, but 20d is falling toward cross; low-conviction entry.
