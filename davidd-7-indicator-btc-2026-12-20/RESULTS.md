# RESULTS — DaviddDotTech 7-indicator stack on BTC-USD

Run 2026-12-20 (PT). Spec frozen in SPEC.md before results. Reproduce: `python fetch.py && python backtest.py && python audit.py`.
All sub-windows are **retrospective validation** (history already exists and has been seen in aggregate), not untouched out-of-sample.

## Verdict: RESEARCH ONLY (all 4 variants fail the pre-specified PAPER CANDIDATE gates)

The stack makes money after base costs in every variant and loses far less than holding BTC in drawdowns, but:
- On **daily** bars it trails simply holding BTC (CAGR 9.6% long-only / 11.1% long/short vs 14.6% buy-and-hold) and trails a plain 20/100-day SMA trend rule (19.9%).
- On **4H** bars it beats buy-and-hold on CAGR (12.9% / 12.4% vs 8.4%) but still trails the 20/100-day SMA rule (15.5%), loses money in 2021–22 and 2025–26, and turns negative at Robinhood-level costs.
- Returns are concentrated: removing the top 3 trades turns 3 of 4 variants negative.

**Strongest objection:** the 1%-risk sizing keeps average exposure at only ~10–16% of equity (27% for 4H long/short), so the small drawdowns come mostly from sitting in cash, not from superior timing. Per unit of exposure the edge is modest, it depends on a handful of big trend trades (one daily trade, Oct 2020–May 2021, made +68.7% of equity), and it faded after 2022. The slide claims (+7,207%, PF 1.53, 973 trades) are not reproducible from anything shown and are inconsistent with unlevered 1%-risk results.

## Data (see data_manifest.json)
- Coinbase Exchange BTC-USD, UTC. Daily 2017-06-01..2026-12-19 (warm-up from 2017-06), no missing days.
- 4H: Coinbase rejects 4h granularity, so 1h candles (2020-07-01..2026-12-19, no missing hours) were resampled to UTC 4h bars; 1 incomplete trailing bucket dropped.
- Coinbase daily vs 1h-aggregated daily: identical except 2020-09-04 close ($58.67, warm-up only).
- Yahoo BTC-USD daily closes: median abs diff 0.06%; 212 of 3,275 days differ by >1%, almost all in 2018 (102) and 2019 (98) where Yahoo is a multi-exchange composite. 2023–2026 median diff ~0.02%, none >1%. Daily log-return correlation 0.995. Dec 10–19, 2026 closes agree within ~0.04%. No date shift.

## Full-window results, base cost 0.10%/side

| Variant | Total | CAGR | Max DD | Sharpe | Trades | Win % | PF | Time in mkt | Avg exposure | Turnover/yr | Ex-top-3 total | 1x cap binds |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1. Daily long-only | +126.9% | 9.6% | −21.6% | 0.75 | 29 | 37.9% | 4.67 | 38.3% | 9.9% | 1.4x | **−5.5%** | 0% |
| 2. Daily long/short | +158.1% | 11.1% | −20.9% | 0.82 | 58 (29L/29S) | 37.9% | 3.27 | 66.2% | 13.2% | 2.3x | +22.2% | 0% |
| 3. 4H long-only | +106.7% | 12.9% | −21.4% | 0.94 | 133 | 23.3% | 1.66 | 30.7% | 15.8% | 22.8x | **−5.0%** | 1.5% |
| 4. 4H long/short | +101.2% | 12.4% | −18.3% | 0.74 | 262 (129L/133S) | 25.2% | 1.36 | 58.7% | 27.0% | 41.8x | **−0.5%** | 0.8% |

Benchmarks, same windows, base cost:

| Window | BTC buy-and-hold | 20/100-day SMA trend | Matched-exposure B&H (per variant) |
|---|---|---|---|
| Daily 2018-01-01..2026-12-19 | +238.7% (CAGR 14.6%, DD −81.4%, Sharpe 0.54) | +411.2% (CAGR 19.9%, DD −65.5%, Sharpe 0.63) | V1: +33.9% (CAGR 3.3%, DD −12.9%); V2: +46.4% (CAGR 4.3%, DD −16.9%) |
| 4H 2021-01-01..2026-12-19 | +62.0% (CAGR 8.4%, DD −77.1%, Sharpe 0.43) | +135.9% (CAGR 15.5%, DD −44.9%, Sharpe 0.55) | V3: +23.1% (CAGR 3.5%, DD −18.4%); V4: +38.5% (CAGR 5.6%, DD −29.9%) |

Matched-exposure = constant weight equal to the strategy's average exposure in BTC, rest cash at 0% (hypothetical), rebalanced each bar, no costs.
Max uncapped leverage (notional/equity at 1% risk): daily 0.31 max (median 0.18 / 0.15); 4H 1.59 max (median 0.48 / 0.44). The 1x cap almost never binds, so the 1% risk rule, not the cap, keeps exposure low.

## Cost stress (total return / CAGR)

| Variant | Base 0.10%/side | Stress 0.25%/side | Stress 0.95%/side (Robinhood spot) |
|---|---|---|---|
| 1. Daily long-only | +126.9% / 9.6% | +123.0% / 9.3% | +105.6% / 8.4% |
| 2. Daily long/short | +158.1% / 11.1% | +150.5% / 10.8% | +117.9% / 9.1% |
| 3. 4H long-only | +106.7% / 12.9% | +69.7% / 9.3% | **−32.5% / −6.4%** |
| 4. 4H long/short | +101.2% / 12.4% | +40.0% / 5.8% | **−74.5% / −20.4%** |

Funding is **not** modelled for the long/short variants (perp funding would reduce short-side or long-side returns depending on regime). Shorting BTC spot is not available on Robinhood, so L/S is hypothetical there; the 0.95% stress on L/S is illustrative only.

## Time-ordered sub-windows, base cost (retrospective)

Daily:

| Window | V1 long-only | V2 long/short | Buy-and-hold | SMA 20/100 | Matched-exp (V1 / V2) |
|---|---|---|---|---|---|
| 2018–2022 | +113.4% (DD −20.6%) | +126.6% | +19.1% (DD −81.4%) | +173.5% | +16.1% / +21.2% |
| 2023–2026 | +6.3% (DD −8.7%) | +13.9% | +184.3% | +86.9% | +15.4% / +20.8% |
| 2025–2026 | **−5.5%** | +8.9% | −49.7% | −20.9% | −4.8% / −6.4% |

4H:

| Window | V3 long-only | V4 long/short | Buy-and-hold | SMA 20/100-day | Matched-exp (V3 / V4) |
|---|---|---|---|---|---|
| 2021–2022 | **−5.7%** | **−9.3%** | −43.0% | +31.2% | −1.4% / −4.1% |
| 2023–2024 | +123.4% | +122.4% | +464.7% | +126.1% | +35.5% / +67.0% |
| 2025–2026 | **−1.9%** | **−0.3%** | −49.7% | −20.5% | −7.8% / −13.5% |

Pattern: strong in 2018–2022 (daily) and 2023–2024 (4H), weak since. Both daily variants lagged buy-and-hold and matched exposure in 2023–2026 (+6.3% / +13.9% vs B&H +184.3%, ME +15–21%).

## Gate check (pre-specified in SPEC.md)

| Gate | V1 Daily LO | V2 Daily L/S | V3 4H LO | V4 4H L/S |
|---|---|---|---|---|
| 1. CAGR ≥ B&H | Fail (9.6 vs 14.6) | Fail (11.1 vs 14.6) | Pass (12.9 vs 8.4) | Pass (12.4 vs 8.4) |
| 2. Beats matched-exposure CAGR | Pass | Pass | Pass | Pass |
| 3. Positive at 0.25%/side | Pass | Pass | Pass | Pass |
| 4. Positive in every sub-window | Fail (2025–26 −5.5%) | Pass | Fail (2021–22, 2025–26) | Fail (2021–22, 2025–26) |
| 5. Ex-top-3 return > 0 | Fail (−5.5%) | Pass (+22.2%) | Fail (−5.0%) | Fail (−0.5%) |
| 6. ≥ 30 trades | Fail (29) | Pass (58) | Pass (133) | Pass (262) |
| Verdict | RESEARCH ONLY | RESEARCH ONLY | RESEARCH ONLY | RESEARCH ONLY |

