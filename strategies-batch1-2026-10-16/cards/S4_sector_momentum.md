# S4_sector_momentum: Sector momentum (top-4 of 9 SPDRs, 12m) + SPY 200-day filter
**Verdict: FAIL (0% of grid beats SPY OOS)** · Research and paper only, no execution · Data through 2026-10-16 close (Yahoo Finance adjusted closes; FRED DFII10/DGS10/DTB3 through 2026-10-15)

## Rules
- **Universe:** XLB XLE XLF XLI XLK XLP XLU XLV XLY (fixed since 1998, no survivorship issue; excludes the later XLC/XLRE).
- **Entry:** at month-end, rank sectors by 12-month total return and hold the top 4 at 25% each.
- **Exit:** sectors drop out when they leave the top 4. If SPY is below its 200-day SMA → hold 100% IEF.
- **Sizing:** equal weight. **Stop:** the trend filter. **Execution:** traded at the next day's close.

## Data window and method
- Backtest 2004-01-02 → 2026-10-16 (~22.8 yrs, includes 2008, 2020 and 2022). **IS** 2004-2015, **OOS** 2016-01-04 → 2026-10-16, with default params fixed in the 2026-09-28 runs (except S1, see flags).
- **Walk-forward:** each January from 2010, re-pick the best-Sharpe variant from the 9-variant grid on data from 2004 through the prior year, then trade it for that year.
- **Costs:** 10 bp per unit of one-way turnover (5 bp fees/spread + 5 bp slippage). A 3x-cost (30 bp) row is included. Cash earns the 3m T-bill rate (FRED DTB3). Sharpe and Sortino are measured on returns over T-bills.

## Results (net of costs)
| Window | Series | Dates | CAGR | MaxDD | Sharpe | Sortino | Win (months) | Turnover/yr (1-way) | Trades/yr |
|---|---|---|---|---|---|---|---|---|---|
| FULL | strategy | 2004-01-02→2026-10-16 | 9.9% | -24.6% | 0.63 | 0.87 | 62.4% | 5.56 | 6.64 |
| FULL | SPY_buyhold | 2004-01-02→2026-10-16 | 10.8% | -55.2% | 0.55 | 0.78 | 67.2% | — | — |
| IS | strategy | 2004-01-02→2015-12-31 | 11.6% | -20.4% | 0.76 | 1.06 | 61.8% | 4.21 | 5.92 |
| IS | SPY_buyhold | 2004-01-02→2015-12-31 | 7.3% | -55.2% | 0.39 | 0.56 | 63.9% | — | — |
| OOS | strategy | 2016-01-04→2026-10-16 | 8.0% | -24.6% | 0.48 | 0.65 | 63.1% | 7.06 | 7.43 |
| OOS | SPY_buyhold | 2016-01-04→2026-10-16 | 14.9% | -33.7% | 0.74 | 1.04 | 70.8% | — | — |
| WF | strategy | 2010-01-04→2026-10-16 | 8.3% | -24.6% | 0.54 | 0.74 | 61.9% | 6.67 | 7.16 |
| WF | SPY_buyhold | 2010-01-04→2026-10-16 | 14.2% | -33.7% | 0.78 | 1.09 | 68.8% | — | — |
| 2020 | strategy | 2020-01-02→2020-12-31 | 24.3% | -12.5% | 1.31 | 1.82 | 66.7% | 5.98 | 4.98 |
| 2020 | SPY_buyhold | 2020-01-02→2020-12-31 | 18.3% | -33.7% | 0.66 | 0.90 | 58.3% | — | — |
| 2022 | strategy | 2022-01-03→2022-12-30 | -16.3% | -22.5% | -1.36 | -1.80 | 41.7% | 8.53 | 5.02 |
| 2022 | SPY_buyhold | 2022-01-03→2022-12-30 | -18.2% | -24.5% | -0.79 | -1.09 | 41.7% | — | — |
| FULL | strategy_cost_x3 | 2004-01-02→2026-10-16 | 8.7% | -26.4% | 0.55 | 0.76 | 60.6% | — | — |

Robustness: grid share beating SPY OOS Sharpe = 0%; IS→OOS Sharpe rank corr = 0.08; active-return t vs SPY: OOS -1.52, WF -1.74 (|t|<2 means not significant).

![chart](../charts/S4_sector_momentum.png)

## Overfitting and survivorship flags
- **0 of 9 variants beat SPY OOS Sharpe.** Active t is -1.52 OOS and -1.74 walk-forward (negative). The 2020 result was good, but the edge is gone since 2016.
- Highest turnover in the batch (~7 trades/yr). Four positions in a very small cash balance is impossible without fractional shares.
- Multiple testing: about 1,100 trials across the 09-28 runs plus 45 here. Expect the best-of-batch to look better than it really is.

## Current signal (2026-10-16 close)
Target: **XLB 25%, XLE 25%, XLK 25%, XLV 25%** · last rule flip: 2026-08-31

## Live-fit note
- Closing prices 2026-10-16 (Yahoo): SPY $763.25, QQQ $709.80, QQQM $292.26, XLK $183.47, XLF $55.52, IEF $90.42, SGOV $100.59.
- **Options policy:** these are stock/ETF rules with no options, so the options risk policy is not binding.
- **Tax/wash sale:** each switch out of a held position (e.g. QQQM) realizes gains, mostly short-term. Run it as a paper signal or on new cash, not by churning the core.
