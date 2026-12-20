# PREREGISTRATION ADDENDUM — Volume filters on frozen zone+Fibonacci base rules (MES / MNQ)

Frozen: 2026-11-21 18:20 America/Los_Angeles, BEFORE any volume-filter feature, threshold search, combination selection, or trial P&L was computed. This file's SHA-256 is recorded in `PREREG_ADDENDUM_ZONES_FIB_VOLUME.sha256` at freeze time.

Status: RESEARCH ONLY. No trading, paper alerts, or live-rule changes. Passing any trial means only eligibility for Independent Review, which still requires the researcher's separate approval. This addendum grants no trading authority and changes no live rules.

Parent study: `PREREGISTRATION.md` (sha256 `d0f891c2575dca816421309945e0f30cadd43525a1427075014d11c61f2d5b0d`). Immediate prior addendum: `PREREG_ADDENDUM_ZONES_FIB.md` (sha256 `ccb4c16112ad8004d00f19a8b61ab5c8b941e751c610fdde7f1f1839fbbde54b`). Everything not stated here is inherited unchanged: IS/OOS split, costs, 1-contract sizing, point values, ticks, RTH session universe, flat-by-close policy, 1-minute conservative fill model (stop first if both levels trade in the same bar, except as restated for the rejection-close entry variant), bootstrap method (20,000 resamples, seed 20261121, one-sided zero-edge test on OOS mean net trade $), and promotion-gate structure.

This addendum does not retune zone geometry, Fibonacci levels, stops, or the $40 target. It only applies preregistered volume filters (and one close-entry variant) to three already-frozen official base rules from the zone+Fib addendum.

## Hypothesis
Adding a volume filter to a frozen first-touch zone+Fibonacci $40-target rule improves after-cost expectancy by dropping low-quality pullbacks. Economic prior: retail volume filters on index micros often fail to beat a random drop of the same fraction of trades, once realistic costs and multiple-testing are counted; expect most or all official trials to fail the promotion gates. The test is whether any frozen filter, or one IS-chosen pair, improves the already-published bases enough to pass the gates and to beat a same-retention random-drop control.

## Data
ONLY already-cached processed RTH bars under `data/processed/`: `{MES,MNQ}_{1m,5m,15m}_rth.parquet` (these include a `volume` column; 1-minute, 5-minute, and 15-minute volume is the sum of constituent 1-minute volumes). The addendum code must not instantiate a Databento historical client, call `metadata.get_cost`, import the `databento` package, or make any network request to Databento. It must not read or print the Databento API key (from the `DATABENTO_KEY` environment variable). New spend: $0. If a required cached file is missing, the test stops and reports the gap; it does not download data.

Do not read, write, move, or delete any `*ONH*` file in this folder (another job is using those). Session universe, ATR convention, and the calibrated structural pair are inherited from the zone+Fib addendum: `k=3`, `M=2.0`, adjacency `0.25×ATR`, as recorded in `CALIBRATION_ZONES_FIB.md`.

## Split, costs, sizing (inherited)
- IS: 2019-05-06 through 2023-12-29 inclusive. OOS: 2024-01-02 through 2026-11-20.
- Base costs: $1.30 round-trip commissions+fees per contract, plus 1 tick ($0.25) adverse slippage per side in the fills. Stress 2x: $2.60 RT and 2 ticks/side.
- MES $5/pt, MNQ $2/pt. Tick 0.25 pt both. Exactly 1 contract. No pyramiding.
- One position at a time per trial. No overnight holds. Same-session setups only. Flat by the 15:59 1-minute close. No new entry at or after 15:55 ET.

## Frozen base rules (not retuned)
Three official bases, taken from `RESULTS_ZONES_FIB.md`. Signals and unfiltered fills must replay the zone+Fib engine with the calibrated `(k, M, adjacency)` and the same $40-target, first-touch limit, stop-just-beyond-anchor rule. A replay check against the already-written trade CSVs is required before official filtered P&L is treated as valid.

