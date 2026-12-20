# PREREGISTRATION ADDENDUM — Looser supply/demand zones + Fibonacci retracement entries (MES / MNQ)

Frozen: 2026-11-21 17:59 America/Los_Angeles, BEFORE any loose-zone or Fibonacci trial was computed, and before any in-sample frequency calibration was run or viewed. This file's SHA-256 is recorded in `PREREG_ADDENDUM_ZONES_FIB.sha256` at freeze time.

Status: RESEARCH ONLY. No trading, paper alerts, or live-rule changes. Passing any trial means only eligibility for Independent Review, which still requires the researcher's separate approval. This addendum grants no trading authority and changes no live rules.

Parent study: PREREGISTRATION.md (sha256 d0f891c2575dca816421309945e0f30cadd43525a1427075014d11c61f2d5b0d). Everything not stated here is inherited unchanged: IS/OOS split, costs, 1-contract sizing, point values, ticks, RTH session universe, flat-by-close policy, 1-minute conservative fill model (stop first if both levels trade in the same bar), bootstrap method, and promotion-gate structure.

Prior related addendum (not this study): `PREREG_ADDENDUM_ZONES.md` (sha256 `000fa8951f8f73b380c30127cc1b7cba635b915f2e8dbc8cb0095e340fb4ad79`). That study froze a tight base (2–6 bars, range ≤ 0.8×ATR, each bar ≤ 0.5×ATR) plus a 2×ATR impulse. It formed almost no zones (2–8 per chart over the full sample) and settled nothing. This file is a new, separately preregistered study with a looser formation rule and Fibonacci entries. Seeing the prior count does not authorize loosening that earlier rule after the fact; it is the reason this new study exists.

Source of the idea: the STPX supply/demand reel (base + impulse, first return) combined with a standard Fibonacci retracement of the impulse leg, including a "golden pocket" confluence variant (61.8% also in or adjacent to the zone). Economic prior: most retail zone-and-Fib day-trading rules do not survive realistic costs on index micros; expect most or all official trials to fail the promotion gates.

## Hypothesis
A looser 1–4 bar base followed by a completed swing impulse of at least about 1.5×ATR(14) leaves a demand zone (base below an up-impulse) or a supply zone (base above a down-impulse). A first-touch limit entry at a 50% or 61.8% retracement of that impulse, or at 61.8% only when that level also sits in or adjacent to the zone (confluence), with a stop just beyond the 100% retracement / zone distal edge, is profitable after realistic costs on MES and MNQ during RTH. Two comparisons are pre-specified: (i) zone+Fib confluence versus Fib-only entries that ignore the zone box; (ii) official first-touch entries versus a random-entry control with the same direction, stop distance, and target distance.

## Data
ONLY already-cached files under `data/raw/` and `data/processed/` (Databento GLBX.MDP3 ohlcv-1m already purchased and cached as `data/raw/mes_mnq_ohlcv-1m.dbn.zst`, plus the existing processed 1-minute, 5-minute, and 15-minute RTH series built for the prior zone addendum). The addendum code must not instantiate a Databento historical client, call `metadata.get_cost`, import the `databento` package, or make any network request to Databento. It must not read or print the Databento API key (from the `DATABENTO_KEY` environment variable). New spend: $0. If a required cached file is missing, the test stops and reports the gap; it does not download data.

