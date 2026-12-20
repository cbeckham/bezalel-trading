# Results addendum: wide stop / small $40 target, 2026-11-21

**Verdict: REJECT, all 12 addendum trials (research only).** None were profitable in both the in-sample and holdout periods at base costs, so none are even MARGINAL, and none qualify for Independent Review or paper alerts. No trading authority is granted, and no live rule is changed.

The friend's reported shape — risk more than $100 to make about $40, with a high win rate — does show up. Win rates were typically 64–75%. Average wins clustered around $37–$39 after costs (the $40 price target minus $1.30 commission and entry-tick slippage). Average losses were large, and the realized win rate sat on top of, or just below, the breakeven win rate implied by those averages. That is why profit factors hover near 1.0 and expectancy is a couple of dollars either way.

Frozen addendum: `PREREG_ADDENDUM_WIDESTOP.md` (sha256 `ed2a7820c638eae59c52b38fa122d716b1f24e78f331c9d5aaeaff96059c6f2b`, hashed before any of these trials ran; verified unchanged after). Same cached Databento bars, same IS/OOS split, same $1.30 RT + 1 tick/side costs. **$0 new Databento spend** (`run_widestop.py` never imports or calls the Databento client).

## Compact table
Target is always $40 in price terms (MES 8 pts, MNQ 20 pts). S100 / S120 are $100 / $120 stops (MES 20/24 pts, MNQ 50/60 pts). WR is the realized win rate; BE is the breakeven win rate from actual avg win and avg loss after costs. Exp is expectancy in dollars per trade. DD is max drawdown on 1-contract session P&L. Streak is the longest run of net-losing trades. Worst is the worst single session.

| Trial | IS net | IS n | IS WR / BE | IS PF | IS exp | IS DD | IS streak | IS worst | OOS net | OOS n | OOS WR / BE | OOS PF | OOS exp | OOS DD | OOS streak | OOS worst | OOS 2x | boot p | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| W_ORB_MES_S100 | -519 | 1,076 | 67.5 / 67.9 | 0.98 | -0.48 | -2,915 | 8 | -103 | +740 | 684 | 71.6 / 70.8 | 1.04 | +1.08 | -1,255 | 4 | -103 | -1,412 | 0.326 | REJECT |
| W_ORB_MES_S120 | -376 | 1,076 | 69.1 / 69.3 | 0.99 | -0.35 | -2,823 | 8 | -123 | +1,606 | 684 | 75.1 / 73.5 | 1.09 | +2.35 | -946 | 4 | -123 | -701 | 0.173 | REJECT |
| W_ORB_MNQ_S100 | +407 | 1,062 | 71.7 / 71.4 | 1.01 | +0.38 | -2,402 | 6 | -102 | -1,702 | 662 | 70.5 / 72.4 | 0.91 | -2.57 | -2,697 | 4 | -102 | -2,801 | 1.000 | REJECT |
| W_ORB_MNQ_S120 | +1,467 | 1,062 | 75.1 / 74.2 | 1.05 | +1.38 | -2,149 | 6 | -122 | -767 | 662 | 75.1 / 75.8 | 0.96 | -1.16 | -3,053 | 4 | -122 | -2,354 | 1.000 | REJECT |
| W_PAT_MES_S100 | +693 | 370 | 64.3 / 62.4 | 1.09 | +1.87 | -1,074 | 5 | -103 | -2 | 218 | 64.2 / 64.2 | 1.00 | -0.01 | -1,349 | 4 | -205 | -468 | 1.000 | REJECT |
| W_PAT_MES_S120 | +850 | 369 | 65.3 / 63.0 | 1.11 | +2.30 | -866 | 4 | -123 | -16 | 217 | 65.4 / 65.5 | 1.00 | -0.07 | -1,383 | 4 | -245 | -619 | 1.000 | REJECT |
| W_PAT_MNQ_S100 | +1,771 | 476 | 69.7 / 66.5 | 1.16 | +3.72 | -1,070 | 6 | -204 | -391 | 270 | 69.6 / 70.7 | 0.95 | -1.45 | -874 | 6 | -204 | -977 | 1.000 | REJECT |
| W_PAT_MNQ_S120 | +876 | 473 | 70.2 / 68.7 | 1.07 | +1.85 | -1,329 | 6 | -244 | -517 | 268 | 72.0 / 73.3 | 0.94 | -1.93 | -1,226 | 5 | -210 | -1,070 | 1.000 | REJECT |
| W_ORBV_MES_S100 | +1,651 | 938 | 69.4 / 67.9 | 1.07 | +1.76 | -1,786 | 7 | -103 | -1,120 | 626 | 69.6 / 71.0 | 0.94 | -1.79 | -1,521 | 4 | -103 | -2,951 | 1.000 | REJECT |
| W_ORBV_MES_S120 | +1,159 | 938 | 70.5 / 69.5 | 1.05 | +1.24 | -2,204 | 7 | -123 | -660 | 626 | 73.2 / 73.9 | 0.96 | -1.05 | -1,155 | 3 | -123 | -2,491 | 1.000 | REJECT |
| W_ORBV_MNQ_S100 | +42 | 939 | 71.1 / 71.1 | 1.00 | +0.05 | -2,172 | 6 | -102 | -1,829 | 585 | 70.1 / 72.3 | 0.90 | -3.13 | -2,544 | 4 | -102 | -2,678 | 1.000 | REJECT |
| W_ORBV_MNQ_S120 | +1,023 | 939 | 74.8 / 74.0 | 1.04 | +1.09 | -2,136 | 6 | -122 | -1,597 | 585 | 74.0 / 75.7 | 0.91 | -2.73 | -2,711 | 4 | -122 | -2,596 | 1.000 | REJECT |

