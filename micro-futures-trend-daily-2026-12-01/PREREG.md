# PREREGISTRATION — Daily micro-futures trend following (55/20 Donchian + 3xATR)

Written: 2026-12-01 (PT), before any data for this study was downloaded or any result was computed.
Authorized by the researcher  "Run it."; scope add : account-size sweep / minimum profitable account).
Research only. No accounts, no orders, no live-rule changes. Process: strategy-validation-and-promotion skill.
Frozen file; any later change goes in a dated, versioned ERRATA section below the hash line, never silent edits.

## 1. Hypothesis and rationale
Time-series momentum / Donchian breakout trend following across diversified futures (equity index,
gold, crude, euro) earns positive risk-adjusted returns because trends persist (slow information
diffusion, hedging pressure, crisis convexity). This is the well-published "Turtle-style" 55/20 system,
so the idea itself is NOT new to the literature; IS (2010-2023) is retrospective validation of a
published idea, not untouched evidence. OOS 2024-01-01..2026-11-30 has never been run by this desk.

## 2. Data (Databento GLBX.MDP3, ohlcv-1d, stype parent: ES.FUT NQ.FUT RTY.FUT GC.FUT CL.FUT 6E.FUT)
- Window 2010-06-06 .. 2026-12-01 (exclusive) → bars through 2026-11-30. RTY on CME starts 2017-07.
- Quoted cost before pull: ~$10.43 total (CL $7.80 because spreads are included). Budget cap $30.
- Spreads (symbols containing '-') and non-outright symbols are dropped. Only outright contracts used.
- Signals use parent full-size prices; P&L uses MICRO point values (micros track the same index/
  commodity at 1/10 size; parent history is longer). Label: proxy — micro fills assumed at parent prices.
- Last trading day of each contract inferred as its last daily bar (expiry dates are known in advance
  in reality, so not leakage). Contracts still trading at the end have no inferred expiry.
- SPY + ^IRX (cash) reuse hmm-spy-2026-11-30/data/processed/spy_panel.csv (Yahoo).

