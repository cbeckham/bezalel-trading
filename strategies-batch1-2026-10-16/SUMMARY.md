# Batch 1: systematic ETF strategies (2026-10-16)
Research/paper only. No execution, no messages sent. Data: Yahoo Finance (yfinance auto-adjusted closes) through the **2026-10-16 close**; FRED DFII10/DGS10/DTB3 through **2026-10-15**. Fetched 2026-10-16 15:31 PT (`results/data_inventory.csv`). Window 2004-01-02 → 2026-10-16. IS 2004-15, OOS 2016-26, walk-forward from 2010 with yearly re-pick. Costs: 10 bp per unit of one-way turnover (3x stress included). Excluded: TSLA, SPCX/UFO/ECHO.

## Ranked table (net of costs; Sharpe vs T-bills)
| # | Strategy | Verdict | OOS 2016-26 CAGR / MaxDD / Sharpe | SPY OOS | Walk-forward 2010-26 CAGR / MaxDD / Sharpe | SPY WF | Full 2004-26 CAGR / MaxDD | 2022 | t vs SPY (OOS / WF) |
|---|---|---|---|---|---|---|---|---|---|
| 1 | S1 Real-yield switch (QQQ ↔ T-bills) | **MARGINAL** | 21.4% / −28.6% / 1.01 | 14.9% / −33.7% / 0.74 | 17.5% / −28.6% / 0.87 | 14.2% / −33.7% / 0.78 | 16.9% / −36.2% | −6.5% | 1.63 / 1.37 |
| 2 | S5 XLF rate tilt (XLF ↔ SPY) | **MARGINAL** (fails the drawdown test) | 17.6% / −33.7% / 0.84 | same | 15.3% / −33.7% / 0.81 | same | 13.0% / **−59.2%** | −17.6% | 1.18 / 0.81 |
| 3 | S2 Vol-targeted QQQ (20% target) | **MARGINAL** (risk overlay) | 15.2% / −28.8% / 0.74 | same | 16.1% / −26.6% / 0.89 | same | 12.8% / −37.8% | −25.7% | 0.13 / 0.80 |
| 4 | S3 XLK 250-day trend → IEF | **FAIL** | 19.2% / −31.2% / 0.82 | same | 12.8% / −32.7% / 0.65 | same | 12.4% / −31.2% | −21.4% | 1.04 / −0.26 |
| 5 | S4 Sector momentum top-4 + SPY 200-day filter | **FAIL** | 8.0% / −24.6% / 0.48 | same | 8.3% / −24.6% / 0.54 | same | 9.9% / −24.6% | −16.3% | −1.52 / −1.74 |
| – | S6 (new) Dual momentum SPY/EFA/IEF | **FAIL**, no card | 8.6% / −33.7% / 0.45 | same | 7.8% / −24.1% / 0.53 | same | 8.9% / −33.7% | −16.8% | −2.01 / −1.79 |
| – | SPY buy & hold | benchmark | 14.9% / −33.7% / 0.74 | | 14.2% / −33.7% / 0.78 | | 10.8% / −55.2% | −18.2% | |
| – | QQQ buy & hold | benchmark | 19.6% / −35.1% / 0.81 | | 18.8% / −35.1% / 0.87 | | 14.8% / −53.4% | −32.7% | |

**Bottom line:** nothing is statistically significant (all |t| < 2). S1 is the only rule that beats SPY on Sharpe in IS, OOS and walk-forward, and it's robust across its grid (9/9 variants beat SPY OOS). But its walk-forward Sharpe only *ties* QQQ buy & hold, and the rule was designed after seeing 2008 and 2022. Paper-track S1, S5 and S2; drop S3, S4 and S6. Win rate, Sortino, turnover and the 2020/2022 rows are on each card.

## Current signal state (decided at the 2026-10-16 close; would trade at the next close)
| Strategy | Target | Driver (dated, sourced) | Last flip |
|---|---|---|---|
| S1 | **100% T-bills (OUT)** | DFII10 9/30 2.93% vs 6/30 2.20% (+0.73) at the last month-end; now 2.78% on 10/15 (FRED) | 7/31 month-end |
| S5 | **100% XLF** | DGS10 9/30 5.29% vs 6/30 4.44% (+0.85); 5.10% on 10/15 (FRED) | 7/31 month-end |
| S2 | **92% QQQ / 8% T-bills** | 60-day QQQ vol 18.4% (Yahoo, 10/16): raw target 100%, held at 92% by the 10-pt band | 9/11 |
| S3 | **100% XLK** | XLK 12.9% above its 250-day SMA (10/16) | 5/30/2025 |
| S4 | **XLB / XLE / XLK / XLV, 25% each** | SPY 5.7% above its 200-day SMA (10/16) | 8/31 month-end |
| S6 | 100% SPY | — | 9/30 |
The month-end rules (S1, S3, S4, S5) next re-check on **Fri 10/30 close**. A flip is possible for S1: it goes back IN only if DFII10's 3-month change ≤ +0.25 at 10/30, i.e. roughly ≤ 2.6% given its late-July level (FRED).

## Live fit (all cards)

- **Options policy:** these are stock/ETF rules with no options, so the options risk policy is not binding.
- **Concentration note:** sector tilts (e.g. S5 XLF) can add to an existing financials concentration; S4 can pick XLY. Check overlap with your own holdings before use.

## Proposed cadence
- **Weekly, Friday after the close (~1:30 PM PT):** rerun `run_all.sh` and publish a one-table update: each signal, distance to its flip threshold, and any flip, plus paper P&L since 10/16.
- **Month-end:** official rebalance-decision note for S1/S3/S4/S5 (next: 10/30).
- **Ad hoc:** after FOMC (10/27-28) or if DFII10 moves more than 25 bp in a week.
- **Quarterly:** grid and walk-forward refresh, plus 1-2 new candidates for batch 2.

## Files
`cards/` (5 one-page cards) · `charts/` · `results/` (metrics_all.csv, grid_all.csv, robustness.json, current_signals.json, data_inventory.csv) · `code/` (data.py, engine.py, strategies.py, run_all.py, make_cards.py) · `run_all.sh`

## Unresolved