Session universe is inherited exactly from the parent study: the same kept RTH sessions as `MES_5m_rth.parquet` and `MNQ_5m_rth.parquet`. No new drop rule is added. 1-minute, 5-minute, and 15-minute bars and ATR conventions are inherited from `PREREG_ADDENDUM_ZONES.md` (Wilder ATR(14) on the signal timeframe, seeded on the first 14 true ranges of the instrument's kept-session signal-bar series in calendar order; ATR is undefined on the first 13 bars of the whole series; no impulse may use an undefined ATR).

## Split, costs, sizing (inherited)
- IS: 2019-05-06 through 2023-12-29 inclusive. OOS: 2024-01-02 through 2026-11-20.
- Base costs: $1.30 round-trip commissions+fees per contract, plus 1 tick ($0.25) adverse slippage per side in the fills. Stress 2x: $2.60 RT and 2 ticks/side.
- MES $5/pt, MNQ $2/pt. Tick 0.25 pt both. Exactly 1 contract. No pyramiding.
- One position at a time per trial. No overnight holds. Same-session setups only.

## Signal timeframe
Signals (pivots, impulse, zone box, Fibonacci levels) are computed on 5-minute bars or on 15-minute bars, as the trial specifies. Fills, invalidation, first-touch detection, stops, targets, and the time exit are simulated on 1-minute bars.

## In-sample frequency calibration (no P&L; before official trials)
The prior tight-zone study almost never triggered. To avoid repeating that, one structural pair — fractal half-width `k` and impulse multiple `M` — and, if needed, one adjacency width, is chosen from a frozen candidate list using IS setup frequency only. No win rate, average win or loss, net P&L, profit factor, or other performance number may be computed or viewed during calibration. OOS data may not be used for calibration, even for counts. The official trial list, costs, fills, stops, targets, controls, and promotion gates are not calibrated.

**Candidates** (all other rules in this file stay fixed):
1. `k=2`, `M=1.5` (default; preferred)
2. `k=3`, `M=1.5`
3. `k=2`, `M=2.0`
4. `k=2`, `M=1.25`
5. `k=3`, `M=2.0`

**Frequency statistic.** For each candidate, on IS sessions only, count same-session first touches of the 61.8% Fib-only entry (F618): after confirmation, a 1-minute bar trades the 61.8% level before 15:55 ET, without a pre-touch 78.6% breach, and before any replacement-cancellation of that setup. Convert to a weekly rate as touches / (N_IS_sessions / 5). Let `r` be the mean of that weekly rate on MES 5-minute and MNQ 5-minute. Also record the same statistic for F50 and for GP (61.8% with confluence at the candidate's adjacency), and the 15-minute F618 weekly rates, as disclosure only.

**Decision rule (apply in this order):**
- Target band: `2.0 ≤ r ≤ 8.0` (roughly several first-touch opportunities per week per symbol on 5-minute charts).
- If candidate 1 is inside the band, choose candidate 1.
- If candidate 1 has `r < 2.0`, choose the candidate whose `r` is closest to 3.0 among those with `r ≥ 1.0`; if every candidate has `r < 1.0`, choose the candidate with the largest `r`.
- If candidate 1 has `r > 8.0`, choose the tighter candidate (higher `k` or higher `M`) with `r` still ≥ 2.0 whose `r` is closest to 5.0; if every candidate still has `r > 8.0`, choose the candidate with the smallest `r`.
- The same chosen `(k, M)` is used for both symbols and both timeframes. 15-minute frequency is not used to pick `(k, M)` and is not loosened separately, even if 15-minute counts are low.
- Default adjacency is `0.25 × ATR` at the ending pivot (and at least 1 tick). After `(k, M)` is chosen, if the 5-minute mean GP weekly first-touch rate is less than 10% of the 5-minute mean F618 weekly first-touch rate, widen adjacency once to `0.50 × ATR`. If GP is more than 90% of F618, keep `0.25 × ATR` and disclose that confluence is a weak filter. No further adjacency tuning.

Write the counts, the chosen `(k, M)`, and the chosen adjacency to `CALIBRATION_ZONES_FIB.md` before any official P&L is computed. That note does not change this file's hash. Official trials then use those chosen structural values and no others.

## Impulse, zone, and Fibonacci definitions (frozen)

Scan each kept session independently, left to right, on the signal timeframe. No overnight or prior-session swings are used.

**Fractal pivots.** Let `k` be the calibrated fractal half-width. Signal bar `i` is a swing high if `i ≥ k`, bar `i+k` exists in the same session, `high[i] > high[i−j]` for every `j = 1..k`, and `high[i] ≥ high[i+j]` for every `j = 1..k`. It is a swing low if the same holds with lows and the inequalities reversed (`low[i] < low[i−j]` on the left, `low[i] ≤ low[i+j]` on the right). A bar may be both. The pivot is known only at the close of bar `i+k` (confirmation). Strict inequality on the left and non-strict on the right assigns a plateau to the leftmost bar.

**Online zigzag (no lookahead).** Process pivots in confirmation-time order (confirmation index, then pivot index). Maintain an alternating zigzag:
- The first confirmed pivot starts the zigzag.
- A later opposite-type pivot closes a leg from the previous zigzag point to this pivot and becomes the new zigzag point.
- A later same-type pivot that is more extreme (higher high or lower low) extends the current leg: it replaces the previous same-type end. Any still-unfilled setup that used the replaced end is cancelled at this new confirmation (replacement-cancellation). Open trades already filled from the old setup are not cancelled.
- A later same-type pivot that is not more extreme is ignored.

**Qualifying impulse.** A zigzag leg is a qualifying impulse if:
- Direction `d = +1` (up / demand) or `d = −1` (down / supply).
- Origin price: up-leg = low of the origin swing-low bar `p`; down-leg = high of the origin swing-high bar `p`.
- Extreme price: up-leg = high of the ending swing-high bar `q`; down-leg = low of the ending swing-low bar `q`.
- ATR at bar `q`, `ATR_q`, is defined and `> 0`.
- Price length `(extreme − origin) × d ≥ M × ATR_q`, with `M` the calibrated impulse multiple.
- Origin and end are in the same session, and `q > p`.

The setup is known at the close of confirmation bar `c = q+k`. The first 1-minute bar that may fill, invalidate, or first-touch the setup is the 1-minute bar whose start equals the end of bar `c` (confirmation start + signal timeframe). If that 1-minute start is at or after 15:55 ET, the setup is untradeable and expires unused (no entry).

**Base and zone box.** The base is the 1 to 4 consecutive signal bars ending at the origin pivot `p`: bars `max(session_start, p − 3) .. p` inclusive (so `L ∈ {1,2,3,4}`). The zone box is the full high-low of those base bars, wicks included.
- Demand (up-impulse): proximal = base high, distal = base low, `d = +1`.
- Supply (down-impulse): proximal = base low, distal = base high, `d = −1`.

**Fibonacci measurement.** Retracement of the impulse is measured from the extreme (0%) to the origin (100%):
- `fib(r) = extreme − d × r × (extreme − origin)`.
- Frozen ratios: 50% = `0.50`, 61.8% = `0.618`, 78.6% = `0.786`, 100% = `1.00`.
- 0% is the impulse extreme (the natural IMP target).

**100% / distal stop anchor.** The stop-side anchor is the more distal of the 100% origin and the zone distal: demand `anchor = min(origin, zone distal)`; supply `anchor = max(origin, zone distal)`. Planned stop = `anchor − d × 0.25` (one tick beyond the anchor).

**Confluence (golden pocket).** The 61.8% level is in or adjacent to the zone if it lies inside `[min(proximal, distal), max(proximal, distal)]` or within `A` of either edge, where `A = max(0.25, adjacency × ATR_q)` and adjacency is the calibrated value (`0.25` or, if the one-step rule fired, `0.50`).

## Entry families
After confirmation, watch 1-minute bars in time order, until the setup is consumed, cancelled, invalidated, or the session ends.

**Invalidation or cancellation before a fill.**
- Replacement-cancellation, as defined above, cancels an unfilled setup.
- 78.6% breach before the entry level is touched: if a 1-minute bar trades at or through `fib(0.786)` (demand: `low ≤ fib(0.786)`; supply: `high ≥ fib(0.786)`) and that same bar does not also trade the entry level, the setup expires unused.
- 100% / distal close-through before the entry level is touched: demand `close < anchor`; supply `close > anchor`. The setup expires unused.
- Same-session expiry: a setup that has not been first-touched expires at the end of the session in which it formed. It is not valid the next day.

**First touch / first return only.** The first 1-minute bar after confirmation whose range trades at or through the trial's entry level is the first touch (demand: `low ≤ entry_level`; supply: `high ≥ entry_level`). A setup is used up by that first touch whether or not a trade is taken. A first touch that occurs while a position is already open still consumes the setup and does not queue a second position. If the first-touch bar also trades `fib(0.786)` or the stop, the first-touch fill rules below still apply (this is not a pre-entry 78.6% cancellation).

**Entry levels, by official family:**
- **F50** (Fib-only): `entry_level = fib(0.50)`. No zone-confluence requirement.
- **F618** (Fib-only): `entry_level = fib(0.618)`. No zone-confluence requirement.
- **GP** (zone+Fib confluence): `entry_level = fib(0.618)`, but only if that level is in or adjacent to the zone as defined above. If it is not, no setup is armed (not an official GP opportunity; the same impulse may still appear in F50/F618).

**Limit entry** (only if flat at the start of the first-touch bar, and the bar start is before 15:55 ET):
- Planned entry = `entry_level + d × slip`, where `slip = 0.25 × slip_ticks` (1 tick base, 2 ticks at 2x stress).
- If the first-touch bar opens at or through the planned stop (demand: `open ≤ stop`; supply: `open ≥ stop`), treat as a gap through the stop: no fill, setup consumed.
- Otherwise fill at planned entry (no favorable slippage if the bar opens through the entry level).
- Risk cap: skip the fill (setup still consumed) if `(planned entry − planned stop) × d × point value > $150`. This uses the slipped entry and the 1-tick-buffer stop at that trial's `slip_ticks`. If risk is not positive, skip the fill and consume the setup.

**Targets, by official trial family (price distance from the slipped entry, before commissions):**
- **T40:** $40 gross, i.e. MES 8.00 points, MNQ 20.00 points, in the trade direction.
- **IMP:** the impulse extreme (`fib(0.00)`). If that extreme is not at least 0.25 points beyond the planned entry in the trade direction, skip the fill (setup consumed). Target price is exactly the impulse extreme.
- **R1:** 1R, where `R = |planned entry − planned stop|`. Used only in the pre-specified exploratory family below; not an official trial and not in the Bonferroni family. R1 is omitted for F50 as an official target because, with the stop at 100% and entry at 50%, IMP and 1R are nearly the same distance (they differ only by the 1-tick stop buffer and slip).

**Stop and target management on 1-minute bars (conservative; inherited).** After a fill, including on the entry bar:
- Stop is hit if demand `low ≤ stop` or supply `high ≥ stop`.
- Target is hit if demand `high ≥ target` or supply `low ≤ target`.
- If both are hit in the same 1-minute bar, the stop is assumed first.
- Stop fill on the entry bar: `stop − d × slip` (no worse-open adjustment).
- Stop fill on a later bar: `(min(open, stop) − slip)` for longs, `(max(open, stop) + slip)` for shorts (worse of open and stop, plus adverse slip).
- Target fills at the target price (no favorable slippage).
- Time exit: if still open after checking the last RTH 1-minute bar (the bar starting 15:59 ET, or the last available RTH 1-minute bar of the session if 15:59 is missing), exit at that bar's close − `d × slip`. Stop and target are still checked on that bar first. No new entries on a 1-minute bar whose start is at or after 15:55 ET.
- After an exit, a later still-fresh setup in the same session may be traded. There is no other daily trade cap.

## Official trials (24; none may be added or dropped)
`{MES, MNQ} × {5m, 15m} × {F50, F618, GP} × {IMP, T40}`.

IDs: `ZF_<INST>_<TF>_<ENTRY>_<TGT>` with INST in {MES, MNQ}, TF in {5m, 15m}, ENTRY in {F50, F618, GP}, TGT in {IMP, T40}.

Examples: `ZF_MES_5m_F50_T40`, `ZF_MNQ_15m_GP_IMP`.

This is 24 official trials. The 1R target is not in this official family.

## Random-entry control (not a promotion candidate)
For each official trial, a matched control `C_<ID>` uses the same armed setups (same confirmation, direction, entry family including the GP confluence filter, planned stop distance, and planned target distance, including the $150 cap and the IMP skip rule) but does not enter on the first touch of the Fibonacci level. Instead, after confirmation, a single 1-minute bar start is drawn uniformly from those strictly after the first watch bar and before 15:55 ET (RNG seed 20261121; setups processed in chronological order within the trial, one draw per setup from a single Generator created with that seed at the start of the trial). Entry is at that bar's open + `d × slip`. If no eligible 1-minute bar exists, the control skips that setup. Stop, target, stop-first, time exit, one-position-at-a-time, and costs are identical in distance/geometry to the official trial (stop and target are placed from the random fill using the official planned risk and target distances). If the random entry bar itself trades the stop and the target, stop first. Controls cannot pass promotion gates, are not part of the Bonferroni family, and exist only to ask whether Fibonacci first-touch entries beat chance entries with the same payoff geometry. Report official vs control expectancy and net P&L in IS and OOS, and the share of official trials whose OOS expectancy exceeds their control.

## Fib-only vs confluence comparison (pre-specified; not a promotion gate)
Compare F618 (Fib-only 61.8%) with GP (61.8% plus zone confluence) on the same instrument, timeframe, and target, in both IS and OOS: trade count, expectancy, profit factor, and whether GP beats F618 on OOS expectancy. Also report, for each official trial, whether the official OOS expectancy beats its random-entry control. These comparisons cannot promote a trial.

## Exploratory robustness (cannot pass; not in the 24; not in Bonferroni)
**R1 target:** `{MES, MNQ} × {5m, 15m} × {F618, GP} × {R1}` (8 geometries; IDs `ZF_<INST>_<TF>_<ENTRY>_R1`). Same frozen formation, fills, costs, and IS/OOS split. Run after official IS and OOS results are written, labeled exploratory, and cannot promote a trial or change a verdict. F50×R1 is not run, because it is nearly a duplicate of F50×IMP.

No other parameter, timeframe, filter, or target may be added as an official trial. Any later cut is exploratory and cannot pass.

## Promotion gates (all required; official 24 only)
1. IS net > 0 at base costs and at 2x stress.
2. OOS net > 0 at base costs and at 2x stress.
3. OOS profit factor > 1.2.
4. OOS trades ≥ 200.
5. One-sided zero-edge bootstrap p on OOS mean net trade (20,000 resamples, seed 20261121, method as parent §8) < 0.05/24 = 0.0020833 (use 0.05/24 exactly).

Passing = eligibility for independent review only, which still requires the researcher's separate approval. Otherwise REJECT, or MARGINAL if net > 0 in both periods at base costs but another gate fails. Secondary disclosure (not a gate): family-wide Bonferroni across parent 16 + wide-stop 12 + strict-zone 16 + this 24, 0.05/68 = 0.0007353.

## Reported per official trial (IS and OOS)
Net $ (base, 2x), trades, win rate, avg win, avg loss, breakeven win rate = |avg loss| / (avg win + |avg loss|) from actual net-of-cost trades, profit factor, expectancy $/trade, max drawdown on session P&L including flat days, longest losing streak (consecutive net-losing trades), worst single session $. Also: number of impulses/setups armed, number skipped by the $150 cap or IMP-untradeable rule, median stop risk in dollars.

## Lucky two-month window statistic
Inherited definition: over sessions in calendar order, including no-trade days, every rolling 40-session window. A window "looks like mostly wins and profitable" if it has at least 10 trades, win rate ≥ 70%, and window net P&L > 0 at base costs. Report the fraction of all windows, and of windows with ≥ 10 trades, for the full sample (pre-specified) and for windows wholly inside IS and wholly inside OOS.

## +500% bootstrap
From each official trial's OOS daily net P&L (including no-trade days): 10,000 paths × 40 sessions, with replacement, seed 20261121, start $2,000, fixed 1, 2, and 3 contracts (daily P&L × n). Stop trading if equity < $500 (ruin). Report P(end ≥ $12,000) and P(ruin). Margin is ignored (labeled: intraday micro margins are typically well below $2,000 at 1–3 contracts; this is not a margin model). Descriptive only; cannot promote a trial.

## Process
Write this file and its SHA-256 before any frequency calibration is run and before any official or exploratory trial is computed. Run the IS-only frequency calibration, write `CALIBRATION_ZONES_FIB.md`, then run official IS trials. Append every official trial to TRIAL_LEDGER.md. Write IS results to `results_zonesfib_IS.csv` before the OOS loop. After IS and before declaring OOS final, hand-check at least two IS trades on signal-timeframe and 1-minute bars (entry at the Fibonacci limit plus slip, stop-first on the same 1-minute bar, time exit at the 15:59 1-minute close). An implementation correction after results is a versioned erratum plus rerun, not a silent fix. No rule, parameter, cost, or threshold may be changed after OOS is viewed. The calibrated `(k, M, adjacency)` may not be changed after official IS P&L is viewed.

## Evidence states
Possible states for each official trial: RESEARCH, REJECTED, MARGINAL, REVIEW PENDING (only if it SURVIVES). This addendum will not itself open a paper trial or change live rules.