## 3. Contract months, roll, back-adjustment
- Eligible months: ES/NQ/RTY/6E H,M,U,Z; GC G,J,M,Q,V,Z; CL all 12.
- Held contract = nearest eligible contract not yet rolled. Roll from current to the next eligible
  contract at the OPEN of day t when EITHER (a) next contract's volume on t-1 > current's volume on
  t-1 (volume shift) OR (b) t is 5 trading days (in that market's bars) before current's last trading day.
  GC/CL extra guard: force roll no later than 5 trading days before the 1st calendar day of the
  delivery month (GC) / before last trading day (CL, same as b). Never roll backwards.
- Back-adjusted continuous series (additive / Panama): at each roll, gap = close(new, t-1) - close(old, t-1);
  all history before t shifted by gap. Signals/ATR/SMA computed on the adjusted series.
- Roll execution for an open position: sell/buy old at open of t and open same-size position in new at
  open of t; charged 2 sides of commission + slippage per contract.

## 4. Rules (all on daily closes of adjusted series; orders filled at NEXT day's open of the held contract)
- Long entry: close_t > max(close_{t-55..t-1}) (55-day closing breakout).
- Short entry: close_t < min(close_{t-55..t-1}).
- ATR(20): Wilder ATR on adjusted OHLC, 20 days.
- Initial/trailing stop (on closes): long exit if close_t < max(close since entry) - 3*ATR20_t;
  short exit if close_t > min(close since entry) + 3*ATR20_t.
- Channel exit: long exit if close_t < min(close_{t-20..t-1}); short exit if close_t > max(close_{t-20..t-1}).
- Exit filled next open. Stop-and-reverse not allowed same day; a new entry needs a new signal day while flat.
- Re-entry allowed on any later day the entry condition is true while flat.
- 200-day filter variant (F): long entries only if close_t > SMA200_t; short only if close_t < SMA200_t.
  Filter applies to entries only.
- Variant grid (fixed, 4 trials): LS_F (PRIMARY), LS_noF, LO_F, LO_noF. LO = long-only.

## 5. Sizing and caps
- equity_t = account equity marked at close t (start equity per run, no deposits/withdrawals).
- Stop distance D = 3*ATR20_t points. contracts = floor(0.005*equity_t / (D * micro_PV)).
- Micro point values: MES 5, MNQ 2, M2K 5, MGC 10, MCL 100, M6E 12500.
- Equity cluster (MES, MNQ, M2K): sum of entry risk (contracts*D*PV) of open cluster positions ≤ 1.0% of equity.
- Gross notional cap: sum |contracts|*price*PV ≤ 2.0x equity (checked at entry using signal close).
- New trade size is reduced to fit caps; if 0 contracts → skipped. Skips counted separately:
  (i) round-down-to-zero from 0.5% risk rule ("untradeable"), (ii) cluster cap, (iii) notional cap.
- Margin (reporting only, not a constraint): approx initial margin as fraction of notional
  MES/MNQ/M2K 7%, MGC 6%, MCL 10%, M6E 3% (approximation of recent CME levels; labeled). Report
  avg and peak margin/equity. If peak margin/equity > 100% it is flagged as infeasible.
- Running equity ≤ 0 → account blown, run stops.

## 6. Costs
- Commission $0.85 per micro contract per side (all-in broker+exchange+NFA, conservative).
- Slippage 1 tick per side: MES $1.25, MNQ $0.50, M2K $0.50, MGC $1.00, MCL $1.00, M6E $1.25.
- Applied on entry, exit and both legs of every roll. Stress: 2x (2 ticks + $1.70).
- No interest on idle cash in primary metrics (excess-return basis). Reported separately with ^IRX
  T-bill accrual on equity, labeled hypothetical.

## 7. Periods
- Warm-up: first 200 adjusted bars per market not tradable (RTY joins after its own warm-up).
- IS: 2010 first tradable day .. 2023-12-31. OOS: 2024-01-01 .. 2026-11-30.
- Each period is a separate run starting FLAT with the stated starting equity (indicators use all prior data).

## 8. Account-size sweep 
Starting equity: $5k, $10k, $15k, $25k, $35k, $50k, $75k, $100k — all 4 variants, IS and OOS.
Report at each size: net P&L after costs/rolls, CAGR, max DD, Sharpe, PF, trades, % of signals skipped
for round-down-to-zero (and cap skips), avg/max # markets held at once, avg/peak margin/equity,
random-control percentile.

## 9. Benchmarks
- Random-entry controls: per market, keep the strategy's actual trades' count, directions and holding
  lengths (in bars); place them at random non-overlapping start dates inside the same period/market
  (random permutation of trade blocks and the idle gaps). Same sizing (0.5% / 3ATR at the random entry),
  same caps and costs, same engine. 200 seeds for every variant x size x period. p = share of seeds with
  net P&L ≥ strategy net P&L.
- Buy-and-hold MES: 1.0x notional, fractional contracts (excess return, rolled per same schedule, roll costs at micro costs ignored for fractional), plus version with T-bill.
- SPY 200-day rule: hold SPY (adj close total return) when prior close > SMA200 else cash (^IRX); 5 bp per switch. Plus SPY buy-and-hold.

## 10. Metrics
CAGR (from daily equity), max drawdown, Sharpe (daily, annualized sqrt 252, zero rf on excess basis),
profit factor (gross trade wins / gross trade losses, net of costs), trade count, % winners, avg hold.

## 11. Pass/fail (decision at the $50k reference size; size sweep determines minimum)
Bonferroni over 4 variants.
IS gate (all): net CAGR > 0; PF > 1.2; Sharpe > 0.4; random p < 0.0125.
OOS gate (all): net P&L > 0; PF > 1.1; random p < 0.10; net P&L > 0 under 2x cost stress; max DD ≤ 25%.
- PAPER-TEST CANDIDATE: a variant passes IS gate and full OOS gate (primary LS_F preferred; a
  non-primary variant passing is reported as such and still needs independent review).
- MARGINAL: passes IS gate and OOS net P&L > 0 but fails ≥1 other OOS criterion.
- REJECTED: otherwise.
Concentration (reported, downgrades candidate→marginal if failed): OOS net P&L stays > 0 after removing the
single best market.

## 12. Minimum account size definitions (per variant; headline = primary or best-passing variant)
- Break-even minimum: smallest swept size S with OOS net P&L > 0 (base costs) and OOS net P&L > 0 at
  every larger swept size.
- Robust minimum: smallest swept size S such that at S and every larger size: IS net > 0, OOS net > 0,
  OOS random p < 0.10, OOS net > 0 at 2x costs, and peak margin/equity ≤ 50%.
- If no size meets a definition: state "no swept account size meets it" plainly.

## 13. Not allowed after viewing results
No changing lookbacks, stop multiple, risk %, caps, cost model, roll rule, markets, or split.
Bugs found after results → ERRATA with rerun, all versions kept.

---
## IMPLEMENTATION CLARIFICATIONS (v1.1, appended 2026-12-01 ~20:05 PT after data download and a raw-format
## inspection only — symbol lists/row counts; NO signals, trades or P&L computed yet)
C1. Signal episodes: per market and variant, the entry/exit rules run as a sizing-independent state machine
    on the adjusted series ("episodes"). The portfolio takes an episode only if sizing+caps give ≥1 contract
    on its entry-signal day; a skipped episode is sat out to its exit (no daily re-attempts). This is what
    "% of signals skipped" counts.
C2. Databento ohlcv-1d bars are UTC-calendar-day aggregates of trades (not CME settlement sessions);
    "close" = last trade before 00:00 UTC. Labeled as such; signals/fills use these bars.
C3. Contract identity uses instrument_id (1-digit-year symbols such as ESH0 repeat for 2010 and 2020);
    expiry year = smallest year ≥ first-bar year matching the symbol's year digit(s).
C4. Positions still open at a period's end are closed at the final close with exit costs charged.
C5. Random controls reuse the episodes (count, direction, holding length in bars) of the same variant,
    market and period, placed uniformly at random without overlap, ≥1 idle bar between episodes.
C6. (appended before any signal/P&L computation) Databento UTC-day bars include a short Sunday-evening bar
    (Globex reopen). Sunday (and any Saturday) bars are merged into the next day's bar (open=Sunday open,
    high/low max/min, close=Monday close, volume summed), so 1 bar = 1 CME session. Contract-year decoding
    for 1-digit years uses the expiry month nearest the contract's last bar (expired) or the first year whose
    contract month is ≥ the data end (live). GC first-notice guard counts business days (np.busday_count).
