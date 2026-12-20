# REPORT: Walk-forward HMM regime rule on SPY (tax-advantaged assumption)

- **Verdict:** REJECT (research-standard state: REJECTED)
- **Decision window:** out-of-sample, 2017-01-01 through 2026-11-30
- **Binding failure:** Gate B (timing skill vs random switching). OOS Sharpe of the primary 2-state rule was at the **69.3rd percentile** of 1,000 matched random paths; the preregistered bar was the 75th percentile.
- **Authority:** research / ideas only. This study does not change the tax-advantaged IRA the account 200-day rule, start a paper trial, or place trades.
- **Preregistration:** frozen 2026-11-30 17:16:25 America/Los_Angeles (PST). SHA-256 `37ab6580365f2f1ffac5aa9ea6ce0898963f25ac8757ec34aa932104a2bf4c69`. That file was not edited after the hash.
- **Run finished:** 2026-11-30 18:04:19 PST.

Gates A, C, and D passed. Gate B failed, so the frozen decision rule is REJECT. The primary rule did beat the monthly 200-day filter out of sample on Sharpe, drawdown, and CAGR after 3 bp costs, but that Sharpe is not high enough, under the preregistered test, to count as timing skill rather than a quieter path with the same time in the market and the same number of switches. Over the full 1998–2026 common window, and in-sample through 2016, the simple 200-day rule was clearly better. Buy-and-hold made more money in every official long window.

## 1. Data window and sources

| Item | Detail |
|------|--------|
| Common evaluation window | 1998-02-02 through 2026-11-30 (7,252 trading days, 28.78 years). Starts at the first fill of the primary HMM (decision at the 1998-01-30 month-end refit, fill at the next close). |
| SPY source | Yahoo Finance chart API v8, `curl` with `User-Agent: Mozilla/5.0`. Daily dividend- and split-adjusted close. Raw file `data/raw/spy_yahoo_chart.json`. |
| SPY coverage | 1993-01-29 through 2026-11-30, 8,517 clean sessions. Last unadjusted close **732.92**. |
| Incomplete last bar | The 2026-11-30 chart bar had a null close and adj close (open 731.83, high 735.74, low 728.83, volume 58,759,452 were present). Close and adj close were filled from `meta.regularMarketPrice` = 732.92. Independently corroborated at 732.92 by Morningstar, StockAnalysis (S&P Global), Optionistics, and the Yahoo history page. |
| Cash yield | FRED DTB3 (the primary source in the plan) could not be downloaded from this environment (timeout / HTTP 500). Used the **preregistered fallback:** Yahoo `^IRX` (13-week T-bill). Last quote 4.147 on 2026-11-30 (Yahoo history agrees). Daily cash return = `(rate_percent / 100) / 252`, a hypothetical discount-rate accrual, not an SGOV share class. H.15/FRED DTB3 was last published at 4.17% on 2026-11-27 (not downloaded; public page only). ^IRX that day was 4.153. |
| Stooq | Blocked by a JavaScript check. Not used. Stress-day unadjusted closes were checked against independent as-traded prints: 2008-10-15 = 90.02, 2020-03-23 = 222.95, 2022-10-12 = 356.56, all matching Yahoo to the cent. |
| Splits | Yahoo `events.splits` is empty. SPY did not split in this sample. 136 dividend events. |
| Adjustment check | On ex-dividend days, the adjusted simple return differs from `(close_t + dividend) / close_{t-1} - 1` by at most 2.5 bp (largest absolute gap in the full dividend list). Recent 2024–2026 ex-dates agree to a fraction of a basis point. Backward-adjusted closes remain a residual look-ahead risk for the historical 200-day SMA, as preregistered. |
| Buy-and-hold audit | Terminal wealth on the common window after the 3 bp day-1 cost matches a separately coded one-liner to a relative difference of 1.4e-14. |

See `DATA_MANIFEST.md` for hashes and corroboration notes.

## 2. What was tested (frozen primary)

Gaussian HMM (`hmmlearn` 0.3.3), 2 states, daily log returns only, expanding window, monthly refit, 5 random EM inits with frozen seeds, filtered (forward-only) state at each close, invest in the lowest-volatility state among those with positive mean log return, otherwise T-bills. Decision at the close, fill at the **next close**, 0 commission, **3 bp** one-way slippage. Treated as a tax-advantaged IRA (no taxes).

The 3-state companion is reported in the main table but cannot replace a failed primary. Sensitivity cells are logged; none is promoted.

## 3. Main metrics (after 3 bp costs)

Sharpe and Sortino are excess over the same T-bill daily accrual. Max drawdown restarts a $1 equity at the start of each window. “Time inv.” is the fraction of days the SPY leg earned the day’s return.

