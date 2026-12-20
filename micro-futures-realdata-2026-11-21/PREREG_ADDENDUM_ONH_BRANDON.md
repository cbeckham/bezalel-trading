# PREREGISTRATION ADDENDUM — BrandonTrades stated ONH/ONL rules (candle confirmation, close-through exit, breakout, scale-out)

Frozen: 2026-11-21 18:11 America/Los_Angeles, BEFORE any ONH/ONL trial was computed, and before any trade list, metric, or result was viewed.

Status: RESEARCH ONLY. No trading, paper alerts, or live-rule changes. Passing any trial means only eligibility for Independent Review, which still requires the researcher's separate approval.

Parent study: PREREGISTRATION.md (sha256 d0f891c2575dca816421309945e0f30cadd43525a1427075014d11c61f2d5b0d). Overnight window, session universe, costs, point values, ticks, IS/OOS split, 1-minute conservative fill conventions where a hard stop is used, time exit at the 15:59 ET 1-minute close, $150 per-contract planned-risk cap, and the combined Bonferroni family are inherited from `PREREG_ADDENDUM_ONH.md`. This file does not alter any trial frozen there.

Source: transcript of BrandonTrades, "How to Make $500 a Day with Futures Trading." Where that transcript differs from the earlier second-hand description, this file follows the transcript for this family only. The volume-filter family in the companion file is kept as preregistered. Economic prior: most retail overnight-break rules, including candle-confirmation and scale-out variants, do not survive realistic costs on index micros; expect most or all official trials here to fail the promotion gates.

His stated points used here: the range is the overnight + premarket session, 18:00 ET to 09:30 ET; skip trading inside the range; preferred entry is a retest of ONH/ONL with candle-based confirmation (bullish rejection at ONH: long lower wicks, hammers, dragonfly dojis, other bullish candles; the mirror at ONL), entered at the close of a 2-minute or 5-minute confirmation candle; he sometimes also enters on a breakout/breakdown at the close of the first 5-minute candle that closes beyond the level; the stop is mental — exit when price invalidates the level, which this file operationalizes as a signal-bar close back through the level, not an intrabar hard stop — because, in his words, the market will often wick a hard stop and then continue; examples showed about 6 ES points of risk on one long, and about 51 NQ points on one short, which are descriptive and not frozen as a stop width; management is a partial at about 1:1 minimum, stop to break-even, and a runner; he prefers micros so he can scale; sizing is volatility-targeted (lower size when volatility is higher, higher size when volatility is lower).

Discretionary overlays he mentions but does not specify fully — supply/demand, Fibonacci, "it depends on overall price action," "did an entry make sense to you," and "other bullish candles in general" — are not tested. Combining this rule with the earlier zone or Fibonacci studies is not in this trial budget.

## Hypothesis
A mechanical version of his preferred retest-plus-rejection-candle entry, and separately his 5-minute close-beyond breakout entry, is profitable after realistic costs on MES and MNQ during RTH, using either a close-back-through-level exit or a hard stop at the level ± 1 tick, and using either a full-size 3R target or a 2-unit scale-out (1 unit at 1R, runner on a break-even then trailing stop, flat by the inherited close). The close-through exit is hypothesized to avoid some stop-outs from wicks; that is an empirical question and may also increase average losses.

## Shared structure (inherited except as stated)
Overnight ONH/ONL, skip-if-invalid overnight, signal timeframes, 1-minute simulation grid, costs, 15:55 no-new-entry rule, max 2 fills per session, one position at a time, and the $150 planned-risk cap are the same as in `PREREG_ADDENDUM_ONH.md`. Retest tolerance is the same: `tol = max(0.50, 0.10 × ATR_b)` with ATR defined there.

Planned risk, used for 1R/3R distances, the $150 cap, and break-even math, is `R = |planned entry − planned_hard_level|`, where `planned_hard_level` is ONH − 0.25 for a long (one tick below ONH) and ONL + 0.25 for a short. A mental-stop exit may lose more or less than this planned R; any overshoot is part of the result and will be summarized (mean and median excess loss vs planned R on mental-stop exits).

If planned R is not strictly positive or exceeds $150 per contract, skip the fill (setup consumed, not a fill toward the cap).

## (a) Retest + rejection-candle-close entry (REJ)
Arm an upside (downside) breakout on the first signal bar whose high > ONH (low < ONL), as in the companion file. After that bar's close, the first later signal bar that satisfies all of the following is the confirmation bar.

Bullish rejection at an ONH retest (long):
1. The bar retests the level: `low <= ONH + tol`.
2. `close > ONH` (it closes back above the level).
3. Lower wick ≥ upper wick, where lower wick = `min(open, close) − low` and upper wick = `high − max(open, close)`.
4. Lower wick ≥ 0.40 × (high − low) OR lower wick ≥ 2 × max(|close − open|, 0.25).
5. Close in the upper 60% of the bar: `close >= low + 0.40 × (high − low)`.

Bearish rejection at an ONL retest (short) is the exact mirror (high ≥ ONL − tol; close < ONL; upper wick ≥ lower wick; upper wick ≥ 0.40 × range OR ≥ 2 × max(body, 0.25); close in the lower 60% of the bar).

