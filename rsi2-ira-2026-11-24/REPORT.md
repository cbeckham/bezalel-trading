# Connors RSI(2) on SPY in a tax-advantaged IRA — backtest report

- **Date:** Tuesday, Nov 24, 2026, America/Los_Angeles
- **Account assumed:** tax-advantaged IRA, illustrative small balance. No taxes. The researcher would trade it himself.
- **Standard:** `strategy-validation-and-promotion`. Preregistration frozen before any results, SHA-256 `19774b89c638527cd7c45321461825f3f162c3fbf128541b5740e89310e28a81`.
- **Authority:** Ideas only. No trades, no rule or routine changes, no contact with other agents. A backtest is a veto, not a decision engine.
- **Evidence state:** **REJECTED**

## Verdict

**REJECT.** Do not paper-trade this rule, and do not change the tax-advantaged IRA.

Out of sample (2013 through the Nov 24, 2026 close), the primary Connors RSI(2) rule made less money than both SPY buy-and-hold and the researcher's current monthly 200-day filter. It also failed the risk-adjusted test versus buy-and-hold. The famous in-sample profile (high win rate, shallow drawdowns, decent Sharpe) did not carry over to the post-publication window.

On a restart of $8,100 at the start of 2013:

| Rule (after 2 bp costs) | Ending value, Nov 24, 2026 |
| --- | ---: |
| SPY buy-and-hold | **$51,608** |
| Monthly 200-day filter (baseline monthly 200-day rule) | $28,481 |
| RSI(2) primary | $17,943 |

The primary rule was invested only about 11% of trading days. That is why the drawdowns are smaller. It is also why the wealth gap is large: most of a 14-year bull-and-recovery market was spent in T-bills.

## What was tested

Primary rule, frozen before the run:

- Buy SPY at the close when the 2-day Wilder RSI is under 10 and the adjusted close is above the 200-day average.
- Sell at the close when the adjusted close is back above the 5-day average.
- While flat, earn a daily T-bill accrual from the 13-week rate (`^IRX` / 252).
- Costs: 2 bp slippage per side, $0 commission.
- No leverage, no shorts, no stop, no adds. If entry and exit conditions are both true while flat, do not enter. No same-day re-entry after an exit.

Benchmarks: (1) SPY buy-and-hold, with a one-time 2 bp entry cost; (2) the baseline monthly 200-day rule — month-end close versus the 200-day average, applied from the next day, T-bills when below, 2 bp on switches.

Common window: **Nov 11, 1993** (first day the 200-day average exists) through **Nov 24, 2026**. In-sample through Dec 31, 2012. Out-of-sample, the decision window, from Jan 1, 2013. Last five years: Nov 24, 2021 through Nov 24, 2026.

The Nov 24, 2026 SPY close of **$718.78** was taken from the Yahoo regular-market price (the daily chart bar had a missing close) and matches the desk midweek note from the same afternoon.

## Key numbers

Returns are after costs. Sharpe is excess over the same T-bill daily rate. Subperiod metrics restart $8,100 at the first day of the window. Trade counts are round-trips whose exit falls in the window.

### Out-of-sample (2013-01-01 to 2026-11-24) — decision window

|  | Buy-and-hold | Monthly 200-day | RSI(2) primary |
| --- | ---: | ---: | ---: |
| CAGR | **14.28%** | 9.49% | 5.90% |
| Max drawdown | −33.7% | −24.2% | −8.1% |
| Sharpe | **0.77** | 0.65 | 0.68 |
| Time invested | 100% | 85.0% | 11.5% |
| Round-trips / year | 0 | 0.9 | 8.6 |
| Win rate | — | 58% | 74% |
| Average win / loss | — | +28.1% / −5.1% | +1.11% / −1.26% |
| Worst trade | — | −8.8% | −4.2% |
| Terminal wealth of $8,100 | **$51,608** | $28,481 | $17,943 |

