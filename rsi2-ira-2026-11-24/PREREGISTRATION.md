# Pre-Registration: Connors RSI(2) Reversion on SPY, tax-advantaged IRA assumption

- **Date Frozen:** 2026-11-24 17:15 America/Los_Angeles, prior to downloading study data or running any strategy backtests
- **Author:** Research Desk (for the researcher, research-only / ideas-only)
- **Research Standard:** `strategy-validation-and-promotion`
- **Authority:** None. This study may not place trades, change live rules or routines, or contact other agents. All execution is manual and outside this study. A passing backtest is eligibility for independent review only, not a paper or live instruction.
- **Account Context:** tax-advantaged IRA, illustrative small balance. Tax-free; wash-sale rules do not apply. No contributions modeled (closed portfolio). Dollar illustrations use a small illustrative starting balance at the common-window start date, or at the start of a subperiod when metrics are sliced.

## 1. Hypothesis and economic rationale

In an uptrend, a broad index can overshoot to the downside over one or two days and then snap back. A 2-day RSI identifies those short, extreme selloffs. Restricting entries to days when the close is above the 200-day average is meant to avoid buying falling knives in a bear market. The claim to test: in a tax-advantaged IRA (no tax drag from high turnover), this short-term reversion rule can beat both SPY buy-and-hold and the researcher's current monthly 200-day tax-advantaged IRA filter on risk-adjusted return, and can beat the monthly filter on compound return, after realistic ETF costs.

This rule is widely published (Connors, late 2000s). The 2013–2026 window is a post-publication holdout for this study, but it is not untouched secret evidence: the rule has been well known throughout that window. Last-five-year results are even more public. Previously inspected history is retrospective validation.

## 2. Data and conventions

- **Universe:** SPY, daily bars, from the first available session (1993-01-29) through the last completed US cash-session close as of this run (expected 2026-11-24).
- **Primary price series:** dividend- and split-adjusted close (Yahoo Finance `Adj Close` or equivalent). Signals (RSI, SMAs) and strategy/benchmark returns both use this adjusted close. Open for the next-open sensitivity is the Yahoo adjusted open if available, otherwise unadjusted open scaled by `Adj Close / Close`.
- **Known limitation:** Yahoo Adj Close is backward-adjusted, so a historical SMA computed today is not identical to the SMA a trader would have computed on a live total-return index. SPY has not regularly split; dividends are quarterly and modest. This is labeled, not hidden. A raw-close-signal / adj-close-return variant is a logged sensitivity only.
- **Cash yield:** 13-week T-bill secondary market rate (`^IRX` or FRED `DTB3` if IRX is gapped or unusable). Daily cash return = `(rate_percent / 100) / 252`. This is a constant-rate daily accrual of the quoted discount rate, **hypothetical** and not an investable share class. SGOV (inception 2020-05-26) may be used as a labeled recent-period check, not as the primary cash series.
- **Missing data:** forward-fill the T-bill rate across market holidays and IRX gaps; do not forward-fill SPY prices. Drop days with a missing SPY adjusted close.
- **Snapshots:** dated raw downloads saved under `data/` with a manifest (source, timestamp, row counts, first/last date, SHA-256).
- **Corroboration:** cross-check a sample of SPY dates against Stooq (and note any adjustment-convention differences). Independently corroborate the latest SPY close and a few stress-day closes (2008-10-15, 2020-03-23, 2022-10-12). Unresolved material discrepancies block promotion (they cannot block a REJECT).
- **No future leakage:** indicators at day t use data through t only. Fills never precede the signal. Backward-adjusted prices are the residual leakage risk noted above.

## 3. Frozen primary rule (Connors RSI(2), one configuration)

Indicators, all on adjusted close:

- `RSI(2)`: Wilder / smoothing-form RSI, period 2. Average gain and average loss use EWM with `alpha = 1/2`, `adjust=False`, `min_periods=2`. If avg loss = 0 and avg gain > 0, RSI = 100. If both are 0, RSI = 50.
- `SMA200`: 200-day simple moving average of adjusted close, min_periods=200.
- `SMA5`: 5-day simple moving average of adjusted close, min_periods=5.

**Position:** 100% SPY or 100% T-bill cash. No leverage, no shorts, no pyramiding, no stop-loss (classic rule has none; adding one would be an extra degree of freedom).

**Entry (only when flat):** at day t, after the close is known, if `RSI(2)_t < 10` and `Close_t > SMA200_t`, enter.

**Main fill:** buy at the signal-day close (day t), paying 2 bp slippage: effective entry price = close * (1 + 0.0002). This is the classic Connors timing and is slightly optimistic (the signal uses the same close as the fill). A next-open fill is a required sensitivity.

