# PREREGISTRATION ADDENDUM — Video 4: order block + FVG limit entry (MES / MNQ)

Frozen: 2026-11-21 18:54 America/Los_Angeles, BEFORE any official, control, or exploratory trial for this Video 4 family was computed, and before any P&L from this rule was viewed on the cached MES/MNQ bars. Also before any Video 1–3 official OOS result was viewed. This file's SHA-256 is recorded in `PREREG_ADDENDUM_ORB5OB.sha256` at freeze time.

Status: RESEARCH ONLY. No trading, paper alerts, or live-rule changes. Passing any trial means only eligibility for Independent Review, which still requires the researcher's separate approval. This addendum grants no trading authority and changes no live rules.

Parent study: `PREREGISTRATION.md` (sha256 `d0f891c2575dca816421309945e0f30cadd43525a1427075014d11c61f2d5b0d`). Companions: Video 1–3 addenda and prior Bonferroni amendments. Combined multiplicity for promotion is N = 46, threshold 0.05/46, per `PREREG_AMENDMENT_ORB5_BONFERRONI_N46.md`. Inherited: IS/OOS split, costs ($1.30 RT + 1 tick/side; 2x = $2.60 and 2 ticks), 1-contract sizing, point values, ticks, RTH session universe and drop rules, flat-by-15:55-ET, conservative 1-minute stop-first fills, bootstrap method (20,000, seed 20261121), and $0 new Databento spend. Code must not import `databento` or read the Databento API key (from the `DATABENTO_KEY` environment variable).

Do not read, write, or modify any `*ONH*` file. This family's outputs use the `_ORB5OB` suffix. Results are reported separately under the heading "Video 4: order block + FVG limit entry."

## Source of the idea, and an important labeling rule

A fourth video describes a long as an order block plus a fair value gap, then a limit entry on the retrace into the gap. The video gives no timeframe, session, instrument, or stop. **Every operational choice in this file that the video did not state is OUR assumption and must be labeled as such in the write-up.** The video shows the long idea; shorts are an exact mirror, labeled as an extrapolation. Long-only metrics are reported for every official trial as a descriptive slice that cannot promote a long-only rule. Economic prior: expect most or all official trials to fail the promotion gates after realistic costs.

## Hypothesis

On MES/MNQ during RTH, a three-candle FVG that is immediately preceded by a three-candle order block, entered with a limit at the FVG's near edge on the first retrace, with a stop one tick beyond the order block and a target at a confirmed swing at least 1R away, is profitable after realistic costs. A pre-specified comparison asks whether the order-block requirement adds anything: the official rule versus the same FVG limit entry without the order-block filter.

## Assumptions (all ours unless noted)

- Universe and session: same kept RTH sessions as the parent study. Trade only 09:30–15:55 ET. Flat at the 15:55 bar close ± 1 tick. No overnight holds. No overnight bars are used to form swings or blocks.
- Instruments: 1 MES or 1 MNQ contract.
- Primary signal timeframe: 5-minute bars. Official 5-minute trials detect the FVG, order block, and swings on 5-minute bars, then arm, fill, and manage on 1-minute bars. A 1-minute signal timeframe is a pre-specified exploratory robustness check only: it is run and reported, cannot pass, and is not in N = 46, because the official budget is capped at 6 trials.
- At most 2 fills per instrument per session, one position at a time. After an exit, a later setup may fill if the cap has not been reached.
- $150 maximum risk per contract, from the slipped planned entry to the planned stop. If risk is not positive or exceeds $150, skip that fill and cancel that setup; a later setup may still be used.
- Limit expiry: 30 signal-timeframe bars after the first watch bar (official 5-minute: 150 minutes; exploratory 1-minute: 30 minutes), or earlier if the stop is traded before the limit is touched, or at 15:55 ET (no new fill on a bar starting at or after 15:55).
- Swing definition, for the swing-high/low target only: fractal pivot with N = 3 bars on each side, identical to Video 3 (strict vs all six neighbors, known only at confirm bar p+3).

## Official long rule (5-minute signals; 1-minute fills)

Let candle1, candle2, and candle3 be three clock-consecutive signal-timeframe bars (exactly one bar-length apart). The FVG is known only at candle3's close.

