# Pre-Registration: Walk-forward Hidden Markov Model regime rule on SPY (tax-advantaged IRA assumption)

- **Date Frozen:** 2026-11-30 17:16 America/Los_Angeles (PST), prior to downloading study data or running any strategy backtests
- **Author:** Technical Analyst / Research Desk (for the researcher, research-only / ideas-only)
- **Requested by:** Chief of Staff — Financials, as a focused exception the researcher authorized on 2026-11-30 to the open-ended strategy-research pause
- **Research Standard:** `strategy-validation-and-promotion`
- **Evidence state:** RESEARCH
- **Authority:** None. This study may not place trades, change the live baseline 200-day rule or any routine, start a paper portfolio, or contact other agents with trading instructions. All execution is manual and outside this study. A passing backtest is eligibility for independent review only, not a paper or live instruction. The pause otherwise stays in force.
- **Account Context:** tax-advantaged IRA, illustrative small balance. Tax-free; wash-sale rules do not apply. No contributions modeled (closed portfolio). Dollar illustrations use a small illustrative starting balance at the common-window start, or at the start of a subperiod when metrics are sliced. The baseline uses a monthly SPY 200-day trend filter (invested above, else T-bills via SGOV or a money market fund).

## 1. Hypothesis and economic rationale

Equity returns are often described as switching between a calmer, positive-drift regime and a higher-volatility, lower-or-negative-drift regime. A Gaussian Hidden Markov Model (HMM) estimates those latent states from returns (and optionally a realized-volatility feature). If the states are persistent and identifiable in real time from data available at the close, staying in SPY only in the low-volatility / bull state, and otherwise earning a T-bill cash rate, might cut drawdowns relative to buy-and-hold and might improve on the researcher's current monthly 200-day rule, which is a simpler, slower trend filter.

The claim to test: a preregistered, walk-forward, no-look-ahead Gaussian HMM rule, after realistic ETF switch costs and with no taxes (tax-advantaged), beats the current monthly 200-day rule out of sample on risk-adjusted return and drawdown, not merely on compound return, and shows timing skill above a random-switching baseline that matches time invested and switch count.

This is a well-known idea (Hamilton-style regime switching; many practitioner HMM timing blogs and papers). The out-of-sample window defined below is untouched for this rule, but the SPY path itself is public and has been used in prior desk studies (including the 2026-11-24 RSI(2) study). It is retrospective validation of a new rule on public data, not a secret holdout.

## 2. Data and conventions

- **Universe:** SPY, daily bars, from the first available session (expected 1993-01-29) through the last completed US cash-session close as of this run (expected 2026-11-30).
- **Primary price series:** dividend- and split-adjusted close from Yahoo Finance (`Adj Close` or the current chart-API equivalent). Signals, HMM features, and strategy/benchmark returns all use this adjusted close. Open for the next-open sensitivity is the Yahoo adjusted open if available, otherwise unadjusted open scaled by `Adj Close / Close`.
- **Download method:** `curl` (or equivalent) with `User-Agent: Mozilla/5.0`. Dated raw snapshots saved under `data/raw/` with a manifest (source, URL or endpoint, timestamp, row counts, first/last date, SHA-256).
- **Known limitation:** Yahoo Adj Close is backward-adjusted, so a historical 200-day SMA computed today is not identical to the SMA a trader would have computed on a live total-return index. SPY has not regularly split; dividends are quarterly and modest. This is labeled, not hidden. It affects the 200-day benchmark more than the HMM (the HMM uses daily returns, which coincide with a point-in-time total-return series if adjustments are consistent).
- **Cash yield (primary):** FRED series `DTB3` (3-month Treasury bill secondary-market rate, discount basis, percent, daily). Source URL expected: `https://fred.stlouisfed.org/graph/fredgraph.csv?id=DTB3`. Daily cash return = `(rate_percent / 100) / 252`. This is a constant-rate daily accrual of the quoted discount rate, **hypothetical** and not an investable share class (SGOV / money-market NAV will differ). If FRED is unavailable, fall back to Yahoo `^IRX` (13-week T-bill) with the same daily-accrual formula, and label the fallback in the manifest. Do not mix sources mid-series unless a gap in the primary is filled from the fallback and flagged.
- **Missing data:** forward-fill the T-bill rate across weekends, market holidays, and source gaps; do not forward-fill SPY prices. Drop days with a missing SPY adjusted close. If DTB3 is missing at the start of the SPY sample, wait until the first available T-bill rate (do not back-fill from the future).
- **Corroboration (required before trusting results, not before freezing this file):** cross-check a sample of SPY adjusted returns against Stooq (and note adjustment-convention differences). Independently corroborate the latest SPY close and stress-day closes or returns around 2008-10-15, 2020-03-23, and 2022-10-12. Unresolved material discrepancies block promotion (they cannot block a REJECT).
- **No future leakage:** features, model fits, filtered states, and the 200-day SMA at day t use data through t only. Fills never precede the signal. The residual leakage risk is backward-adjusted prices, noted above. Smoothed (forward-backward) state probabilities and full-sample Viterbi paths are forbidden as trading inputs.