This is an inclusive mechanical stand-in for "hammers, dragonfly dojis, long wicks, and other bullish/bearish candles." It is frozen and will not be tightened or loosened after results. If no qualifying confirmation occurs before 15:55 ET, the breakout expires unused. REJ trials take only this continuation-style rejection entry; they do not take failure/reversal trades (those remain in the volume-filter FAIL family).

**Entry fill:** at the confirmation bar's close + `d × slip` (he said enter at the close). Management on 1-minute bars begins at the first 1-minute bar after that close. If the confirmation close is at or after 15:55 ET, skip.

## (b) 5-minute close-beyond-level breakout, no retest (BO)
5-minute bars only. The first 5-minute RTH bar whose close > ONH is a long; the first whose close < ONL is a short. Enter at that close + `d × slip`. No retest is required. If that close is at or after 15:55 ET, skip. Inside-range closes do not enter. BO and REJ are separate trials, not combined. A session may produce a BO signal without ever producing a REJ signal, which is the point of this family.

## (c) Two exit styles
- **HARD:** intrabar hard stop at the level ± 1 tick (`planned_hard_level` above). Inherited stop-first 1-minute rule if the stop and a target trade in the same bar.
- **CLOSE:** mental stop. Exit only when a *signal-timeframe* bar closes back through the level (long: signal-bar close < ONH; short: signal-bar close > ONL). Fill that exit at that signal-bar close − `d × slip`. Targets may still fill intrabar on 1-minute bars as working limits. If a 1-minute target fill occurs before the signal bar closes, the target is taken and the mental stop is not used. The mental stop is checked only at signal-bar closes while the position is still open. Time exit still applies. CLOSE trials have no intrabar stop at the level.

## (d) Two management styles
- **R3:** 1 contract, full exit at 3R (planned R as defined above), or at the trial's stop, or at the time exit.
- **SCALE:** 2 units (treated as 2 contracts for commissions and P&L; $1.30 — or $2.60 at 2x — per unit round trip). Until 1R is hit, both units share the trial's stop (HARD or CLOSE). When 1R is hit on a 1-minute bar, one unit exits at the 1R price (limit, no favorable slippage). The remaining unit's stop is moved to break-even = the slipped entry price. Thereafter the runner's stop is a trailing stop 1R behind the most favorable 1-minute extreme since entry, ratcheted only in the trade's favor and never worse than break-even. The runner also uses the trial's CLOSE invalidation if the trial is a CLOSE trial (a signal-bar close back through the level still exits the runner). Time exit flattens any remaining unit at the 15:59 close ± slip. SCALE is counted as one trade whose net P&L is the sum of both units, for trade counts, win rate, PF, and the 200-trade gate.

## Official trials in this file (28)

REJ, 2 instruments × 2 timeframes × 2 exits × 2 management = 16:
`ONH_{MES,MNQ}_{2m,5m}_REJ_{CLOSE,HARD}_{R3,SCALE}`

BO, 2 instruments × 5-minute only × 2 exits × 2 management = 8:
`ONH_{MES,MNQ}_5m_BO_{CLOSE,HARD}_{R3,SCALE}`

Sizing layer (4), applied only after fills are fixed, on the single frozen geometry `ONH_{MES,MNQ}_5m_REJ_CLOSE_SCALE` (his preferred entry, mental stop, and scale-out, on 5-minute bars). Schemes PRO and BRANDON are identical to `PREREG_ADDENDUM_ONH.md` (trailing 20-session overnight-range terciles; BRANDON is his stated volatility-targeted rule). IDs: `ONH_{INST}_5m_REJ_CLOSE_SCALE_{PRO|BRANDON}`. Contracts multiply both SCALE units (2, 4, or 6 unit-contracts at size 1/2/3 on the 2-unit structure), which is labeled. Alternative: size multiplies the 2-unit package as 1×, 2×, or 3× the whole package (2, 4, or 6 units). Yes, that is the rule: n in {1,2,3} multiplies the entire SCALE trade's dollar P&L and commissions, same as the companion sizing layer.

## Random-entry control (not a promotion candidate; not in Bonferroni)
For each official 1-package REJ and BO trial (the 24 non-sizing IDs), a matched control `C_<ID>` draws a random 1-minute entry after the official confirmation/breakout close and before 15:55 ET, same seed and procedure as the companion file, and uses the same planned R, exit style, and management. Controls cannot pass.

## Gates
These 28 trials are official members of the combined family N = 68 with the companion file. Bonferroni threshold 0.05/68 = 0.0007353. The same SURVIVES / MARGINAL / REJECT gates apply. Lucky windows, +500% bootstraps, 2x-cost results, and sizing-layer reporting follow the companion file.

## Process
Hash this file before any ONH trial is computed. Append ledger notes with flock only. Write IS results for this family to `results_onh_brandon_IS.csv` before this family's OOS loop (may be produced in the same run as the companion IS file, but OOS for any trial starts only after that trial family's IS file exists). Hand-check at least two IS REJ trades and, if any exist, one IS BO trade, including one CLOSE exit and one SCALE management if those fire in IS. No rule in this file may be changed after OOS is viewed. The 2026-02-02 spot-check described in the companion file also reports these REJ and BO rules and cannot retune them.

## Evidence states
RESEARCH, REJECTED, MARGINAL, or REVIEW PENDING (only if it SURVIVES). This addendum will not itself open a paper trial or change live rules.