The primary rule did not beat buy-and-hold on return or on Sharpe. It did not beat the monthly 200-day filter on return. It did beat the filter slightly on Sharpe (0.68 vs 0.65) and had a shallower drawdown, but not by enough to offset compounding 3.6 points a year less than the filter, or 8.4 points less than buy-and-hold.

### In-sample (1993-11-11 to 2012-12-31) — diagnostic only

|  | Buy-and-hold | Monthly 200-day | RSI(2) primary |
| --- | ---: | ---: | ---: |
| CAGR | 8.01% | **11.15%** | 8.48% |
| Max drawdown | −55.2% | −19.0% | −14.8% |
| Sharpe | 0.34 | 0.65 | **0.81** |
| Time invested | 100% | 72.7% | 10.5% |
| Terminal wealth of $8,100 | $35,345 | **$61,202** | $38,434 |

This is the period the published rule is known for. RSI(2) looked respectable: it slightly beat buy-and-hold on CAGR, with a much smaller drawdown and a higher Sharpe. The monthly filter did even better on wealth, because it sat out most of 2000–2002 and 2008. Those in-sample results are why the rule has a reputation. They are not the decision window.

### Last five years (2021-11-24 to 2026-11-24)

|  | Buy-and-hold | Monthly 200-day | RSI(2) primary |
| --- | ---: | ---: | ---: |
| CAGR | **10.46%** | 3.92% | 8.91% |
| Max drawdown | −24.5% | −24.2% | −6.8% |
| Sharpe | 0.43 | 0.06 | **0.81** |
| Time invested | 100% | 78.1% | 12.4% |
| Terminal wealth of $8,100 | **$13,296** | $9,808 | $12,393 |

RSI(2) beat the monthly filter here and came closer to buy-and-hold, helped by higher T-bill rates while it sat in cash about 88% of the time. That does not reverse the out-of-sample failure, and it is not a basis for live advice from a rejected study.

### Full common window (1993-11-11 to 2026-11-24)

|  | Buy-and-hold | Monthly 200-day | RSI(2) primary |
| --- | ---: | ---: | ---: |
| CAGR | **10.60%** | 10.45% | 7.39% |
| Max drawdown | −55.2% | −24.2% | −14.8% |
| Sharpe | 0.50 | 0.65 | **0.76** |
| Time invested | 100% | 77.9% | 10.9% |
| Round-trips | 0 | 21 | 268 (8.1 per year) |
| Win rate | — | 62% | 76% |
| Worst trade | — | −8.8% | −10.2% (Jul 27–Aug 11, 2011) |
| Terminal wealth of $8,100 | **$225,193** | $215,195 | $85,138 |

The full-period Sharpe advantage for RSI(2) is almost entirely the in-sample crash avoidance plus low time in the market. Out of sample, that Sharpe advantage versus buy-and-hold is gone.

Equity curves: `charts/equity_curve.png`.

## Gates (frozen in the preregistration)

- **Gate A vs the baseline monthly 200-day rule:** FAIL. Out-of-sample CAGR was 5.90% vs 9.49% (short by 3.59 points; the bar was +0.50 points). Out-of-sample Sharpe and last-five-year Sharpe did beat the filter, but the return test failed.
- **Gate B vs buy-and-hold, risk-adjusted:** FAIL. Out-of-sample Sharpe 0.68 was below buy-and-hold 0.77. Drawdown was much better (−8.1% vs −33.7%), which passed that half of the gate.
- **Gate C robustness:** FAIL. None of the three entry thresholds (5, 10, 15) with the main SMA5 exit beat buy-and-hold's out-of-sample Sharpe. At 4 bp per side, primary out-of-sample CAGR was 5.54%, still below the 2 bp monthly filter at 9.49%.
- **Gate D materiality:** FAIL, as expected once A–C failed. The out-of-sample CAGR gap versus the better benchmark (buy-and-hold) is about −8.4 points, or roughly −$680 a year on $8,100 of starting capital. The terminal gap is $33,665.

**Decision rule:** any failure of A, B, or C is **REJECT**.

