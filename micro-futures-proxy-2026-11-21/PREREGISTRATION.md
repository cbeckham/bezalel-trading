# PREREGISTRATION — Intraday micro-futures rule sets (MES / MNQ)
Frozen: 2026-11-21 09:50 PT, BEFORE any backtest result was computed or viewed.
Status: RESEARCH ONLY. No trading authority. No live rules, accounts or data purchases.
Requested by the researcher: "Figure out some rules that might work and backtest."

## 1. Rationale
a friend's day-trades MES/MNQ, tags trades by chart pattern, uses volume (likely VWAP / volume profile),
possibly spreads. We test the commonly taught, codifiable versions of those ideas. Prior (from the 11/21 brief):
most retail intraday rules do not survive costs; expect most to fail.

## 2. Data (free only; proxies labeled)
- PRIMARY (proxy): Dukascopy 1-minute bid bars, `USA500.IDX/USD` (S&P 500 cash-index CFD) -> MES proxy;
  `USATECH.IDX/USD` (Nasdaq-100 CFD) -> MNQ proxy. 2023-01-01 .. 2026-11-20. Resampled to 5-minute bars.
  PROXY LIMITS: tracks the cash index, not the future (basis ~constant intraday, ignored); "volume" is Dukascopy
  liquidity-provider volume, NOT CME exchange volume -> all volume filters use RELATIVE volume only.
- CROSS-CHECK (real futures, short): Yahoo Finance `ES=F` / `NQ=F` 5-minute bars, 2026-09-14 .. 2026-11-20
  (~50 sessions; continuous front month; real CME volume). Overlaps the holdout, so it is a data-source check,
  NOT independent evidence.
- Session: RTH only, 09:30-16:00 America/New_York. Days with <70 RTH 5m bars are dropped (half days/gaps).
- Point values: MES $5/pt, MNQ $2/pt. Tick 0.25 pt both (MES $1.25, MNQ $0.50).

## 3. Split (time-ordered)
- IN-SAMPLE (IS): 2023-01-03 .. 2025-06-30. Variant selection uses IS only.
- HOLDOUT (OOS): 2025-07-01 .. 2026-11-20. Evaluated once, after IS selection is written to the ledger.

## 4. Execution model (all rules)
- Signal on 5m bar CLOSE; entry at NEXT bar OPEN plus 1 tick adverse slippage.
- Fixed hard stop (points from entry). Stop/target checked on bar high/low; if both touched in one bar,
  STOP is assumed first (conservative). Stop fills at stop price + 1 tick adverse slippage (gaps: worse of open/stop).
- Flat by session close: any open position exits at the 15:55 bar close (no overnight).
- One position at a time per rule/instrument. Max trades/day per rule as stated.
- Costs per contract, round trip: commission+exchange+NFA $1.40 + slippage 1 tick/side (MES $2.50, MNQ $1.00 RT).
  => base RT: MES $3.90, MNQ $2.40 (slippage already applied in prices; $1.40 deducted in $).
  STRESS 2x: commission $2.80 + 2 ticks/side.
- Base hard stops: MES 10 pts ($50); MNQ 40 pts ($80).

## 5. Rule sets (exact)
Notation: VWAP = session cumulative sum(typical*vol)/sum(vol), typical=(H+L+C)/3. RV20 = bar vol / mean vol of
prior 20 bars (same session allowed back into prior session). TOD-RV = bar vol / mean vol of the same
time-of-day bar over prior 20 sessions.

R1 VWAP pullback in trend. Window 10:30-15:00. Long if: close>VWAP, VWAP > VWAP 6 bars ago, EMA20(close) > VWAP,
  bar low <= VWAP + 0.1*stop, close > open, RV20 >= 1.2. Short mirror. Target 2.0 x stop. Max 2 trades/day.
R2 Opening-range breakout + relative volume. OR = high/low of 09:30-10:00. Window 10:00-12:00, first qualifying
  signal only: long if close > OR high and TOD-RV >= 1.5; short mirror. Target 2.0 x stop, else time exit. 1/day.
