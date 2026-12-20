# PREREGISTRATION ADDENDUM — BOS Leg Fixed-Range Volume Profile POC Pullback (MES / MNQ)

Frozen: 2026-11-22 15:30 America/Los_Angeles, BEFORE any official, control, or exploratory trial for this POC family was computed, and before any P&L, trade list, or setup frequency from this rule was viewed on the cached MES/MNQ bars. This file's SHA-256 is recorded in `PREREG_ADDENDUM_POC.sha256` at freeze time.

Status: RESEARCH ONLY. No trading, paper alerts, or live-rule changes. Passing any trial means only eligibility for Independent Review, which still requires the researcher's separate approval. This addendum grants no trading authority and changes no live rules.

Parent study: `PREREGISTRATION.md` (sha256 `d0f891c2575dca816421309945e0f30cadd43525a1427075014d11c61f2d5b0d`). Cumulative program multiplicity is updated from N = 114 (ORB5 46 + ONH 68) to **N = 122** (114 + 8 official trials in this addendum); Bonferroni threshold **0.05 / 122 ≈ 0.00040984**. Everything not overridden here is inherited from the parent study: IS/OOS split (IS 2019-05-06 through 2023-12-29; OOS 2024-01-02 through 2026-11-20), costs ($1.30 round-trip + 1 tick/side adverse slip; 2x stress = $2.60 RT + 2 ticks/side), 1-contract sizing, point values (MES $5/pt, MNQ $2/pt), tick size (0.25 pt), kept RTH session universe, flat-by-15:55-ET, conservative 1-minute stop-first fills, bootstrap method (20,000 resamples, seed 20261121), and $0 new Databento spend. Code must not import `databento` or read the Databento API key (from the `DATABENTO_KEY` environment variable).

Do not modify any `*ONH*` or prior `*ORB5*` file.

## Source of the idea and SUBSTITUTE test labeling

