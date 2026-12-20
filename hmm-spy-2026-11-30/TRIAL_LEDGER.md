# Trial ledger — HMM SPY 2026-11-30

Preregistration frozen 2026-11-30 17:16:25 PST, SHA-256 `37ab6580365f2f1ffac5aa9ea6ce0898963f25ac8757ec34aa932104a2bf4c69`. This file records every completed cell and every deviation from the planned *implementation*, not changes to the frozen rule.

## Deviations and implementation notes (no rule changes)

1. **Cash source fallback (preregistered).** FRED DTB3 could not be downloaded (timeout, 0 bytes; WebFetch HTTP 500). Used Yahoo `^IRX` as specified in PREREGISTRATION.md §2. Labeled in `DATA_MANIFEST.md`.
2. **Stooq corroboration unavailable.** `stooq.com` / `stooq.pl` returned a JS bot-check page. Independent unadjusted closes were taken from Morningstar, StockAnalysis, Optionistics, and as-traded daily prints instead. No material discrepancy on the preregistered stress dates or the 2026-11-30 close.
3. **Incomplete 2026-11-30 Yahoo bar.** Close and adj close were null in the chart array; they were filled from `meta.regularMarketPrice` = 732.92 (open/high/low/volume already present). Corroborated independently at 732.92.
4. **Parallel EM, same seeds.** After the primary (P) was fit serially (~341 s), later walk-forwards used an 8-process pool with the same `20261130 + 10007*serial + init` seeds. A short-panel check (`n_jobs=1` vs `n_jobs=8`) produced identical signals and states. BLAS/OpenMP threads were set to 1 so workers would not oversubscribe the 8 cores. This is an implementation speedup, not a change in the statistical procedure. Logged here because the plan did not mention parallelism.
5. **Weekly calendar mask bug.** The first `week_end_mask` used an object array of ISO `(year, week)` tuples and crashed with a numpy dimension error before any S5 results existed. The mask was rewritten to a numeric year-week key and tested on a known Friday calendar. S5 was then run once. No weekly results were viewed or discarded.
6. **Process interruptions.** The first `run_study` process was stopped after P had been cached, during the start of C (no C cache). A later resume reused P and completed C, S1–S4, then crashed on the weekly mask (item 5). A further resume reused P and C–S4, completed S5–S7, simulations, random baselines, charts, and gates. No completed walk-forward cache was recomputed except that S5 had never successfully finished before the mask fix.

## Completed walk-forwards

| ID | Config | First refit | n refits | First fill | Notes |
|----|--------|-------------|----------|------------|-------|
| P | 2-state, returns, expanding, monthly | 1998-01-30 (idx 1264) | 347 | 1998-02-02 | Serial EM; verdict configuration |
| C | 3-state, returns, expanding, monthly | 1998-01-30 | 347 | 1998-02-02 | Companion |
| S1 | 2-state + 20d vol, expanding, monthly | 1998-02-27 (idx 1283) | 346 | 1998-03-02 | Vol feature delays the first refit |
| S2 | 3-state + 20d vol, expanding, monthly | 1998-02-27 | 346 | 1998-03-02 | |
| S3 | 2-state, expanding, quarterly | 1998-03-31 (idx 1305) | 116 | 1998-04-01 | |
| S4 | 3-state, expanding, quarterly | 1998-03-31 | 116 | 1998-04-01 | |
| S5 | 2-state, expanding, weekly | 1998-01-30 | 1506 | 1998-02-02 | After mask fix |
| S6 | 2-state, rolling 10y, monthly | 1998-01-30 | 347 | 1998-02-02 | Expanding until 10y of data exist |
| S7 | 3-state, rolling 10y, monthly | 1998-01-30 | 347 | 1998-02-02 | |

Metrics for S1–S4 on the primary common window (1998-02-02 start) are also reported; those four begin a few weeks later, so a native-window full-sample line is stored in `results/metrics.json` under `native_full`. Differences are small.

## Simulated cells (no new fits)

| ID | Source signal | Fill | Cost | Official metrics computed |
|----|---------------|------|------|---------------------------|
| P | P | next close | 3 bp | yes (primary) |
| C | C | next close | 3 bp | yes (companion) |
| S1–S7 | own | next close | 3 bp | yes |
| S8 | P | next close | 6 bp | yes (cost stress) |
| S9 | C | next close | 6 bp | yes |
| S10 | P | next open | 3 bp | yes (sensitivity only) |
| SMA200 | month-end Close > SMA200 | next close | 3 bp | yes |
| SMA200_6bp | same | next close | 6 bp | yes (disclosure; not a gate) |
| BH | always SPY | 3 bp once on first common day | yes |

No additional cells were added after results were viewed. No rejected cell was dropped from the ledger.

## Benchmarks and baselines

- Buy-and-hold one-liner reconciliation: relative terminal-wealth difference 1.4e-14.
- Random baseline: 1,000 paths each for P full, P IS, P OOS, and C OOS. Stored in `results/random_*.npz` and `results/random_baseline.json`.
- 200-day startup: a month-end signal already existed before 1998-02-02, so the rule was invested at the common-window start. The one-time “Close > SMA200 on the first common day” convention was not needed.

## Gate outcomes (see REPORT.md and results/gates.json)

- A: PASS (OOS Sharpe, DD, CAGR vs 200-day)
- B: FAIL (OOS Sharpe 69.3rd percentile of random < 75th)
- C: PASS (C1 and C2, 5/5 nearby cells)
- D: would PASS (moot)
- **Verdict: REJECT**

Unit tests in `code/test_backtest.py` (labelling, planted regime, next-close lag and costs, buy-and-hold one-liner, shuffle counts, month-end mask, 200-day timing, no look-ahead) all passed before the grid was trusted, and again after the walk-forward refactor.