1. **MNQ 5-minute 61.8% golden-pocket confluence, $40 target.** Parent id `ZF_MNQ_5m_GP_T40`. Short name in this file: `MNQ_GP`. This is the previously highlighted MNQ confluence shortlist rule.
2. **MNQ 5-minute Fib-only 61.8%, $40 target.** Parent id `ZF_MNQ_5m_F618_T40`. Short name: `MNQ_F618`.
3. **Best MES 15-minute $40 variant.** Chosen from the already-published official IS table by highest in-sample net P&L at base costs, without using this addendum's volume results. That is `ZF_MES_15m_F618_T40` (IS net +$391.75) rather than `ZF_MES_15m_GP_T40` (IS net +$229.60). Short name: `MES_F618`. The parent addendum's OOS figures were already viewed and are not used for this selection.

Unfiltered bases are reference rows only. They are not new official trials in this addendum and are not counted in this addendum's Bonferroni N.

## Volume conventions (no lookahead)
All volume features use only bars that would have been complete at the decision time.

- **20-bar volume average** at signal-timeframe bar index `i` of the instrument's full signal-bar series in calendar order (kept RTH sessions, including prior days): the simple mean of `volume` on bars `i-20` through `i-1` inclusive. If fewer than 20 prior bars exist, the feature is undefined and the filter fails (the setup is consumed without an entry). The bar being measured is never included in its own baseline.
- **Impulse-leg bars:** on the signal timeframe, bars from the origin pivot index `p` through the extreme pivot index `q` inclusive (same-session indices from the frozen impulse record). Impulse-leg average volume is the mean of those bars' `volume`.
- **Retracement bars:** on the signal timeframe, every bar strictly after `q`, up to and including the signal-timeframe bar that contains the first valid 1-minute touch of the entry level. If that set is empty, or if impulse-leg average volume is not > 0, the pullback-volume feature is undefined and the filter fails.
- **Session VWAP:** computed on that session's RTH 1-minute bars from the first RTH bar through, but not including, the decision bar. Typical price is `(high + low + close) / 3`. `VWAP_{i} = sum_{j<i} (typical_j × volume_j) / sum_{j<i} volume_j`. If there is no prior bar in the session or the prior cumulative volume is 0, VWAP is undefined and the filter fails.
- A failed or undefined filter consumes the first touch (or the rejection-close decision) without entering, leaving the book flat so a later same-session setup may still trade. This is the same one-position interaction as skipping a setup for the $150 risk cap.

## Preregistered filters and frozen thresholds
Thresholds below are frozen in this file. They are not searched on P&L. The only IS-only choice in this addendum is the combination rule in filter (5).

**(1) Pullback volume (PB).** At the first valid 1-minute touch of the frozen limit, pass if

`mean(retracement-bar volume) / mean(impulse-leg volume) < 0.70`.

Entry, stop, and $40 target are unchanged (limit at the Fibonacci level plus adverse slip; stop just beyond the anchor).

**(2) Impulse strength (IMP).** Known at confirmation, evaluated when the frozen first touch occurs. Pass if

`mean(impulse-leg volume) / (20-bar volume average at the confirmation bar) ≥ 1.5`.

The 20-bar average at the confirmation bar uses the 20 signal bars before confirmation, not the confirmation bar itself. Entry remains the frozen limit.

**(3) Entry / rejection close variant (REJ).** This is a separate entry variant, not a same-fill subset. After the same first valid 1-minute touch of the entry level, wait until the signal-timeframe bar that contains that touch has closed. During the remainder of that signal bar, the same 1-minute invalidations apply (78.6% pre-touch breach, close through the 100% / anchor, replacement cancellation). If invalidated before the close, there is no trade. At the close of that signal bar (the last 1-minute bar of the interval):

- Relative volume: that signal bar's `volume` / 20-bar volume average at that signal bar ≥ 1.5.
- Rejection wick ≥ 50% of the bar's range. Range = `high - low`. If range is 0, fail. For a long (`d = +1`), lower wick = `min(open, close) - low`. For a short (`d = -1`), upper wick = `high - max(open, close)`. Wick fraction is wick / range. Pass if fraction ≥ 0.50.

