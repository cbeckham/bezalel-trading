# Extracted strategy: "Dumbest Scalping Strategy" / "STUPID strategy" ($10,000 Every Month)

Source: Facebook reel 1622549582661778, page TRADING CHART (id 61587878702140)
Posted: 2026-10-18 14:11 PDT. Duration: 11:06. Caption is the title only.
Primary spoken rules: 5:24–8:52 in transcript.txt. Worked examples: 8:52–11:06.
Do NOT use the opening Gemini prompt as the rule set; it is incomplete (inside-bar only, no stop/next-bar cancel/full-candle filter).

## Indicators (same chart, length 20, standard EMA with 2/(n+1) smoothing)
- Upper band: EMA(20) of candle highs
- Center / middle / target line: EMA(20) of candle closes
- Lower band: EMA(20) of candle lows
Together called the "EMA channel" or "dynamic value band."

## Timeframe and universe
- Primary: 5-minute charts (stated: "It's a scalping strategy, so we will use it on the five minute charts.")
- Also claimed to work on other timeframes (day/swing) without a second specified default.
- Speaker says he uses it on all major forex pairs and US indices (SPX, NASDAQ, "and more"), and "any instrument with liquidity."
- Worked examples: EURUSD 5-minute only.
- On-screen "Works on these and more" watchlist: SPX, NDQ, DJI, VIX, DXY, AAPL, TSLA, NFLX, USOIL, GOLD, SILVER, EURUSD, GBPUSD, USDJPY.

## Pattern definitions (two-candle, closed bars; colors required)
Bullish inside bar: red mother (close < open) then smaller green (close > open) whose high is below the mother's high and low is above the mother's low (entire range inside).
Bearish inside bar: green mother then smaller red, entire range inside the mother.
Bullish engulfing: red then bigger green whose high is higher than the prior high and low is lower than the prior low (full range engulf, not body-only).
Bearish engulfing: green then bigger red, full range engulf (high above prior high AND low below prior low).

## Long (buy) rules — use these as the official rule set
1. A closed candle forms completely below the lower 20-EMA: even its high must be below the lower EMA.
2. After that, wait for a bullish inside bar OR bullish engulfing bar whose entire pattern stays completely below the lower EMA (even the highs below the lower EMA). Intervening outside candles are allowed (example: "the price moves even lower before finally forming this bullish inside bar"). If price comes back into the band first, the setup is void until a new fully-below candle appears.
3. After the confirmation candle closes, place a buy stop above the high of that confirmation candle (the inside or engulfing candle, not the mother).
4. The order is valid only for the immediately next candle. If that candle does not trigger it, cancel. Do not leave it working.
5. If filled: stop-loss below the low of the confirmation candle; target is a touch of the center EMA (20 EMA of closes). Exit when price touches the center line, no matter what.

## Short (sell) rules — mirror image
1. A closed candle forms completely above the upper 20-EMA: even its low must be above the upper EMA.
2. Then a bearish inside bar OR bearish engulfing bar staying completely above the upper EMA (even the lows above the upper EMA).
3. Sell stop below the low of the confirmation candle, valid only for the next candle; else cancel.
4. If filled: stop-loss above the high of the confirmation candle; exit when price touches the center EMA, no matter what.

## Stated but unspecified
- Position sizing: none. Default: 1 unit / 1 lot, no compounding, one position at a time, ignore new signals while in a trade.
- Session/hours filter: none. Default: trade all sessions on FX; all regular hours on indices.
- Costs: none mentioned. Must still apply realistic spreads/commissions/slippage, especially on 5-min scalps.
- Same-bar stop and target: not specified. Default: conservative — if both could be touched in the fill bar or a later bar, assume the stop is hit first unless the open gaps through the target.
- "Above/below" vs at the extreme: speech says place the order above the high / below the low; on-screen markers sit on the confirmation candle's high/low. Default: stop order at the confirmation extreme; fill if the next bar trades beyond it (buy if next high > confirmation high; sell if next low < confirmation low). If the next bar gaps through, fill at that bar's open.
- EMA comparison timing: not specified. Default: on a closed bar t, compare that bar's high/low to the EMA computed through bar t (standard TradingView include-current-bar). For the live target, to avoid using the in-progress close inside EMA(close), use the prior bar's 20-EMA of close as the intra-bar touch level; also report a close-through-EMA exit as a sensitivity.
- Doji (close == open): not specified. Default: it does not count as the required green or red candle.
- No pyramiding, no trailing stop, no time stop, no news filter.

## Claims (quotes)
- Title/caption: "How this STUPID strategy makes me $10,000 Every Month"
- "the dumbest scalping strategy that consistently catches profitable trades."
- "It uses a simple triple EMA trick to spot instant reversal signals with crazy accuracy."
- "You can use it for scalping, day trading, or swing trading. It works for all types of trading without losing much accuracy."
- "And almost every time, the price then reverses and moves back to the moving averages."
- No win rate, no sample size, no date range, no equity curve, no costs, and no desk-level backtest are shown. Two cherry-picked EURUSD 5-min cartoons are the only "results."
