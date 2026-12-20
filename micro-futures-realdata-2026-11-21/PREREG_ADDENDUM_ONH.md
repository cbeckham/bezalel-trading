# PREREGISTRATION ADDENDUM — Overnight high/low breakout + retest with volume (MES / MNQ)

Frozen: 2026-11-21 18:11 America/Los_Angeles, BEFORE any overnight-high/low trial was computed, and before any ONH/ONL trade list, metric, filter ranking, or result was viewed.

Status: RESEARCH ONLY. No trading, paper alerts, or live-rule changes. Passing any trial means only eligibility for Independent Review, which still requires the researcher's separate approval. This addendum grants no trading authority and changes no live rules.

Parent study: PREREGISTRATION.md (sha256 d0f891c2575dca816421309945e0f30cadd43525a1427075014d11c61f2d5b0d). Everything not stated here is inherited unchanged: IS/OOS split, costs, 1-contract base sizing unless a trial explicitly varies contracts, point values, ticks, RTH session universe and drop rules, flat-by-close policy, conservative 1-minute fill model (stop first if both levels trade in the same bar), bootstrap method, and promotion-gate structure.

Companion addenda, frozen separately and also before any ONH trial is computed:
- `PREREG_ADDENDUM_ONH_BRANDON.md` — the trader's stated candle-confirmation, close-through exit, breakout-without-retest, and scale-out rules.
- `PREREG_ADDENDUM_ONH_FILTER.md` — a second-stage go/no-go filter study that uses in-sample trades only for selection and is not applied until the official trials in this file and the Brandon addendum have been run.

This file freezes the volume-comparison retest rule as first described, plus a 3R target, a no-volume-filter control, a random-entry control, and a volatility sizing layer. Seeing a later transcript of the trader does not authorize changing these trials after the fact. They remain official.

Source of the idea: a day-trading approach described to the researcher as marking the overnight high and low, waiting for a Regular Trading Hours break of that high or low, then using the retest and a volume comparison to decide continuation versus failure, with a stop beyond the retest, on 2- and 5-minute charts. A later screenshot (ES, 2026-02-02, about 3:1 reward-to-risk, tight stop) is a post-hoc spot-check only, not a parameter-tuning target. Economic prior: most retail overnight-break day-trading rules do not survive realistic costs on index micros; expect most or all official trials to fail the promotion gates.

## Hypothesis
After the overnight (18:00 ET prior Globex reopen to 09:30 ET) high (ONH) or low (ONL) is broken during RTH, the first retest of that level contains a usable directional edge: lower retest volume plus a close back on the breakout side favors continuation; higher retest volume or a close back inside the overnight range favors a failure/reversal. A stop one tick beyond the retest bar's extreme, with 1R, 3R, or a $40 target, is profitable after realistic costs on MES and MNQ. A no-volume-filter version and a random-entry control test whether the volume comparison adds anything. A separate sizing layer, applied after the 1-contract fills are fixed, tests whether contracts = 1/2/3 from the trailing overnight-range tercile improves return versus drawdown relative to flat 1-contract sizing.

## Data
ONLY the already-cached file `micro-futures-realdata-2026-11-21/data/raw/mes_mnq_ohlcv-1m.dbn.zst` (Databento GLBX.MDP3 ohlcv-1m, continuous `MES.v.0` / `MNQ.v.0`, all sessions including overnight) plus existing processed files used solely to inherit the parent session-drop universe. The code may read that local DBN via `databento.DBNStore.from_file`. It must not instantiate a Databento historical client, call `metadata.get_cost`, or make any network request to Databento. It must not read, print, or log the Databento API key (from the `DATABENTO_KEY` environment variable). New spend: $0. If the cached file is missing, the test stops and reports the gap; it does not download data.

Session universe is inherited exactly from the parent study: the same kept RTH sessions as `MES_5m_rth.parquet` and `MNQ_5m_rth.parquet` (short sessions with fewer than 70 RTH 5-minute bars, and intra-RTH 1-minute jump days, already dropped). No new RTH drop rule is added. Rebuilt RTH 5-minute bars on kept sessions must match the existing processed 5-minute files on open/high/low/close; a material OHLC mismatch blocks the test.