## 3. Frozen primary rule

### 3.1 Model

- **Library:** `hmmlearn.hmm.GaussianHMM` (install if needed; record the installed version in the manifest).
- **Primary configuration:** 2 states, one feature (daily log return), expanding training window, monthly refit.
- **Emission:** multivariate Gaussian, `covariance_type="diag"`, `min_covar=1e-6`.
- **Optimizer:** EM, `n_iter=200`, `tol=1e-4`, `init_params="stmc"`, `params="stmc"`.
- **Multiple inits:** at each refit, run **5** independent EM starts. Base seed `20261130`. The seed for refit serial `r` (0-based, in chronological order within a configuration) and init `i` in `{0,1,2,3,4}` is `20261130 + 10007 * r + i`. Keep the start with the highest training log-likelihood. Discard a start that fails to converge to a finite log-likelihood, that produces a non-finite parameter, or that has any state’s fitted return variance below `1e-12`. If all five starts are discarded, keep the previous refit’s model; if there is no previous model, stay in cash until a later refit succeeds.
- **Features (primary):** `r_t = log(AdjClose_t / AdjClose_{t-1})`. No standardization for the one-feature model (an affine rescale would not change 2-state assignments in a material way once means and variances adjust).
- **Optional feature (sensitivity only):** 20-day realized volatility `v_t = sample_stdev(r_{t-19}, …, r_t; ddof=1) * sqrt(252)`, defined only once 20 log returns exist. When this feature is on, the observation is `(r_t, v_t)`. At each refit, z-score each feature with the training-window mean and population std (`ddof=0`); apply those frozen moments to later days until the next refit. If a training std is 0, do not use that refit (keep the previous model / cash rule above).

### 3.2 Walk-forward schedule (no look-ahead)

- **Minimum training window:** 1,260 feature-complete trading days (~5 years). For the vol-feature variant, the clock starts after `v_t` exists.
- **Primary refit:** on the last US equity trading day of each calendar month, after that close is known, if at least 1,260 feature-complete days are available through that close.
- **Training sample (primary):** expanding: all feature-complete days from the start of the series through the refit close (inclusive).
- **Model availability:** a model fitted at month-end T may be used to label day T and all later days until a newer successful refit exists. Parameters are estimated only on data through T.
- **State at day t (filtered, forward-only):** using the most recent model whose refit date is `<= t`, run the forward (filter) algorithm on the observations from that model’s training-start through t, or an equivalent online update from the filtered probabilities at t−1, and take the last-step filtered state probabilities. The last step of a forward-backward pass on a series that ends at t equals the filtered probability; it is therefore permissible to call `predict_proba` (or `score_samples`) on data **through t only** and read the last row. It is forbidden to call `predict_proba` / `decode` / Viterbi on a series that extends past t and then read the row for t (that would be smoothed or full-path inference).
- **Hard state:** `S_t = argmax_i P(state_i | data through t, parameters available at t)`. Filtered-probability ties: keep the previous day’s target state if one exists, otherwise treat as not investable.

