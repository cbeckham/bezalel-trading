# Options deep dive: small-account (~$1,000) options sleeve, 2026-10-24
Prices are from the 10/23 close. No orders were placed. Scripts: opt_bt.py and sens.py. Results: options_results.csv, options_sensitivity.csv and cboe_index_results.csv. Data is in data/.

## Bottom line
1. **Options Level 2 constraint (illustrative retail tier).** Level 2 allows long calls and puts, covered calls and cash-secured puts, but no spreads (no debit spreads, credit spreads, iron condors or calendars). Spreads require Level 3 approval. Under Level 2, the only defined-risk choice is a single long call or put.
2. **Illustrative sleeve size: ~$1,000, all cash.**
3. **No defined-risk options strategy reached $160 a month on $974 in any test**, whether real CBOE indexes or my models. The best modeled result is about $20–45 a month before realistic costs, and close to $0 after them.
4. **The edge (the volatility risk premium) is real but thin.** Fill quality decides whether it shows up at all. With 2 contracts at about $2 wide, $0.01–0.02 of slippage per leg is the difference between a small profit and a loss.

## Evidence (research)
- **Volatility risk premium:** implied volatility is usually higher than the volatility that follows, so option sellers earn a premium (Carr & Wu 2009; Bakshi & Kapadia 2003). Index puts are the most overpriced options (Bondarenko 2003/2014, "Why are put options so expensive?"). This is the only well-documented, durable options edge.
- **CBOE strategy indexes (real, fully collateralized, SPX):** PUT, which sells cash-secured puts, matched about equity returns with lower volatility (Wilshire 2016 and Bondarenko 2019 CBOE studies). CNDR (iron condor) and BFLY (butterfly) did poorly over 2007–2026 (see below).
- **Managing at 50% profit or 21 DTE (tastytrade-style studies):** this mostly smooths the P&L and raises the win rate. It doesn't create the edge. These studies are vendor research, not peer-reviewed.
- **Earnings IV crush:** implied volatility is usually overpriced into earnings, so selling earns on average but with fat tails (Dubinsky, Johannes, Kaeck & Seeger 2019). Gao, Xing & Zhang (2018) find long straddles a few days *before* the announcement earned positive returns. Single-stock spreads need Level 3, and I have no free history of single-stock option prices, so this wasn't backtested.
- **Post-earnings drift:** the drift has weakened sharply in large caps since the 2000s (Martineau 2022, "Rest in peace post-earnings announcement drift"). Weak evidence for buying calls on it.
- **Buying options in general:** long calls and puts earn negative average returns, especially out-of-the-money and short-dated ones (Coval & Shumway 2001; Ni 2008 on lottery-like calls). That works against the only structure Level 2 allows.
- **Weekly vs. monthly expiries:** weeklies have higher gamma, so slippage is a larger share of the trade. The evidence that the premium is larger in weeklies is mixed. For a $974 account, 30–45 DTE is the sensible choice.
- **The wheel:** not feasible. Selling a cash-secured put on SPY needs about $72k, IWM about $26k and QQQ about $67k. Only a stock under $9.70 fits in $974, which runs into the penny-stock and quality bans.

## Data sources tried
- CBOE strategy indexes (PUT, BXM, CNDR, BFLY, PPUT, CLL) plus VIX and VXN daily history: **real**, downloaded from cdn.cboe.com.
- philippdubach/options-data on GitHub: 404, the repo doesn't exist. OptionsDX and Kaggle need a login, so I skipped them.
- Current chains: Yahoo (yfinance) for the 10/23 close. Account-tier constraints are modeled as illustrative retail Level 2 / ~$1,000 cash limits.
- Full option-price history for SPY/QQQ/IWM wasn't available for free, so the spread backtests are **modeled**: Black–Scholes with IV = VIX (SPY) or VXN (QQQ) × 0.88 for at-the-money, a linear skew of 2× log-moneyness, r = 3%, $0.03 per contract in fees, and slippage of $0.00–0.05 per leg per side (sensitivity shown below).

