# S5_xlf_rate_tilt: XLF rate tilt (XLF when 10y yield rising, else SPY)
**Verdict: MARGINAL (OOS/WF slightly > SPY; fails moderate-risk on drawdown)** · Research and paper only, no execution · Data through 2026-10-16 close (Yahoo Finance adjusted closes; FRED DFII10/DGS10/DTB3 through 2026-10-15)

## Rules
- **Signal:** FRED DGS10 (10y Treasury), lagged 1 business day. At month-end, compute the 63-day change.
- **Entry:** change > +0.25 pts → hold 100% XLF next month. **Exit:** otherwise → hold 100% SPY.
- **Sizing:** always 100% invested. **Stop:** none, which is why drawdown equals the worst of SPY/XLF.
- **Execution:** traded at the next day's close.

## Data window and method
- Backtest 2004-01-02 → 2026-10-16 (~22.8 yrs, includes 2008, 2020 and 2022). **IS** 2004-2015, **OOS** 2016-01-04 → 2026-10-16, with default params fixed in the 2026-09-28 runs (except S1, see flags).
- **Walk-forward:** each January from 2010, re-pick the best-Sharpe variant from the 9-variant grid on data from 2004 through the prior year, then trade it for that year.
- **Costs:** 10 bp per unit of one-way turnover (5 bp fees/spread + 5 bp slippage). A 3x-cost (30 bp) row is included. Cash earns the 3m T-bill rate (FRED DTB3). Sharpe and Sortino are measured on returns over T-bills.

## Results (net of costs)
| Window | Series | Dates | CAGR | MaxDD | Sharpe | Sortino | Win (months) | Turnover/yr (1-way) | Trades/yr |
|---|---|---|---|---|---|---|---|---|---|
| FULL | strategy | 2004-01-02→2026-10-16 | 13.0% | -59.2% | 0.60 | 0.88 | 66.1% | 4.83 | 2.42 |
| FULL | SPY_buyhold | 2004-01-02→2026-10-16 | 10.8% | -55.2% | 0.55 | 0.78 | 67.2% | — | — |
| IS | strategy | 2004-01-02→2015-12-31 | 9.1% | -59.2% | 0.43 | 0.64 | 63.2% | 5.00 | 2.50 |
| IS | SPY_buyhold | 2004-01-02→2015-12-31 | 7.3% | -55.2% | 0.39 | 0.56 | 63.9% | — | — |
| OOS | strategy | 2016-01-04→2026-10-16 | 17.6% | -33.7% | 0.84 | 1.21 | 69.2% | 4.64 | 2.32 |
| OOS | SPY_buyhold | 2016-01-04→2026-10-16 | 14.9% | -33.7% | 0.74 | 1.04 | 70.8% | — | — |
| WF | strategy | 2010-01-04→2026-10-16 | 15.3% | -33.7% | 0.81 | 1.16 | 67.3% | 3.82 | 1.91 |
| WF | SPY_buyhold | 2010-01-04→2026-10-16 | 14.2% | -33.7% | 0.78 | 1.09 | 68.8% | — | — |
| 2020 | strategy | 2020-01-02→2020-12-31 | 23.5% | -33.7% | 0.77 | 1.09 | 58.3% | 5.98 | 2.99 |
| 2020 | SPY_buyhold | 2020-01-02→2020-12-31 | 18.3% | -33.7% | 0.66 | 0.90 | 58.3% | — | — |
| 2022 | strategy | 2022-01-03→2022-12-30 | -17.6% | -27.9% | -0.77 | -1.10 | 41.7% | 6.02 | 3.01 |
| 2022 | SPY_buyhold | 2022-01-03→2022-12-30 | -18.2% | -24.5% | -0.79 | -1.09 | 41.7% | — | — |
| FULL | strategy_cost_x3 | 2004-01-02→2026-10-16 | 11.9% | -59.7% | 0.55 | 0.81 | 66.1% | — | — |

Robustness: grid share beating SPY OOS Sharpe = 33%; IS→OOS Sharpe rank corr = 0.52; active-return t vs SPY: OOS 1.18, WF 0.81 (|t|<2 means not significant).

![chart](../charts/S5_xlf_rate_tilt.png)

## Overfitting and survivorship flags
- Always fully invested, so it gives **no crash protection**: full-period max drawdown is −59% (2008 financials). That fails a moderate-risk mandate as a whole-book rule.
- OOS Sharpe 0.84 vs SPY 0.74 (t 1.18), walk-forward 0.81 vs 0.78 (t 0.81). Only 3 of 9 grid variants beat SPY OOS, so the result depends on its parameters.
- **Concentration note:** sector tilts (e.g. S5 XLF) can add to an existing financials concentration; S4 can pick XLY. Check overlap with your own holdings before use.
- Multiple testing: about 1,100 trials across the 09-28 runs plus 45 here. Expect the best-of-batch to look better than it really is.

## Current signal (2026-10-16 close)
Target: **XLF 100%** · last rule flip: 2026-07-31

## Live-fit note
- Closing prices 2026-10-16 (Yahoo): SPY $763.25, QQQ $709.80, QQQM $292.26, XLK $183.47, XLF $55.52, IEF $90.42, SGOV $100.59.
- **Options policy:** these are stock/ETF rules with no options, so the options risk policy is not binding.
- **Tax/wash sale:** each switch out of a held position (e.g. QQQM) realizes gains, mostly short-term. Run it as a paper signal or on new cash, not by churning the core.