### 3.3 State labelling (handles label switching)

Applied independently at every refit, using that fit’s emission parameters for the **log-return feature** (even if realized vol is also a feature):

Let `μ_i` and `σ_i` be state i’s fitted mean and standard deviation of the daily log-return feature (after undoing any z-score, so they are in daily log-return units).

1. Candidate bull states: those with `μ_i > 0`.
2. If at least one candidate exists, the **investable state** is the candidate with the smallest `σ_i`. Ties: highest `μ_i`, then lowest state index.
3. If no state has `μ_i > 0`, there is no investable state until the next successful refit; the target position is cash.

For the 3-state model the same rule applies: only the lowest-volatility positive-mean state is investable. A higher-volatility positive-mean state is not invested in. This is intentional and may cause the rule to sit out high-vol rallies.

### 3.4 Trade rule

- **Position:** 100% SPY or 100% T-bill cash. No leverage, no shorts, no pyramiding, no stop-loss.
- **Decision:** after close t, if `S_t` equals the investable state of the model used at t, the target is 100% SPY; otherwise 100% cash.
- **Primary fill:** execute at the **next close** (close of t+1). This matches the current tax-advantaged IRA 200-day rule’s next-session close fill. The position that earns the close-to-close return from t to t+1 is the position already in force at close t (the decision made at t−1 and filled at t). A decision at t first affects the return from t+1 to t+2.
- **Until the first successful refit and fill:** hold cash (T-bill accrual).
- **Cash policy:** on any day the position is cash, the book earns the T-bill daily accrual defined above. No cash yield while invested in SPY (dividends are in the adjusted close).
- **Costs (primary):** $0 listed-equity commission. **3 basis points** of slippage **per one-way switch**, charged on the equity at the fill close when the position changes (cash→SPY or SPY→cash). 3 bp is the midpoint of the 2–5 bp range in the request; SPY is highly liquid and a small retail balance is not a capacity issue, so this is conservative rather than tight. Buy-and-hold pays 3 bp once on the first invested day of the common window. No borrowing costs. No taxes (tax-advantaged assumption).
- **Cost stress (required):** same rule at **6 bp** per switch (2× primary).
- **Next-open fill (sensitivity only, primary config only):** signal at close t, fill at the adjusted open of t+1, 3 bp on the open; if that open is missing, skip to the following open. After a next-open entry, the strategy earns the open-to-close return on the fill day plus subsequent close-to-close returns until an exit, which is also at the next open after an exit signal.

### 3.5 Operational note (disclosed, not modeled)

The HMM can change its target any day, so a live version would need a daily after-close check. The baseline monthly 200-day rule is a month-end check only. Settlement (T+1; T+2 before May 2024) and settled-cash constraints are not modeled.

## 4. Benchmarks (frozen)

Common window: the first date on which the primary HMM rule has a fill (the close of the trading day after the first successful monthly refit) through the last complete SPY close. All reported comparisons use this common window unless a sensitivity’s first fill is later, in which case that sensitivity is also reported on the overlap with the primary common window.

1. **SPY buy-and-hold.** 100% invested in SPY for the whole common window. Returns from adjusted close. One 3 bp entry cost on the first day of the window; no further trading costs.
2. **Baseline monthly 200-day rule (monthly 200-day trend filter).** On the last trading day of each month, the signal is 1 if `AdjClose > SMA200`, else 0, with `SMA200` the 200-day simple moving average of adjusted close (`min_periods=200`). The signal is known at that month-end close and is applied starting the next trading day (position change at the next close, 3 bp per side on the switch). When the signal is 0, hold T-bills. The 200-day rule may be computed from the start of the SPY series; a month-end signal dated before the common window may already be in force at the common-window start (no synthetic flatten at the window edge). If no prior month-end signal with a defined SMA200 exists, treat the position as invested if `Close > SMA200` on the first common-window day, otherwise cash (a one-time startup convention, disclosed in the trial ledger).
3. **Random-switching baseline.** For the primary HMM’s position series on a given reporting window, decompose it into alternating invested and cash runs. Shuffle the invested run lengths among themselves and the cash run lengths among themselves, keeping the alternating structure and the starting state, using RNG seed `20261130` plus a stream offset for the window. This exactly preserves time invested, switch count, and start state. Apply the same 3 bp cost on each switch and the same T-bill cash return. Generate **1,000** such paths per reported window (full, IS, OOS). Report the primary rule’s Sharpe, CAGR, and max drawdown as percentiles of this distribution (higher Sharpe / CAGR and less-severe drawdown = higher percentile). The same procedure is run for the 3-state companion on the OOS window (also 1,000 paths) so both official configurations have a skill check.

