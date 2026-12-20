# PREREGISTRATION ADDENDUM — 5-minute opening candle + 1-minute FVG breakout, 2:1 RR (MES / MNQ)

Frozen: 2026-11-21 18:36 America/Los_Angeles, BEFORE any official, control, or exploratory trial for this addendum was computed, and before any P&L, trade list, or frequency count from this rule was viewed on the cached MES/MNQ bars. This file's SHA-256 is recorded in `PREREG_ADDENDUM_ORB5FVG.sha256` at freeze time.

Status: RESEARCH ONLY. No trading, paper alerts, or live-rule changes. Passing any trial means only eligibility for Independent Review, which still requires the researcher's separate approval. This addendum grants no trading authority and changes no live rules.

Parent study: `PREREGISTRATION.md` (sha256 `d0f891c2575dca816421309945e0f30cadd43525a1427075014d11c61f2d5b0d`). Everything not stated here is inherited unchanged: IS/OOS split (IS 2019-05-06 through 2023-12-29; OOS 2024-01-02 through last kept session, 2026-11-20), costs ($1.30 round-trip commissions and fees per contract plus 1 tick slippage per side; 2x stress = $2.60 RT and 2 ticks per side), 1-contract sizing, point values (MES $5/pt, MNQ $2/pt), tick size 0.25 both, RTH session universe and drop rules, flat-by-15:55-ET policy, conservative 1-minute fill model (stop first if both stop and target trade in the same bar), zero-edge bootstrap method (20,000 resamples, seed 20261121), and promotion-gate structure.

## Related prior work (not this study)

An earlier official family in this folder tested opening-range breakouts on 5-minute bars (`R2_*` in `PREREGISTRATION.md` / `RESULTS.md`). Those rules used a 30-minute opening range (09:30–10:00 ET), a 5-minute close beyond that range, and fixed point stops (MES 10 pts / $50, MNQ 40 pts / $80) with a 2×-stop target. Closest result: `R2_MNQ_NF` was MARGINAL (IS +$2,025, OOS +$2,146, OOS PF 1.06, bootstrap p = 0.23). Small-target OR scalps (`R7_*`) were all REJECTED after costs. This addendum is a new, separately preregistered variant: a 5-minute first-candle range, a 1-minute fair-value-gap definition of the break, and a stop at the breakout candle's wick. Seeing those earlier results does not authorize changing this file after the fact. Results will be compared to `R2_MES_NF` / `R2_MNQ_NF` descriptively; that comparison is not a promotion gate.

Overnight-high/low (`*ONH*`) work in this folder is a separate concurrent study. This addendum must not read, write, or modify any `*ONH*` file, and must use only `_ORB5FVG` suffixes for its own outputs.

## Source of the idea

A Steven Collins reel, "The One Scalping Method That Works Consistently," as described from the video and a screenshot of the 5-minute opening candle with 1-minute execution. The video's operational claims, frozen here, are:

1. The range is the 09:30 ET 5-minute candle's high and low, including wicks.
2. The break is defined by a three-candle fair value gap, not by a candle close and not by a wick alone. He says it is "not a candle closure and not just a wick."
3. Entry is at market at the close of candle 3; there is no pullback wait in the primary rule.
4. The stop is at the breakout candle's (candle 2's) wick tip.
5. The target is 2:1 risk-to-reward.

The screenshot illustrates a long on (full-size) NQ with a 2R target on the order of $1,000, which is not 1 MNQ contract. This study tests 1 MES or 1 MNQ contract only. The video shows the long setup. Shorts are an exact mirror, labeled as an extrapolation; long-only metrics are also reported for every official trial (see §8). The video gives no time-of-day window and no trade-count cap. The first-signal-per-day rule and the 11:00 ET cutoff (and its "FULL" contrast) are our assumptions, not claims from the video, and are labeled as such.

Economic prior: most retail opening-range and FVG scalping rules do not survive realistic costs on index micros. Expect most or all official trials to fail the promotion gates.

## Hypothesis