Source: Facebook reel `1779474144182202` (watermark ABDIKANI).
Stated reel rules:
1. Find the trend (higher highs / higher lows).
2. Mark the last break of structure (BOS) in trend direction.
3. Take the leg from the higher low to the higher high that made the BOS.
4. Draw a fixed-range volume profile over that leg and mark the Point of Control (POC, highest-volume price).
5. Wait for price to pull back and touch the POC.
6. Check that the trend structure is still intact (price has not broken below the leg's higher low).
7. Enter long at the POC on touch.
8. Stop below the deepest wick of the reaction (note: look-ahead at limit entry time, replaced causally below).
9. Target the previous higher high (the BOS leg's peak).

Missing from the reel: instrument (the example chart showed a ~$65-priced asset, not ES/NQ), timeframe, session hours, and trade management. **Testing this rule on MES and MNQ RTH bars is therefore a SUBSTITUTE test, and every operational choice below is our assumption.** Mirroring the rule for downtrends (shorts) is implied by "find the trend"; both directions are included in the primary two-sided trials, and long/short splits are reported descriptively. Economic prior: expect most or all official trials to fail the promotion gates after realistic costs.

## Assumptions and operationalization (all ours unless stated in reel)

- **Data & Universe**: Cached processed RTH bars only (`MES_1m_rth.parquet`, `MES_5m_rth.parquet`, `MES_15m_rth.parquet`, `MNQ_1m_rth.parquet`, `MNQ_5m_rth.parquet`, `MNQ_15m_rth.parquet`; 5m and 15m were aggregated from 1m RTH bars on the parent kept sessions).
- **Session & Intraday Scope**: Trade only RTH 09:30–15:55 ET. All swing detection, BOS detection, volume-profile legs, and trade management run per single RTH session (no overnight bars, and no multi-day legs across unadjusted continuous-contract roll gaps). Positions are flattened at the 15:55 ET 1-minute bar close ± adverse slip. No new entry at or after 15:55 ET. One open position at a time per trial (no pyramiding).
- **Risk Cap**: Inherited $150 maximum planned risk per contract (`d * (planned_entry - stop) * PV <= 150.0`). Setups exceeding $150 risk or with non-positive risk are skipped.
- **Swings (Fractal Pivots, K = 3)**: On the signal timeframe (`5m` or `15m`), a Swing High (SH) at bar index `p` requires `p >= 3`, `p + 3 < n`, and `high[p] > high[p - j]` and `high[p] > high[p + j]` for `j = 1, 2, 3`. A Swing Low (SL) requires `low[p] < low[p - j]` and `low[p] < low[p + j]` for `j = 1, 2, 3`. A pivot at `p` is confirmed only when bar `p + 3` closes (at `times[p + 3] + tf_minutes`). Zero look-ahead.
- **Trend, BOS, and Leg Identification**:
  - **Bullish (Long) Setup**: Triggered when a new confirmed `SH` (call it `HH` at index `p_hh`) is confirmed at bar `c = p_hh + 3`. Look up the most recent confirmed `SL` with `p_hl < p_hh` (`HL`), the most recent confirmed `SH` with `p_sh1 < p_hl` (`SH_prev`), and the most recent confirmed `SL` with `p_sl1 < p_sh1` (`SL_prev`). All four pivots must exist and be confirmed by bar `c`. Require:
    1. Uptrend structure: `price(HL) > price(SL_prev)` and `price(HH) > price(SH_prev)`.
    2. BOS: at least one signal bar `b` in `[p_hl + 1, p_hh]` has `close[b] > price(SH_prev)`. Let `i_bos` be the first such bar, with timestamp `t_bos = times[i_bos]`.
    3. Structure still intact through confirmation: on all signal bars in `(p_hl, c]`, `low > price(HL) - TICK` (i.e. `min(low) >= price(HL)`), and on all 1m bars from `times[p_hl] + tf_minutes` through confirmation end `times[c] + tf_minutes` (exclusive), `low > price(HL) - TICK`.
  - **Bearish (Short) Setup**: Exact mirror when a new `SL` (`LL` at `p_ll`) is confirmed at `c = p_ll + 3`: find most recent `SH` (`LH` at `p_lh < p_ll`), prior `SL` (`SL_prev` at `p_sl1 < p_lh`), prior `SH` (`SH_prev` at `p_sh1 < p_sl1`). Require `price(LH) < price(SH_prev)`, `price(LL) < price(SL_prev)`, first `b` in `[p_lh + 1, p_ll]` with `close[b] < price(SL_prev)` (`t_bos = times[i_bos]`), and `max(high) <= price(LH)` through confirmation.
  - **Active Setup Replacement**: If flat and waiting on a prior unentered setup when a newer valid BOS leg confirms, the newer setup replaces the older pending setup ("last break of structure"). While in an open position, no new order fills; once exited, a subsequent confirmed BOS leg (confirmed at or after exit, or still valid and active after exit) may arm from the next 1m bar after exit.
- **Fixed-Range Volume Profile & POC**:
  - For a bullish leg (`[p_hl, p_hh]`) or bearish leg (`[p_lh, p_ll]`), take all 1-minute RTH bars whose start time `t` satisfies `t_leg_start <= t < t_leg_end`, where `t_leg_start = times_sig[p_start]` and `t_leg_end = times_sig[p_end] + tf_minutes`.
  - Discretize prices onto tick bins (`TICK = 0.25`, integer bin `k = round(price / 0.25)`).
  - For each 1-minute bar with `(low_1m, high_1m, vol_1m)`, distribute `vol_1m` uniformly across all tick bins from `round(low_1m / 0.25)` to `round(high_1m / 0.25)` inclusive (`vol_1m / n_bins` per bin).
  - POC is the tick price `k_poc * 0.25` with the highest accumulated volume. Deterministic tie-breaker: closest to leg midpoint `(leg_low + leg_high) / 2`, then lower tick.
- **Conservative Entry, Invalidation, and Expiry (1-minute bars)**:
  - Watch begins on the first 1-minute bar starting at or after `first_watch = times_sig[c] + tf_minutes` (and strictly before `15:55 ET`).
  - **Pre-touch invalidation / expiry** (checked on each 1-minute bar `i >= first_watch`):
    - Session cutoff: `time[i] >= 15:55 ET` expires setup.
    - Structure break: `l[i] <= HL - TICK` (long) or `h[i] >= LH + TICK` (short) expires setup immediately (stop-first: if `l[i] <= HL - TICK` on the same bar as touch, invalidation/stop takes precedence for `HL`; for `PB`, stop is also checked first).
    - Target reached first: `h[i] >= HH` (long) or `l[i] <= LL` (short) before a valid fill expires setup.
  - **Fill condition**: Bar `i` must actually trade across POC and **through POC by >= 1 tick** (conservative):
    - Long: `h[i] >= POC - 1e-12` and `l[i] <= POC - TICK + 1e-12`.
    - Short: `l[i] <= POC + 1e-12` and `h[i] >= POC + TICK - 1e-12`.
  - **Fill price**: `entry = POC + d * slip`, where `slip = 1 * TICK` at base costs and `2 * TICK` at 2x cost stress. If `open[i]` already gapped at or beyond `stop`, skip fill and expire setup.
- **Target & RR Filter**:
  - Target = leg peak (`HH` for long, `LL` for short).
  - Require `reward_pts = d * (target - entry) > 0`, `risk_pts = d * (entry - stop) > 0`, `risk_pts * PV <= 150.0`, and `reward_pts / risk_pts >= 1.0 - 1e-12` (skip trades with target-to-stop RR < 1).
- **Two Stop Variants**:
  1. **HL (Primary — structure invalidation)**: `stop = HL - TICK` (long) / `LH + TICK` (short).
  2. **PB (Secondary — pullback low so far without look-ahead)**: Compute `pb_ext` over all completed 1-minute bars strictly before the fill bar from BOS start: `t_bos <= times_1m[k] < times_1m[i]`:
     - Long: `pb_ext = min(low_1m[k])`, `stop = pb_ext - TICK`.
     - Short: `pb_ext = max(high_1m[k])`, `stop = pb_ext + TICK`.
     - Require `d * (POC - stop) > 0` (stop strictly on protective side of nominal POC) and `risk_pts * PV <= 150.0` and `RR >= 1.0`. If no such bar or invalid stop, skip fill and expire setup.
- **Trade Management**:
  - Same-bar conservative stop-first from entry bar `i` onward (`manage_from=i, entry_bar_i=i`): stop checked before target; gap-aware stop exit (`min(o, stop) - slip` for long after entry bar, `stop - slip` on entry bar); time exit at 15:55 close `- d * slip`.

## Official Trial Grid (8 trials; N added = 8 -> cumulative N = 122)

1. `POC_MES_5m_HL` — MES, 5m signal / 1m VP & fills, HL stop
2. `POC_MNQ_5m_HL` — MNQ, 5m signal / 1m VP & fills, HL stop
3. `POC_MES_15m_HL` — MES, 15m signal / 1m VP & fills, HL stop
4. `POC_MNQ_15m_HL` — MNQ, 15m signal / 1m VP & fills, HL stop
5. `POC_MES_5m_PB` — MES, 5m signal / 1m VP & fills, PB stop
6. `POC_MNQ_5m_PB` — MNQ, 5m signal / 1m VP & fills, PB stop
7. `POC_MES_15m_PB` — MES, 15m signal / 1m VP & fills, PB stop
8. `POC_MNQ_15m_PB` — MNQ, 15m signal / 1m VP & fills, PB stop

## Matched Random-Entry Control (`_RND`)

For each of the 8 official trials, run a matched random-entry control (`POC_{inst}_{tf}_{stop}_RND`):
- For each filled official trade in a session (in chronological order, respecting one-position-at-a-time), draw a uniform random 1-minute bar `i` from eligible bars in `[first_watch_idx, cutoff_1555_idx)` strictly after any prior control trade exit (`i > busy_until_i`), using deterministic per-session-and-trade SHA-256 RNG seeded with `20261121`.
- Enter at `open[i] + d * slip`, with **matched** `risk_pts` and `reward_pts` distances from the official trade (`stop = entry - d * risk_pts`, `target = entry + d * reward_pts`), managed identically (stop-first, 15:55 flat).
- Controls cannot pass promotion gates and are outside the 8 official trials. Report official vs matched RND OOS expectancy and net P&L per cell.

## Promotion Gates & Illustrations

A non-control official trial **SURVIVES** only if ALL of the following hold:
1. IS net P&L > $0 at base costs and at 2x cost stress.
2. OOS net P&L > $0 at base costs and at 2x cost stress.
3. OOS profit factor > 1.2 at base costs.
4. OOS trades >= 200.
5. OOS zero-edge bootstrap p-value < `0.05 / 122` (`0.00040984`), 20,000 resamples, seed `20261121`.

Otherwise **MARGINAL** if IS and OOS net P&L > $0 at base costs, else **REJECT**.
Descriptive illustrations (cannot promote): long vs short split, lucky 40-session windows (active >= 10 trades, net > 0, win rate >= 40% since trades have RR >= 1), and 10,000-path 40-session Monte Carlo from $2,000 start at 1/2/3 contracts (P(+500% >= $12,000), P(ruin < $500), median ending equity).

## Process

Freeze this file and compute `PREREG_ADDENDUM_POC.sha256` before writing or running any POC backtest. Write IS results (`results_poc_IS.csv`), freeze `SELECTION_FROZEN_POC.json`, and write `AUDIT_SAMPLES_POC.md` (~10 sample trades with timestamps, levels, volume profile check, and zero-lookahead verification) before computing OOS. Append official rows to `TRIAL_LEDGER.md` atomically using `flock` on `.trial_ledger.lock`.