## 5. Periods (frozen)

- **Full history:** common-window start through last complete close.
- **In-sample (IS):** common-window start through **2016-12-31** (inclusive). Given an expected first fill in 1998, this is about two-thirds of a 1998–2026 span.
- **Out-of-sample (OOS):** **2017-01-01** through the last complete close. This is the **decision window**. It is untouched for this rule until this file is hashed. It is not a secret holdout of the SPY path.
- **If the common window starts after 1999-12-31** (unexpected): still use 2016-12-31 / 2017-01-01 if at least 8 calendar years remain in OOS; otherwise set OOS start to January 1 of the year that makes OOS as close as possible to one-third of the common span, record that date in the trial ledger **before** computing strategy metrics, and do not change it later.
- **Preregistered subperiods** (metrics only; not verdict inputs):
  - 2000-01-01 through 2002-12-31
  - 2008-01-01 through 2009-12-31
  - 2020-01-01 through 2020-12-31
  - 2022-01-01 through 2022-12-31
- Also report a **calendar-year table** for the common window (CAGR/year return, max DD, time invested, switches) as disclosure, not as a selection tool.

Subperiod and IS/OOS metrics are computed from the daily return series inside that window, restarting a $1 (or $8,100) equity at the first day of the window. Positions may already be open at a window boundary; do not flatten at the split (no synthetic trade). Switch counts in a window count position changes whose fill date falls in the window.

## 6. Metrics (all after costs, unless a zero-cost reference is explicitly labeled)

- **CAGR:** `(end/start)^(252/n) - 1`, n = number of daily return observations in the window.
- **Max drawdown:** peak-to-trough of the window’s cumulative equity curve, `min(equity / cummax(equity) - 1)`.
- **Sharpe (excess over T-bills):** `mean(r_t - rf_t) / std(r_t - rf_t, ddof=1) * sqrt(252)`. If the denominator is 0, Sharpe is undefined.
- **Sortino (excess):** `mean(r_t - rf_t) / downside_dev * sqrt(252)`, where `downside_dev = sqrt(mean(min(r_t - rf_t, 0)^2))` (zeros included in the mean). If downside_dev is 0, Sortino is undefined.
- **Percent time invested:** fraction of trading days in the window whose earned return used the SPY leg.
- **Switches per year:** number of one-way position changes with fill date in the window, divided by `n/252`.
- **Equity-curve PNG:** overlaid curves for buy-and-hold, monthly 200-day, primary 2-state HMM, and 3-state companion, full common window, with the IS/OOS split marked. A second figure for the OOS window.
- Also report terminal wealth of $8,100 started at the OOS start, and a rough annualized dollar edge vs each benchmark: `8100 * (CAGR_a - CAGR_b)`.

A zero-cost run of the primary may be stored as a diagnostic. It is never a verdict input.

## 7. Trial budget and permitted robustness checks

**Official configurations (both fully reported in the main table):**

- **Primary (verdict configuration):** 2-state, returns only, expanding window, monthly refit, next-close fill, 3 bp.
- **Companion (reported; cannot replace a failed primary):** 3-state, returns only, expanding window, monthly refit, next-close fill, 3 bp.

**Permitted sensitivity grid, all logged in `TRIAL_LEDGER.md`, not for selection or promotion of a different winner:**

