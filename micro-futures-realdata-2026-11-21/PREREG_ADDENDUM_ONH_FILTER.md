# PREREGISTRATION ADDENDUM — Go/no-go filter study on base ONH/ONL entries

Frozen: 2026-11-21 18:11 America/Los_Angeles, BEFORE any ONH/ONL trial was computed, and before any filter ranking, in-sample filter metric, or out-of-sample filter result was viewed.

Status: RESEARCH ONLY. This is a second-stage study. It does not alter any official trial frozen in `PREREG_ADDENDUM_ONH.md` or `PREREG_ADDENDUM_ONH_BRANDON.md`. It grants no trading authority and changes no live rules.

## When it runs
Core official trials in the two companion addenda must be frozen (they are, in those files) and their in-sample 1-contract trade lists must exist before any candidate filter is scored. Out-of-sample filter evaluation happens only after the selected filter(s), if any, are written to `FILTER_SELECTION_ONH.json`. This protocol itself is hashed now, so the candidate list and the selection rule cannot be revised after seeing core or filter results.

## Base entries (all signals, before filtering)
Pooled base set B is the union of filled 1-contract trades from these eight official trials at base costs:

`ONH_{MES,MNQ}_{2m,5m}_{CONT,FAIL}_VOL_R1`

Each trade keeps the features known at or before its official entry time (no lookahead). Ranking uses the pooled IS trades of B only. The same filter definition is then described per instrument and per trial as disclosure. Transfer to Brandon REJ/BO trades, if reported, is disclosure only and cannot be used to pick a filter.

## Official candidates (go if the condition is true; otherwise no-go)
Trailing quantities use only kept sessions of the same instrument strictly before session D.

1. **F_ON_GE_MED** — overnight range ≥ trailing 20-session median overnight range.
2. **F_ON_LT_MED** — overnight range < that median.
3. **F_GAP_AGREE** — gap direction agrees with the trade: sign(RTH open − prior kept RTH close) equals the trade direction (long +1, short −1). Zero gap does not agree.
4. **F_GAP_LARGE** — absolute gap ≥ trailing 20-session median of absolute gaps.
5. **F_OR15_AGREE** — direction of the first 15 minutes of RTH (09:30–09:45 ET close minus 09:30 open, known at 09:45) agrees with the trade direction. If the official entry is before 09:45 ET, the filter is not yet known: treat as no-go (skip the trade; no lookahead).
6. **F_BRK_RV10** — breakout signal-bar volume / mean volume of the prior 20 signal bars (window may extend into prior kept sessions) ≥ 1.0. If the 20-bar mean is undefined, no-go.
7. **F_RET_RV_LE1** — retest signal-bar volume / that same 20-bar mean, using bars strictly before the retest bar, ≤ 1.0 (quiet retest). Undefined mean: no-go.
8. **F_RET_WICK** — retest-bar rejection wick ratio ≥ 0.50. For a long, lower wick / (high − low); for a short, upper wick / (high − low). Zero-range bar: no-go.
9. **F_VIX_GE20** — prior session's daily VIX close ≥ 20. If a free or already-cached daily VIX series (no Databento request, no API key use) cannot be obtained, skip F_VIX_GE20 and F_VIX_LT20 entirely, document the skip in `FILTER_STUDY_ONH.md` before IS ranking, and drop them from K.
10. **F_VIX_LT20** — prior session's daily VIX close < 20, same data rule as above.
11. **F_TREND_AGREE** — prior kept RTH close versus the 20-session simple moving average of RTH closes, computed through that prior close, agrees with the trade direction (long only if prior close > SMA; short only if prior close < SMA). SMA undefined: no-go.
12. **F_BREAK_AM** — breakout signal-bar start is before 10:30 ET.
13. **F_BREAK_LATE** — breakout signal-bar start is at or after 10:30 ET.
14. **F_VWAP_SIDE** — at the signal (retest) bar close, price is on the break side of RTH VWAP (session VWAP from 09:30 ET on 1-minute bars, typical price × volume, known at that bar): long only if close > VWAP; short only if close < VWAP.
15. **F_VWAP_STRETCH** — absolute distance from that close to RTH VWAP ≥ 0.50 × ATR on the signal timeframe at the breakout bar.
16. **F_MON** — session date is a Monday (America/New_York).
17. **F_TUE_THU** — session date is Tuesday, Wednesday, or Thursday.
18. **F_NOT_EVENT** — session date is not a US CPI release, FOMC decision, or NFP (employment situation) date, if a free or cached calendar covering 2019-05 through 2026-11 is easily available without a Databento request. Otherwise skip F_NOT_EVENT and F_EVENT and drop them from K, documented before IS ranking.
19. **F_EVENT** — session date is one of those event dates, same data rule.

