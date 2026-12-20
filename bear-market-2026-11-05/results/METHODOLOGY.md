# Bear-market backtests — 2026-11-05

## Scope
Research-only. No live trades, no strategy/routine activation.

## Capital & cutoff
- Start capital: $930.66
- History cutoff (verified full session): **2026-11-04**
- Common sample start: **2007-06-01** (BIL cash-proxy era)
- SH actual prices from inception **2006-06-21** (no synthetic inverse)

## Data
- Source: Yahoo Finance daily via `yfinance`, `auto_adjust=False`
- Adjusted OHLC = raw OHLC × (Adj Close / Close) for dividend/split consistency
- Cash proxy: **BIL**; **SHV** bridge before BIL inception
- Flat **6% APY**: HYPOTHETICAL constant compounding (calendar-day). **Not** historical guaranteed savings; **not** a seamless overnight brokerage↔savings transfer model

## Execution (frozen, no tuning)
- Signal at close → fill **next session Open**
- SH stops: if Open gaps through stop, fill at Open; else if Low ≤ stop, fill at stop
- One-way costs: 5 / 10 / 25 bps (primary **10 bps**)
- Fractionals assumed; whole-share SH / tiny-sleeve affordability **not** enforced
- Settlement / GFV / unsettled cash **not** modeled

## Strategies
| ID | Rule |
|----|------|
| A_flat6_hypothetical | Constant 6% APY on cash |
| B_bil_cash_proxy | 100% BIL/SHV buy-and-hold |
| C_trend_core_approx | Equal-weight QQQ/XLK/SMH when each > own 200d else cash (**approx**, no RSI dip overlay) |
| D_spy_200d_cash | 100% SPY if close>200d else cash |
| E_spy_200d_sh10 | SPY if >200d; else 10% SH + 90% cash |
| F_strict_sh_gate_10pct | Cash default; 10% SH after 5 closes <200d AND 200d declining over 20d; exits +8%/−5%/10 days/SPY>200d |
| G_monthly_spy_ief_cash | Month-end: hold best of SPY/IEF/CASH by 12m return if >0 else cash |

## Explicitly NOT claimed exact
- Live Robinhood $150 fractional / 1-share XLK sizing
- RSI(2) dip overlay
- Options (paused)