| ID | States | Features | Window | Refit | Fill | Cost |
|----|--------|----------|--------|-------|------|------|
| P  | 2 | returns | expanding | monthly | next close | 3 bp |
| C  | 3 | returns | expanding | monthly | next close | 3 bp |
| S1 | 2 | returns + 20d vol | expanding | monthly | next close | 3 bp |
| S2 | 3 | returns + 20d vol | expanding | monthly | next close | 3 bp |
| S3 | 2 | returns | expanding | quarterly | next close | 3 bp |
| S4 | 3 | returns | expanding | quarterly | next close | 3 bp |
| S5 | 2 | returns | expanding | weekly | next close | 3 bp |
| S6 | 2 | returns | rolling 10y | monthly | next close | 3 bp |
| S7 | 3 | returns | rolling 10y | monthly | next close | 3 bp |
| S8 | P at 6 bp (2× cost stress) |  |  |  |  |  |
| S9 | C at 6 bp |  |  |  |  |  |
| S10 | P with next-open fill, 3 bp |  |  |  |  |  |

- **Quarterly refit:** last US equity trading day of March, June, September, and December, otherwise identical to the monthly protocol (including the 1,260-day minimum).
- **Weekly refit:** last US equity trading day of each calendar week (typically Friday), otherwise identical.
- **Rolling 10y:** at each monthly refit, train on the last 2,520 feature-complete days through that close. If fewer than 2,520 days exist, use all available days once the 1,260-day minimum is met (expanding until the 10-year mark). This sensitivity’s first fill may coincide with the primary’s; if it does not, report both its native window and the overlap with the primary common window.

**Frozen, not to be searched:** other state counts, other covariance types, other vol windows, extra features, probability thresholds other than argmax, holding-period caps, stops, leverage, other ETFs, or any parameter outside this list. If an implementation bug is found after results are viewed, issue a versioned erratum, rerun, and invalidate the affected outputs. Do not silently replace them. Do not add cells after seeing results.

## 8. Primary metric and numerical pass/fail gates

Decision window: **OOS, 2017-01-01 through the last close.** IS and subperiod results are diagnostic only and cannot pass a failed OOS.

A backtest is a veto, not a decision engine. The possible study verdicts are **REJECT**, **NEEDS MORE**, or **ADOPT**. These map to the research standard as **REJECT**, **RESEARCH ONLY**, and **PAPER CANDIDATE**. **ADOPT means only eligibility for independent review, not permission to paper-trade, change the baseline 200-day rule, or go live.**

**Gate A — vs the baseline monthly 200-day rule (monthly 200-day), OOS, after primary costs:**
- A1: Primary OOS Sharpe is strictly greater than the 200-day OOS Sharpe.
- A2: Primary OOS max drawdown is no worse than the 200-day OOS max drawdown plus 1.0 percentage point (i.e., `DD_HMM >= DD_200d - 0.01` when drawdowns are negative numbers, equivalently `|DD_HMM| <= |DD_200d| + 0.01`).
- A3: Primary OOS CAGR is at least the 200-day OOS CAGR minus 0.50 percentage points.

All three of A1–A3 are required. The key question is risk-adjusted return and drawdown versus the 200-day rule, not CAGR alone; A3 only forbids a material compound-return lag.

**Gate B — timing skill vs random switching, OOS:**
- The primary’s OOS Sharpe is at or above the **75th percentile** of the 1,000 matched random-switching paths on the same OOS window with the same 3 bp costs.

**Gate C — robustness:**
- C1: At 6 bp per switch, the primary still satisfies A1 and A2 versus the 200-day rule computed at the frozen 3 bp benchmark cost (a conservative comparison). Also report the same-cost 6 bp vs 6 bp figures; those do not run the gate.
- C2: At least **3 of these 5** nearby cells have OOS Sharpe at least as high as the 200-day OOS Sharpe (3 bp, next close): S-set = {C, S1, S3, S5, S6} (3-state monthly expanding returns-only; 2-state + vol; 2-state quarterly; 2-state weekly; 2-state rolling 10y).

