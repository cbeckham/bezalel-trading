# PREREGISTRATION ADDENDUM — Video 3: sweep, structure break, retest (MES / MNQ)

Frozen: 2026-11-21 18:48 America/Los_Angeles, BEFORE any official, control, or exploratory trial for this Video 3 family was computed, and before any P&L, trade list, or frequency count from this rule was viewed on the cached MES/MNQ bars. Also before any Video 1 or Video 2 official result was viewed. This file's SHA-256 is recorded in `PREREG_ADDENDUM_ORB5SWP.sha256` at freeze time.

Status: RESEARCH ONLY. No trading, paper alerts, or live-rule changes. Passing any trial means only eligibility for Independent Review, which still requires the researcher's separate approval. This addendum grants no trading authority and changes no live rules.

Parent study: `PREREGISTRATION.md` (sha256 `d0f891c2575dca816421309945e0f30cadd43525a1427075014d11c61f2d5b0d`). Companions: `PREREG_ADDENDUM_ORB5FVG.md`, `PREREG_ADDENDUM_ORB5FVG2.md`, and Bonferroni amendments. Combined multiplicity for promotion is N = 40, threshold 0.05/40 = 0.00125, per `PREREG_AMENDMENT_ORB5_BONFERRONI_N40.md`. Everything not stated here is inherited: IS/OOS split, costs ($1.30 RT + 1 tick/side; 2x = $2.60 and 2 ticks), 1-contract sizing, point values, ticks, RTH session universe and drop rules, flat-by-15:55-ET, conservative 1-minute stop-first fills, bootstrap method (20,000, seed 20261121), and $0 new Databento spend. Code must not import `databento` or read the Databento API key (from the `DATABENTO_KEY` environment variable).

Do not read, write, or modify any `*ONH*` file. This family's outputs use the `_ORB5SWP` suffix. Results are reported separately under the heading "Video 3: sweep, structure break, retest."

## Source of the idea, and an important labeling rule

A third video describes a long setup as: sweep a low, break structure, then retest. The video is abstract: it gives no timeframe, session, or instrument. **Every operational choice in this file is OUR assumption, not a claim from the video, and must be labeled as such in the write-up.** The video shows only longs; shorts are an exact mirror, labeled as an extrapolation. Long-only metrics are reported for every official trial as a descriptive slice that cannot promote a long-only rule. Economic prior: expect most or all official trials to fail the promotion gates after realistic costs.

## Hypothesis

On MES/MNQ during RTH, a liquidity sweep of a confirmed swing low (or high), followed by a closing break of the most recent opposite swing formed before the sweep, then a limit retest of that broken level, with a stop one tick beyond the sweep bar and a 3R target, is profitable after realistic costs. Two pre-specified comparisons ask whether the sweep adds anything: (i) the official sweep rule versus the same structure-break plus retest without requiring a sweep; (ii) the official rule versus a random-entry control with the same direction and stop/target distances.

## Assumptions (all ours)

- Universe and session: same kept RTH sessions as the parent study. Trade only 09:30–15:55 ET. Flat at the 15:55 bar close ± 1 tick. No overnight holds. No overnight bars are used to form swings.
- Instruments: 1 MES or 1 MNQ contract.
- Primary signal timeframe: 5-minute bars (our assumption). A 1-minute signal timeframe is a pre-specified exploratory robustness check only: it is run and reported, cannot pass, and is not in the N = 40 Bonferroni family, because the official budget is capped at 8 trials.
- Swing definition, used on the signal timeframe: a fractal pivot with N = 3 bars on each side. Bar p is a swing low if its low is strictly less than the lows of p−3..p−1 and p+1..p+3. It is a swing high if its high is strictly greater than the highs of those six neighbors. The pivot is known only at confirm bar p+3 (no lookahead). If a neighbor is missing because of a session edge, there is no pivot. Ties are not pivots.
- At most 2 fills per instrument per session, one position at a time. After an exit, a later setup may fill if the cap has not been reached. This cap is our assumption.
- $150 maximum risk per contract, measured from the slipped planned entry to the planned stop. If risk is not positive or exceeds $150, skip that fill; the setup is cancelled; a later setup may still be used.
- Limit expiry: 30 signal-timeframe bars after the first watch bar (5-minute official trials: 150 minutes; exploratory 1-minute: 30 minutes), or earlier if the stop is traded before the limit is touched, or at 15:55 ET (no new fill on a bar starting at or after 15:55).

