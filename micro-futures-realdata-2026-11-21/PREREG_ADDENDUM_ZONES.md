# PREREGISTRATION ADDENDUM — Supply/demand zone day-trading rule (MES / MNQ)

Frozen: 2026-11-21 12:48 America/Los_Angeles, BEFORE any zone trial was computed and before any zone-rule trade list, metric, or result was viewed.
Status: RESEARCH ONLY. No trading, paper alerts, or live-rule changes.
Parent study: PREREGISTRATION.md (sha256 d0f891c2575dca816421309945e0f30cadd43525a1427075014d11c61f2d5b0d). Everything not stated here is inherited unchanged: IS/OOS split, costs, 1-contract sizing, point values, ticks, RTH session, flat-by-close policy, bootstrap method, promotion-gate structure.

Source of the idea: a 3-minute STPX reel on supply and demand "zones" (the likely meaning of the friend's "zomi/zumi"). The reel describes why a leftover institutional order near a pre-impulse base can cause a reaction on the first return. It does not specify entry, stop, target, or invalidation. Those execution details are frozen here so the idea can be tested honestly. This is a new entry rule, not a new exit bolted onto the parent opening-range or pattern signals.

## Hypothesis
A tight sideways base immediately followed by a strong impulsive move leaves a supply or demand zone. The first return to the zone's proximal edge, with a stop just beyond the distal edge, is profitable after realistic costs on MES and MNQ during RTH. Economic prior: most retail zone rules do not survive costs; expect most or all official trials to fail the promotion gates.

## Data
ONLY already-cached files under `data/raw/` and `data/processed/` (Databento GLBX.MDP3 ohlcv-1m already purchased and cached as `data/raw/mes_mnq_ohlcv-1m.dbn.zst`). The addendum code may read that local DBN file and the existing processed 5-minute bars to build 1-minute and 15-minute RTH series. It must not instantiate a Databento historical client, call `metadata.get_cost`, or make any network request to Databento. New spend: $0.

Session universe is inherited exactly from the parent study: the same kept RTH sessions as `MES_5m_rth.parquet` and `MNQ_5m_rth.parquet` (short sessions with fewer than 70 RTH 5-minute bars, and intra-session 1-minute jump days, already dropped). No new drop rule is added.

1-minute bars: RTH 09:30 inclusive to 16:00 exclusive ET, America/New_York, bar time = bar start. 5-minute and 15-minute bars are resampled from those 1-minute bars (open=first, high=max, low=min, close=last, volume=sum), `resample(..., label="left", closed="left")`, then restricted to bars whose start is in RTH. Rebuilt 5-minute bars on kept sessions must match the existing processed 5-minute files on open/high/low/close (volume may be checked; a material OHLC mismatch blocks the test).

## Split, costs, sizing (inherited)
- IS: 2019-05-06 through 2023-12-29 inclusive. OOS: 2024-01-02 through 2026-11-20.
- Base costs: $1.30 round-trip commissions+fees per contract, plus 1 tick ($0.25) adverse slippage per side in the fills. Stress 2x: $2.60 RT and 2 ticks/side.
- MES $5/pt, MNQ $2/pt. Tick 0.25 pt both. Exactly 1 contract. No pyramiding.
- One position at a time per trial. No overnight holds.

## Signal timeframe and ATR
Signals (base, impulse, zone box) are computed on 5-minute bars or on 15-minute bars, as the trial specifies. Fills, invalidation-by-close, first-touch detection, stops, targets, and the time exit are simulated on 1-minute bars.

ATR(14) is Wilder's average true range on the signal timeframe. True range uses the prior bar's close, including the prior kept session's last signal bar when needed. Seed: ATR at bar 14 is the arithmetic mean of the first 14 true ranges of the instrument's kept-session signal-bar series (calendar order). Thereafter ATR_t = (ATR_{t-1} × 13 + TR_t) / 14. ATR is undefined on the first 13 bars of the whole series; no zone may use an undefined ATR. When a base ends at signal bar e, the ATR used for all thresholds of that zone is ATR_e (known at the close of e, before the impulse bars). No future bars enter ATR_e.

## Zone formation (frozen)
Scan each kept session independently, left to right, on the signal timeframe. A valid zone is a base immediately followed by an impulse, with no intervening bar.

**Base.** Length L ∈ {2, 3, 4, 5, 6} consecutive signal bars, indexes s .. s+L−1 (inclusive), last base bar e = s+L−1.
- Combined range: max(high[s..e]) − min(low[s..e]) ≤ 0.8 × ATR_e.
- Individual bars small: for every bar j in s..e, (high[j] − low[j]) ≤ 0.5 × ATR_e.
- If ATR_e is undefined or ATR_e ≤ 0, the base is invalid.

**Impulse.** Length K ∈ {1, 2, 3} consecutive signal bars immediately after the base, indexes e+1 .. e+K, confirmation bar c = e+K. The confirmation bar must exist in the same session. Direction is a single direction for all K bars.
- Demand (up / long zone): every impulse bar has close > open; every impulse bar's body |close−open| / (high−low) ≥ 0.50 (if high=low, fail); every impulse bar closes at or above the base high; and (close of bar c) − (base high) ≥ 2 × ATR_e.
- Supply (down / short zone): every impulse bar has close < open; the same 0.50 body-ratio rule; every impulse bar closes at or below the base low; and (base low) − (close of bar c) ≥ 2 × ATR_e.

**Selection when several (s, L, K) qualify.** Greedy earliest confirmation: the valid tuple with the smallest confirmation index c; ties broken by smaller L, then smaller K, then smaller s. After recording that zone, the next base may not start until bar c+1 (formations do not overlap). Repeat until no further valid zone exists in the session.

**Zone box.** Full high-low of the base bars, wicks included.
- Demand: proximal = base high, distal = base low. Trade direction d = +1 (long).
- Supply: proximal = base low, distal = base high. Trade direction d = −1 (short).
- Impulse extreme: demand = max(high of the K impulse bars); supply = min(low of the K impulse bars).

**Confirmation timing.** The zone is known only at the close of confirmation bar c. The first 1-minute bar that may fill, invalidate, or first-touch the zone is the 1-minute bar whose start equals the end of bar c (confirmation start + signal timeframe). If that 1-minute start is at or after 15:55 ET, the zone is untradeable and expires unused (no entry).

## Official expiry (all 16 official trials)
Same-session only. A zone that has not been first-touched and has not been invalidated expires at the end of the session in which it formed. It is not valid the next day.

## Entry, invalidation, and risk cap
After confirmation, watch 1-minute bars in time order.

**Invalidation before a fill.** The zone is cancelled, with no trade, if a 1-minute close prints strictly through the distal edge (demand: close < distal; supply: close > distal) before the first touch.

**First touch / first return only.** The first 1-minute bar after confirmation whose range trades at or through the proximal edge is the first touch (demand: low ≤ proximal; supply: high ≥ proximal). A zone is used up by that first touch whether or not a trade is taken. A first touch that occurs while a position is already open still consumes the zone and does not queue a second position.

**Limit entry (only if flat at the start of the first-touch bar, and the bar start is before 15:55 ET).**
- Planned stop = distal − d × 0.25 (one tick buffer beyond the distal edge).
- Planned entry = proximal + d × slip, where slip = 0.25 × slip_ticks (1 tick base, 2 ticks at 2x stress).
- If the first-touch bar opens at or through the planned stop (demand: open ≤ stop; supply: open ≥ stop), treat as a gap through the zone: no fill, zone consumed.
- Otherwise fill at planned entry (no favorable slippage if the bar opens inside the zone).
- Risk cap: skip the fill (zone still consumed) if (planned entry − planned stop) × d × point value > $150. This uses the slipped entry and the 1-tick-buffer stop at that trial's slip_ticks.

**Target, by official trial family (price distance from the slipped entry, before commissions):**
- **T40:** $40 gross, i.e. MES 8.00 points, MNQ 20.00 points, in the trade direction.
- **R1:** 1R, where R = |planned entry − planned stop|.
- **R2:** 2R, same R.
- **IMP:** the prior impulse extreme. If that extreme is not at least 0.25 points beyond the planned entry in the trade direction, skip the fill (zone consumed). Target price is exactly the impulse extreme.

**Stop and target management on 1-minute bars (conservative).** After a fill, including on the entry bar:
- Stop is hit if demand low ≤ stop or supply high ≥ stop.
- Target is hit if demand high ≥ target or supply low ≤ target.
- If both are hit in the same 1-minute bar, the stop is assumed first.
- Stop fill on the entry bar: stop − d × slip (no worse-open adjustment).
- Stop fill on a later bar: (min(open, stop) − slip) for longs, (max(open, stop) + slip) for shorts (worse of open and stop, plus adverse slip). This matches the parent engine convention.
- Target fills at the target price (no favorable slippage).
- Time exit: if still open after checking the last RTH 1-minute bar (the bar starting 15:59 ET, or the last available RTH 1-minute bar of the session if 15:59 is missing), exit at that bar's close − d × slip. Stop and target are still checked on that bar first. No new entries on a 1-minute bar whose start is at or after 15:55 ET.
- After an exit, a later still-fresh zone in the same session may be traded. There is no other daily trade cap.

## Official trials (16; none may be added or dropped)
{MES, MNQ} × {5m, 15m} × {T40, R1, R2, IMP}.

IDs: `Z_<INST>_<TF>_<TGT>` with INST in {MES, MNQ}, TF in {5m, 15m}, TGT in {T40, R1, R2, IMP}.

Examples: Z_MES_5m_T40, Z_MNQ_15m_IMP.

## Random-entry control (not a promotion candidate)
For each official trial, a matched control `C_<INST>_<TF>_<TGT>` uses the same formed zones (same confirmation, direction, planned stop distance, and planned target distance, including the $150 cap and the IMP skip rule) but does not enter on the return to the zone. Instead, after confirmation, a single 1-minute bar start is drawn uniformly from those strictly after the first watch bar and before 15:55 ET (RNG seed 20261121; zones processed in chronological order within the trial, one draw per zone from a single Generator created with that seed at the start of the trial). Entry is at that bar's open + d × slip. If no eligible 1-minute bar exists, the control skips that zone. Stop, target, stop-first, time exit, one-position-at-a-time, and costs are identical to the official trial. If the random entry bar itself trades the stop and the target, stop first. Controls cannot pass promotion gates, are not part of the Bonferroni family, and exist only to ask whether zone-return entries beat chance entries with the same payoff geometry. Report official vs control expectancy and net P&L in IS and OOS, and the share of official trials whose OOS expectancy exceeds their control.

## Exploratory robustness (cannot pass; not in the 16; not in Bonferroni)
**Prior-session carry (PCarry):** unused, never-touched, never-invalidated official zones remain valid into the next kept session for that instrument, and expire at that next session's close (or on first touch or 1-minute close through distal). Carry is cancelled, and the zone expires, if the overnight gap from the prior session's last RTH 1-minute close to the next session's first RTH 1-minute open exceeds 1.0% in absolute value (protects unadjusted roll jumps). This check is run on all 16 geometries after official IS and OOS results are written, labeled exploratory, and cannot promote a trial or change a verdict.

No other parameter, timeframe, filter, or target may be added as an official trial. Any later cut is exploratory and cannot pass.

## Promotion gates (all required; official 16 only)
1. IS net > 0 at base costs and at 2x stress.
2. OOS net > 0 at base costs and at 2x stress.
3. OOS profit factor > 1.2.
4. OOS trades ≥ 200.
5. One-sided zero-edge bootstrap p on OOS mean net trade (20,000 resamples, seed 20261121, method as parent §8) < 0.05/16 = 0.003125.

Passing = eligibility for independent review only, which still requires the researcher's separate approval. Otherwise REJECT, or MARGINAL if net > 0 in both periods at base costs but another gate fails. Secondary disclosure (not a gate): family-wide Bonferroni across parent 16 + wide-stop 12 + this 16, 0.05/44 = 0.001136.

## Reported per official trial (IS and OOS)
Net $ (base, 2x), trades, win rate, avg win, avg loss, breakeven win rate = |avg loss| / (avg win + |avg loss|) from actual net-of-cost trades, profit factor, expectancy $/trade, max drawdown on session P&L including flat days, longest losing streak (consecutive net-losing trades), worst single session $. Also: number of zones formed, number skipped by the $150 cap or IMP-untradeable rule, median stop risk in dollars.

## Lucky two-month window statistic
Inherited definition: over sessions in calendar order, including no-trade days, every rolling 40-session window. A window "looks like mostly wins and profitable" if it has at least 10 trades, win rate ≥ 70%, and window net P&L > 0 at base costs. Report the fraction of all windows, and of windows with ≥ 10 trades, for the full sample (pre-specified) and for windows wholly inside IS and wholly inside OOS.

## +500% bootstrap
From each official trial's OOS daily net P&L (including no-trade days): 10,000 paths × 40 sessions, with replacement, seed 20261121, start $2,000, fixed 1, 2, and 3 contracts (daily P&L × n). Stop trading if equity < $500 (ruin). Report P(end ≥ $12,000) and P(ruin). Margin is ignored (labeled: intraday micro margins are typically well below $2,000 at 1–3 contracts; this is not a margin model). Descriptive only; cannot promote a trial.

## Process
Write this file and its SHA-256 before any zone trial is computed. Append every official trial to TRIAL_LEDGER.md. Write IS results to `results_zones_IS.csv` before the OOS loop. After IS and before declaring OOS final, hand-check at least two IS trades on 5-minute and 1-minute bars (entry at the proximal limit plus slip, stop-first on the same 1-minute bar, time exit at the 15:59 1-minute close). An implementation correction after results is a versioned erratum plus rerun, not a silent fix. No rule, parameter, cost, or threshold may be changed after OOS is viewed.

## Evidence states
Possible states for each official trial: RESEARCH, REJECTED, MARGINAL, REVIEW PENDING (only if it SURVIVES). This addendum will not itself open a paper trial or change live rules.