If both pass, enter at that signal bar's close plus adverse slippage (`close + d × slip`), not at the Fibonacci limit. The 1-minute entry bar's clock must be strictly before 15:55 ET. The stop remains `anchor - d × 1 tick`. The $40 target is measured from this actual entry (MES 8 points, MNQ 20 points). Recompute dollar risk from actual entry to that stop; skip if risk ≤ 0 or risk > $150, or if the target is not in the trade's direction. Because entry is at the close, there is no same-bar stop/target fill on the entry 1-minute bar; exits are managed from the next 1-minute bar (stop first if both levels trade), or a time exit if that entry bar is the session's last 1-minute bar (which the 15:55 cutoff should already prevent). If the close is already through the stop, skip.

**(4) VWAP side (VWAP).** At the frozen first-touch 1-minute bar, using session VWAP from prior 1-minute bars only: longs (`d = +1`) only if `entry_level > VWAP`; shorts (`d = -1`) only if `entry_level < VWAP`. Equality fails. Entry remains the frozen limit. For a combination that includes REJ, the decision bar is the 1-minute close-entry bar, and the same inequality is applied to `entry_level` versus VWAP at that bar (still using prior 1-minute bars only).

**(5) Best combination of at most two filters (COMBO).** Chosen separately for each of the three bases, using IS only, after official IS results for the four single filters on that base have been written, and before any OOS P&L (including the singles) is computed or viewed. The chosen pair — or single, if a single wins — is then frozen in `SELECTION_FROZEN_ZONES_FIB_VOLUME.json` and applied once to OOS.

Candidate set per base (10 candidates): the four singles `PB`, `IMP`, `REJ`, `VWAP`, and the six pairs `PB+IMP`, `PB+REJ`, `PB+VWAP`, `IMP+REJ`, `IMP+VWAP`, `REJ+VWAP`. A pair uses AND: both filters must pass. Any pair that includes `REJ` uses the rejection-close entry; any pair that does not uses the frozen limit entry.

Eligibility: a candidate must have at least 100 in-sample trades at base costs. Among eligible candidates with IS net P&L > 0 at base costs, choose the one with the highest IS expectancy ($/trade) at base costs. If no eligible candidate has IS net > 0, choose the eligible candidate with the highest IS expectancy anyway (even if negative). Ties: fewer filters first, then lexicographic order of the candidate name as listed above. If no candidate has 100 IS trades, choose the eligible-count-relaxed candidate with the most IS trades (then the same expectancy / tie rules). The COMBO trial is still run even if it duplicates a single-filter official trial; both count toward Bonferroni N = 15.

No other threshold, filter, or candidate may be added as an official trial. Any later cut is exploratory and cannot pass.

## Official trials (exactly 15)
IDs, in this frozen order:

1. `ZFV_MNQ_5m_GP_T40_PB`
2. `ZFV_MNQ_5m_GP_T40_IMP`
3. `ZFV_MNQ_5m_GP_T40_REJ`
4. `ZFV_MNQ_5m_GP_T40_VWAP`
5. `ZFV_MNQ_5m_GP_T40_COMBO`
6. `ZFV_MNQ_5m_F618_T40_PB`
7. `ZFV_MNQ_5m_F618_T40_IMP`
8. `ZFV_MNQ_5m_F618_T40_REJ`
9. `ZFV_MNQ_5m_F618_T40_VWAP`
10. `ZFV_MNQ_5m_F618_T40_COMBO`
11. `ZFV_MES_15m_F618_T40_PB`
12. `ZFV_MES_15m_F618_T40_IMP`
13. `ZFV_MES_15m_F618_T40_REJ`
14. `ZFV_MES_15m_F618_T40_VWAP`
15. `ZFV_MES_15m_F618_T40_COMBO`

N = 15. Bonferroni threshold for this addendum: 0.05/15 = 0.003333... (use 0.05/15 exactly). Secondary disclosure only, not a gate: a family-wide cut of 0.05/(68+15) = 0.05/83 ≈ 0.0006024, where 68 is the previously disclosed parent + wide-stop + strict-zone + zone+Fib official count. Unfinished ONH trials are not included in that secondary figure and are not part of this addendum's official N.

