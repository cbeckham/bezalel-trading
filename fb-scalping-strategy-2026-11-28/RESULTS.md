# RESULTS: "Dumbest Scalping Strategy" (FB reel, "$10,000 every month"): 10-year backtest
Run 2026-11-28 (PST). Educational research only. No trades placed. Preregistered in PREREGISTRATION.md, frozen 17:05 PST before any result.
**Verdict: REJECT.** It fails every preregistered pass condition on the primary market (EURUSD).

## Bottom line (the cold hard truth)
- **After realistic costs it lost money in every market, in both in-sample and out-of-sample, at both 5m and 15m, with either exit rule.** The single exception was a noise-level +$1.2k on NDX 15m OOS.
- **Before costs, the edge is about zero.** With intrabar order resolved on real 1-minute data (S3), the average gross result per trade was +0.14 pip on EURUSD, +0.03 pt on SPX and −0.03 pt on NDX. That is a coin flip. The "price almost always snaps back" claim holds about 46–49% of the time, and winners average about 1.2R against 1.0R losers.
- **Costs are what kill it.** The confirmation candle is tiny, so the median stop on EURUSD is about 3 pips. A realistic ~1.9-pip round trip is about 0.6R per trade. EURUSD's gross edge breaks even at roughly **0.14 pip** of total cost per round trip, which no retail account gets.
- **It doesn't beat random entries.** Under the preregistered convention it ran *below* the random-entry median (0–9th percentile). With 1-minute resolution it was roughly level with random (17th–99th percentile), and both lose after costs.
- **Buy-and-hold crushed it.** Over the same 10-year window, holding 1 ES-equivalent made about +$268k (price only) against −$164k for the strategy. For NQ it was +$463k against −$183k.
- **The $10k/month claim.** At 1 standard EURUSD lot the strategy averaged about **−$2,270 to −$2,470 per month** after costs, and about **−$23 to +$176/month** even with zero costs. Nothing here supports $10k/month at any size. More size just loses faster.

## Data sources and actual windows (stated plainly; shorter than requested)
| Market | Source | Actual window | Notes |
|---|---|---|---|
| EURUSD 5m (primary) | HistData.com free M1 bid, resampled | 2016-12-01 → **2026-11-13** | Free files end Nov 13. Feb–Jul 2023 is missing ~25–35% of bars. Bid-only, so spread is charged as a cost. |
| SPX proxy 5m RTH | HistData.com free SPXUSD M1 (index CFD-style quote, **not futures**) | 2016-12-01 → **2026-11-13** | 5m changes correlate 0.9975 with real MES after the timezone fix. Feb–Jul 2023 is missing ~45–50% of bars. |
| NDX proxy 5m RTH | HistData.com free NSXUSD M1 (**proxy**) | 2016-12-01 → **2026-11-13** | Correlates 0.9942 with real MNQ. Same 2023 gap. |
| MES 5m RTH (real futures) | Databento GLBX ohlcv-1m, **cached from the 2026-11-21 study, $0 new spend** | **2019-05-06 → 2026-11-20 only (~7.5y)** | Micros launched May 2019. IS is only 4.6 years. |
| MNQ 5m RTH (real futures) | same | **2019-05-06 → 2026-11-20 only** | same |
Dukascopy refused access from the box today (HTTP 429/403), so EURUSD had no second free source. HistData's timestamps turned out to be UTC-5 with *European* DST, not the documented fixed EST. This was found and fixed before any strategy result (DATA_CHECKS.md).
Split: IS = 2016-12-01 → 2023-11-30; OOS = 2023-12-01 → end. The rule has no parameters, so IS/OOS is a stability check. The futures and 2023+ index data were viewed by earlier studies of *other* strategies on this box, so OOS is untouched for this rule only.

## Costs used (round trip, 1 unit)
EURUSD 1.9 pips (0.8 spread + 0.7 commission + 0.2+0.2 slippage). ES/SPX 0.60 pt. NQ/NDX 1.10 pt. Stress = 2x. Zero cost is a reference only.