1. **Bullish FVG (from the video):** candle1.high < candle3.low. Candle2 is the displacement (the middle candle). No close-beyond-a-level and no opening-range filter are required in this family.
2. **Bullish order block (our reading of "3 consecutive down-close candles ending at candle1 or just before it").** The three consecutive down-close candles (close < open) immediately precede candle1, i.e. the bars at candle1−3, candle1−2, and candle1−1. We use "just before," not "ending at candle1," because if candle1 were inside the block, the next containment condition would be automatic. This choice is our assumption. The order block's range is the max high and min low of those three bars.
3. **Containment (from the video, applied to that block):** the FVG top (candle1.high) lies inside the order block's high–low range, including the edges: `OB_low <= candle1.high <= OB_high`.
4. **Entry (from the video):** after candle3 closes, a buy limit at the FVG top (candle1.high) on the first retrace. First-watch is the first 1-minute bar after the 5-minute candle3 bar ends. Planned fill = level + 1 tick adverse slip (2 ticks at 2x). If the fill bar opens through the limit in the trader's favor, still fill at the planned price. If the fill bar opens through the stop, or the same 1-minute bar trades the stop at or before the limit (stop-first), skip the fill and cancel the setup.
5. **Stop (not given in the video; our assumption, official default):** 1 tick below the order block's low. A variant stop 1 tick below candle1's low is pre-specified exploratory only (cannot pass, not in N).
6. **Target, official primary (our assumption):** the most recent confirmed swing high, known at candle3's close, whose price is strictly above the planned slipped entry and at least 1R away, where R = |planned entry − planned stop|. If the most recent confirmed swing high above the entry is closer than 1R, or if no confirmed swing high is above the entry, skip the setup (do not walk back to an older swing). Target price is exactly that swing-high price.
7. **Target variant, official (our assumption):** a fixed 2R from the slipped entry. No swing requirement.

Working limits: the first armed setup is worked until fill, expiry, or stop-before-fill. A later FVG does not replace a working limit. After a setup is consumed, a later valid FVG may be used, up to two fills.

## Shorts (extrapolation; exact mirror)

1. Bearish FVG: candle1.low > candle3.high; candle2 is the middle displacement candle.
2. Bearish order block: three consecutive up-close candles (close > open) immediately before candle1. OB range = those three bars' max high and min low.
3. FVG bottom (candle1.low) lies inside the OB range.
4. Sell limit at candle1.low on the first retrace; same slip and expiry.
5. Official stop: 1 tick above the order block's high. Exploratory variant: 1 tick above candle1's high.
6. Primary target: the most recent confirmed swing low below the planned entry that is at least 1R away; otherwise skip. 2R variant: fixed 2R, no swing requirement.

Official two-sided trials take both directions, in clock order, subject to the two-trades-per-day cap.

## Control (official, in the combined Bonferroni family)

**NOOB — same FVG limit entry, no order-block requirement.** A valid three-candle FVG as above, with no down-close/up-close block and no containment filter. Entry is the same limit at the FVG near edge (longs: candle1.high; shorts: candle1.low). Stop, because there is no block: 1 tick beyond candle1's far wick (longs: candle1.low − 1 tick; shorts: candle1.high + 1 tick). Target: the official swing rule (≥1R), same expiry, caps, and 1-minute fills. This isolates the order-block filter. NOOB is logged and counted in N but cannot promote the order-block rule. If NOOB is as good as or better than the matched official swing-target trial out of sample, that official trial is not interpreted as having an order-block-specific edge.

## Official trial budget (frozen): 6 trials