## A. CBOE indexes (REAL), 2007-01 to 2026-10, monthly, $974 unlevered
| Index | CAGR | Avg $/mo | Median | Months ≥$160 | Max DD | Worst mo | 2018 | 2020 | 2022 | Apr-25 |
|---|---|---|---|---|---|---|---|---|---|---|
| PUT (cash-secured SPX puts) | 7.2% | 6.1 | 10.9 | 0% | -33% | -172 | -6% | 2% | -8% | -1.6% |
| BXM (buy-write) | 5.9% | 5.2 | 10.3 | 0% | -36% | -146 | -5% | -3% | -11% | -1.6% |
| CNDR (iron condor) | 0.9% | 0.9 | 5.5 | 0% | -19% | -77 | -5% | -6% | -1% | -1.4% |
| BFLY (iron butterfly) | -2.1% | -1.2 | -3.2 | 0% | -53% | -84 | -13% | -2% | -5% | -5.3% |
| PPUT (protective put) | 8.1% | 6.9 | 11.2 | 0% | -39% | -95 | -4% | 29%* | -20% | -1.3% |
| SPX total return | 10.9% | 9.4 | 14.1 | 0% | -51% | -164 | -4% | 18% | -18% | -0.7% |
*The CBOE series prints this figure; I haven't independently verified it.
These indexes are unlevered. Getting to $160 a month would need about 15–25× leverage, and a 2008- or 2020-style month would wipe the account out.

## B. Modeled spread backtests (MODELED), 2010-02 to 2026-10, sized for $974
Sizing: 1 contract per trade, at most 2 open, entries on Fridays. A $2 width keeps max risk at about $160–195, or 20% of the account. Avg/median are per calendar month. P(floor) is a 12-month Monte Carlo resampling of the trades (5,000 paths).

**At $0.01 slippage per leg per side (good mid-ish fills, SPY/QQQ penny-wide markets):**
| Strategy | Trades | Avg $/mo | Median | ≥$160 | Win% | Max DD* | Worst mo | 2018 | 2020 | 2022 | 2025 | Apr-25 | P(hit $500) | P(hit $300) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| SPY bull put 20Δ $5w 35DTE, TP50%/21DTE (46% risk, breaks the 20% rule) | 859 | 28.3 | 75.8 | 10.2% | 76 | -43% | -647 | -848 | -14 | -1022 | 907 | -7 | 12% | 5% |
| SPY bull put 30Δ $2w 45DTE, TP50%, out at 7DTE | 473 | 14.6 | 45.4 | 0% | 83 | -25% | -307 | -173 | 229 | -660 | 149 | -106 | 2% | 0% |
| QQQ RSI(2)<10 & >200d, ATM $5w call debit 30DTE | 145 | 6.5 | 0 | 0.5% | 61 | -31% | -194 | -132 | 14 | -126 | 146 | 0 | 0% | 0% |
| SPY bull put 20Δ $2w 35DTE, TP50%/21DTE | 859 | 4.3 | 24.5 | 0% | 74 | -38% | -272 | -428 | -74 | -539 | 276 | -10 | 1% | 0% |
| QQQ bull put 20Δ $2w 35DTE, TP50%/21DTE | 858 | 0.4 | 16.4 | 0% | 74 | -51% | -219 | -361 | 48 | -634 | 146 | 9 | 2% | 0% |
| SPY iron condor 16Δ $2w 35DTE | 858 | -14.0 | -6.1 | 0% | 56 | large | -219 | -624 | -580 | -365 | -33 | -56 | 5% | 0% |
*Max DD is on non-compounded equity starting at $974.

**Slippage sensitivity (avg $/mo):**
| Strategy | $0 | $0.01 | $0.02 | $0.03 |
|---|---|---|---|---|
| SPY put 20Δ $2w | 20.2 | 4.3 | -12.0 | -29.0 |
| SPY put 20Δ $5w | 45.7 | 28.3 | 11.7 | -5.0 |
| SPY put 30Δ $2w 45DTE | 24.7 | 14.6 | 6.4 | -2.5 |
| SPY IC 16Δ $2w | 20.1 | -14.0 | -47.5 | -80.8 |
| QQQ put 20Δ $2w | 16.7 | 0.4 | -15.2 | -31.8 |
| QQQ RSI2 call debit $5w | 9.5 | 6.5 | 3.5 | 0.5 |
(The first run, at $0.05 per leg per side, lost $44–148 a month on every credit strategy.) The prior survey's "$39/mo, 14% ≥$160" estimate for the QQQ RSI(2) spread doesn't hold up once VXN-priced options are used: it comes to about $3–10 a month.