## Official long rule (5-minute signals; 1-minute fills)

All of the following are our assumptions about how to code the video's words.

1. **Confirmed swing low.** As defined above, on 5-minute RTH bars.
2. **Sweep.** After that swing low is confirmed, a later 5-minute bar trades below it (`low < swing low`) and closes back above it (`close > swing low`). The sweep is evaluated only on bars at or after the confirmation bar. The swing low being swept is the most recent confirmed swing low as of that bar (confirmed at or before the bar; pivot earlier).
3. **Structure break.** After the sweep bar, a 5-minute bar *closes* above the most recent confirmed swing high that was *formed before the sweep*. Formally: among swing highs whose pivot index is earlier than the sweep bar and whose confirm index is at or before the candidate break bar, take the one with the latest pivot. A close strictly above that swing-high price is the break. If no such swing high exists, the setup is invalid.
4. **Entry.** After the break bar's close, place a buy limit at that broken swing-high price. First touch on subsequent 1-minute bars fills. Planned fill = level + 1 tick adverse slip (2 ticks at 2x). If the fill bar opens through the limit in the trader's favor, still fill at the planned price (no favorable slippage). If the fill bar opens through the stop, or if the same 1-minute bar trades the stop at or before the limit (stop-first), skip the fill and cancel the setup. First-watch is the first 1-minute bar after the 5-minute break bar ends.
5. **Stop.** 1 tick below the sweep bar's low.
6. **Target.** 3R primary, 2R as a separate official variant, from the slipped entry. R = |entry − stop|.

Working limits: the first armed setup is worked until fill, expiry, or stop-before-fill. A later break does not replace a working limit.

## Shorts (extrapolation; exact mirror)

1. Confirmed swing high, fractal N = 3.
2. Sweep: a later bar trades above that swing high (`high > swing high`) and closes back below it (`close < swing high`). Most recent confirmed swing high as of that bar.
3. Structure break: a later bar closes below the most recent confirmed swing low formed before the sweep (latest pivot earlier than the sweep bar, already confirmed).
4. Sell limit at that broken swing-low price on first 1-minute touch; same slip and expiry rules.
5. Stop: 1 tick above the sweep bar's high.
6. Same 3R / 2R targets and risk cap.

Official two-sided trials take both directions, in clock order, subject to the two-trades-per-day cap.

## Controls (official, in the combined Bonferroni family)

**NOSWEEP — same break and retest, no sweep required (our assumption).** A structure break is a 5-minute close through the most recent already-confirmed same-direction swing (long: close above the most recent confirmed swing high; short: close below the most recent confirmed swing low), with no sweep filter. Entry is the same limit retest of the broken level on 1-minute bars, 30 five-minute-bar expiry, 3R, 11:00 is not used; the window is RTH to 15:55 as above. Stop (our assumption, because there is no sweep bar): 1 tick beyond the most recent confirmed opposite swing at the break bar (longs: 1 tick below the most recent confirmed swing low whose confirm is at or before the break bar; shorts: 1 tick above the most recent confirmed swing high). If that opposite swing does not exist, skip. If the stop is traded before the limit, cancel. Max 2 fills/day, $150 cap. This isolates the sweep.

**RND — random-entry control.** On each session, take the official `5m_SWP_3R` two-sided setups that would have produced a valid planned fill at the same slip, in clock order (up to 2). For each such setup, independently draw one uniformly random 1-minute bar with start time in [09:35, 15:54] ET from bars that are not the session's last bar, using `numpy.random.default_rng(int(hashlib.sha256(f"20261121|V3|{inst}|5m|{ISO date}|{k}".encode()).hexdigest()[:16], 16))` where k is 0 or 1 in setup order. Enter in that setup's direction at the bar's open + direction × slip, with the same stop distance and a 3R target, one position at a time (the second random trade may start only after the first has exited; if its drawn bar is during the first trade, skip that second trade, no redraw). If risk is not positive or exceeds $150, skip that draw. RND is logged and counted in N but cannot be promoted as a trading rule. If RND or NOSWEEP is as good as or better than the matched sweep trial out of sample, that sweep trial is not interpreted as having a sweep-specific edge.

## Official trial budget (frozen): 8 trials

