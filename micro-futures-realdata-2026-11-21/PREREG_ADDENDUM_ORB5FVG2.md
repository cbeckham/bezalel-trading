# PREREGISTRATION ADDENDUM — Video 2: FVG retest + engulfing (MES / MNQ)

Frozen: 2026-11-21 18:42 America/Los_Angeles, BEFORE any official, control, or exploratory trial for this Video 2 family was computed, and before any P&L, trade list, or frequency count from this rule was viewed on the cached MES/MNQ bars. Also before any Video 1 official P&L was viewed. This file's SHA-256 is recorded in `PREREG_ADDENDUM_ORB5FVG2.sha256` at freeze time.

Status: RESEARCH ONLY. No trading, paper alerts, or live-rule changes. Passing any trial means only eligibility for Independent Review, which still requires the researcher's separate approval. This addendum grants no trading authority and changes no live rules.

Parent study: `PREREGISTRATION.md` (sha256 `d0f891c2575dca816421309945e0f30cadd43525a1427075014d11c61f2d5b0d`). Video 1 companion: `PREREG_ADDENDUM_ORB5FVG.md` (sha256 `47035398a4ca44dbb3a7d41923349b62b12f60414a27afbe6e5c1e81302d78b1`). Combined multiplicity: `PREREG_AMENDMENT_ORB5FVG_BONFERRONI.md`. Everything not stated here is inherited from the parent and from Video 1: IS/OOS split, costs ($1.30 RT + 1 tick / side; 2x = $2.60 and 2 ticks), 1-contract sizing, point values, ticks, RTH session universe and drop rules, flat-by-15:55-ET, conservative 1-minute stop-first fills, bootstrap method (20,000, seed 20261121), and $0 new Databento spend. Code must not import `databento` or read the Databento API key (from the `DATABENTO_KEY` environment variable).

Do not read, write, or modify any `*ONH*` file. This family's outputs use the `_ORB5FVG2` suffix. Results are reported separately under the heading "Video 2: FVG retest + engulfing."

## Source of the idea

A second reel (described as a "GROUP LINK IN BIO" video). The range and the break are the same as Video 1's primary. The entry is not Video 1's market-at-candle3-close. After the FVG through the opening-candle level forms, the video waits for a retrace into the FVG and then an engulfing candle in the breakout direction, enters at the engulfing close, stops at the wick of the candle before the breakout candle, and targets 3R. The video shows a short; both directions are official, with the long an exact mirror. Economic prior: expect most or all official trials to fail the promotion gates after realistic costs.

## Hypothesis

After a Video 1 primary FVG-defined break of the 09:30 ET 5-minute candle (wicks included), a retrace into the FVG followed by a next-bar engulfing candle in the breakout direction, entered at that engulfing close, with a stop one tick beyond FVG candle 1's extreme wick and a 3R target, is profitable after costs on MES and MNQ. Two pre-specified comparisons ask whether the engulfing trigger adds anything: (i) the official engulfing rule versus the same retest entry with no engulfing requirement; (ii) the official rule versus a random-entry control with the same direction and stop/target distances.

## Opening range and FVG (identical to Video 1 primary)

The opening range is the 09:30–09:35 ET 5-minute candle's high and low, including wicks, from 1-minute bars with start times 09:30–09:34, requiring at least 4 of those 5 bars. The FVG-defined break, including the clearance condition, is exactly Video 1's primary (not a close, not a wick alone):

- Long: candle1.high <= ORH; candle2.high > ORH (close may be inside); candle3.low > candle1.high; and candle3.low > ORH.
- Short: candle1.low >= ORL; candle2.low < ORL (close may be inside); candle3.high < candle1.low; and candle3.high < ORL.

Three bars must be clock-consecutive (exactly one minute apart). Candle2 start >= 09:35 ET. The FVG is known at candle3's close. The FVG zone (the gap) is the closed price interval between candle1's relevant wick and candle3's relevant wick:

- Long: [candle1.high, candle3.low].
- Short: [candle3.high, candle1.low].

## After the FVG: retest, invalidation, and engulfing

The first FVG of the session, in clock time (either direction), is the only setup of the day. If it invalidates, times out, or fails the risk cap at the trigger, the session is flat (no second hunt).

Watch starts on the 1-minute bar after candle3. The stop level used for invalidation and for the eventual trade is the Video 2 stop: longs at candle1.low − 1 tick; shorts at candle1.high + 1 tick (extreme wick of the candle before the breakout candle).

