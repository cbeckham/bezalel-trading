# S2_vol_target_qqq: Volatility-targeted QQQ
**Verdict: MARGINAL (risk overlay, not alpha)** · Research and paper only, no execution · Data through 2026-10-16 close (Yahoo Finance adjusted closes; FRED DFII10/DGS10/DTB3 through 2026-10-15)

## Rules
- **Signal:** 60-day realized volatility of QQQ daily returns, annualized.
- **Sizing:** QQQ weight = min(1, 20% ÷ realized vol); the rest goes to T-bills. Rebalanced on Fridays only when the target weight moves by more than 10 pts (to limit churn).
- **Entry/exit:** continuous scaling, no binary signal. **Stop:** none; the vol scaling is the stop.
- **Execution:** traded at the next day's close.

## Data window and method
- Backtest 2004-01-02 → 2026-10-16 (~22.8 yrs, includes 2008, 2020 and 2022). **IS** 2004-2015, **OOS** 2016-01-04 → 2026-10-16, with default params fixed in the 2026-09-28 runs (except S1, see flags).
- **Walk-forward:** each January from 2010, re-pick the best-Sharpe variant from the 9-variant grid on data from 2004 through the prior year, then trade it for that year.
- **Costs:** 10 bp per unit of one-way turnover (5 bp fees/spread + 5 bp slippage). A 3x-cost (30 bp) row is included. Cash earns the 3m T-bill rate (FRED DTB3). Sharpe and Sortino are measured on returns over T-bills.

## Results (net of costs)
| Window | Series | Dates | CAGR | MaxDD | Sharpe | Sortino | Win (months) | Turnover/yr (1-way) | Trades/yr |
|---|---|---|---|---|---|---|---|---|---|
| FULL | strategy | 2004-01-02→2026-10-16 | 12.8% | -37.8% | 0.68 | 0.95 | 60.9% | 0.72 | 2.55 |
| FULL | SPY_buyhold | 2004-01-02→2026-10-16 | 10.8% | -55.2% | 0.55 | 0.78 | 67.2% | — | — |
| FULL | QQQ_buyhold | 2004-01-02→2026-10-16 | 14.8% | -53.4% | 0.67 | 0.95 | 60.9% | — | — |
| IS | strategy | 2004-01-02→2015-12-31 | 10.7% | -37.8% | 0.62 | 0.88 | 58.3% | 0.45 | 1.75 |
| IS | SPY_buyhold | 2004-01-02→2015-12-31 | 7.3% | -55.2% | 0.39 | 0.56 | 63.9% | — | — |
| IS | QQQ_buyhold | 2004-01-02→2015-12-31 | 10.7% | -53.4% | 0.53 | 0.76 | 57.6% | — | — |
| OOS | strategy | 2016-01-04→2026-10-16 | 15.2% | -28.8% | 0.74 | 1.03 | 63.8% | 1.02 | 3.44 |
| OOS | SPY_buyhold | 2016-01-04→2026-10-16 | 14.9% | -33.7% | 0.74 | 1.04 | 70.8% | — | — |
| OOS | QQQ_buyhold | 2016-01-04→2026-10-16 | 19.6% | -35.1% | 0.81 | 1.15 | 64.6% | — | — |
| WF | strategy | 2010-01-04→2026-10-16 | 16.1% | -26.6% | 0.89 | 1.25 | 61.9% | 2.13 | 6.21 |
| WF | SPY_buyhold | 2010-01-04→2026-10-16 | 14.2% | -33.7% | 0.78 | 1.09 | 68.8% | — | — |
| WF | QQQ_buyhold | 2010-01-04→2026-10-16 | 18.8% | -35.1% | 0.87 | 1.23 | 62.9% | — | — |
| 2020 | strategy | 2020-01-02→2020-12-31 | 17.3% | -25.0% | 0.74 | 0.96 | 66.7% | 3.01 | 9.96 |
| 2020 | SPY_buyhold | 2020-01-02→2020-12-31 | 18.3% | -33.7% | 0.66 | 0.90 | 58.3% | — | — |
| 2020 | QQQ_buyhold | 2020-01-02→2020-12-31 | 48.2% | -28.6% | 1.27 | 1.78 | 66.7% | — | — |
| 2022 | strategy | 2022-01-03→2022-12-30 | -25.7% | -28.5% | -1.33 | -1.77 | 33.3% | 1.36 | 5.02 |
| 2022 | SPY_buyhold | 2022-01-03→2022-12-30 | -18.2% | -24.5% | -0.79 | -1.09 | 41.7% | — | — |
| 2022 | QQQ_buyhold | 2022-01-03→2022-12-30 | -32.7% | -34.8% | -1.13 | -1.54 | 33.3% | — | — |
| FULL | strategy_cost_x3 | 2004-01-02→2026-10-16 | 12.6% | -38.0% | 0.67 | 0.94 | 60.6% | — | — |

Robustness: grid share beating SPY OOS Sharpe = 67%; IS→OOS Sharpe rank corr = 0.58; active-return t vs SPY: OOS 0.13, WF 0.80 (|t|<2 means not significant).

![chart](../charts/S2_vol_target_qqq.png)

## Overfitting and survivorship flags
- OOS Sharpe ties SPY (active t 0.13). The walk-forward beat SPY (t 0.80), but that's below significance. It lagged QQQ buy & hold OOS.
- **It did worse than SPY in 2022** (−25.7% vs −18.2%): a slow grind lower doesn't spike volatility enough to cut exposure. It helps in fast crashes (2008, 2020), not in rate bears.
- 6 of 9 grid variants beat SPY OOS, and IS→OOS rank corr is +0.58, so it's reasonably stable.
- Frequent small trades (~3/yr on default) are impractical for a very small cash balance unless fractional shares are available.
- Multiple testing: about 1,100 trials across the 09-28 runs plus 45 here. Expect the best-of-batch to look better than it really is.

## Current signal (2026-10-16 close)
Target: **QQQ 92%, CASH 8%** · last rule flip: 2026-09-11

## Live-fit note
- Closing prices 2026-10-16 (Yahoo): SPY $763.25, QQQ $709.80, QQQM $292.26, XLK $183.47, XLF $55.52, IEF $90.42, SGOV $100.59.
- **Options policy:** these are stock/ETF rules with no options, so the options risk policy is not binding.
- **Tax/wash sale:** each switch out of a held position (e.g. QQQM) realizes gains, mostly short-term. Run it as a paper signal or on new cash, not by churning the core.