A three-candle fair value gap that breaks the first 5-minute RTH candle's range on 1-minute MES/MNQ bars, entered at market at candle 3's close, with a stop one tick beyond candle 2's wick and a 2R target, is profitable after realistic costs. Two pre-specified comparisons ask whether the FVG definition of the break adds anything: (i) the official FVG rule versus a close-based 1-minute breakout of the same 5-minute range with the same stop and 2R geometry (no FVG required); (ii) the official FVG rule versus a random-entry control that uses the same direction and the same stop/target distances.

## Data

ONLY already-cached files under `data/raw/` and `data/processed/`. The 1-minute source is `data/raw/mes_mnq_ohlcv-1m.dbn.zst` (sha256 `0187ba8115b439992688592698f6d332023259543a7a1ea878c9d9d089f0b56e`), already purchased. Official code must not instantiate a Databento historical client, call `metadata.get_cost`, import the `databento` package, or make any network request to Databento. It must not read or print the Databento API key (from the `DATABENTO_KEY` environment variable). New spend: $0. If a required cached file is missing, the test stops and reports the gap; it does not download data.

Session universe is inherited exactly from the parent study: the kept RTH sessions in `MES_5m_rth.parquet` and `MNQ_5m_rth.parquet`. No new drop rule is added. Existing processed 1-minute RTH files `MES_1m_rth.parquet` and `MNQ_1m_rth.parquet` (built earlier from the same cached DBN, same keep-dates) may be reused after confirming that their session dates match the parent 5-minute keep-set. Bar time is the bar start in America/New_York. The 09:30 5-minute opening candle is the 09:30–09:35 ET window, built from 1-minute bars with start times 09:30, 09:31, 09:32, 09:33, and 09:34 (left-labeled, left-closed). High and low of that window include wicks (max high, min low). If fewer than 4 of those 5 one-minute bars are present, the session is skipped (no trade, session still in the daily P&L as a flat day).

## Opening range

For each kept session and instrument:

- Opening range high (ORH) = maximum 1-minute high among bars with start time in [09:30, 09:35) ET.
- Opening range low (ORL) = minimum 1-minute low among those bars.

Wicks are included by construction. No close, body, or midpoint is used to define the range.

## Primary signal: FVG-defined break (not a close)

Signals are evaluated only on 1-minute bars. Let the three consecutive 1-minute bars be candle1 (index i−1), candle2 (index i, the breakout candle), and candle3 (index i+1). Candle2's start time must be >= 09:35 ET. Candle1 may be the 09:34 bar (last bar of the opening range).

**Long (as in the video):**

1. candle1.high <= ORH (candle 1 is at or below the range high; it is still inside the range).
2. candle2.high > ORH (candle 2 trades through the range high; its close may be inside or outside the range). Do **not** require candle2 to close above ORH.
3. candle3.low > candle1.high (a bullish 3-candle fair value gap).

**Short (exact mirror; not shown in the video; labeled an extrapolation):**

1. candle1.low >= ORL (candle 1 is at or above the range low).
2. candle2.low < ORL (candle 2 trades through the range low; close may be inside or outside).
3. candle3.high < candle1.low (a bearish 3-candle fair value gap).

**Interpretive condition, frozen here, required to make "the break is the FVG itself, not just a wick" operational:** the displacement gap must clear the range, not merely sit inside it after a wick poke.

- Longs: candle3.low > ORH.
- Shorts: candle3.high < ORL.

A one-tick gap counts (strict inequality). Equal prices are not a gap. No volume condition. No other candle-shape filter. Official two-sided trials take the first valid signal of either direction in clock time (at most one trade per session per trial; this cap is our assumption). If long and short conditions cannot both be true on the same candle2, no conflict arises; if a later opposite signal appears after an earlier valid one, it is ignored.

The FVG is known only at candle3's close. There is no lookahead.

## Entry variants

**(a) Market, primary (video):** enter at market at candle3's close. Planned fill = candle3.close + direction × slip, where slip is 1 tick (0.25 pts) at base costs and 2 ticks at 2x stress. This is a documented departure from the parent study's "signal on close, fill at next open" convention; it follows the video. Position management (stop/target/time) begins on the next 1-minute bar. Candle3 itself cannot stop or target the trade after a close fill, because that bar is already finished.