## Databento: cost estimates only, $0 spent (metadata.get_cost, GLBX.MDP3 ohlcv-1m)
| Request | Symbols | Window | Quoted cost |
|---|---|---|---|
| Full 10y ES+NQ | ES.v.0, NQ.v.0 | 2016-12-01 → 2026-11-28 | **$25.63** |
| Only the missing pre-micro gap | ES.v.0, NQ.v.0 | 2016-12-01 → 2019-05-06 | **$6.12** (ES $3.07, NQ $3.05) |
| Tail after the cache | MES.v.0, MNQ.v.0 | 2026-11-21 → 11-28 | $0.05 |
| 6E (EURUSD futures) 10y | 6E.v.0 | 2016-12-01 → 2026-11-28 | $12.67 |
None of this was purchased. The researcher would have to approve any spend. Given these results it is not worth buying: the free 10-year proxies and the real-futures 7.5 years agree.

## Preregistered pass/fail (EURUSD, base costs)
1. PF ≥ 1.15 in IS and OOS: **FAIL** (0.36 / 0.32; S3 0.39 / 0.35)
2. OOS bootstrap 95% CI lower bound > 0: **FAIL** (whole CI ≈ −1.9 pips/trade)
3. Above the 95th percentile of random entries: **FAIL** for T1 (9th / 7th percentile). S3 post-hoc reached the 99th / 90th percentile, but random also loses about the same.
4. Positive under 2x cost stress: **FAIL** (PF 0.13 / 0.11)

## Key metrics: T1 (preregistered main test: 5m bars, touch exit, stop-first)
$ per trade at 1 standard unit: EURUSD 100k (1 lot, $10/pip); SPX proxy/MES at ES $50/pt; NDX proxy/MNQ at NQ $20/pt. Micro contracts are 1/10 of these. R = entry-to-stop distance.

| Market | Split | Costs | Trades | Win % | Avg win R | Avg loss R | PF | Exp R | Exp $/trade | Total $ | Max DD $ | $/month |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| EURUSD | IS | zero | 10910 | 46.5 | 1.21 | -1.01 | 1.00 | +0.026 | -0.09 | -971 | 5,882 | -12 |
| EURUSD | IS | base | 10910 | 36.2 | 0.71 | -1.67 | 0.36 | -0.804 | -19.09 | -208,261 | 208,336 | -2,481 |
| EURUSD | OOS | zero | 4457 | 47.3 | 1.18 | -1.00 | 0.98 | +0.027 | -0.39 | -1,760 | 6,253 | -50 |
| EURUSD | OOS | base | 4457 | 33.5 | 0.67 | -1.66 | 0.32 | -0.880 | -19.39 | -86,443 | 86,443 | -2,441 |
| SPX_proxy | IS | zero | 2689 | 42.8 | 1.15 | -1.00 | 0.92 | -0.076 | -8.63 | -23,210 | 34,792 | -277 |
| SPX_proxy | IS | base | 2689 | 41.8 | 0.96 | -1.24 | 0.70 | -0.322 | -38.63 | -103,880 | 104,233 | -1,239 |
| SPX_proxy | OOS | zero | 1414 | 44.7 | 1.14 | -0.99 | 0.92 | -0.039 | -12.76 | -18,038 | 21,494 | -509 |
| SPX_proxy | OOS | base | 1414 | 44.6 | 1.00 | -1.16 | 0.74 | -0.197 | -42.76 | -60,458 | 61,858 | -1,707 |
| NDX_proxy | IS | zero | 3386 | 44.0 | 1.15 | -1.00 | 0.95 | -0.058 | -8.20 | -27,756 | 47,003 | -331 |
| NDX_proxy | IS | base | 3386 | 43.7 | 1.03 | -1.15 | 0.83 | -0.199 | -30.20 | -102,248 | 107,081 | -1,218 |
| NDX_proxy | OOS | zero | 1351 | 44.3 | 1.20 | -0.99 | 0.88 | -0.023 | -37.91 | -51,216 | 72,969 | -1,448 |
| NDX_proxy | OOS | base | 1351 | 44.2 | 1.15 | -1.05 | 0.82 | -0.078 | -59.91 | -80,938 | 93,957 | -2,288 |
| MES_fut | IS | zero | 1528 | 42.9 | 1.11 | -0.99 | 0.89 | -0.091 | -15.96 | -24,388 | 34,343 | -446 |
| MES_fut | IS | base | 1528 | 42.6 | 0.96 | -1.17 | 0.71 | -0.261 | -45.96 | -70,228 | 71,453 | -1,283 |
| MES_fut | OOS | zero | 1092 | 43.5 | 1.11 | -0.99 | 0.87 | -0.079 | -22.87 | -24,978 | 28,757 | -701 |
| MES_fut | OOS | base | 1092 | 43.2 | 0.99 | -1.14 | 0.72 | -0.217 | -52.87 | -57,738 | 59,898 | -1,620 |
| MNQ_fut | IS | zero | 2146 | 42.8 | 1.10 | -0.99 | 0.90 | -0.094 | -20.86 | -44,759 | 58,841 | -816 |
| MNQ_fut | IS | base | 2146 | 42.7 | 1.03 | -1.08 | 0.81 | -0.178 | -42.86 | -91,971 | 98,062 | -1,677 |
| MNQ_fut | OOS | zero | 1260 | 42.3 | 1.12 | -0.99 | 0.81 | -0.099 | -67.40 | -84,925 | 103,996 | -2,387 |
| MNQ_fut | OOS | base | 1260 | 42.3 | 1.07 | -1.04 | 0.76 | -0.149 | -89.40 | -112,645 | 124,777 | -3,166 |