ORB = frozen opening-range breakout, no volume filter. PAT = frozen mechanical H&S / double top-bottom (RV20 ≥ 1.2). ORBV = ORB with RV20 ≥ 1.0. Dollars rounded to the nearest dollar in the net/DD/worst columns; exact values are in `results_widestop_IS.csv` and `results_widestop_OOS.csv`.

Every trial had at least 200 OOS trades (217–684). Only W_PAT_MNQ_S100 also had a positive in-sample 2×-cost result (+$803). Its holdout was −$391, PF 0.95. The best-looking holdout, W_ORB_MES_S120 (+$1,606, PF 1.09, win rate 75%), had a negative in-sample result (−$376) and a bootstrap p of 0.17, far above the 0.004167 Bonferroni bar.

## Why a 70% win rate is not an edge here
A $40 target and a $100–$120 stop need a high win rate just to break even after costs. After $1.30 commissions and a tick of slippage, the typical win was about $38, and a full stop plus costs was about $102–$123 (time exits pulled some average losses below the full stop). The breakeven win rate from those realized averages was about 62–76%. Observed win rates were in the same band, usually within one or two percentage points of breakeven. When the win rate is 75% and you need 76% to break even, a month of “mostly winners” is what a slightly losing rule looks like, not a skillful one.

## Lucky two-month windows
A rolling 40-session window “looks like mostly wins and profitable” if it has at least 10 trades, a win rate of at least 70%, and positive net P&L. Fractions below are of all 40-session windows in the period (IS+OOS is the pre-specified full-sample figure). “Of active” is the same fraction among windows that had at least 10 trades (only the pattern rules miss that bar in some windows).

| Trial | Full sample (pre-specified) | Of active windows | IS | OOS |
|---|---|---|---|---|
| W_ORB_MES_S100 | 42.4% (780 / 1,842) | 42.4% | 37.7% | 52.5% |
| W_ORB_MES_S120 | 45.8% (844 / 1,842) | 45.8% | 39.2% | 59.1% |
| W_ORB_MNQ_S100 | 48.9% (902 / 1,844) | 48.9% | 52.0% | 41.0% |
| W_ORB_MNQ_S120 | **56.2% (1,036 / 1,844)** | 56.2% | 57.6% | 51.4% |
| W_PAT_MES_S100 | 25.6% (471 / 1,842) | 37.4% | 25.2% | 27.6% |
| W_PAT_MES_S120 | 25.0% (461 / 1,842) | 36.7% | 24.2% | 27.8% |
| W_PAT_MNQ_S100 | 43.4% (801 / 1,844) | 49.1% | 44.8% | 38.0% |
| W_PAT_MNQ_S120 | 41.5% (766 / 1,844) | 46.9% | 42.7% | 36.3% |
| W_ORBV_MES_S100 | 45.6% (840 / 1,842) | 45.6% | 47.2% | 44.9% |
| W_ORBV_MES_S120 | 44.5% (819 / 1,842) | 44.5% | 44.6% | 45.1% |
| W_ORBV_MNQ_S100 | 48.3% (890 / 1,844) | 48.3% | 52.7% | 39.2% |
| W_ORBV_MNQ_S120 | 51.8% (956 / 1,844) | 51.8% | 56.6% | 42.4% |

For the opening-range rules, about **42–56% of all two-month windows** look like a 70%+ winning, profitable stretch. That includes rules whose full holdout lost money (for example W_ORB_MNQ_S120: 56% lucky windows, OOS −$767, expectancy −$1.16 per trade). A friend can honestly show a couple of strong months without that being evidence the payoff works over years. The large losers are infrequent enough to sit outside many 40-session snapshots.

## +500% in ~40 sessions from $2,000
10,000 bootstrap paths from each trial's OOS daily P&L, seed 20261121, fixed 1 / 2 / 3 contracts (no margin haircut; labeled as such). **P(end ≥ $12,000) was 0.0% for every trial at 1, 2, and 3 contracts.** A $38 typical win cannot compound to a 6× result in 40 sessions at these sizes. Ruin (equity < $500) at 1 contract was 0.0–0.1%. At 2 contracts it was 0.1–9%. At 3 contracts it was 1–25%, highest on the MNQ opening-range and volume-confirmed rules.

## What this does and does not say
This addendum tests the *payoff shape* on the already-frozen opening-range and pattern entries, not a new discretionary setup, not “zomi,” and not a 1-minute or order-flow rule. If the friend enters on something else, these results do not refute that entry. They do show that pairing those frozen entries with a ~$40 target and a $100–$120 stop produces a high win rate that is almost entirely consumed by the occasional full stop and by costs — and that this shape will often *look* good over a two-month window even when the full sample is flat or negative.

Next permitted action remains research only.