Extra observation outside the gates: every variant trails the simple 20/100-day SMA trend rule on CAGR, at every cost level.

## Checks and trade audit
- Indicator checks: RSI 14 and ATR 14 match an independent Wilder EWM implementation to ~1e-14 (after warm-up); McGinley recursion verified; Supertrend direction is −1 exactly when close is above the line (100%) and +1 when below (100%).
- Accounting: sum of trade net P&L equals final equity − 1 for all 4 variants. Every entry is exactly one bar after its signal bar; no overlapping positions.
- Manual audit (daily, base cost), all recomputed by hand from raw bars:
  1. **Winner, trade #7 (long):** signal close 2020-10-17: close 11,367.89 > MD 11,116.47, MD rising (prev 11,086.13), ADX 25.88, stDir −1, RSI 59.47, BBW 0.1287 > SMA 0.0909 → long. Fill open 2020-10-18 at 11,367.90. Stop = 11,367.90 − 1.5×311.90 = 10,900.05. Qty = 1.255986×0.01/467.85 = 0.000026846 BTC. Donchian trigger: close 2021-05-17 43,580.50 < prior-20-bar low 43,825.00 → exit open 2021-05-18 at 43,571.89. Lowest low during the hold 11,350 > stop. Net P&L 0.863067 (= +68.7% of equity), matches.
  2. **ATR stop-out, trade #21 (long):** signal 2025-03-02 (close 94,265.48 > MD 90,071.34, MD rising, ADX 42.77, stDir −1, RSI 51.21, BBW 0.2089 > 0.1134). Fill open 2025-03-03 at 94,265.47. Stop = 94,265.47 − 1.5×4,367.85 = 87,713.70. Same bar low 85,007.01 ≤ stop, open above stop → filled at stop 87,713.70. Net −0.024551 = −1.03% of equity (1% risk plus fees), matches.
  3. **Donchian exit, trade #17 (long):** signal 2023-10-18 (ADX 25.24, RSI 62.41, BBW 0.07978 > 0.07975). Fill open 2023-10-19 at 28,326.24; stop 27,201.29. Close 2024-01-22 39,524.27 < prior-20-bar low 40,236.49 → exit open 2024-01-23 at 39,524.27. Min low in hold 28,122.57 > stop. Net +0.206252 (+9.9% of equity), matches.
  4. Extra short check (daily L/S, 2022-05-07 signal): close 35,458 < MD 37,821.75, MD falling, ADX 27.87, stDir +1, RSI 35.30, BBW expanding. Short fill 2022-05-08 at 35,458; stop 38,147.68. Close 2022-07-19 23,395.06 > prior-20-bar high 22,777 → cover open 2022-07-20 at 23,398.46. Net +0.098255, matches.
- No lookahead found: signals use closed-bar values, fills use the next open, Donchian levels use the prior 20 bars.

## Limits
- Single asset, one venue's candles; 2018–19 Yahoo composite differs by ~0.5% median (returns correlation still 0.995).
- Funding, taxes, and borrow for shorts not modelled. Stop fills assume the stop price unless the bar opens beyond it; no intrabar ordering ambiguity beyond OHLC.
- One fixed parameter set (as specified); no robustness sweep was run, by design (zero optimisation). Third-party replies on X claimed sensitivity to timeframe.
- Nothing here authorises trading. Even a pass would only qualify for independent review.

## Files
SPEC.md, data_manifest.json, fetch.py, backtest.py, audit.py, data/, outputs/ (results.json, trades_*.csv, equity_*.csv, indicators_*.csv).