K is the number of candidates not skipped for missing data (at most 19). No other candidate may be added after this file is hashed. Descriptive cuts (for example other single weekdays) may be shown as labeled non-official disclosure and cannot be selected.

## In-sample reporting, for every non-skipped candidate
On pooled IS trades of B, with vs without the filter (without = the full base): trade count, retention (kept / all IS base trades), win rate, expectancy ($/trade at base costs), and profit factor. Also report the same four numbers on the kept subset alone.

## Selection rule (IS only; at most 1–2 filters)
A candidate is eligible if and only if all of the following hold on pooled IS B:
- retention ≥ 40%;
- at least 100 IS trades kept;
- expectancy on the kept subset > expectancy on the full unfiltered IS base (strictly positive lift);
- profit factor on the kept subset > profit factor on the full unfiltered IS base.

Rank eligible candidates by expectancy lift (kept − unfiltered), descending, ties broken by higher retention, then by the candidate's name in the list above.

- If none are eligible, select none. Do not apply any official filter to OOS. Write that decision to `FILTER_SELECTION_ONH.json`.
- If at least one is eligible, select the top-ranked candidate.
- Also select the second-ranked candidate if it is eligible, its lift is at least 50% of the top lift, and the Jaccard similarity of the two kept-trade sets is ≤ 0.80 (otherwise it is treated as a duplicate of the first and is not selected).

Freeze the selection in `FILTER_SELECTION_ONH.md` and `FILTER_SELECTION_ONH.json` after IS ranking and before any official OOS filter result is viewed or written.

## Random / shuffled controls
- **Shuffled-label (IS):** for each selected filter, and as a family-wide check for the top eligible or, if none, the highest-lift ineligible candidate, permute the IS trade P&L values against the filter's keep-mask 10,000 times (seed 20261121) and report the percentile of the observed lift in that null (one-sided, higher lift). This is a data-mining check, not a promotion gate.
- **Random-filter control (IS and OOS):** keep the same number of trades at random, without using the feature, 10,000 times (seed 20261121). IS: same-count random subsets of the IS base. OOS: each OOS base trade is kept independently with probability p = the selected filter's IS retention (if two filters were selected, run this separately at each p). Report the percentile of the official filtered expectancy in that null.

A random control cannot be selected as a go/no-go filter.

## Official OOS evaluation
After the selection file is written, apply every non-skipped candidate to the OOS trades of B once, for honest reporting, but only the pre-selected 1–2 filters can "pass." Unselected candidates' OOS numbers are labeled as not pre-selected.

Multiple-testing adjustment for this filter study (separate from the N = 68 trial family): a selected filter officially beats a zero-edge / no-lift OOS claim only if the one-sided bootstrap p-value that OOS kept-subset mean trade $ exceeds the OOS unfiltered mean trade $ is < 0.05/K, using 20,000 resamples, seed 20261121, on the difference in means constructed by a bootstrap of OOS trades (resample the OOS base trades, recompute kept vs all means, compare the lift). If the OOS kept expectancy is not greater than the unfiltered OOS expectancy, p = 1.

A selected filter PASSES this study only if: it was pre-selected on IS; OOS kept expectancy > OOS unfiltered expectancy; OOS kept net $ > 0 at base costs; OOS kept trades ≥ 40; and the lift bootstrap p-value is < 0.05/K. Otherwise it FAILS OOS, and any IS benefit is labeled data-mined. Unselected candidates cannot pass even if their OOS looks strong.

## Outputs
- `FILTER_STUDY_ONH.md` — all IS candidate tables, the selection, controls, OOS results, the pass/fail decision, and a plain-English verdict.
- `FILTER_SELECTION_ONH.json` — the frozen IS pick (or none), written before official OOS filter results.
- A simple go/no-go checklist, only if at least one selected filter PASSES OOS, as a short section or a small companion note in `FILTER_STUDY_ONH.md`. If none pass, do not publish a checklist.

## Process
Hash this file before any ONH trial or filter score is computed. Do not score filters until companion IS trade lists for the eight base trials exist. Do not look at official OOS filter lifts until `FILTER_SELECTION_ONH.json` is written. Append ledger notes with flock only. No candidate, threshold, or selection rule may be changed after IS filter metrics are viewed.