**Exit (only when invested):** at day t, if `Close_t > SMA5_t`, exit at that close, receiving 2 bp slippage: effective exit price = close * (1 - 0.0002). Same-day close fill, same optimism caveat.

**Conflict rules:**

- Entry is evaluated only when flat. If already invested, ignore additional oversold prints (no adds).
- If flat and both the entry condition and the exit condition are true on the same day, **do not enter** (the bounce is already in place).
- If invested and the exit triggers, exit that close and **do not re-enter on the same day**.
- After an exit, the strategy may re-enter on a later day when flat and the entry condition holds.

**Cash policy:** on any day the position is flat, the book earns the T-bill daily accrual defined above. No cash yield while invested in SPY (dividends are in the adjusted close).

**Costs:** 2 bp per side of slippage, $0 listed-equity commission. Initial deployment of buy-and-hold also pays 2 bp once on the first invested day. No borrowing costs. No taxes (tax-advantaged assumption).

**Capacity / liquidity:** SPY is highly liquid; $8,100 is not a capacity issue. Slippage of 2 bp is conservative for SPY.

## 4. Benchmarks (frozen)

Common window: first date on which SMA200 is defined, through the last complete SPY close.

1. **SPY buy-and-hold.** 100% invested in SPY for the whole window. Returns from adjusted close. One 2 bp entry cost on the first day; no further trading costs.
2. **Baseline monthly 200-day rule (monthly 200-day trend filter).** On the last trading day of each month, signal = 1 if `Close > SMA200`, else 0 (same adjusted close as the primary). The signal is known at that month-end close and is applied starting the **next trading day** (position change at the next close, with 2 bp per side on the switch). When the signal is 0, hold T-bills. Until the first month-end signal exists, treat the position as invested if `Close > SMA200` on the first common-window day, otherwise cash (a one-time startup convention, disclosed in the trial ledger).

3. **Optional simple combo (not the primary; cannot be promoted if the primary fails):** same RSI(2) entry/exit and close fills as the primary, except the trend gate is the monthly 200-day filter (must currently be in the "invested" regime from the last completed month-end) rather than the daily `Close > SMA200` test. Same costs and cash policy. Logged and reported, not selectable.

## 5. Periods (frozen)

- **Full history:** common-window start through last complete close.
- **In-sample (IS):** common-window start through 2012-12-31 (inclusive).
- **Out-of-sample (OOS):** 2013-01-01 through last complete close. This is the **decision window**. It is post-publication, not a secret holdout.
- **Last 5 years:** last complete close minus 5 calendar years, through last complete close (if the last close is 2026-11-24, the window is 2021-11-24 through 2026-11-24).

Subperiod metrics are computed from the daily return series inside that window, restarting a $1 (or $8,100) equity at the first day of the window. Positions may already be open at a window boundary; do not flatten at the split (no synthetic trade). Round-trip trade statistics in a window count trades whose **exit date** falls in the window.

## 6. Metrics (all after costs)

- CAGR, using 252 trading days: `(end/start)^(252/n) - 1`.
- Max drawdown: peak-to-trough of the cumulative equity curve in the window.
- Sharpe (excess): `mean(r_t - rf_t) / std(r_t, ddof=1) * sqrt(252)`, where `rf_t` is the same T-bill daily accrual. If std is 0, Sharpe is undefined.
- Percent time invested: fraction of trading days with a SPY position.
- Trades per year: number of round-trip exits in the window / (n/252).
- Win rate: share of those round-trips with positive net return after costs.
- Average win and average loss: mean net return of winning round-trips and of losing round-trips.
- Worst trade: most negative round-trip net return after costs.
- Equity-curve PNG: overlaid curves for buy-and-hold, monthly 200-day, and the primary RSI(2) rule, full history, with the IS/OOS split marked. A second panel or second figure for the OOS window.

Also report terminal wealth of $8,100 started at the OOS start, and the average annual dollar difference vs each benchmark in the OOS window: `8100 * ((1+CAGR_a)^(T) - (1+CAGR_b)^(T)) / T` with T in years, or simply the difference in terminal wealth, plus a rough annualized dollar edge `8100 * (CAGR_a - CAGR_b)`.

## 7. Trial budget and permitted robustness checks

Primary configuration (the only one that can pass the gates): RSI entry threshold 10, exit `Close > SMA5`, fill at signal close, 2 bp per side.

Permitted sensitivities, all logged in the trial ledger, **not for selection or promotion**:

- RSI entry thresholds 5, 10, and 15, each with both exits (`Close > SMA5` and `RSI(2) > 70`), close fill, 2 bp. This is the small robustness grid (6 cells).
- Next-open fill on the primary only (signal at close t, fill at adjusted open t+1, 2 bp on the open; if open is missing, skip to the following open). Exit likewise at the next open after the exit signal.
- 2x cost stress: 4 bp per side, primary only.
- Signals on raw close, returns on adjusted close: primary parameters only, labeled.
- Optional monthly-gate combo, primary parameters only.