2-minute and 5-minute bars are resampled from 1-minute bars (`open=first, high=max, low=min, close=last, volume=sum`, `resample(..., label="left", closed="left")`). Bar time is the bar start. Timestamps are America/New_York, converted from UTC `ts_event`.

## Split, costs, sizing baseline (inherited)
- IS: 2019-05-06 through 2023-12-29 inclusive. OOS: 2024-01-02 through 2026-11-20.
- Base costs: $1.30 round-trip commissions+fees per contract, plus 1 tick ($0.25) adverse slippage per side in the fills. Stress 2x: $2.60 RT and 2 ticks/side.
- MES $5/pt, MNQ $2/pt. Tick 0.25 pt both.
- Default official trials: exactly 1 contract. Sizing-layer trials multiply the already-fixed 1-contract fill list by 1, 2, or 3 contracts as defined below; commissions scale with contracts; no extra size-slippage is added (labeled limitation).
- One position at a time per trial. No overnight holds. Max 2 fills per session per trial. After an exit, a later signal in the same session may enter if the cap has not been reached.
- Time exit: close of the 15:59 ET 1-minute bar minus (plus) 1 tick for longs (shorts), matching the parent 15:55 5-minute bar close. No new entry if the entry timestamp would be at or after 15:55 ET.

## Overnight range (frozen)
For each kept RTH session date `D` (the New York date of the 09:30 ET open):
- The overnight window starts at the latest 18:00 America/New_York timestamp that is strictly before 09:30 ET on `D` and that has at least 60 one-minute bars in `[start, 09:30 ET)`. If the immediately prior calendar day has no such 18:00 Globex reopen (weekend or holiday), walk back at most five calendar days and use the most recent qualifying 18:00 start (typically Sunday 18:00 before a Monday open).
- The window ends at 09:30 ET exclusive. The 09:30 RTH bar is not part of the overnight range.
- ONH = maximum high in the window. ONL = minimum low in the window. Overnight range = ONH − ONL.
- If fewer than 60 one-minute overnight bars exist, or if any overnight 1-minute close-to-close jump on the same continuous symbol exceeds 2% (MES) or 3% (MNQ) — the same jump threshold as the parent intra-RTH rule, applied here because unadjusted roll gaps can corrupt ONH/ONL — the session is not tradeable (flat day in the daily P&L, still counted in the session universe).

ATR(14) is Wilder's average true range on the signal timeframe (2-minute or 5-minute), computed on that instrument's kept-session RTH signal bars in calendar order. True range uses the prior signal bar's close, including the prior kept session's last signal bar when needed. Seed: ATR at bar 14 is the arithmetic mean of the first 14 true ranges of the series. Thereafter ATR_t = (ATR_{t−1} × 13 + TR_t) / 14. ATR is undefined on the first 13 bars of the whole series; a breakout bar with undefined ATR uses tolerance = 2 ticks only.

Retest tolerance at a breakout: `tol = max(0.50, 0.10 × ATR_b)` points, where ATR_b is ATR at the close of the breakout signal bar (2 ticks = 0.50 points).

## Volume-filter entry rule (official family in this file)
Signals are computed on 2-minute or 5-minute RTH bars as the trial specifies. Fills, stops, targets, and the time exit are simulated on 1-minute bars.

**Breakout.** Scan RTH signal bars from 09:30 ET. An upside breakout is the first signal bar whose high > ONH. A downside breakout is the first signal bar whose low < ONL. The two sides are armed independently. The breakout bar's volume is `V_brk`. After the close of the breakout bar, watch later signal bars for a retest. A gap through the level at the 09:30 open counts as a breakout on that first bar if its high > ONH or low < ONL.

**Retest.** The first later signal bar whose range comes within `tol` of the broken level is the retest bar: after an upside break, `low <= ONH + tol`; after a downside break, `high >= ONL − tol`. If no retest occurs before 15:55 ET, that breakout expires unused. The retest bar's volume is `V_ret`. Its close is `C_ret`.

