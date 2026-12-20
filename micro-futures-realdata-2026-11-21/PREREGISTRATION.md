# PREREGISTRATION — Real-CME re-test of micro-futures day-trading rules (MES / MNQ)

Frozen: 2026-11-21 10:40 America/Los_Angeles, BEFORE any Databento price data was downloaded, loaded, or viewed, and before any backtest result was computed.

Status: RESEARCH ONLY. No trading authority. No live rule, account, paper-alert, or spending-limit changes. This test does not promote a strategy.

Requested by the researcher: "Get started on a better test" after a prior proxy-data backtest rejected all 33 variants. This is a new, separately preregistered study on real CME data.

Prior study (not this one): `micro-futures-proxy-2026-11-21/` (Dukascopy index-CFD proxies, 2023-01 to 2026-11, 5-minute bars). All 33 variants REJECTED. Closest: MES opening-range breakout (OOS +$820, IS -$588) and mechanical head-and-shoulders/double tops (OOS +$558, IS +$6). That holdout has been viewed on proxy data; it is not untouched evidence.

## 1. Rationale
a friend's claims roughly +500% in a couple of months day-trading MES/MNQ micros on chart patterns (head-and-shoulders, "zomi"), using volume, possibly spreads, with many trades mostly under $100 each. We re-test the codifiable, previously frozen opening-range breakout and mechanical pattern rules on real CME 1-minute data (true exchange volume), plus two pre-specified additions: a simple volume-confirmed breakout filter, and a small-target scalp variant that produces many sub-$100 trades. Economic prior is unchanged: most retail intraday rules do not survive realistic costs; expect most or all to fail.

"Zomi" remains undefined; it is not tested. Discretionary judgment and order-flow reading are not tested. Spreads are not re-tested here (prior R6 failed badly; not in the requested set).

## 2. Data (to be obtained after this file is hashed)
- Source: Databento dataset `GLBX.MDP3` (CME Globex), schema `ohlcv-1m`, optionally `ohlcv-1d` for daily-volume cross-checks if the cost quote is under $2.
- Symbols: continuous front-month `MES.v.0` and `MNQ.v.0` (`stype_in=continuous`, volume-rank roll). Prices are the original unadjusted contract prices; Databento does not back-adjust roll jumps. Because every rule is flat by the session close, inter-session roll gaps are not held. If a continuous-symbol map change produces an intra-session jump of more than 2% (MES) or 3% (MNQ) between consecutive 1-minute bars during RTH, that entire session is dropped and listed in DATA_CHECKS.md.
- Intended range: 2019-05-06 (MES/MNQ listing date) through the latest complete RTH session available (expected 2026-11-20). If `metadata.get_cost` shows the full request would push cumulative spend over $40, later-start or shorter range is taken and the actual coverage is documented; the IS/OOS calendar split below does not change.
- Hard spend cap: $40 total, well inside the $125 credit and $130 monthly limit. Every request is preceded by `client.metadata.get_cost`, logged in COST_LOG.md, and skipped if it would exceed the cap. Downloaded files are cached under `data/raw/` and never re-requested.
- Tick/MBO/trades schemas will not be requested unless a quote is under $5 total and a specific, pre-stated validation need exists. None is planned at freeze time.
- Session: Regular trading hours only, 09:30–16:00 America/New_York. 1-minute bars are resampled to 5-minute bars (open=first, high=max, low=min, close=last, volume=sum) before any signal is computed. This keeps R2 and R5 identical to the frozen 5-minute definitions in the prior `engine.py`. Days with fewer than 70 RTH 5-minute bars are dropped (half days / outages).
- Point values and ticks (unchanged): MES $5/pt, MNQ $2/pt. Tick 0.25 pt both (MES $1.25, MNQ $0.50).
- Timestamps: Databento `ts_event` is treated as UTC and converted to America/New_York before session filters. Bar time is the bar start (09:30 bar = 09:30–09:31).
- Label: this is real CME futures data, not a cash-index proxy. Volume is exchange volume of the mapped front-month contract.