**(b) Limit pullback, variant only (not the video primary):** after candle3 closes, place a limit at the FVG's near edge (longs: candle3.low; shorts: candle3.high). First touch of that level on a subsequent 1-minute bar fills. Fill price = limit level + direction × slip. If the fill bar opens through the limit in the trader's favor, still fill at that planned price (no favorable slippage). If the fill bar opens through the stop, skip the fill and consume the setup. The working order expires at the earlier of 30 one-minute bars after the first watch bar (the bar after candle3) or the trial's entry cutoff (11:00 ET on `1100` trials; 15:50 ET on `FULL` trials). If unfilled, that setup is consumed; a later FVG in the same session may still be used only if no prior setup was filled and the one-trade cap has not been met — actually, because the first valid *signal* is armed, a working limit consumes the day's slot even if it expires unfilled. Frozen: the first valid FVG of the day arms the only order of the day; if the limit expires unfilled, the session is flat (no second hunt).

## Stops, targets, risk cap

- **BO stop (video, default):** longs at candle2.low − 1 tick; shorts at candle2.high + 1 tick (one tick beyond the wick tip).
- **C1 stop (variant):** longs at candle1.low − 1 tick; shorts at candle1.high + 1 tick.
- **Risk cap:** skip the fill (and, for market entries, continue to the next later valid signal in the window; for limits, the armed setup is consumed as above) if risk is not positive or if risk exceeds $150 per contract. Risk is measured from the slipped planned entry to the planned stop, times the point value.
- **Targets, from the slipped entry, as separate official trials:** 1R, 2R (primary), 3R, where R = |planned entry − planned stop|.
- A trial that fails the risk cap on a market signal does not consume the day; the next later valid FVG in the same window may be used (first *valid* signal).

## Windows and trade cap (our assumptions, not in the video)

The video does not state a time window or a trade cap. Frozen assumptions:

- One official fill per instrument per session (first valid signal).
- **`1100` trials:** candle3 start time must be < 11:00 ET. No new market or limit fill on a bar whose start time is >= 11:00 ET. Last allowed market fill is at the 10:59 bar's close (candle3 start 10:59). Last allowed limit fill bar starts at 10:59.
- **`FULL` trials:** no 11:00 cutoff. Last market fill: candle3 start time < 15:55 ET (the 15:54 bar close is allowed). Last limit fill bar start is 15:50 ET. All trials flatten any open position at the 15:55 ET bar close minus (plus) 1 tick for longs (shorts). If that bar is missing, use the session's last 1-minute bar.

## Controls (official, in the Bonferroni family)

**CLS — close-based 1-minute breakout, no FVG required.** After 09:35 ET, the first 1-minute bar that *closes* beyond the range (close > ORH long, close < ORL short) is the signal. Entry at the next bar's open + direction × slip (inherited next-open convention, because this control is not the video's close-of-candle3 rule). Stop at that breakout bar's wick ± 1 tick (same BO convention). Target 2R. Same risk cap, one trade per day, and the trial's 11:00 or FULL window. This asks whether the FVG definition of the break beats a plain close breakout.