### Full common window: 1998-02-02 to 2026-11-30

| Rule | CAGR | Max DD | Sharpe | Sortino | Time inv. | Switches/yr |
|------|------|--------|--------|---------|-----------|-------------|
| HMM 2-state (primary) | 5.56% | −31.14% | 0.357 | 0.483 | 69.84% | 12.44 |
| HMM 3-state | 4.16% | −23.91% | 0.264 | 0.357 | 55.09% | 14.11 |
| Monthly 200-day | 8.63% | −26.16% | 0.547 | 0.757 | 76.08% | 1.32 |
| Buy-and-hold SPY | 9.08% | −55.19% | 0.437 | 0.617 | 100% | 0 (one entry) |

$8,100 started at the common-window start grows to about $38,405 (HMM 2-state), $87,626 (200-day), and $98,884 (buy-and-hold). The simple monthly rule compounds far ahead of the HMM over the whole sample.

### In-sample: 1998-02-02 to 2016-12-31 (diagnostic only)

| Rule | CAGR | Max DD | Sharpe | Sortino | Time inv. | Switches/yr |
|------|------|--------|--------|---------|-----------|-------------|
| HMM 2-state (primary) | 3.59% | −31.14% | 0.202 | 0.273 | 67.07% | 12.65 |
| HMM 3-state | 2.68% | −23.91% | 0.124 | 0.169 | 53.62% | 13.60 |
| Monthly 200-day | 8.66% | −19.03% | 0.567 | 0.795 | 72.36% | 0.95 |
| Buy-and-hold SPY | 6.35% | −55.19% | 0.312 | 0.443 | 100% | 0 (one entry) |

In-sample, the 200-day rule beat the HMM on every headline metric, including drawdown. The primary’s in-sample Sharpe sits at the **46th percentile** of the matched random-switching baseline (worse than a coin flip).

### Out-of-sample (decision window): 2017-01-01 to 2026-11-30

| Rule | CAGR | Max DD | Sharpe | Sortino | Time inv. | Switches/yr |
|------|------|--------|--------|---------|-----------|-------------|
| HMM 2-state (primary) | 9.41% | −20.06% | 0.653 | 0.885 | 75.15% | 12.04 |
| HMM 3-state | 7.05% | −11.39% | 0.552 | 0.733 | 57.89% | 15.07 |
| Monthly 200-day | 8.56% | −26.16% | 0.508 | 0.689 | 83.18% | 2.02 |
| Buy-and-hold SPY | 14.51% | −33.72% | 0.698 | 0.979 | 100% | 0 |

$8,100 started at the OOS start grows to about $19,712 (HMM 2-state), $18,238 (200-day), and $30,917 (buy-and-hold). The rough annualized dollar edge of the primary versus the 200-day rule on $8,100 is about **$69 a year** (`8100 × 0.86 pp`). Versus buy-and-hold the primary **lags by about $413 a year**.

### Preregistered subperiods (diagnostic, not verdict inputs)

| Window | HMM 2-state CAGR / DD / Sharpe | 200-day CAGR / DD / Sharpe | B&H CAGR / DD / Sharpe |
|--------|--------------------------------|----------------------------|------------------------|
| 2000–02 | −10.41% / −28.04% / −1.51 | 0.00% / −11.44% / −0.24 | −14.59% / −47.52% / −0.68 |
| 2008–09 | −7.72% / −16.12% / −0.89 | **+9.53%** / −6.97% / 0.95 | −10.62% / −51.87% / −0.17 |
| 2020 | +8.58% / −10.90% / 0.78 | **+18.89%** / −12.44% / 1.09 | +18.25% / −33.72% / 0.66 |
| 2022 | −15.46% / −18.41% / −1.93 | −20.81% / −22.38% / −2.05 | −18.24% / −24.50% / −0.79 |

The 200-day rule was substantially better in 2000–02, 2008–09 (it was in cash through the crash and still made money over the two calendar years), and 2020 (it captured more of the rebound). The HMM only looks better in 2022, and even then buy-and-hold’s Sharpe was less bad. In 2008 the primary lost 11.94% while the 200-day rule was about flat; in 2009 the primary lost another 3.27% while the 200-day rule gained 19.51%. That is the cost of sitting out recoveries after a high-turnover filter.

## 4. Random-switching baseline

1,000 paths, run lengths shuffled so time invested, switch count, and start state match exactly; same 3 bp costs; seed 20261130.