| Trial | Instrument | Signal TF | Rule | Stop | Target | Role |
|-------|------------|-----------|------|------|--------|------|
| ORB5OB_MES_5m_OB_SWING | MES | 5m (assumption) | OB + FVG limit | OB low/high ± 1 tick | swing ≥1R | Video 4 primary |
| ORB5OB_MNQ_5m_OB_SWING | MNQ | 5m (assumption) | OB + FVG limit | OB low/high ± 1 tick | swing ≥1R | Video 4 primary |
| ORB5OB_MES_5m_OB_2R | MES | 5m (assumption) | OB + FVG limit | OB low/high ± 1 tick | fixed 2R | Target variant |
| ORB5OB_MNQ_5m_OB_2R | MNQ | 5m (assumption) | OB + FVG limit | OB low/high ± 1 tick | fixed 2R | Target variant |
| ORB5OB_MES_5m_NOOB_SWING | MES | 5m (assumption) | FVG limit, no OB | candle1 wick ± 1 tick | swing ≥1R | No-OB control |
| ORB5OB_MNQ_5m_NOOB_SWING | MNQ | 5m (assumption) | FVG limit, no OB | candle1 wick ± 1 tick | swing ≥1R | No-OB control |

**Exploratory, cannot pass, not in N=46:**

- `ORB5OB_MES_5m_OB_C1_SWING` and `ORB5OB_MNQ_5m_OB_C1_SWING` — official OB+FVG swing-target rule, but stop 1 tick beyond candle1's far wick rather than the order-block extreme.
- `ORB5OB_MES_1m_OB_SWING` and `ORB5OB_MNQ_1m_OB_SWING` — the official primary rule on 1-minute signals and 1-minute fills, 30 one-minute-bar expiry.

These exploratory trials are frozen before any result. They are reported in a separate exploratory table.

No other official parameter is varied.

## Execution model

Inherited 1-minute stop-first model (entry-bar and later-bar stop fills as in the parent study; targets fill at the target price). Time exit at 15:55 close − direction × slip. Official 5-minute trials fill and manage on 1-minute bars after the 5-minute candle3 close.

## Metrics, selection, and gates

Same metrics as Videos 1–3, IS and OOS, two-sided, plus descriptive long-only and short-only slices. IS-only primary pick for illustrations, written to `SELECTION_FROZEN_ORB5OB.json` before this family's OOS: among official non-NOOB trials with IS trades >= 200 and IS net $ > 0 at base costs, highest IS net $ (fallback as in the parent; label "failed IS / descriptive only" if needed). Controls cannot be the primary.

A non-NOOB Video 4 trial SURVIVES only if all inherited gates hold on the two-sided list, with bootstrap p < 0.05/46. Otherwise REJECT, or MARGINAL if both periods are positive at base costs but another gate fails. NOOB is booked under the same labels but cannot promote the order-block rule. Passing is not a paper or live instruction.

Descriptive comparisons (not gates): OOS expectancy of each official OB_SWING trial versus the same-instrument NOOB control. "OB beats control" means strictly higher OOS average $/trade.

Lucky windows and +500% illustrations follow the earlier addenda: 40-session windows with ≥10 trades, net $ > 0, and win-rate bars 50% for 2R trials and 40% for swing-target trials (treated as a ≥1R runner, same bar as 3R). Monte Carlo: 10,000 paths, seed 20261121, 40 OOS sessions including flats, $2,000 start, fixed 1/2/3 contracts, P(end >= $12,000), P(path equity < $500), median ending equity. Illustrations cannot promote a failed trial.

## Process

Write this file, the N=46 Bonferroni amendment, and both SHA-256 hashes before any official OOS result for Videos 1–3 is viewed and before any Video 4 P&L is computed. Priority if time is short: finish Video 1, then Video 2, then Video 3, then Video 4. If a Video 1/2 runner writes verdicts against 0.05/40, recompute those verdicts at 0.05/46 from the frozen trade lists before treating them as final. This family's IS results go to `results_orb5ob_IS.csv`; freeze `SELECTION_FROZEN_ORB5OB.json` before this family's OOS. After IS and before declaring OOS final, hand-check at least two IS fills: one long 5m OB_SWING (verify the FVG, the three prior down-closes, containment of candle1.high in the OB, the 1-minute limit touch, and the stop 1 tick below the OB low) and one NOOB or skipped-for-<1R-swing if one exists. An implementation correction after results is a versioned erratum plus rerun, not a silent fix. No rule, parameter, cost, or threshold may be changed after OOS is viewed.

Append official rows to `TRIAL_LEDGER.md` only atomically, holding `flock` on `.trial_ledger.lock`. Do not rewrite earlier ledger sections. Do not modify any `*ONH*` file.
