# PREREGISTRATION — "Dumbest Scalping Strategy" (FB reel 1622549582661778)
Frozen: 2026-11-28 (America/Los_Angeles), before any strategy backtest output was produced.
Author: Grok Bot Technical Analyst (executor). Status: RESEARCH. No trading authority. No Databento spend permitted ($0 cap; metadata.get_cost only).

## Hypothesis
Claim under test (video): fading 5-minute candles that close completely outside an EMA(20) high/low channel, after an inside-bar or engulfing confirmation, "consistently" profits ("$10,000 every month").
Economic rationale offered: short-term mean reversion after overextension. Null hypothesis: after realistic costs, expectancy per trade <= 0 and the rule does not beat random entries with matched risk/holding time.

## Exact rules (from strategy-rules.md, used verbatim; no tuning)
- Bars: 5-minute OHLC. EMA length 20, alpha=2/21, seeded with the first value, continuous across sessions (on RTH-only index series the EMA runs over RTH bars only).
- U=EMA20(high), C=EMA20(close), L=EMA20(low), each including the current closed bar.
- Long pattern on closed bars (m = mother, k = confirmation, k = m+1):
  both bars fully below their own L (high_m < L_m and high_k < L_k);
  bullish inside: m red (close<open), k green (close>open), high_k < high_m and low_k > low_m;
  bullish engulfing: m red, k green, high_k > high_m and low_k < low_m.
  (Rule 1 "a fully-below candle first" is automatically satisfied by the fully-below mother; intervening bars are allowed; a re-entry into the band voids nothing extra because both pattern bars must be fully below.)
- Dojis (close==open) never count as red/green.
- Entry: buy stop at high_k, valid for bar k+1 only. Fill if high_{k+1} > high_k; fill price = max(open_{k+1}, high_k) (gap through -> open). Else cancel.
- Stop: low_k. Target: touch of C of the PRIOR bar (C_{t-1}) during bar t. On the fill bar the target level is C_k.
- Exit check order inside each bar (conservative): if open gaps beyond stop -> exit at open; else if open gaps beyond target -> exit at open; else if stop touched -> stop (stop-first even if the target was also touched); else if target touched -> exit at target level.
  On the fill bar, only the part of the bar after the fill is unknowable, so the fill bar is also checked with stop-first.
  If, at fill, the target is already on the wrong side (long with C_k <= fill price), the trade exits at the fill price as a scratch (still pays costs).
- Short: exact mirror (fully above U, bearish inside/engulfing with green mother/red confirmation, sell stop at low_k, stop high_k).
- 1 unit, one position at a time, signals ignored while in a trade, no compounding, no time stop.
- Index series (RTH only): any open position is closed at the close of the last RTH bar of the session (no overnight holding, implied by "RTH only"); a pending order cannot carry into the next session. FX: no forced exit (24x5, weekend gap handled by gap rule).
- R per trade = |entry - stop|. Trades with R <= 0 are impossible by construction (stop at k's far extreme).

## Markets and data (free only)
Primary: EURUSD 5m, built from HistData.com free M1 bid bars (EST fixed UTC-5, no DST), resampled to 5m (label = bar open). If unavailable, Dukascopy.
Secondary: S&P 500 and Nasdaq-100 5m RTH 09:30–16:00 America/New_York.
 - Full 10y free proxy: HistData.com SPXUSD / NSXUSD M1 (index CFD-style quotes, not futures) — labeled PROXY.
 - Real futures corroboration (already-cached, already-paid Databento MES.v.0/MNQ.v.0 1m, 2019-05-06..2026-11-20; $0 new spend): run on that sub-window only, labeled as shorter window.
 - Missing ES/NQ futures 5m for 2016-12..2019-05 and full ES/NQ: Databento metadata.get_cost estimate only. NO download.
Window: 2016-12-01 to 2026-11-27 (last available bar). Any shorter coverage will be stated in every result.

## Splits
In-sample (IS): 2016-12-01 00:00 to 2023-11-30 23:59 (~7y).
Out-of-sample (OOS): 2023-12-01 to end (~3y). There are no parameters to fit, so IS/OOS is a stability check; OOS results are computed in the same single run after this file is hashed. Caveat: the MES/MNQ cache and 2023+ index data were viewed by earlier, different strategy studies on this box (not this rule), so OOS is untouched for THIS rule only.

## Costs (per round trip, 1 unit, in price units)
EURUSD (100k): data is bid-only, so spread is charged as a cost: 0.8 pip spread (typical ECN avg incl. off-hours) + commission $7/100k round trip (0.7 pip) + slippage 0.2 pip per stop-type fill (entry stop and stop-loss; target exit modeled as a touch fill with 0.2 pip too) => base = 0.8 + 0.7 + 0.4 = 1.9 pips (0.00019) round trip. Stress = 2x base.
ES/SPX: 1 tick (0.25) slippage per side + commission $2.50 RT per ES-equivalent... modeled in points: base = 0.25*2 + 0.05 = 0.55 pt RT (MES: $0.62/side = 0.248 pt RT; ES $4.5 RT = 0.09 pt). Base = 0.60 pt RT. Stress = 2x.
NQ/NDX: base = 0.25*2*2 (1 tick each side, NQ ticks are often 2+ under stress; use 2 ticks per side) + 0.10 = 1.10 pt RT. Stress = 2x.
(CFD proxy series carry the same point costs as futures; real CFD spreads are usually wider, so this is generous.)
Zero-cost run: reference only, never a verdict input.

## Metrics
Trades, long/short counts, win rate, avg win R, avg loss R, profit factor (in price), expectancy per trade in R and in price/$ (EURUSD $ per 100k; ES $50/pt, NQ $20/pt, also micro), total P&L, max drawdown (closed-trade equity, price units/$), yearly breakdown, trades/month, average $/month at 1 standard unit.
Benchmarks: (a) buy-and-hold 1 unit over the same window (ES/NQ points & $, max DD); (b) random-entry control: 1,000 Monte Carlo runs, same number of trades per year, entry at random 5m bar opens in the same series, side copied from a randomly drawn real trade, stop distance = that real trade's R, exit at stop (stop-first) or at the close after the same number of bars that real trade was held; same costs. Report strategy percentile vs random.
Uncertainty: bootstrap 95% CI of after-cost expectancy per trade (10,000 resamples).

## Pass/fail (frozen)
PASS for "eligible for independent review" requires ALL on the primary market (EURUSD), base costs:
 1. IS and OOS profit factor >= 1.15 and after-cost expectancy > 0;
 2. bootstrap 95% CI lower bound of OOS expectancy > 0;
 3. after-cost expectancy above the 95th percentile of the random-entry control in both IS and OOS;
 4. still positive under 2x cost stress.
Otherwise: REJECT. Index results are secondary and cannot rescue a failed primary.
Also report: does the average $/month at 1 standard lot come anywhere near $10,000?

## Trial budget (frozen)
T1 main (5m, touch exit) x {EURUSD, SPX, NDX, MES, MNQ} x {base, zero, stress}.
Sensitivities (reported, cannot change the verdict): S1 close-through-C exit (exit at the close of the first bar that closes at/through C_t); S2 15m bars (resampled from the same M1). Total distinct rule variants: 3. All are logged in TRIAL_LEDGER.md, winners and losers.