| Window | HMM Sharpe (percentile) | HMM CAGR (percentile) | HMM max DD (percentile) | Random Sharpe p25 / p50 / p75 |
|--------|-------------------------|------------------------|-------------------------|--------------------------------|
| Full | 0.357 (60.6th) | 5.56% (29.0th) | −31.14% (99.1st) | 0.275 / 0.332 / 0.400 |
| IS | 0.202 (46.0th) | 3.59% (38.0th) | −31.14% (98.1st) | 0.140 / 0.212 / 0.298 |
| OOS (Gate B) | 0.653 (**69.3rd**) | 9.41% (**25.0th**) | −20.06% (96.2nd) | 0.486 / 0.578 / 0.684 |
| 3-state OOS | 0.552 (60.7th) | 7.05% (26.7th) | −11.39% (99.8th) | 0.368 / 0.496 / 0.640 |

Higher percentile is better (including for drawdown, where a higher percentile means a less severe decline than most random paths). The HMM is consistently excellent on drawdown versus random switching, and consistently **poor on compound return** (only the 25th percentile out of sample: the median random path with the same activity compounded at 10.95%, above the HMM’s 9.41%). OOS Sharpe is above the median but **short of the frozen 75th-percentile gate** (the 75th percentile of random OOS Sharpe was 0.684; the HMM printed 0.653). The 3-state companion also fails that skill bar (60.7th).

## 5. Sensitivity summary

All figures below are **OOS, after 3 bp, next-close fill**, unless noted. The 200-day OOS Sharpe is 0.508.

| ID | Configuration | OOS CAGR | OOS max DD | OOS Sharpe | vs 200-day Sharpe |
|----|---------------|----------|------------|------------|-------------------|
| P | 2-state, returns, expanding, monthly (primary) | 9.41% | −20.06% | 0.653 | higher |
| C | 3-state, returns, expanding, monthly | 7.05% | −11.39% | 0.552 | higher |
| S1 | 2-state + 20d vol, expanding, monthly | 8.57% | −12.04% | 0.643 | higher |
| S2 | 3-state + 20d vol, expanding, monthly | 7.20% | −9.59% | 0.595 | higher |
| S3 | 2-state, expanding, quarterly | 9.41% | −20.06% | 0.653 | higher |
| S4 | 3-state, expanding, quarterly | 7.20% | −11.39% | 0.565 | higher |
| S5 | 2-state, expanding, weekly | 9.26% | −20.59% | 0.641 | higher |
| S6 | 2-state, rolling 10y, monthly | 9.04% | −14.77% | 0.590 | higher |
| S7 | 3-state, rolling 10y, monthly | 8.03% | −13.90% | 0.588 | higher |
| S8 | P at 6 bp (2× costs) | 9.02% | −20.71% | 0.620 | still higher than 3 bp 200-day |
| S9 | C at 6 bp | 6.56% | −11.61% | 0.498 | slightly below 3 bp 200-day |
| S10 | P with next-open fill, 3 bp | 10.87% | −14.00% | 0.792 | higher (not eligible to pass the study) |

Gate C2 required at least 3 of {C, S1, S3, S5, S6} to have OOS Sharpe at least as high as the 200-day rule. All five did. At 6 bp the primary still beat the 3 bp 200-day rule on Sharpe and drawdown (Gate C1). Same-cost 6 bp vs 6 bp (not a gate): primary OOS Sharpe 0.620 vs 200-day 0.504, CAGR 9.02% vs 8.49%.

S10 (next-open fill) is the strongest OOS cell (Sharpe 0.792, even above buy-and-hold’s 0.698, with a smaller drawdown). It is a **preregistered sensitivity, not the verdict configuration**, and it still trails buy-and-hold on OOS CAGR (10.87% vs 14.51%). It cannot be shopped in after seeing results. Over the full window S10 CAGR is 6.32%, still well behind the 200-day rule’s 8.63%.

On the **full** window, every HMM cell has a lower Sharpe than the 200-day rule (0.547). The “best” full-window HMM Sharpes are S1 at 0.438 and S6/S10 at 0.425.

The vol-feature and 3-state models spend less time in SPY and cut drawdowns further, at the cost of even more leftover return. Quarterly 2-state OOS metrics matched the monthly primary to the reported precision (same 9.41% CAGR, −20.06% DD, 0.653 Sharpe, 119 switches); that is an observed coincidence on this path, not a reason to prefer either.

## 6. Gates (frozen) and verdict

Decision window: OOS only.

