# S3_xlk_trend: XLK 250-day trend → IEF
**Verdict: FAIL (walk-forward below SPY)** · Research and paper only, no execution · Data through 2026-10-16 close (Yahoo Finance adjusted closes; FRED DFII10/DGS10/DTB3 through 2026-10-15)

## Rules
- **Signal:** XLK close vs its 250-day simple moving average, checked at month-end.
- **Entry:** XLK above its SMA → hold 100% XLK next month. **Exit:** below it → hold 100% IEF.
- **Sizing:** 100% of the sleeve. **Stop:** monthly check only, no intramonth stop.
- **Execution:** traded at the next day's close.

## Data window and method
- Backtest 2004-01-02 → 2026-10-16 (~22.8 yrs, includes 2008, 2020 and 2022). **IS** 2004-2015, **OOS** 2016-01-04 → 2026-10-16, with default params fixed in the 2026-09-28 runs (except S1, see flags).
- **Walk-forward:** each January from 2010, re-pick the best-Sharpe variant from the 5-variant grid on data from 2004 through the prior year, then trade it for that year.
- **Costs:** 10 bp per unit of one-way turnover (5 bp fees/spread + 5 bp slippage). A 3x-cost (30 bp) row is included. Cash earns the 3m T-bill rate (FRED DTB3). Sharpe and Sortino are measured on returns over T-bills.

## Results (net of costs)
| Window | Series | Dates | CAGR | MaxDD | Sharpe | Sortino | Win (months) | Turnover/yr (1-way) | Trades/yr |
|---|---|---|---|---|---|---|---|---|---|
| FULL | strategy | 2004-01-02→2026-10-16 | 12.4% | -31.2% | 0.64 | 0.89 | 60.6% | 2.46 | 1.23 |
| FULL | SPY_buyhold | 2004-01-02→2026-10-16 | 10.8% | -55.2% | 0.55 | 0.78 | 67.2% | — | — |
| FULL | XLK_buyhold | 2004-01-02→2026-10-16 | 15.0% | -53.0% | 0.66 | 0.94 | 61.3% | — | — |
| IS | strategy | 2004-01-02→2015-12-31 | 6.6% | -25.6% | 0.42 | 0.58 | 60.4% | 3.00 | 1.50 |
| IS | SPY_buyhold | 2004-01-02→2015-12-31 | 7.3% | -55.2% | 0.39 | 0.56 | 63.9% | — | — |
| IS | XLK_buyhold | 2004-01-02→2015-12-31 | 7.9% | -53.0% | 0.41 | 0.59 | 59.7% | — | — |
| OOS | strategy | 2016-01-04→2026-10-16 | 19.2% | -31.2% | 0.82 | 1.15 | 60.8% | 1.86 | 0.93 |
| OOS | SPY_buyhold | 2016-01-04→2026-10-16 | 14.9% | -33.7% | 0.74 | 1.04 | 70.8% | — | — |
| OOS | XLK_buyhold | 2016-01-04→2026-10-16 | 23.4% | -33.6% | 0.89 | 1.27 | 63.1% | — | — |
| WF | strategy | 2010-01-04→2026-10-16 | 12.8% | -32.7% | 0.65 | 0.91 | 59.9% | 3.34 | 1.67 |
| WF | SPY_buyhold | 2010-01-04→2026-10-16 | 14.2% | -33.7% | 0.78 | 1.09 | 68.8% | — | — |
| WF | XLK_buyhold | 2010-01-04→2026-10-16 | 19.5% | -33.6% | 0.85 | 1.22 | 62.9% | — | — |
| 2020 | strategy | 2020-01-02→2020-12-31 | 23.1% | -31.2% | 0.73 | 1.00 | 58.3% | 3.98 | 1.99 |
| 2020 | SPY_buyhold | 2020-01-02→2020-12-31 | 18.3% | -33.7% | 0.66 | 0.90 | 58.3% | — | — |
| 2020 | XLK_buyhold | 2020-01-02→2020-12-31 | 43.4% | -31.2% | 1.09 | 1.55 | 66.7% | — | — |
| 2022 | strategy | 2022-01-03→2022-12-30 | -21.4% | -24.8% | -1.18 | -1.60 | 33.3% | 2.01 | 1.00 |
| 2022 | SPY_buyhold | 2022-01-03→2022-12-30 | -18.2% | -24.5% | -0.79 | -1.09 | 41.7% | — | — |
| 2022 | XLK_buyhold | 2022-01-03→2022-12-30 | -27.8% | -33.1% | -0.89 | -1.24 | 33.3% | — | — |
| FULL | strategy_cost_x3 | 2004-01-02→2026-10-16 | 11.8% | -31.2% | 0.61 | 0.85 | 59.5% | — | — |

Robustness: grid share beating SPY OOS Sharpe = 60%; IS→OOS Sharpe rank corr = -0.50; active-return t vs SPY: OOS 1.04, WF -0.26 (|t|<2 means not significant).

![chart](../charts/S3_xlk_trend.png)

## Overfitting and survivorship flags
- **IS→OOS rank correlation is −0.50:** the best in-sample lookback doesn't stay best. The walk-forward (lookback re-picked yearly) has Sharpe 0.65 vs SPY's 0.78 (t -0.26).
- In 2022 IEF fell together with stocks, so the "safe" leg failed (−21.4% vs SPY −18.2%).
- It trails XLK buy & hold in OOS and walk-forward. The gain is only drawdown trimming in 2008.
- Survivorship: same as QQQ; sector ETF with no delisting issue.
- Multiple testing: about 1,100 trials across the 09-28 runs plus 45 here. Expect the best-of-batch to look better than it really is.

## Current signal (2026-10-16 close)
Target: **XLK 100%** · last rule flip: 2025-05-30

## Live-fit note
- Closing prices 2026-10-16 (Yahoo): SPY $763.25, QQQ $709.80, QQQM $292.26, XLK $183.47, XLF $55.52, IEF $90.42, SGOV $100.59.
- **Options policy:** these are stock/ETF rules with no options, so the options risk policy is not binding.
- **Tax/wash sale:** each switch out of a held position (e.g. QQQM) realizes gains, mostly short-term. Run it as a paper signal or on new cash, not by churning the core.
