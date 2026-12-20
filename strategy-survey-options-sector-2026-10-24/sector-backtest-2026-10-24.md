# Sector strategy backtest — 2026-10-24 (no orders)
Data: Yahoo daily adjusted closes, 2010-01-04 (XLRE from 2015-10, XLC from 2018-06) to 2026-10-23. Code: `sector_bt.py`. CSV: `sector_backtest_2026-10-24.csv` (periods: full, 2010-17, 2018-26).
Sizing: fixed $974 per position, no compounding, so CAGR understates true compounded ETF returns. Costs: 0.05%/side on ETFs. PCS = MODELED only: Black-Scholes, IV = VIX x 0.88 x (ETF 60d RV / SPY 60d RV) with linear skew, 45 DTE, short ~27 delta, $2 wide, $0.02/leg slippage, $0.03/contract fee, TP 50% or exit at 21 DTE, one spread at a time, Friday entries. No real option-chain history.

## Headline
- No strategy in any sector gets near $160/month. Best row: SMH buy-and-hold ~$22/mo. No row exceeds 3% of months at $160+.
- Buy-and-hold has the highest avg $/mo in every ticker. Trend200 is the best ACTIVE style for growth names (SMH, XLK, QQQ, XLC, SPY), with similar Sharpe and modestly different drawdown.
- RSI(2): 65-77% win rate but $0-6/mo. Only works in growth/consumer (SMH, XLY, XLC, QQQ); ~zero in XLU, XLB, XLRE, XLE, XLP, the opposite of the textbook "defensives mean-revert" claim.
- 20-day breakout + 2xATR: $1-6/mo everywhere; best risk profile in XLY (Sharpe 0.76, DD -8%).
- Modeled put credit spreads lost on every ticker. On low-priced sector ETFs, $2 wide at 27 delta blows through $974 cumulatively (CAGR -100%) on 10 tickers; SPY/QQQ ~break-even. Earlier IWM-positive result used 20 delta/35 DTE, so this is parameter/model-sensitive, not proof either way.

## Winner by sector (active styles) and stability, avg $/mo 2010-17 -> 2018-26
| Ticker | Best active | Full $/mo | Split | Stable? |
|---|---|---|---|---|
| SMH | Trend200 | 16.1 | 9.5 -> 22.2 | Yes (semis boom inflates 2nd half) |
| XLK | Trend200 | 10.9 | 7.0 -> 14.5 | Yes |
| QQQ | Trend200 | 10.7 | 8.4 -> 12.8 | Yes |
| XLC | Trend200 | 10.3 | n/a -> 10.3 | Short history |
| SPY | Trend200 | 7.8 | 6.9 -> 8.5 | Yes |
| XLY | Breakout / Trend200 | 6.4 / 7.3 | Brk 5.3 -> 7.4; Trend 10.0 -> 4.8 | Breakout stable, trend decayed |
| XLI | Trend200 | 7.2 | 8.1 -> 6.3 | Mostly |
| XLE | Trend200 | 6.1 | 3.7 -> 8.3 | Regime-driven |
| XLF | Trend200 | 5.7 | 6.5 -> 5.0 (RSI2 4.3 -> 1.3) | RSI2 edge faded |
| IWM | Trend200 | 5.0 | 5.9 -> 4.3 | Weak |
| XLV | Breakout | 3.5 | 3.5 -> 3.5 | Stable but tiny (Trend 7.6 -> 1.8) |
| XLB | Trend200 | 3.0 | 5.2 -> 1.1 | Decayed |
| XLP | Breakout | 2.7 | 1.0 -> 4.3 | Flipped (Trend 6.0 -> -0.8) |
| XLU | Trend200 | 2.5 | 1.9 -> 3.1 | Tiny |
| XLRE | Breakout | 1.4 | 1.6 -> 1.3 | Nothing works |

Overfitting read: only the growth group (SMH/XLK/QQQ/SPY -> Trend200) keeps its winner across both halves. Defensive/cyclical winners flip or halve; don't trust sector-specific style picks there.