## 3. Split (time-ordered; frozen)
- IN-SAMPLE (IS): 2019-05-06 through 2023-12-29 (inclusive). Variant selection and IS pass/fail use IS only.
- HOLDOUT (OOS): 2024-01-02 through the last available complete RTH session (expected 2026-11-20). Evaluated once, after IS selection is written to SELECTION_FROZEN.json and the IS ledger section is saved.
- Overlap disclosure (material): 2023-01-03 to 2023-12-29 was in-sample in the proxy study; 2025-07-01 to 2026-11-20 was the proxy holdout and has been viewed. 2019-05-06 to 2022-12-30 and 2024-01-02 to 2025-06-30 were not a holdout in that study, but 2023–2026 prices were inspected on a correlated proxy. This OOS is therefore a new data-source test, not a fully untouched period. It is still held out from this study's parameter choices. No rule, parameter, cost, or pass threshold will be changed after OOS is viewed. Any extra cut is labeled exploratory and cannot pass.

## 4. Execution model (all rules)
- Signal on the 5-minute bar CLOSE; entry at the NEXT 5-minute bar OPEN plus 1 tick adverse slippage.
- Fixed hard stop (points from the slipped entry). Stop and target are checked on bar high/low; if both are touched in the same bar, the STOP is assumed first (conservative). Stop fills at the worse of the bar open and the stop, plus 1 tick adverse, except the entry bar itself, which fills at stop minus (plus) 1 tick for longs (shorts) without using a worse open (same convention as prior `engine.py`). Limit targets fill at the target price (no favorable slippage).
- Flat by session close: any open position exits at the 15:55 bar close minus (plus) 1 tick for longs (shorts). No overnight holds.
- One position at a time per rule/instrument. After an exit, a later signal in the same session may enter only if the rule's max-trades-per-day has not been reached.
- Sizing: exactly 1 contract per rule/instrument (R7 included). No pyramiding, no equity-based sizing inside the backtest P&L. Account illustrations are descriptive and come after the trade list exists.
- Days are processed in calendar order. Indicators that look at prior bars (RV20, TOD-RV) may use the immediately preceding sessions, including the last IS session when computing the first OOS days (no future information).

## 5. Costs (frozen exact numbers)
Retail all-in commissions and fees for MES/MNQ, per contract:
- Exchange + NFA (non-member, 2026 schedules): about $0.36/side (TradeStation/IBKR list $0.35 exchange + $0.01 NFA).
- Clearing is broker-specific (e.g. Tradovate $0.19).
- Broker commission is broker-specific (Tradovate Lifetime all-in $0.64/side; monthly $0.84; "free" $0.94, as of their 2026-08-14 schedule).
- The study brief's ~$0.62/side ≈ $1.24 round-trip is slightly below the cheapest common all-in. Rounded conservatively:
  - **BASE: $0.65 per side = $1.30 per contract round-trip** all-in commissions, exchange, clearing, Globex, and NFA.
  - **Slippage: 1 tick per side**, applied in the fill prices (MES $2.50 RT, MNQ $1.00 RT). Not double-counted in the $1.30.
  - **Base all-in friction: MES $3.80 RT, MNQ $2.30 RT.**
  - **2x STRESS: $2.60 RT commissions+fees, and 2 ticks per side slippage.**

Net P&L on a trade = (exit − entry) × direction × point value, with slippage already in the prices, minus $1.30 (or $2.60) per contract.

## 6. Rule sets (exact)

Notation, unchanged from the prior engine unless noted:
- VWAP = session cumulative sum(typical × vol) / sum(vol), typical = (H+L+C)/3, on 5-minute bars.
- RV20 = bar volume / mean volume of the prior 20 five-minute bars (the window may extend into prior sessions).
- TOD-RV = bar volume / mean volume of the same time-of-day 5-minute bar over the prior 20 sessions (min_periods=10), same as prior `engine.py`.
- Session times below are America/New_York.

### R2 — Opening-range breakout (frozen definition)
OR = high/low of 09:30–10:00 (bars with time < 10:00). Window 10:00–12:00, first qualifying signal only (max 1 trade/day). Long if close > OR high; short if close < OR low. Target = 2.0 × stop. Stops are the base hard stops: MES 10 pts ($50); MNQ 40 pts ($80). Time exit at 15:55 if not stopped or targeted.

Volume-filter variants (the only R2 grid; stops are not re-gridded):
- **NF**: no volume filter.
- **TOD**: TOD-RV >= 1.5 (identical to prior frozen R2).
- **RV**: RV20 >= 1.0 (new volume-confirmed variant: breakout bar volume at or above its 20-bar average).

