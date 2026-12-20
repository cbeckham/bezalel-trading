# Results brief: real-CME re-test of micro-futures day-trading rules (MES/MNQ), 2026-11-21

**Verdict: REJECT, all rules (research only).** None of the 16 preregistered trials survived the frozen promotion gates. One trial, the MNQ opening-range breakout with no volume filter (R2_MNQ_NF), is **MARGINAL**: it made money in both the in-sample and holdout periods at base costs, but it failed the 2× cost stress in-sample, its holdout profit factor is only 1.06 (the bar was 1.2), and its edge is not distinguishable from luck (bootstrap p = 0.23 vs a 0.0031 multiple-testing threshold). It is not eligible for Independent Review or paper alerts. No trading authority is granted, and no live rule or account is changed.

Files: `PREREGISTRATION.md` (frozen 10:40 America/Los_Angeles, before any price data was loaded; sha256 in `PREREGISTRATION.sha256`, verified unchanged), `DATA_CHECKS.md`, `DATA_MANIFEST.json`, `COST_LOG.md`, `SELECTION_FROZEN.json` (in-sample primary pick, written before the holdout ran), `TRIAL_LEDGER.md` (all 16 trials), `results_IS.csv`, `results_OOS.csv`, `extras_results.json`, `AUDIT_SAMPLES.md`, `trades/`, and code in `engine.py`, `run_backtest.py`, `extras.py`, `prep_data.py`.

## What was tested
Real CME Globex 1-minute bars from Databento (`GLBX.MDP3`, continuous volume-rank front month `MES.v.0` / `MNQ.v.0`), resampled to 5-minute RTH bars so the opening-range and pattern rules match the prior frozen definitions. Coverage of kept sessions: **2019-05-06 through 2026-11-20 America/New_York**. In-sample is 2019-05-06 to 2023-12-29; holdout is 2024-01-02 to 2026-11-20. One contract, flat by 15:55 ET, $1.30 round-trip commissions and fees plus 1 tick of slippage per side.

| Trial | Idea | IS net $ | IS trades | IS PF | IS exp $ | OOS net $ | OOS trades | OOS PF | OOS exp $ | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| R2_MES_NF | OR breakout, no volume filter | -2,228 | 1,076 | 0.93 | -2.07 | +1,210 | 684 | 1.06 | +1.77 | REJECT |
| R2_MES_TOD | OR breakout, TOD-RV ≥ 1.5 (prior frozen) | -1,940 | 584 | 0.90 | -3.32 | +196 | 411 | 1.02 | +0.48 | REJECT |
| R2_MES_RV | OR breakout, bar volume ≥ 20-bar average | -1,247 | 938 | 0.96 | -1.33 | -135 | 626 | 0.99 | -0.22 | REJECT |
| **R2_MNQ_NF** | **OR breakout, no volume filter (IS primary)** | **+2,025** | **1,062** | **1.04** | **+1.91** | **+2,146** | **662** | **1.06** | **+3.24** | **MARGINAL** |
| R2_MNQ_TOD | OR breakout, TOD-RV ≥ 1.5 (prior frozen) | +757 | 542 | 1.03 | +1.40 | -1,231 | 357 | 0.94 | -3.45 | REJECT |
| R2_MNQ_RV | OR breakout, bar volume ≥ 20-bar average | +1,433 | 939 | 1.03 | +1.53 | -140 | 585 | 1.00 | -0.24 | REJECT |
| R5_MES_NF | Mechanical H&S / double top-bottom, no vol filter | -199 | 521 | 0.99 | -0.38 | -2,285 | 351 | 0.81 | -6.51 | REJECT |
| R5_MES_RV12 | Same, RV20 ≥ 1.2 (prior frozen) | +351 | 376 | 1.04 | +0.93 | -1,459 | 221 | 0.80 | -6.60 | REJECT |
| R5_MES_RV10 | Same, RV20 ≥ 1.0 | +360 | 443 | 1.03 | +0.81 | -876 | 272 | 0.90 | -3.22 | REJECT |
| R5_MNQ_NF | Mechanical patterns, no vol filter | +380 | 719 | 1.01 | +0.53 | -806 | 460 | 0.96 | -1.75 | REJECT |
| R5_MNQ_RV12 | Same, RV20 ≥ 1.2 (prior frozen) | -581 | 475 | 0.97 | -1.22 | -2,614 | 268 | 0.80 | -9.75 | REJECT |
| R5_MNQ_RV10 | Same, RV20 ≥ 1.0 | +493 | 595 | 1.02 | +0.83 | -2,091 | 356 | 0.88 | -5.87 | REJECT |
| R7_MES_T30 | Small-target OR scalp, $30 target / $40 stop | -6,505 | 2,878 | 0.88 | -2.26 | -5,218 | 1,964 | 0.86 | -2.66 | REJECT |
| R7_MES_T20 | Same, $20 target / $30 stop | -10,520 | 3,032 | 0.75 | -3.47 | -7,294 | 2,012 | 0.74 | -3.63 | REJECT |
| R7_MNQ_T30 | MNQ scalp, $30 target / $40 stop | -6,477 | 3,022 | 0.88 | -2.14 | -14,511 | 1,941 | 0.65 | -7.48 | REJECT |
| R7_MNQ_T20 | MNQ scalp, $20 target / $30 stop | -13,026 | 3,081 | 0.71 | -4.23 | -18,660 | 1,943 | 0.46 | -9.60 | REJECT |