**Gate D — materiality (practical veto):**
The HMM is substantially more operationally demanding than a month-end SMA check (daily state monitoring, model refits). To be worth independent review, the OOS edge must be large enough to matter on ~$8,100 and to justify that complexity:
- D passes if **at least one** of the following is true:
  - Primary OOS CAGR minus 200-day OOS CAGR is at least **0.50 percentage points**, or
  - Primary OOS max drawdown is better than the 200-day OOS max drawdown by at least **5.0 percentage points** and the primary OOS CAGR is not more than **0.50 percentage points** worse.

**Decision rule:**

- If A or B or C fails: **REJECT**.
- If A, B, and C pass and D fails: **NEEDS MORE**.
- If A, B, C, and D all pass: **ADOPT** (i.e., PAPER CANDIDATE, for independent review only).

The 3-state companion is reported in the main table and used in C2. It cannot rescue a failed primary (no shopping the better of P and C after the fact). No gate may be relaxed after results are viewed. Do not promote a sensitivity cell in place of the primary. Do not give live advice from a rejected or needs-more study.

## 9. Implementation audit (required before trusting results)

- Reconcile buy-and-hold CAGR and terminal wealth on the common window against a separately coded one-liner (`(adj_end/adj_start)**(252/n) - 1`, after the 3 bp day-1 cost).
- Manually inspect at least five representative regime switches, including one in 2008–09, one in 2020, and one in the OOS window: signal date, filtered state / investable label, fill date, costs, and subsequent position.
- Confirm capital is conserved (no negative equity from the accounting, weights in {0,1}, no look-ahead fills, no use of smoothed/Viterbi states).
- Confirm dividend/split handling: document whether SPY split in the sample; confirm a known ex-dividend date does not appear as a spurious price gap in the adjusted return series.
- Confirm that a toy two-state series with a planted regime break is labeled in the expected direction by the fitting and labelling code (unit test).
- Log every completed cell, including failures and crashes, in `TRIAL_LEDGER.md`.

## 10. Promotion and next permitted action

This study cannot start a paper trial or change the baseline 200-day rule. If the verdict is ADOPT / PAPER CANDIDATE, the next permitted action is independent review by someone who did not author the hypothesis or the code. If REJECT or NEEDS MORE, the next permitted action is to leave the baseline monthly 200-day rule unchanged and report the comparison to the researcher as ideas only. The research-pause exception is limited to this preregistered test.

## 11. Caveats to report regardless of outcome

- HMM states are a statistical description, not a claim that two or three true “regimes” exist. Label switching is handled by the μ/σ rule, but short training pockets can still produce unstable labels.
- Filtered (causal) states will lag true breaks; some crash damage can occur before the state flips. That lag is part of the test, not a bug.
- EM can find local maxima; five random inits reduce but do not eliminate this.
- Time in the market will likely be high in long bull markets; raw CAGR vs buy-and-hold is not the primary comparison. Report Sharpe and drawdown too.
- Data-snooping: regime-switching timing is a well-mined idea; the sensitivity grid is small but not zero. The deflated-Sharpe question is acknowledged; with one primary and a frozen grid, Gate B (random baseline) is the preregistered skill check rather than a formal deflated Sharpe.
- Yahoo backward-adjusted closes are a residual look-ahead risk for the 200-day SMA benchmark.
- T-bill accrual is hypothetical, not an SGOV share class.
- The illustrative account is about $8,100; a 0.5 point annual edge is about $40 a year at the start.
- A live HMM would need a daily after-close check and a monthly (or weekly) refit, unlike the current month-end rule.
- Main-run next-close fills are slightly optimistic relative to a next-open fill if the open gaps with the regime.

## 12. File plan

All artifacts under `hmm-spy-2026-11-30/`:

- `PREREGISTRATION.md` (this file) and `PREREGISTRATION.sha256`
- `DATA_MANIFEST.md` / data snapshots
- `code/` (download, backtest, tests, driver)
- `results/` (metrics tables, trial outputs)
- `charts/`
- `TRIAL_LEDGER.md`
- `REPORT.md`
- `EVIDENCE_LEDGER.md`
