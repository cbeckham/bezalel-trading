# SPEC — DaviddDotTech 7-indicator stack on BTC (frozen before any results)

Written: 2026-12-20 ~08:35 PT, before fetching results. Prompt: the researcher, "Check against btc" (Dec 20, 2026).
Source: @DaviddDotTech slides, slide 8 stack. Parameters are exactly as on the slides. No parameter optimisation.

## Hypothesis
The slide-8 trend stack (McGinley baseline, ADX>25, Supertrend and RSI 50 confirmations, BB-width expansion filter, 1.5xATR stop, Donchian 20 exit) produces positive risk-adjusted returns on BTC after costs and is competitive with simply holding BTC.

## Indicators (computed on closed bars only)
- McGinley Dynamic 14: md[0] = close[0]; md = md[1] + (close - md[1]) / (0.6*14*(close/md[1])^4).
- ATR 14: Wilder (RMA of true range, seeded with SMA of first 14 TRs; TR uses prior close).
- ADX 14: Wilder DMI, DI length 14, ADX smoothing 14.
- Supertrend: ta.supertrend(3, 10) — ATR 10 (Wilder), multiplier 3, TradingView band-carry logic; direction -1 = bullish (stDir < 0), +1 = bearish.
- RSI 14: Wilder.
- BB width: ta.bb(close, 20, 2), population stdev (TradingView default); bbw = (upper-lower)/mid; compare with SMA(bbw, 20).
- Donchian: lowest(low, 20)[1] and highest(high, 20)[1] — the prior 20 bars, excluding the current bar.

## Signals (on closed bar t)
- Long entry: close > md and md > md[t-1] and adx > 25 and stDir < 0 and rsi > 50 and bbw > sma(bbw,20).
- Short entry (L/S variants): close < md and md < md[t-1] and adx > 25 and stDir > 0 and rsi < 50 and bbw > sma(bbw,20).
- Signals are only acted on when flat. No pyramiding, no direct reversal on the same bar.

## Execution (no lookahead)
- Entry fills at open[t+1].
- Fixed stop at entry: long = entry_price - 1.5*ATR[t]; short = entry_price + 1.5*ATR[t]. Checked on every bar from the entry bar t+1 onward: long exits at stop if low <= stop (at open if open <= stop, i.e. gap-through); short symmetric on high/open.
- Donchian exit: if still open at close of bar k and close[k] < lowest(low,20)[k-1] (long), or close[k] > highest(high,20)[k-1] (short), exit at open[k+1].
  - If the stop is gapped through at open[k+1] (open beyond stop), fill at open[k+1] and label it a stop exit (same price either way).
  - If a Donchian exit is pending and the stop is hit intrabar on bar k+1, the Donchian exit at the open is assumed to come first (it is scheduled at the open).
- If a stop-out happens intrabar, the bot is flat from that moment; a new entry may be signalled at that bar's close (filled next open).
- End of data: any open position is closed at the final close and labelled "end_of_data".
- Sizing: qty = (equity_at_signal_close * 0.01) / (1.5*ATR[t]); notional capped at 1.0x equity at entry (no leverage). Log share of trades where the cap binds and the maximum uncapped notional/equity.
- Equity compounds; mark-to-market at each bar close for the equity curve (used for drawdown/Sharpe).

## Data
- Primary: Coinbase Exchange public candles, BTC-USD, UTC. Daily 2018-01-01..2026-12-19; 4-hour from 2021-01-01 (or 2023-01-01 if unavailable) ..2026-12-19.
- Corroboration: Yahoo Finance BTC-USD daily (via yfinance) for daily closes; recent Dec 2026 prices also checked against Coinbase 4h-derived daily close.
- Missing bars: check for gaps; forward-fill only if any, and record.

## Trial budget (report all 4)
1. Daily, long-only (1x cap)
2. Daily, long/short (1x cap)
3. 4-hour, long-only (1x cap)
4. 4-hour, long/short (1x cap)
No other variants are tuned. Indicator sanity checks are allowed.

## Costs (per side, on traded notional, entry and exit)
- Base: 0.10% (Davidd's stated fee).
- Stress 1: 0.25%.
- Stress 2 (Robinhood spot-like): 0.95%.
- Funding is NOT modelled for L/S (would apply to perps; shorts on spot are not possible at Robinhood, so L/S is hypothetical).
- Tax not modelled.

## Evaluation windows
- Start: first bar at which all indicators (incl. the 20-bar SMA of BB width) are valid, plus 1 bar so entries fill at a real open. All benchmarks start at the same bar's open.
- Full window and time-ordered sub-windows, all labelled retrospective validation (not untouched OOS):
  - Daily: 2018–2022, 2023–2026, 2025–2026.
  - 4H: 2023–2024, 2025–2026 (and 2021–2022 if 4H data starts 2021).
  - Sub-windows are sliced from the continuous run's mark-to-market equity (positions carried across boundaries).

## Benchmarks (same window, same start)
1. BTC buy-and-hold (entry cost applied once).
2. Simple SMA trend, long-only: long when SMA20 > SMA100 (of closes), flat otherwise; signal on close, fill next open; same per-side cost. On 4H the SMAs are 20 and 100 *days* = 120 and 600 bars.
3. Matched-exposure buy-and-hold: constant weight w = strategy's average exposure (mean over bars of position notional/equity, shorts counted by absolute value) in BTC, rest in cash at 0% (hypothetical), rebalanced each bar, no costs. Also report time-in-market.

## Metrics
CAGR, total return, max drawdown (MTM), Sharpe (annualised, sqrt(365) daily / sqrt(2190) 4H, rf=0), profit factor, win rate, trade count, time in market, average exposure, turnover (sum of traded notional / average equity, per year), return excluding top 3 trades (remove their net P&L from final equity, additive approximation), 1x cap bind rate, max uncapped leverage.

## Pass/fail (pre-specified)
A variant is a PAPER CANDIDATE only if ALL hold at base cost:
1. Net CAGR >= BTC buy-and-hold CAGR on the full window, OR net CAGR > B&H with max drawdown no worse than half of B&H's.
2. Beats the matched-exposure benchmark on CAGR.
3. Stays positive (total return > 0) at Stress 1 (0.25%/side).
4. Positive total return in each time-ordered sub-window.
5. Total return excluding top 3 trades > 0.
6. At least 30 trades.
Otherwise:
- RESEARCH ONLY if positive after base costs and beats matched-exposure on a risk-adjusted basis but fails any of the above.
- REJECT if negative after base costs, or fails to beat matched-exposure and buy-and-hold with no drawdown advantage.
Even a pass means only eligibility for independent review, never a trading instruction.

## Audit
Manually recompute 3 representative trades (1 winner, 1 ATR stop-out, 1 Donchian exit): indicator values at signal bar, fill prices, stop level, exit reason, P&L and costs.

## Implementation notes added after freezing, before interpreting results (errata log)
- 2026-12-20: Coinbase Exchange API rejects granularity=14400 ("Unsupported granularity"). 4H bars were built by resampling Coinbase 1h candles into UTC 4h buckets (00/04/08/12/16/20). Incomplete trailing bucket dropped.
- 2026-12-20: Evaluation windows fixed to start 2018-01-01 (daily) and 2021-01-01 (4H) per the data section; earlier bars are warm-up only. 1h data extended back to 2020-07-01 so the 600-bar (100-day) SMA benchmark is warmed up by 2021-01-01.
- Bug fixes before any results were read: BB-width series index alignment (all-NaN), trade-record key names. No rule or parameter changed.