R3 VWAP 2-sigma fade. sigma = sqrt(volume-weighted variance of typical price around VWAP, session to date).
  Window 10:00-15:00. Short if high > VWAP+2sigma and close < VWAP+2sigma; long mirror at -2sigma.
  Target = VWAP at signal time (skip if distance < 0.3 x stop). Max 2/day.
R4 Prior-day value-area rejection. Prior RTH profile: each 5m bar's volume assigned to its typical price, bins of
  0.05% of prior close; POC = max-volume bin; value area = 70% of volume expanded from POC. Window 09:45-14:00:
  short if high > VAH and close < VAH (and open of day > VAL); long if low < VAL and close > VAL (open < VAH).
  Target = prior POC; skip if target distance < 0.5 x stop. 1/day.
R5 Mechanical double top/bottom + head-and-shoulders (5m). Pivot high/low = fractal with 3 bars each side
  (known only 3 bars after the pivot; no lookahead). Double top: last two pivot highs within 0.10% of each other,
  >= 6 bars apart, intervening pivot low (neckline) >= 0.20% below the lower top. H&S top: last three pivot highs,
  middle >= 0.05% above both shoulders, shoulders within 0.15%, neckline = lower of the two intervening troughs.
  Short when a bar closes below neckline within 12 bars after the last pivot is confirmed, with RV20 >= 1.2.
  Bottoms mirror. Target = pattern height (top - neckline), capped 3 x stop, floored 1 x stop. Window 10:00-15:30. Max 2/day.
R6 MNQ-vs-MES spread (ratio z-score). s = ln(NDX) - ln(SPX) on 5m closes; z = (s - mean)/std over prior 24 bars
  (same session). Window 11:30-15:00. z > +2.0: short spread (short 2 MNQ, long k MES); z < -2.0: long spread.
  k = round(2*2*NDX_prevclose / (5*SPX_prevclose)) (dollar-neutral). Exit when z crosses 0, or spread loss
  >= $150 per unit (checked on bar closes, filled next open), or 15:55. Costs: per contract on all legs. 1/day.

## 6. Trial budget (frozen): 33 trials
R1-R5 x {MES, MNQ} x 3 variants = 30: V0 base stop; V1 stop x0.6; V2 stop x1.6 (targets scale with stop where
stop-based). R6 x 3 variants: z-threshold 2.0 (V0), 1.5 (V1), 2.5 (V2).
No other variants. Every trial is logged in TRIAL_LEDGER.md, including failures. Any bug fix after results ->
versioned erratum + full rerun.

## 7. Metrics
Trades, win rate, avg win, avg loss, profit factor, net $ per contract (base & 2x), avg $/trade, t-stat of mean
trade, max drawdown ($, 1 contract), daily Sharpe-ish (mean/std of daily P&L x sqrt(252)), IS vs OOS.
Multiple testing: Deflated Sharpe Ratio (Bailey & Lopez de Prado 2014) on the OOS daily Sharpe with N=33 trials,
and a Bonferroni note (alpha 0.05/33).
Benchmarks: (a) flat/cash = $0; (b) intraday long 1 contract 09:35 open -> 15:55 close every day, same costs.

## 8. Selection and pass/fail (per rule/instrument)
- Selection: per rule/instrument, pick the variant with highest IS net $ at BASE costs among variants with >= 100 IS trades.
- IS PASS: >= 100 trades, PF >= 1.15 (base), net > 0 at 2x stress.
- SURVIVES (eligible for Independent Review only): IS PASS AND OOS >= 50 trades, OOS PF >= 1.10 (base),
  OOS net > 0 at 2x stress, OOS t-stat >= 2.0.
- "Marginal": OOS net > 0 at base but fails another OOS test. Not eligible.
- Passing = eligibility for review / paper alerts proposal ONLY. Not a paper or live instruction.

## 9. Account / ruin illustration (descriptive, not a recommendation)
Using the best MES trial's OOS trade list (even if it fails): (a) fixed 1 MES on $2,000 and $5,000;
(b) Monte Carlo bootstrap (10,000 paths, 40 sessions) at aggressive sizing (contracts = floor(equity x f / $50 stop),
f in {2%, 10%, 25%, 50%}), ruin = equity < $500; also P(+500% in 40 sessions). Plus the same with zero-edge
(trades de-meaned) to show leverage+luck alone.