## How to read the closest call
R2_MNQ_NF is the only rule that was profitable in both periods at base costs. Over the whole 2019–2026 sample it made about **+$4,171 on 1,724 trades, or $2.42 per trade**. That is a thin edge on an $80 stop and a $160 target. The holdout t-statistic is 0.74; the zero-edge bootstrap p-value is 0.23; the deflated-Sharpe probability is 0.00. At 2× costs the in-sample result flips to **−$539**. In short, this is consistent with noise plus a small, fragile drift — not with a skill that survives costs, a harder friction assumption, or multiple testing.

The MES opening-range breakout and the mechanical head-and-shoulders rules, which looked like the “closest calls” on the earlier proxy data, do **not** confirm on real CME data with a longer holdout. The frozen MES pattern rule (R5_MES_RV12) was +$351 in-sample and **−$1,459** out of sample. The frozen MES opening-range rule (R2_MES_TOD) was **−$1,940** in-sample and only +$196 in the holdout.

## The “many trades, mostly under $100” scalp
R7 did what it was designed to do: it traded a lot, and nearly every trade had an absolute P&L under $100 (100% of R7 trades, by construction of the $20–$30 targets). It also lost money in both periods, on both contracts, at both target sizes. Tighter targets lost more (profit factors 0.46–0.75). After $1.30 commissions and a tick of slippage, a $20–$30 win is not enough to pay for the stops. This is the cost trap in the friend’s description, not a counterexample to it.

For the primary opening-range rule on MNQ, only 17% of all 1,724 trades (and 7% of holdout *winning* trades) made under $100 of profit, because the 2×-stop target is $160 before costs. MES opening-range wins cluster just under $100, and those rules still failed.

## $2,000 account illustration (descriptive; failed / marginal rule, not a recommendation)
Using the IS-frozen primary, R2_MNQ_NF, on its **holdout** trade list, one MNQ contract, no resizing:

- On **$2,000**: ending equity **$4,146 (+107%)** over 720 sessions. Max drawdown **−$2,794**, which is **140% of starting capital**. The account trough was **$650**. That path never quite touched the $500 “ruin” line, but a $2,000 starting balance is not a comfortable home for a rule with an $80 stop and a $2,800 peak-to-trough hole.
- On **$5,000**: +43%, with a −56% drawdown of starting capital (trough $3,650).

## Probability of +500% in about 40 sessions
10,000 bootstrap paths, 40 sessions drawn with replacement from the same holdout daily P&L, seed 20261121:

| Sizing on $2,000 | This rule’s trades: ruin (<$500) | This rule: +500% | Zero-edge: ruin | Zero-edge: +500% |
|---|---|---|---|---|
| Fixed 1 MNQ | 0.8% | **0.0%** | 1.3% | **0.0%** |
| 2% of equity / $80 stop | 0% (cannot even buy 1 contract at the start) | 0% | 0% | 0% |
| 10% of equity | 0% | 0.6% | 0% | 0.3% |
| 25% of equity | **67%** | 3.6% | **74%** | 2.6% |
| 50% of equity | **98%** | 0.7% | **99%** | 0.3% |

A +500% two-month result on a $2,000 micro account does not show up with one contract. It only appears in the tail of very aggressive sizing, and at those sizes most paths go broke. A similar +500% rate appears in the *zero-edge* (de-meaned) paths. That is what survivorship looks like, not evidence of a durable rule.

## Benchmark
Holding 1 contract long every session from the 09:35 open to the 15:55 close, same costs:

- In-sample: MES +$559, MNQ +$7,120.
- Holdout: MES **−$7,278**, MNQ **−$6,312**.

The 2024–2026 holdout was a poor stretch for naive intraday longs. R2_MNQ_NF beat that long benchmark in the holdout, but beating a losing long bias is not the same as beating cash with statistical confidence. Cash is $0. The marginal rule’s holdout edge over cash is not significant.

## Data provenance and limits
- Source: Databento `GLBX.MDP3` ohlcv-1m and ohlcv-1d, volume-rank continuous front month, cached under `data/raw/`. Quoted spend **$19.48**, estimated remaining signup credit **$105.52**. No tick, MBO, or trades data was purchased.
- Volume of the 1-minute file matches the daily schema on 100% of 2,352 UTC dates.
- 99.8% of kept sessions have a full 78 five-minute RTH bars. Short sessions dropped under the frozen <70-bar rule are almost all regular US holidays and early closes (65 days).
- Three intra-session jump days were dropped under the frozen 2%/3% rule: 2020-03-03, 2020-03-16, and 2025-04-09 (MES); 2020-03-16 only for MNQ. These look like genuine crash prints, not roll artifacts. Overnight roll gaps (max about 7.5%) are not held, because every rule is flat by the close.
- 21 provider-degraded days exist in the request range; 10 of them passed the drop rules and remain in the sample. Volume on those days may be incomplete.
- 5-minute bars cannot see intra-bar path; the stop-first assumption is conservative. Fills are not a live queue.
- Material overlap: 2025-07 onward was already viewed on proxy data in the earlier study. This holdout is a new *data-source* test, not a fully untouched period. Parameters were not changed after the holdout was viewed.
- “Zomi,” discretionary judgment, order-flow / footprint reading, and 1-minute-bar signals were not tested and cannot be claimed as tested.

## Strongest objection to this verdict
The friend’s actual method may not be these mechanical 5-minute rules. If his edge is discretionary, tape-based, or defined on a different pattern than the frozen double-top / head-and-shoulders detector, this study does not refute *that* method. It does show that the codified opening-range, pattern, volume-confirm, and small-target scalp rules, run on real CME volume from 2019 through November 2026, do not meet the pre-set bar for even an independent review.

## Next permitted action
Research only. No paper alerts, no live rule, no sizing change. If the researcher later wants a different hypothesis tested (the friend’s exact written rules, or a 1-minute version labeled as a new study), it must be preregistered separately. This holdout has now been viewed on real CME data as well as on the earlier proxy.
