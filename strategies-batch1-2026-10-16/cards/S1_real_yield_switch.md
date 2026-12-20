# S1_real_yield_switch: Real-yield switch on QQQ (QQQM proxy)
**Verdict: MARGINAL (best of batch; not statistically significant)** · Research and paper only, no execution · Data through 2026-10-16 close (Yahoo Finance adjusted closes; FRED DFII10/DGS10/DTB3 through 2026-10-15)

## Rules
- **Signal:** FRED DFII10 (10y TIPS real yield), lagged 1 business day for publication. At each month-end close, compute the change over the last 63 trading days (~3 months).
- **Entry:** if the change is ≤ +0.25 pts, hold 100% QQQ (QQQM live) for the next month.
- **Exit:** if the change is > +0.25 pts, hold 100% T-bills (DTB3 in the backtest; SGOV/BIL live) for the next month.
- **Sizing:** 100% of the sleeve, no leverage. **Stop:** none beyond the monthly rule; the switch is the risk control.
- **Execution:** traded at the next day's close.

## Data window and method
- Backtest 2004-01-02 → 2026-10-16 (~22.8 yrs, includes 2008, 2020 and 2022). **IS** 2004-2015, **OOS** 2016-01-04 → 2026-10-16, with default params fixed in the 2026-09-28 runs (except S1, see flags).
- **Walk-forward:** each January from 2010, re-pick the best-Sharpe variant from the 9-variant grid on data from 2004 through the prior year, then trade it for that year.
- **Costs:** 10 bp per unit of one-way turnover (5 bp fees/spread + 5 bp slippage). A 3x-cost (30 bp) row is included. Cash earns the 3m T-bill rate (FRED DTB3). Sharpe and Sortino are measured on returns over T-bills.

## Results (net of costs)
| Window | Series | Dates | CAGR | MaxDD | Sharpe | Sortino | Win (months) | Turnover/yr (1-way) | Trades/yr |
|---|---|---|---|---|---|---|---|---|---|
| FULL | strategy | 2004-01-02→2026-10-16 | 16.9% | -36.2% | 0.87 | 1.24 | 67.5% | 4.13 | 2.07 |
| FULL | SPY_buyhold | 2004-01-02→2026-10-16 | 10.8% | -55.2% | 0.55 | 0.78 | 67.2% | — | — |
| FULL | QQQ_buyhold | 2004-01-02→2026-10-16 | 14.8% | -53.4% | 0.67 | 0.95 | 60.9% | — | — |
| IS | strategy | 2004-01-02→2015-12-31 | 13.0% | -36.2% | 0.73 | 1.04 | 61.8% | 4.67 | 2.34 |
| IS | SPY_buyhold | 2004-01-02→2015-12-31 | 7.3% | -55.2% | 0.39 | 0.56 | 63.9% | — | — |
| IS | QQQ_buyhold | 2004-01-02→2015-12-31 | 10.7% | -53.4% | 0.53 | 0.76 | 57.6% | — | — |
| OOS | strategy | 2016-01-04→2026-10-16 | 21.4% | -28.6% | 1.01 | 1.45 | 73.8% | 3.53 | 1.76 |
| OOS | SPY_buyhold | 2016-01-04→2026-10-16 | 14.9% | -33.7% | 0.74 | 1.04 | 70.8% | — | — |
| OOS | QQQ_buyhold | 2016-01-04→2026-10-16 | 19.6% | -35.1% | 0.81 | 1.15 | 64.6% | — | — |
| WF | strategy | 2010-01-04→2026-10-16 | 17.5% | -28.6% | 0.87 | 1.24 | 68.3% | 1.91 | 0.95 |
| WF | SPY_buyhold | 2010-01-04→2026-10-16 | 14.2% | -33.7% | 0.78 | 1.09 | 68.8% | — | — |
| WF | QQQ_buyhold | 2010-01-04→2026-10-16 | 18.8% | -35.1% | 0.87 | 1.23 | 62.9% | — | — |
| 2020 | strategy | 2020-01-02→2020-12-31 | 48.2% | -28.6% | 1.27 | 1.78 | 66.7% | 0.00 | 0.00 |
| 2020 | SPY_buyhold | 2020-01-02→2020-12-31 | 18.3% | -33.7% | 0.66 | 0.90 | 58.3% | — | — |
| 2020 | QQQ_buyhold | 2020-01-02→2020-12-31 | 48.2% | -28.6% | 1.27 | 1.78 | 66.7% | — | — |
| 2022 | strategy | 2022-01-03→2022-12-30 | -6.5% | -15.1% | -1.03 | -1.30 | 91.7% | 2.01 | 1.00 |
| 2022 | SPY_buyhold | 2022-01-03→2022-12-30 | -18.2% | -24.5% | -0.79 | -1.09 | 41.7% | — | — |
| 2022 | QQQ_buyhold | 2022-01-03→2022-12-30 | -32.7% | -34.8% | -1.13 | -1.54 | 33.3% | — | — |
| FULL | strategy_cost_x3 | 2004-01-02→2026-10-16 | 15.9% | -37.3% | 0.82 | 1.17 | 66.8% | — | — |

Robustness: grid share beating SPY OOS Sharpe = 100%; IS→OOS Sharpe rank corr = 0.33; active-return t vs SPY: OOS 1.63, WF 1.37 (|t|<2 means not significant).

![chart](../charts/S1_real_yield_switch.png)

## Overfitting and survivorship flags
- **Post-hoc provenance:** this rule was designed (2026-09-28 tech run) after looking at 2008 and 2022, so the 2016–26 "OOS" isn't clean. The edge rests on a few exits (2008, 2022 and some smaller ones).
- 100% of the 9-variant grid beat SPY OOS Sharpe, and IS→OOS rank corr is +0.33, so it's robust to parameters. But the active t-stat vs SPY is only 1.63 OOS and 1.37 walk-forward, so it's not significant. Walk-forward Sharpe roughly *ties* QQQ buy & hold, which means most of the gain over SPY is just holding Nasdaq-100.
- The "win rate" in 2022 is inflated because T-bill months count as small wins.
- Survivorship: QQQ is an index ETF, so there's little survivorship bias at fund level. The Nasdaq-100's own winner bias is a structural tailwind.
- **It's been OUT (T-bills) since 7/31.** DFII10 was 2.78% on 10/15 (FRED), and it has missed the rally since then. In real time this rule can be wrong for months.
- Multiple testing: about 1,100 trials across the 09-28 runs plus 45 here. Expect the best-of-batch to look better than it really is.

## Current signal (2026-10-16 close)
Target: **CASH 100%** · last rule flip: 2026-07-31

## Live-fit note
- Closing prices 2026-10-16 (Yahoo): SPY $763.25, QQQ $709.80, QQQM $292.26, XLK $183.47, XLF $55.52, IEF $90.42, SGOV $100.59.
- **Options policy:** these are stock/ETF rules with no options, so the options risk policy is not binding.
- **Tax/wash sale:** each switch out of a held position (e.g. QQQM) realizes gains, mostly short-term. Run it as a paper signal or on new cash, not by churning the core.