## Robustness (logged, not selected)

All of these are sensitivities. None may replace the primary, and none is a candidate.

- **Next-open fills** (more realistic than trading the signal close): out-of-sample CAGR falls to 4.81%, Sharpe to 0.50 — worse than both benchmarks. The main run's close fills are slightly optimistic, and the more conservative fill looks worse, not better.
- **2× costs (4 bp/side):** out-of-sample CAGR 5.54%, Sharpe 0.62. The conclusion does not change.
- **Signals on raw close, returns still adjusted:** out-of-sample CAGR 6.02% vs 5.90% primary. Immaterial.
- **Entry threshold / exit grid, out-of-sample:**

| Entry / exit | CAGR | Sharpe | Time in market | Trades/year |
| --- | ---: | ---: | ---: | ---: |
| RSI < 5, exit SMA5 | 4.31% | 0.52 | 5.6% | 4.5 |
| RSI < 5, exit RSI > 70 | 4.28% | 0.46 | 7.9% | 4.3 |
| RSI < 10, exit SMA5 (**primary**) | 5.90% | 0.68 | 11.5% | 8.6 |
| RSI < 10, exit RSI > 70 | 6.05% | 0.63 | 15.2% | 8.0 |
| RSI < 15, exit SMA5 | 6.81% | 0.71 | 16.5% | 12.9 |
| RSI < 15, exit RSI > 70 | 7.35% | 0.71 | 21.4% | 11.9 |
| Buy-and-hold (reference) | 14.28% | 0.77 | 100% | 0 |
| Monthly 200-day (reference) | 9.49% | 0.65 | 85.0% | 0.9 |

Looser entries make a bit more money and still lag both benchmarks. No cell is close to buy-and-hold on compound return. No cell beats buy-and-hold on Sharpe.

- **Optional monthly-gate combo:** out-of-sample CAGR 6.39%, Sharpe 0.66, max drawdown −15.2%. It also fails, and cannot be promoted because the primary failed.

## Implementation audit

- Buy-and-hold CAGR and terminal wealth on the common window match a separately coded one-liner to machine precision (CAGR 10.602508802123078%, terminal $225,193.38).
- Capital is conserved: positions are only 0 or 1, equity stays positive, and the equity curve rebuilds from the daily return series.
- SPY has **no splits** in the Yahoo event list (1993–2026). On the Sep 18, 2026 ex-dividend ($1.889), the raw close fell 0.12% and the adjusted close rose 0.13%, matching (close + dividend) / prior close within 0.03 bp.
- Same-vendor overlap versus a desk Yahoo snapshot through Nov 5, 2026: 8,501 days, **zero** raw-close differences above one cent; maximum relative adjusted-close difference 0.00014%. Stress-day raw closes agree exactly: 2008-10-15 $90.02, 2020-03-23 $222.95, 2022-10-12 $356.56, 2026-11-05 $733.00.
- T-bill proxy: `^IRX` versus a FRED DTB3 snapshot through Oct 15, 2026, 8,420 overlapping days, median absolute difference 0.01 percentage points (max 0.51). From Jun 2020 through Nov 23, 2026, the IRX daily accrual compounded at 3.04% a year versus SGOV's 3.02%. The cash series is a hypothetical daily accrual of the quoted bill rate, not an investable share class before SGOV existed.

Representative trades from the primary rule:

