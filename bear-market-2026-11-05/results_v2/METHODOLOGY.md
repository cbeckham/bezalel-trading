# Audited backtests v2

## Common window
All strategies: **2008-01-11 → 2026-11-04** (4734 sessions)
Warmup lookbacks (200d SMA, 20d slope lag, 252d momentum) use prior history but equity curves start together.

## Data
- Yahoo Finance OHLC + Adj Close (`yfinance`, `auto_adjust=False`)
- Adjusted OHLC = OHLC × (AdjClose/Close)
- Cutoff 2026-11-04: raw closes match Robinhood official prior close (abs diff < $0.02)
- Nov 5 2026 excluded (live/incomplete during research)
- Cash: SHV until day before BIL inception (2007-05-30), then BIL — no backfilled BIL

## Execution
- Signal at CLOSE; fill NEXT session OPEN (no capturing overnight gap before decision)
- SH stops: conservative stop-before-TP; gap through stop fills at Open
- Costs one-way on each buy/sell notional only (no double-count on holds)
- Pretax only — no 40% terminal haircut

## Strategies (frozen)
- A flat6: hypothetical 6% APY calendar-day compound
- B BIL/SHV cash proxy buy&hold
- C trend-core **independent 1/3 sleeves** QQQ/XLK/SMH when each > own 200d (approx of live; NOT exact $150/1sh; NO RSI dip)
- D SPY 200d / cash
- E SPY 200d / else 10% SH + 90% CASH ETF
- F strict SH 10%: 5 closes <200d AND 200d < 200d[t-20]; exits +8%/−5%/10d/SPY>200d
- G month-end max 12m return among SPY/IEF/CASH if >0 else CASH

## Validation (not optimization)
Chronological split TRAIN 2008–2015 vs TEST 2016–2026-11-04 is **retrospective validation**, not true out-of-sample — rules were specified in 2026 after history existed. Do not claim OOS alpha.