**Level-2-legal test:** buying a 5% out-of-the-money IWM call (30DTE) on an RSI(2) dip came to -$6.5 a month, a 38% win rate, and up to $493 at risk on one contract. **Rejected.**

## C. Current example (10/23 close, Yahoo chain, Nov 27 expiry = 35 DTE). Requires Level 3.
- **SPY put credit spread at 20Δ, $5 wide:** SPY $759.97. Sell 725P (5.02×5.11, about -0.20Δ) and buy 720P (4.47×4.56). Credit is $0.55 at mid and $0.46 at natural. Max loss is about $445–454, which is **46% of the account and breaks the 20% rule.** SPY strikes are $5 apart down there, so no $2-wide version exists. **Not allowed.**
- **IWM put credit spread, $2 wide (fits the rules):** IWM $275.75. Sell 262P (2.49×2.57, about -0.22Δ) and buy 260P (2.19×2.27). Credit is $0.30 at mid and $0.22 at natural, minus about $0.06 in fees. Max loss is about $170–178 (18% of the account) against a max gain of about $24–30. Breakeven is about $261.70, 5.1% below the price. The rule is to take profit at about $0.15 or close at 21 DTE. Best case it earns roughly $12–15 a trade, so it would take about 11+ winners a month to reach $160.
- **QQQ 20Δ:** about 5-wide strikes too, so the same problem as SPY.

## Ranked shortlist
1. **IWM/SPY 30Δ $2w bull put spread, 45DTE.** Modeled. Level 3 needed. About $6–15 a month realistically, and a 0–2% chance of hitting the $500 floor in 12 months. The best risk-adjusted option, but nowhere near $160.
2. **Cash-secured-put index exposure via the CBOE PUT logic.** Real. Not implementable at $974 on SPX/SPY. Shows the premium exists: about 7% a year.
3. **SPY 20Δ $5w bull put.** Modeled. Breaks the 20% risk cap. About $12–28 a month with 5–10% of months at $160+, but a 12% chance of the $500 floor and 5% of the $300 floor in a year. That comes to roughly a 1-in-8 chance of the review floor per year. Only under aggressive mode, and only with the researcher's explicit approval.
4. **QQQ RSI(2) call debit spread.** Modeled. Level 3. About $3–7 a month. Small and positive, rarely trades.
5. **Iron condors, butterflies, OTM long calls.** Real and modeled. Negative. Avoid.

## Best plan (if the researcher gets Level 3)
- **Underlying:** IWM or SPY, whichever lists $1–2-wide strikes near 25–30Δ.
- **Structure:** 45 DTE, sell the 25–30Δ put and buy the put $2 lower. Only if the underlying is above its 200-day average and VIX is under 30.
- **Size and limits:** 1 contract (max loss ≤ $195). At most 2 open, in different expiries.
- **Entries:** limit at mid, improving by $0.01 at most twice. Never accept natural.
- **Exits:** close at 50% of max profit, or at 7 DTE, or when the short strike is touched (stop).
- **Floors:** $500 review / $300 stop as now. Pause new entries after 2 consecutive max losses.
- **Expectation:** about $10–25 a month. Combined with the survey's sector-momentum and BTC-trend sleeves, about $25–60 a month total. $160 a month is not realistic without about 3–5× the capital.

## Routine changes needed
- **Now (Level 2):** add no options routine. Remove "defined-risk long options allowed" from aggressive mode, or restrict it to A-grade only, since long calls show negative expectancy here.
- **If Level 3 is approved:** add a weekly options scan (Fri 11:00 AM PT) that checks the 200-day/VIX filter, pulls the IWM/SPY 45DTE option chain and stages one put spread at mid for review only, with no placement unless the rules are met. Also add a daily management check (12:30 PM PT) for 50% profit, a short-strike touch, or 7 DTE.
- **Month-one target:** reset to something achievable, about $20–60 a month.