### T1 under 2x cost stress
| Market | Split | PF | Exp $/trade |
|---|---|---|---|
| EURUSD | IS | 0.13 | -38.09 |
| EURUSD | OOS | 0.11 | -38.39 |
| SPX_proxy | IS | 0.54 | -68.63 |
| SPX_proxy | OOS | 0.60 | -72.76 |
| NDX_proxy | IS | 0.72 | -52.20 |
| NDX_proxy | OOS | 0.77 | -81.91 |
| MES_fut | IS | 0.57 | -75.96 |
| MES_fut | OOS | 0.59 | -82.87 |
| MNQ_fut | IS | 0.73 | -64.86 |
| MNQ_fut | OOS | 0.71 | -111.40 |

## S3 (post-hoc diagnostic, NOT preregistered): ambiguous 5m bars replayed on real 1-minute bars
| Market | Split | Costs | Trades | Win % | Avg win R | Avg loss R | PF | Exp R | Exp $/trade | Total $ | Max DD $ | $/month |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| EURUSD | IS | zero | 10899 | 48.9 | 1.23 | -1.01 | 1.08 | +0.088 | +1.44 | +15,692 | 2,718 | +187 |
| EURUSD | IS | base | 10899 | 38.0 | 0.73 | -1.63 | 0.39 | -0.737 | -17.56 | -191,389 | 191,519 | -2,280 |
| EURUSD | OOS | zero | 4452 | 49.9 | 1.19 | -1.00 | 1.07 | +0.091 | +1.19 | +5,296 | 3,519 | +150 |
| EURUSD | OOS | base | 4452 | 35.3 | 0.69 | -1.63 | 0.35 | -0.811 | -17.81 | -79,292 | 79,292 | -2,239 |
| SPX_proxy | IS | zero | 2686 | 45.6 | 1.16 | -1.00 | 1.01 | -0.014 | +1.14 | +3,054 | 19,215 | +36 |
| SPX_proxy | IS | base | 2686 | 44.2 | 0.97 | -1.23 | 0.77 | -0.256 | -28.86 | -77,526 | 77,929 | -924 |
| SPX_proxy | OOS | zero | 1412 | 46.9 | 1.16 | -0.99 | 1.01 | +0.018 | +1.50 | +2,120 | 10,990 | +60 |
| SPX_proxy | OOS | base | 1412 | 46.7 | 1.02 | -1.16 | 0.82 | -0.141 | -28.50 | -40,240 | 41,637 | -1,136 |
| NDX_proxy | IS | zero | 3378 | 46.1 | 1.16 | -1.00 | 1.03 | -0.005 | +4.28 | +14,456 | 27,457 | +172 |
| NDX_proxy | IS | base | 3378 | 45.7 | 1.04 | -1.15 | 0.90 | -0.147 | -17.72 | -59,860 | 66,853 | -713 |
| NDX_proxy | OOS | zero | 1350 | 46.0 | 1.21 | -0.99 | 0.96 | +0.021 | -12.69 | -17,133 | 58,451 | -484 |
| NDX_proxy | OOS | base | 1350 | 45.9 | 1.16 | -1.05 | 0.89 | -0.034 | -34.69 | -46,833 | 71,174 | -1,324 |