**Invalidation:** if any 1-minute bar from the first watch bar through the candidate trigger bar, inclusive, trades the stop level (long `low <= stop`, short `high >= stop`), the setup is invalid. No fill.

**(a) Retest candle:** a 1-minute bar whose range intersects the FVG zone, i.e. not entirely above or entirely below the gap. Formally, `bar.low <= gap_high` and `bar.high >= gap_low`. The first possible retest is the bar after candle3.

**(b) Trigger — engulfing of the immediately prior candle.** Let the candidate trigger bar be index j and the immediately prior bar be j−1. Bar j−1 must itself have been a retest candle (its range intersected the gap). Multi-candle retraces are allowed: only the immediately prior bar must have touched the gap; earlier gap-touches are not required to be engulfed.

**Primary engulfing (ENGW, full range including wicks), as stated for a short and mirrored for a long:**

- Short: trigger.close < retest.low and trigger.open >= retest.high (the body covers the retest candle's full range including wicks).
- Long: trigger.close > retest.high and trigger.open <= retest.low.

**Variant engulfing (ENGB, body only):** the trigger body covers the retest body, and the trigger is in the breakout direction.

- Let body_lo, body_hi be min(open, close), max(open, close).
- Short: trigger.close < trigger.open, and trigger body_lo <= retest body_lo, and trigger body_hi >= retest body_hi.
- Long: trigger.close > trigger.open, and trigger body_lo <= retest body_lo, and trigger body_hi >= retest body_hi.

**(c) Entry (official engulfing trials):** at market at the engulfing candle's close. Planned fill = close + direction × slip (1 tick base, 2 ticks at 2x). Management begins on the next 1-minute bar, same close-fill convention as Video 1 primary. The trigger bar cannot stop or target the trade after a close fill, except that if that same trigger bar already traded the stop, the setup was invalidated and there is no fill.

**(d) Stop:** candle1 wick ± 1 tick, as above.

**(e) Target:** 3R primary, 2R as a separate official variant, measured from the slipped entry to the stop. R = |entry − stop|.

**(f) Risk cap:** skip the fill and consume the day's setup if risk is not positive or exceeds $150 per contract, using the slipped entry and the planned stop.

## Windows and trade cap

One official fill per instrument per session. The 11:00 ET cutoff is the Video 2 primary window: the trigger bar's start time must be < 11:00 ET (last official engulfing close is the 10:59 bar). The 15:55 / `FULL` variant is our assumption, not a claim from the video: trigger start time < 15:55 ET (the 15:54 close is allowed). All trials flatten at the 15:55 close ± 1 tick as in the parent study.

## Controls (official, in the combined Bonferroni family)

**NOENG — same retest entry, no engulfing requirement.** After the first FVG of the day, on the first retest candle whose range intersects the gap, provided the stop has not been traded on any bar from first watch through that retest bar inclusive, enter at market at that retest candle's close + direction × slip. Same C1 stop, 3R target, $150 cap, 11:00 window, one setup per day. If the retest close fill fails the risk cap, the day is consumed. This isolates the engulfing trigger.

**RND — random-entry control.** On each session in which the primary Video 2 trial (`ENGW_C1_3R_1100`, two-sided) produces a valid planned fill at the same slip, draw one uniformly random 1-minute bar with start time in [09:35, 10:59] ET using `numpy.random.default_rng(int(hashlib.sha256(f"20261121|V2|{inst}|{ISO date}".encode()).hexdigest()[:16], 16))` (the `V2` tag keeps this stream distinct from Video 1 RND). Enter in the primary's direction at that bar's open + direction × slip, with the same stop distance (points) and a 3R target. If risk is not positive or exceeds $150, or the bar is the session's last bar, skip (no redraw). RND is logged and counted in N but cannot be promoted as a trading rule. If RND or NOENG is as good as or better than the matched engulfing trial out of sample, that engulfing trial is not interpreted as having an engulfing-specific edge.

## Official trial budget (frozen): 12 trials

These 12 plus Video 1's 20 are the combined official program, N = 32, threshold 0.05/32 = 0.0015625 (see the Bonferroni amendment). Every trial is logged. No trial may be dropped because it looks poor. Directional slices are descriptive and cannot pass on their own.

| Trial | Instrument | Trigger | Target | Window | Role |
|-------|------------|---------|--------|--------|------|
| ORB5FVG2_MES_ENGW_C1_3R_1100 | MES | Full-range engulfing | 3R | 11:00 (primary) | Video 2 primary |
| ORB5FVG2_MNQ_ENGW_C1_3R_1100 | MNQ | Full-range engulfing | 3R | 11:00 (primary) | Video 2 primary |
| ORB5FVG2_MES_ENGW_C1_2R_1100 | MES | Full-range engulfing | 2R | 11:00 | Target variant |
| ORB5FVG2_MNQ_ENGW_C1_2R_1100 | MNQ | Full-range engulfing | 2R | 11:00 | Target variant |
| ORB5FVG2_MES_ENGB_C1_3R_1100 | MES | Body-only engulfing | 3R | 11:00 | Engulfing variant |
| ORB5FVG2_MNQ_ENGB_C1_3R_1100 | MNQ | Body-only engulfing | 3R | 11:00 | Engulfing variant |
| ORB5FVG2_MES_ENGW_C1_3R_FULL | MES | Full-range engulfing | 3R | to 15:55 (our assumption) | Window variant |
| ORB5FVG2_MNQ_ENGW_C1_3R_FULL | MNQ | Full-range engulfing | 3R | to 15:55 (our assumption) | Window variant |
| ORB5FVG2_MES_NOENG_C1_3R_1100 | MES | Retest close, no engulf | 3R | 11:00 | Retest-only control |
| ORB5FVG2_MNQ_NOENG_C1_3R_1100 | MNQ | Retest close, no engulf | 3R | 11:00 | Retest-only control |
| ORB5FVG2_MES_RND_C1_3R_1100 | MES | Random open, matched geometry | 3R | 11:00 | Random-entry control |
| ORB5FVG2_MNQ_RND_C1_3R_1100 | MNQ | Random open, matched geometry | 3R | 11:00 | Random-entry control |

No other official parameter is varied. Any later cut is exploratory, must be labeled as such, and cannot pass.

## Execution model

Inherited 1-minute stop-first model, same later-bar and entry-bar stop fills as Video 1, and the same close-entry convention (management starts on the next bar). Time exit at 15:55 close − direction × slip.

## Metrics, selection, and gates

Same metrics as Video 1, IS and OOS, two-sided. Also report long-only and short-only slices as descriptive (the video showed a short). IS-only primary pick for illustrations, written to `SELECTION_FROZEN_ORB5FVG2.json` before this family's OOS: among official non-RND, non-NOENG trials with IS trades >= 200 and IS net $ > 0 at base costs, highest IS net $ (fallback as in the parent; label "failed IS / descriptive only" if needed). Controls cannot be the primary.

A non-RND Video 2 trial SURVIVES only if all inherited gates hold on the two-sided list, with bootstrap p < 0.0015625. Otherwise REJECT, or MARGINAL if both periods are positive at base costs but another gate fails. NOENG is booked under the same labels but cannot promote the engulfing rule. Passing is not a paper or live instruction.

Descriptive comparisons (not gates): OOS expectancy of each ENGW/ENGB trial versus the same-instrument NOENG control and versus the same-instrument RND control. "Engulfing beats control" means strictly higher OOS average $/trade.

Lucky windows and +500% illustrations follow Video 1: 40-session windows with ≥10 trades, net $ > 0, and win-rate bars 60% (1R, none in this family), 50% (2R), 40% (3R). Monte Carlo: 10,000 paths, seed 20261121, 40 OOS sessions including flats, $2,000 start, fixed 1/2/3 contracts, P(end >= $12,000), P(path equity < $500), median ending equity. Illustrations cannot promote a failed trial.

## Process

Write this file, the Bonferroni amendment, and both SHA-256 hashes before any official P&L for Video 1 or Video 2 is computed. Write this family's IS results to `results_orb5fvg2_IS.csv` and freeze `SELECTION_FROZEN_ORB5FVG2.json` before this family's OOS loop. After IS and before declaring OOS final, hand-check at least two IS fills: one short ENGW (verify the FVG, the retest intersection, full-range engulfing, close fill, C1 stop, and that the stop was not traded earlier) and one NOENG or invalidation/timeout if one exists. An implementation correction after results is a versioned erratum plus rerun, not a silent fix. No rule, parameter, cost, or threshold may be changed after OOS is viewed.

Append official rows to `TRIAL_LEDGER.md` only atomically, holding `flock` on `.trial_ledger.lock`. Do not rewrite earlier ledger sections. Do not modify any `*ONH*` file.