**Direction (volume rule).**
- Continuation, upside: `V_ret < V_brk` AND `C_ret > ONH`. Trade long.
- Continuation, downside: `V_ret < V_brk` AND `C_ret < ONL`. Trade short.
- Failure/reversal, upside break: `V_ret > V_brk` OR `C_ret < ONH`. Trade short.
- Failure/reversal, downside break: `V_ret > V_brk` OR `C_ret > ONL`. Trade long.
- Close-back-inside takes priority as a failure even when `V_ret < V_brk`.
- If `V_ret == V_brk` and the close is not back inside, no trade; the setup is consumed.

**No-volume-filter (NF) variants.** Ignore the volume comparison. Continuation if the retest close is not back inside (`C_ret >= ONH` after an upside break; `C_ret <= ONL` after a downside break). Failure if the close is back inside. The setup is still consumed at the first retest.

**CONT vs FAIL trials.** CONT trials take only continuation signals. FAIL trials take only failure/reversal signals. They are separate official trials, not combined.

**Entry.** Signal on the retest bar close. Planned entry is the open of the next 1-minute bar after that close, plus `d × slip` (1 tick base, 2 ticks at 2x). If that timestamp is at or after 15:55 ET, skip. If risk is not strictly positive, skip.

**Stop (this family).** One tick beyond the retest bar's extreme in the adverse direction:
- Long: stop = retest low − 0.25.
- Short: stop = retest high + 0.25.
Skip the fill (setup consumed, does not count against the 2-trade cap as a fill) if planned risk `(planned entry − stop) × d × point value > $150` or is not positive. The $150 cap is per contract and does not change in the sizing layer.

**Targets, from the slipped entry, before commissions:**
- **R1:** 1R, `R = |planned entry − stop|`.
- **R3:** 3R (the geometry in the 2026-02-02 example; included as a target only, not used to retune the stop or entry).
- **T40:** $40 gross (MES 8.00 points, MNQ 20.00 points).

**1-minute management (inherited, conservative).** After the fill, including on the entry bar: stop is hit if the 1-minute low (high) trades through the stop for a long (short). Target is hit if the 1-minute high (low) trades through the target. If both are hit in the same 1-minute bar, the stop is assumed first. Stop fill on the entry bar: `stop − d × slip`. Stop fill on a later bar: worse of open and stop, plus adverse slip. Target fills at the target price (no favorable slippage). Time exit as above.

## Official trials in this file (40)
Volume-filtered, 1-contract (24):

| ID | Inst | TF | Mode | Filter | Target |
|----|------|----|------|--------|--------|
| ONH_MES_2m_CONT_VOL_R1 | MES | 2m | CONT | VOL | R1 |
| ONH_MES_2m_CONT_VOL_R3 | MES | 2m | CONT | VOL | R3 |
| ONH_MES_2m_CONT_VOL_T40 | MES | 2m | CONT | VOL | T40 |
| ONH_MES_2m_FAIL_VOL_R1 | MES | 2m | FAIL | VOL | R1 |
| ONH_MES_2m_FAIL_VOL_R3 | MES | 2m | FAIL | VOL | R3 |
| ONH_MES_2m_FAIL_VOL_T40 | MES | 2m | FAIL | VOL | T40 |
| ONH_MES_5m_CONT_VOL_R1 | MES | 5m | CONT | VOL | R1 |
| ONH_MES_5m_CONT_VOL_R3 | MES | 5m | CONT | VOL | R3 |
| ONH_MES_5m_CONT_VOL_T40 | MES | 5m | CONT | VOL | T40 |
| ONH_MES_5m_FAIL_VOL_R1 | MES | 5m | FAIL | VOL | R1 |
| ONH_MES_5m_FAIL_VOL_R3 | MES | 5m | FAIL | VOL | R3 |
| ONH_MES_5m_FAIL_VOL_T40 | MES | 5m | FAIL | VOL | T40 |
| ONH_MNQ_2m_CONT_VOL_R1 | MNQ | 2m | CONT | VOL | R1 |
| ONH_MNQ_2m_CONT_VOL_R3 | MNQ | 2m | CONT | VOL | R3 |
| ONH_MNQ_2m_CONT_VOL_T40 | MNQ | 2m | CONT | VOL | T40 |
| ONH_MNQ_2m_FAIL_VOL_R1 | MNQ | 2m | FAIL | VOL | R1 |
| ONH_MNQ_2m_FAIL_VOL_R3 | MNQ | 2m | FAIL | VOL | R3 |
| ONH_MNQ_2m_FAIL_VOL_T40 | MNQ | 2m | FAIL | VOL | T40 |
| ONH_MNQ_5m_CONT_VOL_R1 | MNQ | 5m | CONT | VOL | R1 |
| ONH_MNQ_5m_CONT_VOL_R3 | MNQ | 5m | CONT | VOL | R3 |
| ONH_MNQ_5m_CONT_VOL_T40 | MNQ | 5m | CONT | VOL | T40 |
| ONH_MNQ_5m_FAIL_VOL_R1 | MNQ | 5m | FAIL | VOL | R1 |
| ONH_MNQ_5m_FAIL_VOL_R3 | MNQ | 5m | FAIL | VOL | R3 |
| ONH_MNQ_5m_FAIL_VOL_T40 | MNQ | 5m | FAIL | VOL | T40 |