## Random-entry control (1,000 runs, base costs, expectancy per trade in price units)
T1:
| Market | Split | Strategy | Random median | Random 95th pct | Strategy percentile |
|---|---|---|---|---|---|
| EURUSD | IS | -0.00019089 | -0.000185785 | -0.000179482 | 9.2 |
| EURUSD | OOS | -0.000193949 | -0.000185758 | -0.000176565 | 6.5 |
| SPX_proxy | IS | -0.772631 | -0.558361 | -0.420487 | 0.4 |
| SPX_proxy | OOS | -0.85514 | -0.55453 | -0.284387 | 2.7 |
| NDX_proxy | IS | -1.50986 | -0.978795 | -0.502055 | 3.1 |
| NDX_proxy | OOS | -2.99548 | -0.911307 | +0.623066 | 1.1 |
| MES_fut | IS | -0.919218 | -0.663563 | -0.449795 | 3.4 |
| MES_fut | OOS | -1.05748 | -0.659982 | -0.35823 | 2.6 |
| MNQ_fut | IS | -2.14284 | -1.249 | -0.535158 | 2.1 |
| MNQ_fut | OOS | -4.47003 | -1.23264 | +0.314405 | 0.0 |

S3 (1-minute resolved):
| Market | Split | Strategy | Random median | Random 95th pct | Strategy percentile |
|---|---|---|---|---|---|
| EURUSD | IS | -0.000175603 | -0.000186173 | -0.000179438 | 99.3 |
| EURUSD | OOS | -0.000178105 | -0.000185614 | -0.000176169 | 90.1 |
| SPX_proxy | IS | -0.577256 | -0.554388 | -0.405856 | 40.3 |
| SPX_proxy | OOS | -0.569978 | -0.53772 | -0.268971 | 42.8 |
| NDX_proxy | IS | -0.88603 | -0.985305 | -0.50562 | 64.4 |
| NDX_proxy | OOS | -1.73454 | -0.918581 | +0.655323 | 16.6 |

## Buy-and-hold vs strategy (1 contract-equivalent, base costs, T1)
B&H = last RTH close minus first RTH open, price only (no dividends or financing). Futures B&H is on an unadjusted volume-rank continuous series, so roll jumps are included.
| Market | Split | Window | Strategy $ | Strategy max DD $ | Buy & hold $ | B&H max DD $ |
|---|---|---|---|---|---|---|
| SPX_proxy | IS | 2016-12-01 → 2023-11-30 | -103,880 | 104,233 | +118,191 (+107%) | 65,872 |
| SPX_proxy | OOS | 2023-12-01 → 2026-11-13 | -60,458 | 61,858 | +150,188 (+66%) | 64,616 |
| SPX_proxy | ALL | 2016-12-01 → 2026-11-13 | -164,339 | 164,651 | +268,107 (+244%) | 65,872 |
| NDX_proxy | IS | 2016-12-01 → 2023-11-30 | -102,248 | 107,081 | +222,595 (+231%) | 125,859 |
| NDX_proxy | OOS | 2023-12-01 → 2026-11-13 | -80,938 | 93,957 | +241,024 (+76%) | 112,135 |
| NDX_proxy | ALL | 2016-12-01 → 2026-11-13 | -183,186 | 190,791 | +462,685 (+481%) | 125,859 |
| MES_fut | IS | 2019-05-06 → 2023-11-30 | -70,228 | 71,453 | +83,838 (+58%) | 64,800 |
| MES_fut | OOS | 2023-12-01 → 2026-11-20 | -57,738 | 59,898 | +118,775 (+52%) | 63,875 |
| MES_fut | ALL | 2019-05-06 → 2026-11-20 | -127,967 | 129,678 | +202,312 (+140%) | 64,800 |
| MNQ_fut | IS | 2019-05-06 → 2023-11-30 | -91,971 | 98,062 | +165,815 (+108%) | 124,785 |
| MNQ_fut | OOS | 2023-12-01 → 2026-11-20 | -112,645 | 124,777 | +184,220 (+58%) | 129,930 |
| MNQ_fut | ALL | 2019-05-06 → 2026-11-20 | -204,616 | 214,385 | +349,090 (+227%) | 129,930 |