- **Gate A (vs monthly 200-day, OOS, 3 bp):** PASS. Sharpe 0.653 > 0.508 (A1). Max DD −20.06% is no worse than −26.16% + 1 pp (A2). CAGR 9.41% is no worse than 8.56% − 0.50 pp (A3).
- **Gate B (OOS Sharpe vs random switching):** **FAIL.** 69.3rd percentile, below the frozen 75th percentile (the 75th percentile of the random OOS Sharpes was 0.684).
- **Gate C (robustness):** PASS. 6 bp primary still clears A1 and A2 versus the 3 bp 200-day benchmark. All five nearby cells beat the 200-day OOS Sharpe.
- **Gate D (materiality):** would have PASSed if A–C had passed (CAGR edge 0.86 pp, also a 6.1 pp shallower OOS drawdown). This gate is moot.

**Frozen rule:** if A or B or C fails → **REJECT**.

**ADOPT / PAPER CANDIDATE is not available.** Next permitted action: leave the baseline month-end 200-day rule unchanged and treat this write-up as ideas only. The research-pause exception was limited to this preregistered test.

## 7. Implementation audit

- Buy-and-hold common-window terminal wealth and CAGR match a one-liner `(adj_end / adj_{day before start}) × (1 − 0.0003)` to numerical noise (relative difference 1.4e-14).
- Positions are in {0, 1}; no non-finite equity; no negative equity on the official series.
- No look-ahead in the filter: a unit test that perturbs returns after date t leaves signals through t unchanged. A planted two-regime series is labeled in the expected direction.
- Representative switches (primary, next-close, 3 bp):
  - First fill: 1998-02-02, enter SPY (signal 1998-01-30, investable state, P(investable) ≈ 0.97). The 200-day rule was already invested at the common-window start (prior month-end signal; no synthetic flatten).
  - 2008–09: first switch in the window is an exit filled 2008-01-07 (signal 2008-01-04, P(investable) ≈ 0.038). The rule then churned (38 switches in 2008–09) and missed the 2009 rebound.
  - 2020: exit filled 2020-02-25 (signal 2020-02-24, P(investable) ≈ 0.001), still in SPY during the −3.03% fill day. The 200-day rule stayed invested until the February month-end signal and exited at the 2020-03-02 close. Both were in cash through the March low; the 200-day rule captured more of the rebound (2020 calendar return 18.89% vs 8.58%).
  - OOS example: exit filled 2018-02-06 after the 2018-02-05 signal (P(investable) ≈ 0).
  - Last switch: exit filled 2026-11-06 (signal 2026-11-05).
- Capital is conserved. Unit tests for lag, costs, 200-day next-close timing, run-length shuffling, and labelling all passed before the grid was trusted.

## 8. Strongest objection

The OOS beat versus the 200-day rule is real on the preregistered Sharpe, drawdown, and CAGR comparisons, but it is **not distinguishable from random switching** with the same time in the market and the same 12 switches a year: OOS Sharpe misses the 75th-percentile skill bar, and OOS compound return is only the 25th percentile of those random paths. The HMM’s distinctive feature versus random is a shallower drawdown, not higher growth.

That would be a weak reason to replace a month-end SMA check even if the rest of the record were clean. It is not. In-sample, and over the full 28.8-year window, the 200-day rule beat the HMM on return, Sharpe, and (full-sample) drawdown. In 2008–09 and 2020 — the crises where a regime filter is supposed to earn its keep versus a trend rule — the 200-day rule did better. Buy-and-hold still made more money out of sample, with a higher Sharpe, at the cost of a deeper drawdown. The HMM also needs a **daily after-close check and about 12 switches a year**, versus two switches a year for the incumbent, in a small tax-advantaged IRA (e.g., on an illustrative $10,000 balance, a 0.86-point OOS CAGR edge is about $86 a year).

## 9. Caveats (all still apply)

HMM states are a statistical description, not proof that two true regimes exist. Filtered states lag breaks; some crash damage hits before the flip (as on 2020-02-25). Five random inits reduce but do not eliminate EM local maxima. Yahoo backward-adjusted closes are a residual risk for the 200-day benchmark. T-bill accrual is hypothetical. Previously inspected SPY history is retrospective validation of a new rule on public data, not a secret holdout.

## 10. File paths

All under `hmm-spy-2026-11-30/`:

- `PREREGISTRATION.md`, `PREREGISTRATION.sha256`
- `DATA_MANIFEST.md`
- `REPORT.md` (this file), `RESULTS.md` (identical copy)
- `TRIAL_LEDGER.md`, `EVIDENCE_LEDGER.md`
- `code/` (`process_data.py`, `backtest.py`, `run_study.py`, `test_backtest.py`, `requirements.txt`)
- `data/raw/`, `data/processed/spy_panel.csv`
- `results/metrics.json`, `results/gates.json`, `results/random_baseline.json`, `results/audit.json`, `results/yearly.json`, `results/daily_series.csv`, `results/walkforward/`
- `charts/equity_full.png`, `charts/equity_oos.png`, `charts/drawdown_oos.png`