No-volume-filter, 1-contract, R1 only (8): `ONH_{MES,MNQ}_{2m,5m}_{CONT,FAIL}_NF_R1`.

Sizing layer, applied only after the corresponding 1-contract fills are fixed (8). Geometries, frozen: the four 5-minute VOL R1 trials (`ONH_{MES,MNQ}_5m_{CONT,FAIL}_VOL_R1`). Two schemes:

- **PRO:** size up when overnight range is in a higher trailing tercile: low=1, mid=2, high=3 contracts. This is the earlier (incorrect relative to the trader's later statement) direction; it is kept as a comparison and is not labeled as the trader's rule.
- **BRANDON:** volatility-targeted: low=3, mid=2, high=1 contracts. This is the trader's stated sizing rule ("when volatility is higher, you're going to be using lower size; when volatility is lower, that's where I'll increase my size").

Terciles: for session `D`, take the overnight ranges of the prior 20 kept sessions of the same instrument that had a valid overnight range. Let q33 and q67 be the 1/3 and 2/3 empirical quantiles (`numpy.quantile`, linear). Low if today's range ≤ q33; mid if q33 < range ≤ q67; high if range > q67. If fewer than 20 prior valid ranges exist, size = 1. The tercile uses trailing data only (no lookahead). Both fills in the same session receive the same session size. IDs: `ONH_{INST}_5m_{MODE}_VOL_R1_{PRO|BRANDON}`.

R2 and measured-move / opposite-extreme targets are exploratory only (cannot pass; not in Bonferroni). If run, they use 5-minute VOL, both instruments, both modes, 1 contract.

## Random-entry control (not a promotion candidate; not in Bonferroni)
For each of the 32 official 1-contract signal trials in this file, a matched control `C_<ID>` uses the same consumed setups (same breakout, retest, direction, planned stop distance, planned target distance, including the $150 cap) but does not enter at the next 1-minute open after the retest close. Instead, a single 1-minute bar start is drawn uniformly from those strictly after the official entry bar and before 15:55 ET (RNG seed 20261121; one Generator per trial, setups in chronological order). Entry is at that bar's open + `d × slip`. If no eligible bar exists, the control skips that setup. Stop and target are placed from the random fill using the official planned risk and target distances. Stop-first, time exit, one-position-at-a-time, and costs are identical. Controls cannot pass promotion gates. They exist only to ask whether the official entry beats a chance entry with the same payoff geometry. Report official vs control expectancy and net P&L in IS and OOS, and the share of official trials whose OOS expectancy exceeds their control.

## Bonferroni and promotion gates
Official trials in this file: 40. Official trials in `PREREG_ADDENDUM_ONH_BRANDON.md`: 28. Combined official family N = 68. Bonferroni threshold: 0.05/68 = 0.0007353. A trial beats the zero-edge null only if its pre-specified OOS bootstrap p-value (inherited: 20,000 resamples, seed 20261121, one-sided test that mean trade $ > 0 at base costs; p = 1 if mean ≤ 0) is < 0.0007353.

A trial SURVIVES (eligible for Independent Review only) if and only if: IS net $ > 0 at base and at 2x; OOS net $ > 0 at base and at 2x; OOS profit factor > 1.2 at base costs; OOS trades ≥ 200; and the OOS bootstrap p-value is < 0.0007353. Otherwise REJECT, or MARGINAL if net $ is positive in both periods at base costs but another gate fails. Random controls and exploratory cuts cannot pass. Secondary disclosure (not a gate): family-wide Bonferroni across the parent 16 + wide-stop 12 + strict-zone 16 + this 68, ignoring any still-running companion study that has not yet been logged.

Primary trial for $2,000 illustrations, frozen from IS only among the 32 official 1-contract signal trials in this file (sizing trials are reported separately): highest IS net $ among those with IS trades ≥ 200 and IS net $ > 0; fallback rules inherited from the parent. Written to `SELECTION_FROZEN_ONH.json` after IS and before OOS.

## Sizing-layer reporting
For each official sizing trial and its flat 1-contract counterpart, report IS and OOS: net P&L, max drawdown (session P&L including flat days), $/trade (net / number of fills, not per contract), return/drawdown = net P&L / |max DD|, worst day (minimum daily net P&L), and from $2,000: Monte Carlo P(end ≥ $12,000) and P(equity < $500) over 10,000 paths × 40 sessions drawn from that trial's own OOS daily net P&L (including flat days), seed 20261121. For sizing trials the daily P&L already includes 1/2/3 contracts; do not multiply again. Margin is ignored and labeled as such. Descriptive only; cannot promote a failed trial.

## Lucky two-month windows and +500% (all official trials)
Inherited lucky-window definition: rolling 40-session windows in calendar order, including no-trade days; a window "looks lucky" if it has at least 10 trades, win rate ≥ 70%, and window net P&L > 0 at base costs. Report the fraction of all windows and of windows with ≥ 10 trades, full sample and wholly IS / wholly OOS.

+500% bootstrap: as in the sizing section, for each official trial's OOS daily net P&L, also at fixed 1, 2, and 3 contracts on the 1-contract trials (daily P&L × n). Descriptive only.

## Spot-check (cannot change a rule)
After official IS is written and OOS has been run, describe what the frozen 2-minute and 5-minute MES and MNQ CONT rules (VOL and, in the companion addendum, rejection-candle and 5-minute breakout) would have done on Monday 2026-02-02, compared with the ES example the researcher shared (long about 6,967.50 around 09:36–09:40 ET, stop 6.00 points below, target about 19 points / ~3.17R, filled around 09:52). This is a spot-check, not a retune. 2026-02-02 is inside OOS; the check is descriptive and cannot pass, fail, or alter any trial.

## Process
Write this file and its SHA-256, and the two companion addenda and their SHA-256, before any ONH data prep that inspects overnight ranges for trading, and before any official, control, exploratory, or filter trial is computed. Overnight-range construction and DATA_CHECKS_ONH.md may then run (coverage and drop counts only; no trade P&L). Append ledger notes with a file lock (flock) as a single atomic append at the end of each stage; do not rewrite earlier ledger sections. Write IS results to `results_onh_IS.csv` before the OOS loop. After IS and before declaring OOS final, hand-check at least two IS trades (one continuation and one failure if both exist) on signal-timeframe and 1-minute bars. An implementation correction after results is a versioned erratum plus rerun, not a silent fix. No rule, parameter, cost, or threshold may be changed after OOS is viewed.

## Evidence states
Possible states for each official trial: RESEARCH, REJECTED, MARGINAL, REVIEW PENDING (only if it SURVIVES). This addendum will not itself open a paper trial or change live rules.