| Trial | Instrument | Signal TF | Rule | Target | Role |
|-------|------------|-----------|------|--------|------|
| ORB5SWP_MES_5m_SWP_3R | MES | 5m (assumption) | Sweep + break + retest | 3R | Video 3 primary |
| ORB5SWP_MNQ_5m_SWP_3R | MNQ | 5m (assumption) | Sweep + break + retest | 3R | Video 3 primary |
| ORB5SWP_MES_5m_SWP_2R | MES | 5m (assumption) | Sweep + break + retest | 2R | Target variant |
| ORB5SWP_MNQ_5m_SWP_2R | MNQ | 5m (assumption) | Sweep + break + retest | 2R | Target variant |
| ORB5SWP_MES_5m_NOSWEEP_3R | MES | 5m (assumption) | Break + retest, no sweep | 3R | Sweep-off control |
| ORB5SWP_MNQ_5m_NOSWEEP_3R | MNQ | 5m (assumption) | Break + retest, no sweep | 3R | Sweep-off control |
| ORB5SWP_MES_5m_RND_3R | MES | 5m (assumption) | Random open, matched geometry | 3R | Random-entry control |
| ORB5SWP_MNQ_5m_RND_3R | MNQ | 5m (assumption) | Random open, matched geometry | 3R | Random-entry control |

**Exploratory, cannot pass, not in N=40:** `ORB5SWP_MES_1m_SWP_3R` and `ORB5SWP_MNQ_1m_SWP_3R` — the same official long/short sweep rule on 1-minute signals and 1-minute fills, 30 one-minute-bar limit expiry, 3R. Frozen before any result. Reported in a separate exploratory table.

No other official parameter is varied.

## Execution model

5-minute official trials detect swings, sweeps, and closing breaks on 5-minute bars, then arm, fill, and manage on 1-minute bars with the inherited stop-first model (stop fill on the entry bar: stop − direction × slip; later bars: worse of open and stop, plus adverse slip; targets fill at the target price). Time exit at 15:55 close − direction × slip. Exploratory 1-minute trials do detection and management entirely on 1-minute bars.

## Metrics, selection, and gates

Same metrics as Videos 1 and 2, IS and OOS, two-sided, plus descriptive long-only and short-only slices (the video showed longs). IS-only primary pick for illustrations, written to `SELECTION_FROZEN_ORB5SWP.json` before this family's OOS: among official non-RND, non-NOSWEEP trials with IS trades >= 200 and IS net $ > 0 at base costs, highest IS net $ (fallback as in the parent; label "failed IS / descriptive only" if needed). Controls cannot be the primary.

A non-RND, non-NOSWEEP Video 3 trial SURVIVES only if all inherited gates hold on the two-sided list, with bootstrap p < 0.00125. Otherwise REJECT, or MARGINAL if both periods are positive at base costs but another gate fails. NOSWEEP is booked under the same labels but cannot promote the sweep rule. Passing is not a paper or live instruction.

Descriptive comparisons (not gates): OOS expectancy of each official SWP trial versus the same-instrument NOSWEEP control and versus the same-instrument RND control. "Sweep beats control" means strictly higher OOS average $/trade.

Lucky windows and +500% illustrations follow the earlier addenda: 40-session windows with ≥10 trades, net $ > 0, and win-rate bars 50% (2R) and 40% (3R). Monte Carlo: 10,000 paths, seed 20261121, 40 OOS sessions including flats, $2,000 start, fixed 1/2/3 contracts, P(end >= $12,000), P(path equity < $500), median ending equity. Illustrations cannot promote a failed trial.

## Process

Write this file, the N=40 Bonferroni amendment, and both SHA-256 hashes before any official result for Videos 1–3 is viewed and before any Video 3 P&L is computed. Video 1 and 2 may then be finished first (IS written, selection frozen, audits, then OOS, then `RESULTS_ORB5FVG.md` and `RESULTS_ORB5FVG2.md`) using the N=40 threshold. This family's IS results go to `results_orb5swp_IS.csv`; freeze `SELECTION_FROZEN_ORB5SWP.json` before this family's OOS. After IS and before declaring OOS final, hand-check at least two IS fills: one long 5m SWP 3R (verify the fractal, the sweep close-back, the pre-sweep SH, the 1-minute limit touch, and the stop 1 tick below the sweep low) and one NOSWEEP or cancelled-by-stop-before-fill if one exists. An implementation correction after results is a versioned erratum plus rerun, not a silent fix. No rule, parameter, cost, or threshold may be changed after OOS is viewed.

Append official rows to `TRIAL_LEDGER.md` only atomically, holding `flock` on `.trial_ledger.lock`. Do not rewrite earlier ledger sections. Do not modify any `*ONH*` file.