**Frozen, not to be searched:** RSI period, SMA lengths, stops, scaled entries, other ETFs, holding-period caps, volatility filters, or any parameter outside this list. If an implementation bug is found after results are viewed, issue a versioned erratum, rerun, and invalidate the affected outputs. Do not silently replace them.

## 8. Primary metric and numerical pass/fail gates

Decision window: **OOS, 2013 through the last close.** IS results are diagnostic only and cannot pass a failed OOS.

A backtest is a veto, not a decision engine. The possible verdicts are **REJECT**, **NOT WORTH IT**, or **PAPER CANDIDATE**. PAPER CANDIDATE means only eligibility for independent review, not permission to paper-trade or go live.

**Gate A — vs the baseline monthly 200-day rule (monthly 200-day), OOS:**
- Primary OOS CAGR is at least 0.50 percentage points higher than the monthly 200-day CAGR, and
- Primary OOS Sharpe is at least as high as the monthly 200-day Sharpe, and
- Primary last-5-year Sharpe is at least as high as the monthly 200-day last-5-year Sharpe.

**Gate B — vs buy-and-hold, risk-adjusted, OOS:**
- Primary OOS Sharpe is at least as high as buy-and-hold Sharpe, and
- Primary OOS max drawdown is no worse than buy-and-hold max drawdown plus 5.0 percentage points.

Beating buy-and-hold on CAGR is **not** required, because time in the market is expected to be low. Wealth lag is handled in Gate D.

**Gate C — robustness:**
- At least 2 of the 3 RSI entry thresholds (5, 10, 15) with the main exit (`Close > SMA5`), close fill, 2 bp, have OOS Sharpe at least as high as buy-and-hold OOS Sharpe, and
- At 4 bp per side, the primary OOS CAGR is at least as high as the monthly 200-day OOS CAGR (same 2 bp costs on the benchmark, as a conservative reading: compare 4 bp primary to 2 bp benchmark; if this is too harsh, still report the same-cost 4 bp vs 4 bp figure, but the gate uses 4 bp primary vs the frozen 2 bp benchmark).

**Gate D — materiality (practical veto):**
- If the primary's OOS CAGR advantage versus the **better** (higher OOS CAGR) of buy-and-hold and the monthly 200-day filter is less than 1.00 percentage point, or the rough annualized dollar edge on $8,100 (`8100 * CAGR_advantage`) is under $150, the study cannot be a PAPER CANDIDATE. If Gates A–C passed, the verdict is **NOT WORTH IT**. If A–C failed, it remains **REJECT**.

**Decision rule:**

- If A or B or C fails: **REJECT**.
- If A, B, and C pass and D fails: **NOT WORTH IT**.
- If A, B, C, and D all pass: **PAPER CANDIDATE** (for independent review only).

No gate may be relaxed after results are viewed. Do not promote a sensitivity cell in place of the primary. Do not give live advice from a rejected or not-worth-it study.

## 9. Implementation audit (required before trusting results)

- Reconcile buy-and-hold CAGR and terminal wealth on the common window against a separately coded one-liner (`(adj_end/adj_start)**(252/n)-1`, after the 2 bp day-1 cost).
- Manually inspect at least five representative round-trips, including one in 2008, one in 2020, and one in the last five years: signal date, RSI, SMA relationship, fill, costs, exit.
- Confirm capital is conserved (no negative cash, weights in {0,1}, no look-ahead fills).
- Confirm dividend/split handling: document whether SPY split in the sample; confirm a known ex-dividend date does not appear as a spurious price gap in the adjusted return series.

## 10. Promotion and next permitted action

This study cannot start a paper trial or change the baseline 200-day rule. If the verdict is PAPER CANDIDATE, the next permitted action is independent review by someone who did not author the hypothesis or the code. If REJECT or NOT WORTH IT, the next permitted action is to leave the baseline monthly 200-day rule unchanged and report the comparison to the researcher as ideas only.

## 11. Caveats to report regardless of outcome

- Time in the market is expected to be low; raw CAGR vs buy-and-hold is not a like-for-like risk comparison. Report Sharpe and drawdown too.
- Data-snooping: this is a famous rule with a small sensitivity grid on well-used data.
- The illustrative account is about $8,100; even a 1 point annual edge is about $81 a year at the start.
- Wash sales do not matter in a tax-advantaged IRA. 60+ trades a year, if that is what appears, are a hassle to run by hand, and require a daily after-close check.
- Settlement and cash: US equities are T+1 (T+2 before May 2024). Rapid exit-and-reentry can bump into settled-cash constraints in a small account; this is not modeled.
- Main-run close fills are slightly optimistic relative to a next-open fill.