**RND — random-entry control.** On each session in which the primary FVG rule (`MKT_BO_2R_1100`, two-sided) produces a valid planned setup (direction D, stop distance R in points from that setup's planned slipped close entry and BO stop), draw one uniformly random 1-minute bar with start time in [09:35, 10:59] ET using a deterministic per-session RNG: `numpy.random.default_rng(int(hashlib.sha256(f"20261121|{inst}|{ISO date}".encode()).hexdigest()[:16], 16))`. Enter in direction D at that bar's open + D × slip, with the same stop distance R and a 2R target. If that planned risk is not positive or exceeds $150, or if the bar is the last bar of the session, skip the session (no redraw). RND uses only the primary setup's direction and geometry, not its fill time or P&L. RND is logged and Bonferroni-counted but is not eligible for Independent Review as a trading rule. If a random control is as good as or better than its matched FVG trial out of sample, that FVG trial is not interpreted as having an FVG-specific edge even if other gates look favorable.

## Official trial budget (frozen): 20 trials

N = 20. Bonferroni threshold: 0.05/20 = 0.0025. Every trial is logged, including failures. No trial may be dropped because it looks poor. Long-only slices are not additional official trials and are not in this N.

| Trial | Instrument | Entry | Stop | Target | Window | Role |
|-------|------------|-------|------|--------|--------|------|
| ORB5FVG_MES_MKT_BO_2R_1100 | MES | FVG market at c3 close | BO | 2R | 11:00 (assumption) | Primary video rule |
| ORB5FVG_MNQ_MKT_BO_2R_1100 | MNQ | FVG market at c3 close | BO | 2R | 11:00 (assumption) | Primary video rule |
| ORB5FVG_MES_MKT_BO_1R_1100 | MES | FVG market at c3 close | BO | 1R | 11:00 | Target variant |
| ORB5FVG_MNQ_MKT_BO_1R_1100 | MNQ | FVG market at c3 close | BO | 1R | 11:00 | Target variant |
| ORB5FVG_MES_MKT_BO_3R_1100 | MES | FVG market at c3 close | BO | 3R | 11:00 | Target variant |
| ORB5FVG_MNQ_MKT_BO_3R_1100 | MNQ | FVG market at c3 close | BO | 3R | 11:00 | Target variant |
| ORB5FVG_MES_LMT_BO_2R_1100 | MES | FVG limit pullback | BO | 2R | 11:00 | Pullback variant |
| ORB5FVG_MNQ_LMT_BO_2R_1100 | MNQ | FVG limit pullback | BO | 2R | 11:00 | Pullback variant |
| ORB5FVG_MES_MKT_C1_2R_1100 | MES | FVG market at c3 close | C1 | 2R | 11:00 | Stop variant |
| ORB5FVG_MNQ_MKT_C1_2R_1100 | MNQ | FVG market at c3 close | C1 | 2R | 11:00 | Stop variant |
| ORB5FVG_MES_MKT_BO_2R_FULL | MES | FVG market at c3 close | BO | 2R | no 11:00 cutoff | Window assumption contrast |
| ORB5FVG_MNQ_MKT_BO_2R_FULL | MNQ | FVG market at c3 close | BO | 2R | no 11:00 cutoff | Window assumption contrast |
| ORB5FVG_MES_LMT_BO_2R_FULL | MES | FVG limit pullback | BO | 2R | no 11:00 cutoff | Pullback + full window |
| ORB5FVG_MNQ_LMT_BO_2R_FULL | MNQ | FVG limit pullback | BO | 2R | no 11:00 cutoff | Pullback + full window |
| ORB5FVG_MES_CLS_BO_2R_1100 | MES | Close breakout, next open | BO | 2R | 11:00 | Close-based control |
| ORB5FVG_MNQ_CLS_BO_2R_1100 | MNQ | Close breakout, next open | BO | 2R | 11:00 | Close-based control |
| ORB5FVG_MES_CLS_BO_2R_FULL | MES | Close breakout, next open | BO | 2R | no 11:00 cutoff | Close-based control |
| ORB5FVG_MNQ_CLS_BO_2R_FULL | MNQ | Close breakout, next open | BO | 2R | no 11:00 cutoff | Close-based control |
| ORB5FVG_MES_RND_BO_2R_1100 | MES | Random open, matched FVG geometry | BO dist. | 2R | 11:00 | Random-entry control |
| ORB5FVG_MNQ_RND_BO_2R_1100 | MNQ | Random open, matched FVG geometry | BO dist. | 2R | 11:00 | Random-entry control |

No other official parameter is varied. Any later cut (for example a different FVG definition, a close-required FVG, or a retuned window) is exploratory, must be labeled as such, and cannot pass.

## Execution model (1-minute, conservative)

Inherited stop-first rule: after a fill, on each subsequent 1-minute bar (and on the fill bar itself for limit and close-control entries):

- Stop is hit if long `low <= stop` or short `high >= stop`.
- Target is hit if long `high >= target` or short `low <= target`.
- If both are hit in the same 1-minute bar, the stop is assumed first.
- Stop fill on the entry bar: `stop − direction × slip` (no worse-open adjustment).
- Stop fill on a later bar: `min(open, stop) − slip` for longs, `max(open, stop) + slip` for shorts.
- Target fills at the target price (no favorable slippage).
- Time exit at the 15:55 close − direction × slip.

For primary market entries at candle3's close, the entry bar for stop/target checks is the next 1-minute bar, which uses the later-bar stop fill rule (worse of open and stop, plus adverse slip) if that next bar trades the stop.

## Metrics, selection, and gates

Report for every official trial, IS and OOS, two-sided: trades, win rate, average win, average loss, profit factor, net $ at base and 2x costs, average $/trade, t-statistic of the mean trade, max drawdown $ on cumulative session P&L including flat days. Also report the same metrics on the long-only slice of that trial (dir = +1). The long-only slice is descriptive, is not a separate official trial, is not given its own Bonferroni slot, and cannot pass or promote a long-only rule by itself.

Zero-edge bootstrap: inherited, one-sided, on OOS two-sided net $ per trade at base costs. p = 1 if the mean is <= 0. Otherwise p = (1 + count of resampled means of the de-meaned series that are >= the observed mean) / (20000 + 1), seed 20261121. A trial beats the zero-edge null only if p < 0.0025.

IS-only primary pick for $2,000 / +500% illustrations, written to `SELECTION_FROZEN_ORB5FVG.json` before OOS runs: among official non-RND trials with IS trades >= 200 and IS net $ > 0 at base costs, pick the highest IS net $. If none, fall back as in the parent study and label illustrations "failed IS / descriptive only." RND trials cannot be the primary.

A non-RND trial SURVIVES (eligible for Independent Review only) if and only if all of the following hold on the two-sided trade list:

1. IS net $ > 0 at base costs and at 2x stress.
2. OOS net $ > 0 at base costs and at 2x stress.
3. OOS profit factor > 1.2 at base costs.
4. OOS trades >= 200.
5. OOS zero-edge bootstrap p < 0.0025.

Otherwise REJECT, or MARGINAL if net $ is positive in both periods at base costs but another gate fails. RND cannot SURVIVE as a trading rule. Passing is not a paper or live instruction.

Descriptive comparisons (not gates): OOS expectancy of each FVG `MKT_BO_2R_*` or `LMT_BO_2R_*` trial versus the same-instrument, same-window CLS control, and versus the same-instrument RND control. "FVG beats control" means strictly higher OOS average $/trade.

## Lucky windows and +500% illustrations

For every official trial, on the two-sided base-cost trade list, including flat days in the daily series:

- Lucky rolling 40-session windows: a window "looks great" if it has at least 10 trades, net $ > 0, and win rate at or above the pre-set bar. Bars, frozen: 1R trials 60%; 2R trials 50%; 3R trials 40%. Report the share of all 40-session windows and the share of windows with at least 10 trades, for the full sample and for OOS. Primary reporting sample is the full IS+OOS window share.
- Monte Carlo: 10,000 paths, seed 20261121, 40 sessions drawn with replacement from that trial's OOS daily net P&L (including flat days), start $2,000, fixed 1, 2, and 3 contracts (daily P&L scaled by contract count). Report P(end equity >= $12,000), P(equity < $500) if intra-path equity is marked after each session (ruin stops the path), and the median 40-session ending equity. These illustrations cannot promote a failed trial.

## Process

Write this file and its SHA-256 before any official, control, or exploratory P&L for this addendum is computed. Verify the processed 1-minute session dates against the parent 5-minute keep-set and record that check in `DATA_CHECKS_ORB5FVG.md` (coverage only; no trade P&L). Write IS results to `results_orb5fvg_IS.csv` and freeze `SELECTION_FROZEN_ORB5FVG.json` before the OOS loop. After IS and before declaring OOS final, hand-check at least two IS fills against 1-minute bars: one primary FVG market long (verify OR wicks, the three FVG conditions including the clearance condition, fill at candle3 close ± 1 tick, and stop at candle2's low − 1 tick) and one limit or close-control fill if one exists. An implementation correction after results is a versioned erratum plus rerun, not a silent fix. No rule, parameter, cost, or threshold may be changed after OOS is viewed.

Append official rows to `TRIAL_LEDGER.md` only atomically, holding `flock` on `.trial_ledger.lock`. Do not rewrite earlier ledger sections. Do not modify any `*ONH*` file. Output suffixes use `_ORB5FVG`. Code must not import `databento` or read the API key.

If this specification is later found to differ from the video in a material way, the correction is a dated, separately hashed amendment written before any rerun. This file is not edited silently after its hash is recorded.