### R5 — Mechanical double top/bottom and head-and-shoulders (frozen definition)
Pivot high/low = fractal with 3 five-minute bars each side, known only 3 bars after the pivot (no lookahead). Implementation matches prior `engine.py` (`pattern_signals`, `detect_top`, `detect_bot`):
- Double top: last two pivot highs within 0.10% of each other, at least 6 bars apart, intervening pivot low (neckline) at least 0.20% below the lower top. Short when a bar closes below the neckline within 12 bars after the last pivot is confirmed.
- H&S top: last three pivot highs, middle at least 0.05% above both shoulders, shoulders within 0.15%, neckline = lower of the two intervening troughs. Short on a close below the neckline within 12 bars of confirmation.
- Bottoms are exact mirrors.
- Target = pattern height (extreme − neckline), capped at 3 × stop, floored at 1 × stop.
- Window 10:00–15:30. Max 2 trades/day.
- Stops: base hard stops only (MES 10 pts, MNQ 40 pts).

Volume-filter variants:
- **NF**: no volume filter on the neckline break.
- **RV12**: RV20 >= 1.2 on the break bar (identical to prior frozen R5).
- **RV10**: RV20 >= 1.0 on the break bar (mild volume-confirmed variant).

### R7 — Opening-range small-target scalp (new, preregistered)
Same 30-minute OR as R2 (09:30–10:00 high/low). Window 10:00–15:00. Long if close > OR high; short if close < OR low. Volume filter: RV20 >= 1.0 (required, not varied). Re-entry is allowed after the prior trade exits, up to 3 trades/day. Flat at 15:55. This is the "many trades, mostly under $100" rule; targets are well under $100 by construction.

Target/stop variants (dollar values at 1 contract, before costs):
- **T30**: MES target 6 pts ($30), stop 8 pts ($40); MNQ target 15 pts ($30), stop 20 pts ($40).
- **T20**: MES target 4 pts ($20), stop 6 pts ($30); MNQ target 10 pts ($20), stop 15 pts ($30).

No other rules, instruments, timeframes, or parameters. In particular, 1-minute-bar signals, VWAP-fade, value-area, and spread rules are not in this trial budget. If any of those are later computed, they are exploratory and cannot pass.

## 7. Trial budget (frozen): 16 trials
| Trial        | Rule | Instrument | Variant |
|--------------|------|------------|---------|
| R2_MES_NF    | R2   | MES        | no volume filter |
| R2_MES_TOD   | R2   | MES        | TOD-RV >= 1.5 (prior frozen) |
| R2_MES_RV    | R2   | MES        | RV20 >= 1.0 |
| R2_MNQ_NF    | R2   | MNQ        | no volume filter |
| R2_MNQ_TOD   | R2   | MNQ        | TOD-RV >= 1.5 (prior frozen) |
| R2_MNQ_RV    | R2   | MNQ        | RV20 >= 1.0 |
| R5_MES_NF    | R5   | MES        | no volume filter |
| R5_MES_RV12  | R5   | MES        | RV20 >= 1.2 (prior frozen) |
| R5_MES_RV10  | R5   | MES        | RV20 >= 1.0 |
| R5_MNQ_NF    | R5   | MNQ        | no volume filter |
| R5_MNQ_RV12  | R5   | MNQ        | RV20 >= 1.2 (prior frozen) |
| R5_MNQ_RV10  | R5   | MNQ        | RV20 >= 1.0 |
| R7_MES_T30   | R7   | MES        | target $30 / stop $40 |
| R7_MES_T20   | R7   | MES        | target $20 / stop $30 |
| R7_MNQ_T30   | R7   | MNQ        | target $30 / stop $40 |
| R7_MNQ_T20   | R7   | MNQ        | target $20 / stop $30 |

N = 16. Every trial is logged in TRIAL_LEDGER.md, including failures. No trial may be dropped because it looks poor. Any implementation bug found after results requires a versioned erratum, a full rerun, and invalidation of affected old outputs.

## 8. Metrics (reported for every trial, IS and OOS)
Trades, win rate, average win, average loss, profit factor, net $ (base and 2x), average $/trade (expectancy), t-statistic of the mean trade, max drawdown ($, 1 contract, on the cumulative session P&L including flat days), annualized Sharpe from daily P&L (mean/std × sqrt(252)). Fraction of trades with gross profit < $100, and fraction with absolute net P&L < $100. IS vs OOS.

Multiple-testing correction, frozen:
- Primary: Bonferroni. A trial beats the zero-edge null only if its pre-specified bootstrap p-value is < 0.05/16 = 0.003125.
- Secondary (reported, not a sole gate): Deflated Sharpe Ratio (Bailey & López de Prado 2014) on OOS daily Sharpe with N=16, using the IS cross-trial variance of daily Sharpes to form the haircut, same formula as the prior study. A DSR probability > 0.95 would be supportive, not sufficient by itself.