## Combinations ($974 total, daily $ P&L)
| Combo | Avg $/mo | Median | % mo >= $160 | Max DD | Sharpe |
|---|---|---|---|---|---|
| QQQ buy-and-hold (benchmark) | 15.5 | 20.1 | 0 | -15% | 0.93 |
| Trend200 QQQ+SMH+XLK, 1/3 each | 12.6 | 15.4 | 0.5 | -22% | 0.88 |
| SMH Trend200 + SMH RSI2, 50/50 | 11.0 | 8.3 | 0 | -16% | 0.93 |
| RSI2 across 9 orig sectors, 1/3 each | 5.0 | 9.8 | 0 | -31% | 0.44 |
| SMH Trend200 at 2x (illustrative; margin banned) | 32.3 | 10.9 | 11.9 | -51% | 0.84 |

No allowed combo improves on the earlier ~$20-60/mo estimate; sector styles land at ~$5-16/mo. The upper end of $20-60 depended on the BTC trend and options sleeves, not sector rotation.

## Full-period table
| ticker   | strategy       |   cagr |   avg_mo |   pct_mo160 |   win |   maxdd |   tpy |   sharpe | start      |
|:---------|:---------------|-------:|---------:|------------:|------:|--------:|------:|---------:|:-----------|
| XLK      | RSI2           |    2.8 |      2.8 |         0   |  72.6 |   -13.8 |   8   |     0.43 | 2010-01-04 |
| XLK      | Breakout20_ATR |    4.4 |      5.1 |         0.5 |  39.8 |   -15.5 |   6.7 |     0.54 | 2010-01-04 |
| XLK      | Trend200       |    7.3 |     10.9 |         0.5 |  24.4 |   -24   |   2.7 |     0.79 | 2010-01-04 |
| XLK      | BuyHold        |    9.2 |     16.3 |         1   | 100   |   -15.4 |   0.1 |     0.91 | 2010-01-04 |
| XLK      | PCS45_modeled  |   -2.7 |     -1.8 |         0   |  73.9 |   -53.2 |  15.1 |    -0.21 | 2010-01-04 |
| XLF      | RSI2           |    2.7 |      2.7 |         0   |  72.1 |   -10.9 |   8.1 |     0.49 | 2010-01-04 |
| XLF      | Breakout20_ATR |    3.6 |      3.9 |         0   |  54   |   -18.6 |   6   |     0.45 | 2010-01-04 |
| XLF      | Trend200       |    4.8 |      5.7 |         0   |  16.2 |   -31.3 |   4.1 |     0.5  | 2010-01-04 |
| XLF      | BuyHold        |    7.2 |     10.8 |         0   | 100   |   -31.4 |   0.1 |     0.61 | 2010-01-04 |
| XLF      | PCS45_modeled  | -100   |     -7.5 |         0   |  68.8 |  -155   |  15.9 |    -0.81 | 2010-01-04 |
| XLE      | RSI2           |    0.9 |      0.8 |         0   |  69.6 |   -27.8 |   6.9 |     0.11 | 2010-01-04 |
| XLE      | Breakout20_ATR |    3.8 |      4.2 |         0   |  40.6 |   -23.7 |   5.7 |     0.35 | 2010-01-04 |
| XLE      | Trend200       |    5   |      6.1 |         1.5 |  15.5 |   -27.1 |   4.2 |     0.42 | 2010-01-04 |
| XLE      | BuyHold        |    6.8 |      9.8 |         3   | 100   |   -60.7 |   0.1 |     0.45 | 2010-01-04 |
| XLE      | PCS45_modeled  | -100   |     -8.8 |         0   |  63.7 |  -193.4 |  16.7 |    -0.86 | 2010-01-04 |
| XLV      | RSI2           |    1.9 |      1.8 |         0   |  70.3 |   -16.5 |   8.6 |     0.36 | 2010-01-04 |
| XLV      | Breakout20_ATR |    3.3 |      3.5 |         0   |  46.9 |   -11.1 |   5.8 |     0.47 | 2010-01-04 |
| XLV      | Trend200       |    4   |      4.5 |         0   |  14.4 |   -21.8 |   5.4 |     0.46 | 2010-01-04 |
| XLV      | BuyHold        |    7.3 |     10.8 |         0   | 100   |   -15.7 |   0.1 |     0.82 | 2010-01-04 |
| XLV      | PCS45_modeled  | -100   |     -6.3 |         0   |  67.2 |  -140.7 |  18.2 |    -0.57 | 2010-01-04 |
| XLI      | RSI2           |    2.1 |      2   |         0   |  72.1 |   -19.7 |   9.2 |     0.33 | 2010-01-04 |
| XLI      | Breakout20_ATR |    3.2 |      3.4 |         0   |  47.1 |   -18.7 |   6.2 |     0.42 | 2010-01-04 |
| XLI      | Trend200       |    5.6 |      7.2 |         0   |  24.1 |   -22.8 |   3.2 |     0.64 | 2010-01-04 |
| XLI      | BuyHold        |    7.5 |     11.5 |         0   | 100   |   -21   |   0.1 |     0.73 | 2010-01-04 |
| XLI      | PCS45_modeled  | -100   |     -6.9 |         0   |  69.2 |  -142.2 |  18.4 |    -0.61 | 2010-01-04 |
| XLY      | RSI2           |    3.7 |      4   |         0   |  76.9 |   -14.2 |   9.5 |     0.65 | 2010-01-04 |
| XLY      | Breakout20_ATR |    5.2 |      6.4 |         0   |  52   |    -8.2 |   5.8 |     0.76 | 2010-01-04 |
| XLY      | Trend200       |    5.6 |      7.3 |         0   |  22.6 |   -22.5 |   3.7 |     0.62 | 2010-01-04 |
| XLY      | BuyHold        |    7.9 |     12.4 |         1   | 100   |   -16.9 |   0.1 |     0.75 | 2010-01-04 |
| XLY      | PCS45_modeled  | -100   |     -5   |         0   |  68.9 |  -105.3 |  17.5 |    -0.53 | 2010-01-04 |
| XLP      | RSI2           |    0.9 |      0.8 |         0   |  68.5 |   -13.8 |   8.9 |     0.19 | 2010-01-04 |
| XLP      | Breakout20_ATR |    2.7 |      2.7 |         0   |  43.4 |   -13.5 |   5.9 |     0.44 | 2010-01-04 |
| XLP      | Trend200       |    2.5 |      2.4 |         0   |  16.9 |   -19   |   5.3 |     0.27 | 2010-01-04 |
| XLP      | BuyHold        |    6.3 |      8.7 |         0   | 100   |   -11.5 |   0.1 |     0.78 | 2010-01-04 |
| XLP      | PCS45_modeled  | -100   |     -5.7 |         0   |  70.9 |  -119   |  18   |    -0.63 | 2010-01-04 |
| XLU      | RSI2           |    0.2 |      0.2 |         0   |  65.6 |   -19.5 |   7.5 |     0.04 | 2010-01-04 |
| XLU      | Breakout20_ATR |    2   |      1.9 |         0   |  40.4 |   -14.9 |   5.6 |     0.24 | 2010-01-04 |
| XLU      | Trend200       |    2.6 |      2.5 |         0   |  19.8 |   -23.7 |   5.1 |     0.24 | 2010-01-04 |
| XLU      | BuyHold        |    6.4 |      8.9 |         0   | 100   |   -17.9 |   0.1 |     0.63 | 2010-01-04 |
| XLU      | PCS45_modeled  | -100   |     -6.9 |         0   |  67.6 |  -143.7 |  15.1 |    -0.82 | 2010-01-04 |
| XLB      | RSI2           |   -0.3 |     -0.2 |         0   |  65.4 |   -20   |   8.1 |    -0.04 | 2010-01-04 |
| XLB      | Breakout20_ATR |    1.7 |      1.6 |         0   |  43.4 |   -18.4 |   5.9 |     0.18 | 2010-01-04 |
| XLB      | Trend200       |    3   |      3   |         0   |  15.3 |   -22.3 |   5.1 |     0.27 | 2010-01-04 |
| XLB      | BuyHold        |    6.4 |      8.8 |         0.5 | 100   |   -25.8 |   0.1 |     0.52 | 2010-01-04 |
| XLB      | PCS45_modeled  | -100   |     -7.7 |         0   |  67.2 |  -160.2 |  17.1 |    -0.84 | 2010-01-04 |
| XLRE     | RSI2           |   -0.1 |     -0.1 |         0   |  57.4 |   -13.8 |   6.2 |    -0.02 | 2015-10-08 |
| XLRE     | Breakout20_ATR |    1.6 |      1.4 |         0   |  44.1 |   -22.1 |   5.4 |     0.16 | 2015-10-08 |
| XLRE     | Trend200       |   -1.6 |     -1.2 |         0   |  12.1 |   -33.1 |   6   |    -0.12 | 2015-10-08 |
| XLRE     | BuyHold        |    6.2 |      6.9 |         0   | 100   |   -29.6 |   0.1 |     0.43 | 2015-10-08 |
| XLRE     | PCS45_modeled  | -100   |    -11.4 |         0   |  66.1 |  -155.1 |  17.4 |    -1    | 2015-10-08 |
| XLC      | RSI2           |    4.3 |      4   |         0   |  76.5 |   -10.4 |   8.2 |     0.77 | 2018-06-19 |
| XLC      | Breakout20_ATR |    2.3 |      2   |         0   |  40.4 |   -30.8 |   6.2 |     0.22 | 2018-06-19 |
| XLC      | Trend200       |    9.1 |     10.3 |         0   |  22.2 |   -19.1 |   2.2 |     0.91 | 2018-06-19 |
| XLC      | BuyHold        |    8.9 |     10   |         0   | 100   |   -35.1 |   0.1 |     0.56 | 2018-06-19 |
| XLC      | PCS45_modeled  |  -25.6 |     -8.8 |         0   |  71   |   -91.5 |  17.4 |    -0.7  | 2018-06-19 |
| SMH      | RSI2           |    4.9 |      5.9 |         0   |  69.9 |   -14.7 |   7.9 |     0.72 | 2010-01-04 |
| SMH      | Breakout20_ATR |    3.9 |      4.3 |         0.5 |  50   |   -23.6 |   6.9 |     0.32 | 2010-01-04 |
| SMH      | Trend200       |    9.2 |     16.1 |         1.5 |  24.5 |   -29.4 |   3.2 |     0.84 | 2010-01-04 |
| SMH      | BuyHold        |   10.7 |     21.7 |         2   | 100   |   -21.9 |   0.1 |     0.91 | 2010-01-04 |
| SMH      | PCS45_modeled  |  -13.7 |     -4.4 |         0   |  70.6 |  -113.5 |  17.6 |    -0.45 | 2010-01-04 |
| SPY      | RSI2           |    2.5 |      2.5 |         0   |  71.3 |   -16.7 |   8.5 |     0.49 | 2010-01-04 |
| SPY      | Breakout20_ATR |    3.7 |      4.1 |         0   |  46.7 |   -10.8 |   6.3 |     0.59 | 2010-01-04 |
| SPY      | Trend200       |    5.9 |      7.8 |         0   |  24.4 |   -21.4 |   2.7 |     0.81 | 2010-01-04 |
| SPY      | BuyHold        |    7.6 |     11.8 |         0   | 100   |   -15.9 |   0.1 |     0.86 | 2010-01-04 |
| SPY      | PCS45_modeled  |   -3.2 |     -2   |         0   |  72.5 |   -69.1 |  17.8 |    -0.16 | 2010-01-04 |
| QQQ      | RSI2           |    3   |      3.1 |         0   |  67.1 |   -13   |   8.9 |     0.47 | 2010-01-04 |
| QQQ      | Breakout20_ATR |    4.7 |      5.6 |         0   |  46.5 |   -13.7 |   6.8 |     0.65 | 2010-01-04 |
| QQQ      | Trend200       |    7.2 |     10.7 |         0   |  20   |   -24.2 |   3   |     0.83 | 2010-01-04 |
| QQQ      | BuyHold        |    9   |     15.5 |         0   | 100   |   -14.8 |   0.1 |     0.93 | 2010-01-04 |
| QQQ      | PCS45_modeled  |   -0.4 |     -0.3 |         0   |  71.7 |   -32.6 |  17.5 |    -0.03 | 2010-01-04 |
| IWM      | RSI2           |    0.6 |      0.5 |         0   |  68.5 |   -22.7 |   7.6 |     0.09 | 2010-01-04 |
| IWM      | Breakout20_ATR |    3.2 |      3.3 |         0   |  45.8 |   -17.5 |   5.7 |     0.35 | 2010-01-04 |
| IWM      | Trend200       |    4.4 |      5   |         0.5 |  22.9 |   -26.6 |   4.2 |     0.41 | 2010-01-04 |
| IWM      | BuyHold        |    7   |     10.1 |         0.5 | 100   |   -23.1 |   0.1 |     0.57 | 2010-01-04 |
| IWM      | PCS45_modeled  | -100   |     -6.4 |         0   |  67.6 |  -139.1 |  17.1 |    -0.5  | 2010-01-04 |