## Yearly P&L, T1 base costs ($ at 1 unit) vs buy-and-hold
| Year | EURUSD | MES_fut | MNQ_fut | NDX_proxy | SPX_proxy | MES_fut B&H | MNQ_fut B&H | NDX_proxy B&H | SPX_proxy B&H |
|---|---|---|---|---|---|---|---|---|---|
| 2016 | -3,310 |  |  | -837 | -799 |  |  | +1,020 | +1,750 |
| 2017 | -35,264 |  |  | -6,021 | -5,311 |  |  | +30,202 | +21,225 |
| 2018 | -32,429 |  |  | -11,846 | -11,433 |  |  | -2,173 | -8,993 |
| 2019 | -25,546 | -4,545 | -3,409 | -8,860 | -11,124 | +16,575 | +21,160 | +50,619 | +38,129 |
| 2020 | -30,884 | -8,147 | -12,751 | -7,887 | -10,185 | +24,888 | +80,980 | +81,572 | +25,480 |
| 2021 | -30,881 | -13,357 | -25,932 | -29,605 | -19,945 | +50,038 | +67,820 | +67,877 | +50,042 |
| 2022 | -29,091 | -27,542 | -32,145 | -25,530 | -28,721 | -45,588 | -107,195 | -108,930 | -47,141 |
| 2023 | -22,892 | -15,862 | -19,674 | -14,668 | -15,793 | +46,900 | +117,990 | +115,946 | +45,769 |
| 2024 | -26,138 | -17,317 | -40,188 | -25,880 | -24,513 | +57,562 | +87,175 | +86,799 | +57,347 |
| 2025 | -34,632 | -18,064 | -20,764 | -8,400 | -15,644 | +46,200 | +82,140 | +82,122 | +46,357 |
| 2026 | -23,636 | -23,132 | -49,752 | -43,650 | -20,872 | +825 | -10,845 | +49,259 | +34,132 |

## Strongest objection and limitations
- **Fill-bar ambiguity.** The memo's stop-first default hurts the strategy on about 18% of trades, because it enters on a stop inside the same bar. S3 replays those bars on real 1-minute data: the gross edge moves to about zero but stays negative after costs. MES/MNQ were not 1-minute resolved (the raw 1m cache needs the databento reader, not installed). The SPX/NDX proxies were resolved, and they track MES/MNQ at 0.99+.
- **Data gaps.** HistData has a Feb–Jul 2023 gap and the window ends Nov 13. The proxies are index CFD-style quotes, not exchange futures. EURUSD is bid-only, so the spread is a modeled cost, not measured.
- The cost model is a single fixed number. Real EURUSD spreads are tighter in London/NY hours and much wider around the 17:00 ET rollover and on news. Even 0.5 pip round trip would still lose, since the gross edge is about 0.14 pip.
- No taxes or financing. Index runs are flat at the RTH close (the "RTH only" interpretation).
- Multiple trials: 4 variants (3 preregistered, 1 post-hoc) × 5 markets × 3 cost levels. The losses are so consistent that a selection-bias correction would only strengthen the rejection.

## Ledger state and next permitted action
State: **REJECTED**. No independent review is needed to reject. No paper or live use is permitted or recommended. Next permitted action: none. Re-running on paid data is not justified by these results.

## Files
- PREREGISTRATION.md / .sha256 is the frozen plan.
- TRIAL_LEDGER.md has every variant and the errata.
- DATA_CHECKS.md and DATA_MANIFEST.json have coverage, hashes and the timezone finding.
- databento_cost_estimates.json has the quotes ($0 spent).
- code/: fetch_histdata.py, prep_data.py, data_checks.py, engine.py, engine_m1.py, run_backtest.py, run_s3_m1.py, databento_cost_estimate.py.
- results/: metrics_all.csv, metrics_S3_M1resolved.csv, yearly.csv, random_control.csv, random_control_S3.csv, and trades/*.csv (every trade).
- data/raw_histdata/ (zips) and data/processed/ (5m/15m bars).