Zero-edge bootstrap (primary statistical test, one-sided, OOS trades):
- Let T be the vector of OOS net $ per trade at base costs. Observed mean m = mean(T).
- If m <= 0, p = 1.
- If m > 0, form the zero-edge series Z = T − m. Draw 20,000 bootstrap samples of length |T| with replacement from Z (RNG seed 20261121). p = (1 + count of sample means >= m) / (20000 + 1).
- This is the test referred to in the pass criteria below.

Benchmarks (descriptive, same costs and slippage, 1 contract, RTH, flat at 15:55):
- (a) cash / flat = $0.
- (b) buy-and-hold the 15:55 close-to-close of the continuous contract is NOT used as a day-trading benchmark (rolls and overnight gaps).
- (c) Intraday long: long 1 contract at the 09:35 bar open + 1 tick, exit at the 15:55 close − 1 tick, every eligible session, same $1.30 RT.

## 9. Selection (IS only, written to SELECTION_FROZEN.json before OOS is run)
There is no "pick one variant then only evaluate that one on OOS." All 16 OOS results are logged. For the $2,000 equity-curve and +500% illustrations only, a single primary trial is frozen from IS:
- Eligible: IS trades >= 200 and IS net $ > 0 at base costs.
- Among eligible, pick the highest IS net $ at base costs.
- If none are eligible, pick the highest IS net $ among trials with IS trades >= 200 (or, if none have 200 trades, the highest IS net $ overall) and label the illustrations "failed IS / descriptive only."

## 10. Pass / fail (promotion criteria)
A trial SURVIVES (eligible for Independent Review only — not a paper or live instruction) if and only if all of the following hold:
1. IS net $ > 0 at base costs and IS net $ > 0 at 2x stress.
2. OOS net $ > 0 at base costs and OOS net $ > 0 at 2x stress.
3. OOS profit factor > 1.2 at base costs.
4. OOS trades >= 200.
5. The OOS zero-edge bootstrap p-value is < 0.003125 (Bonferroni 0.05/16).

Otherwise REJECT, or, if net $ is positive in both periods at base costs but another gate fails, MARGINAL (not eligible for review). Passing this backtest means only eligibility for independent review. It is not a paper-alert or live-trading authorization. No live rule will be changed on the basis of this file or its results.

## 11. Account / +500% illustrations (descriptive, not a recommendation)
Using the primary trial frozen in section 9, on its OOS trade list (even if the trial fails):
- (a) Fixed 1 contract on a $2,000 starting account: end equity, simple return, max drawdown in $ and % of start, equity-curve stats over the full OOS. Also report the same for $5,000 as a sensitivity, labeled as such.
- (b) Fraction of that trial's trades (IS, OOS, and combined) with net profit < $100 and with |net P&L| < $100.
- (c) Bootstrap of a +500% result in ~40 sessions: 10,000 paths, RNG seed 20261121, 40 sessions drawn with replacement from the OOS daily net P&L (including flat days). Report P(end equity >= 6 × start) and P(equity < $500) for (i) fixed 1 contract on $2,000 and (ii) aggressive contracts = floor(equity × f / stop_dollars) with f in {2%, 10%, 25%, 50%}, start $2,000, ruin = equity < $500, stop_dollars = the rule's hard stop in dollars (R2/R5 MES $50, MNQ $80; R7 T30 MES $40 / MNQ $40; R7 T20 MES $30 / MNQ $30). Repeat (c) on a zero-edge daily series (non-zero days de-meaned) to show leverage-plus-luck alone.
These illustrations cannot promote a failed trial.

## 12. Implementation audit (required before treating OOS as final)
After IS and before declaring OOS final: hand-check at least two R2 trades, two R5 trades, and two R7 trades against the 5-minute bars (entry = next open ± 1 tick; stop-first when both levels trade). Reconcile session counts, first/last timestamps, and a sample of daily volumes against `ohlcv-1d` if it was purchased, or against publicly visible CME settlement days. Document in DATA_CHECKS.md. An implementation correction after results is an erratum plus rerun, not a silent fix.

## 13. Evidence states
Possible states for each trial: RESEARCH, REJECTED, MARGINAL, REVIEW PENDING (only if it SURVIVES). This study will not itself open a paper trial or change live rules. Independent review, if ever requested, requires the researcher's separate approval and a reviewer who did not author this test.