- **First trade, Nov 22–24, 1993.** RSI(2) 4.5, close above the 200-day and below the 5-day at entry; exited two days later when close reclaimed the 5-day. Net +0.91% after costs.
- **2008.** No trades. The strategy was in T-bills for all 253 sessions. The close was already below the 200-day on Jan 2, 2008, and stayed there almost all year (only five sessions above). Thirty-nine oversold prints were ignored by design. Equity rose only with T-bill interest (about 1.3%).
- **COVID, Feb 24–Mar 2, 2020 (worst out-of-sample trade).** Entered at the close on Feb 24, RSI(2) 1.8, still above the 200-day. The close broke the 200-day on Feb 27 while the trade was still open (the classic rule has no stop). Exited at the close on Mar 2, when a bounce recaptured the 5-day. Net **−4.17%**. After that, no new entries until June, once the daily 200-day gate reopened.
- **Jan 3–8, 2024.** RSI(2) 3.4 at entry, exit when close recaptured the 5-day. Net +1.20%.
- **Worst trade in the full sample, Jul 27–Aug 11, 2011 (U.S. downgrade selloff).** Entered above the 200-day, rode the decline, exited on a 5-day reclaim. Net **−10.20%**.
- **Most recent trade, Nov 16–23, 2026.** Entered at $739.95, RSI(2) 9.95, still above the 200-day ($729.58). SPY then fell to $689.81 on Nov 20 (RSI(2) 0.33). The bounce to $722.29 on Nov 23 recaptured the 5-day ($718.12) and the rule sold, net **−2.43%**. On Nov 24 the close was $718.78, now **below** the 200-day ($730.62), so the gate is closed and the book is in T-bills. Median holding period across all 268 round-trips: 5 calendar days.

## Caveats

- **Time in the market is low.** Comparing raw CAGR with buy-and-hold is not a like-for-like risk comparison. Risk-adjusted figures are in the tables. Even on Sharpe, the rule lost to buy-and-hold out of sample.
- **Data snooping.** This is a well-known published rule. 2013–2026 is a post-publication holdout for this study, not a secret sample. The in-sample edge fading out of sample is the usual pattern for a widely used short-term idea.
- **Close fills are optimistic.** The next-open sensitivity is weaker on every decision metric.
- **Yahoo-only adjusted history.** Live Stooq and FRED downloads were blocked from this machine. Corroboration is a same-vendor earlier snapshot, a FRED DTB3 file saved on Oct 16, 2026, SGOV as a recent cash check, and the desk's own Nov 24 close. That is adequate for a REJECT. It would not have been enough, on its own, to support promotion.
- **The illustrative account is about $8,100.** A one-point annual edge would be about $81 in the first year. The study found a large negative gap, not a small positive one.
- **Trading burden.** The rule produced about **8 to 10 round-trips a year** out of sample (about 17 fills), not 60. That is fewer executions than some write-ups imply, but it still requires a check after almost every close, because you cannot know in advance which day will trigger. Wash-sale rules do not apply in a tax-advantaged IRA. Settlement (T+1, T+2 before May 2024) is usually not an issue with a typical 5-day hold; it is not modeled.
- **Backward-adjusted prices.** Yahoo's adjusted close is revised when later dividends are paid, so a historical 200-day average computed today is not identical to the live average a trader would have seen. The raw-signal sensitivity says this did not matter here.

## Strongest objection to any leftover enthusiasm

The attractive parts of the result — a 74% win rate, −8% out-of-sample drawdown, and a last-five-year Sharpe above the monthly filter — are what a strategy that is in cash 88% of the time is supposed to look like. The question the gates asked is whether that profile beat a simple alternative after costs, especially after the rule was already public. It did not. Sitting out most of 2013–2026, including the long climb after 2013 and the rebound after 2022, is the cost of those shallow drawdowns.

## Next permitted action

Leave the baseline monthly 200-day rule unchanged. Do not start a paper trial of RSI(2). Independent review is not required in order to reject. If the researcher later wants a separate, preregistered look at whether the monthly 200-day filter itself still earns its keep versus buy-and-hold in the tax-advantaged IRA, that is a different study, not a side decision from this one.

## How to rerun

From `rsi2-ira-2026-11-24/`:

```
.venv/bin/python -m pytest test_backtest.py -v
.venv/bin/python run_study.py
```

The preregistration hash is checked before results are written. Artifacts: `data/metrics.csv`, `data/gates.json`, `data/audit_trades.json`, `data/DATA_MANIFEST.json`, path and trade CSVs, and `charts/equity_curve.png`.