## Random-drop control
For each official trial and each period, let `n_base` be the number of unfiltered base-rule trades and `n_filt` the number of filtered trades. Retention = `n_filt / n_base` if `n_base > 0`, else undefined. The control randomly drops unfiltered base trades down to the same count: 1,000 draws without replacement of `n_filt` trades from that period's unfiltered trade list (or all of them if `n_filt ≥ n_base`), seed `20261121 + trial_index` where `trial_index` is 1..15 in the list above. For each draw, recompute expectancy at base costs. Report the mean and median random-drop expectancy, and a one-sided p-value `(1 + number of draws with expectancy ≥ filtered expectancy) / (1000 + 1)`. A filter "beats the random-drop control" on OOS if its OOS expectancy is greater than the median random-drop expectancy and that p-value is < 0.05. This control is descriptive and is not a promotion gate. For `REJ` and any combo that uses `REJ`, fills are not a subset of the unfiltered limit entries; the control still samples the unfiltered limit-entry trades of the same count, and that apples-to-oranges limit is disclosed.

## Promotion gates (all required; official 15 only)
1. IS net > 0 at base costs and at 2x stress.
2. OOS net > 0 at base costs and at 2x stress.
3. OOS profit factor > 1.2.
4. OOS trades ≥ 200.
5. One-sided zero-edge bootstrap p on OOS mean net trade (20,000 resamples, seed 20261121, method as parent) < 0.05/15.

Passing = eligibility for independent review only, which still requires the researcher's separate approval. Otherwise REJECT, or MARGINAL if net > 0 in both periods at base costs but another gate fails.

## Reported per official trial (IS and OOS)
Trades, retention % versus the unfiltered base in that period, win rate, expectancy $/trade, profit factor, net $ at base and at 2x costs, max drawdown on session P&L including flat days, bootstrap p with this addendum's Bonferroni threshold, and the random-drop control (median expectancy and p; whether it beats the control on OOS). Also report the unfiltered base's same metrics as a reference row.

## Lucky two-month window and +500% bootstrap
Inherited definitions from the zone+Fib addendum (rolling 40-session windows including no-trade days; lucky = at least 10 trades, win rate ≥ 70%, and window net > 0; +500% is 10,000 paths × 40 sessions from OOS daily net P&L, seed 20261121, start $2,000, fixed 1/2/3 contracts, ruin if equity < $500, report P(end ≥ $12,000) and P(ruin); margin ignored and labeled). These two statistics are required for the single official trial with the highest OOS expectancy at base costs (ties: higher OOS net). They are descriptive and cannot promote a trial.

## Process
Write this file and its SHA-256 before any volume feature is computed and before any official or combination P&L is computed. Replay the three unfiltered bases and confirm they match the published trade counts and base-cost nets in `RESULTS_ZONES_FIB.md` (tolerance: exact trade count; net within $0.02). Run official IS for the 12 single-filter trials. Then, using IS only, choose and freeze the three COMBO selections in `SELECTION_FROZEN_ZONES_FIB_VOLUME.json`, run official IS for the three COMBO trials, and write `results_zonesfibvol_IS.csv` before the OOS loop. After IS and before declaring OOS final, hand-check at least two IS decisions against signal-timeframe and 1-minute bars: one passed limit-entry filter (verify the volume ratio and/or VWAP using only prior bars) and one REJ close entry (verify relative volume, wick fraction, and fill at the signal-bar close plus slip). An implementation correction after results is a versioned erratum plus rerun, not a silent fix. No rule, parameter, cost, or threshold may be changed after OOS is viewed. The IS-chosen COMBO sets may not be changed after official IS P&L for the singles is frozen. Append official rows to `TRIAL_LEDGER.md` only atomically, holding `flock` on `.trial_ledger.lock`. Do not modify any `*ONH*` file.

## Evidence states
Possible states for each official trial: RESEARCH, REJECTED, MARGINAL, REVIEW PENDING (only if it SURVIVES). This addendum will not itself open a paper trial or change live rules.
