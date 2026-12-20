# Results addendum: volume filters on frozen zone+Fibonacci $40 rules, 2026-11-21

**Verdict: no official trial is eligible for Independent Review or paper alerts (research only).** All 15 preregistered trials fail the promotion gates. Nine are **REJECT**. Six are **MARGINAL** only because both the in-sample and holdout periods were profitable at base costs. None beats a same-retention random-drop control on holdout expectancy, and none clears every gate. No trading authority is granted, and no live rule is changed.

Plain-English answer to "does adding volume help?": **not in a way that survives this test.** A quiet-pullback volume filter raised holdout dollars-per-trade on the frozen MNQ and MES $40 rules, but it lost a little money in-sample, did not beat a random drop of the same fraction of trades, and missed the pre-specified significance cutoff. The filters that looked best in-sample — especially "only trade on the right side of VWAP" — flattened or lost money in the holdout. Impulse-volume and rejection-candle rules traded too rarely to judge. An in-sample-chosen pair of filters did not rescue the result.

Frozen addendum: `PREREG_ADDENDUM_ZONES_FIB_VOLUME.md` (sha256 `f8c1066c6bc1d34d3d8aef2a62f8b0bd288478562ea73eec149f503f1200845c`, hashed at 18:21 America/Los_Angeles on 2026-11-21, before any volume feature or trial was computed; verified unchanged after). Combo choices were frozen from in-sample results only in `SELECTION_FROZEN_ZONES_FIB_VOLUME.json` before any holdout P&L was computed: `PB+VWAP` on the MNQ golden-pocket base, `VWAP` on the MNQ Fib-only base, and `PB` on the MES Fib-only base. Same cached Databento bars, same IS/OOS split (IS 2019-05-06..2023-12-29, OOS 2024-01-02..2026-11-20), same $1.30 RT + 1 tick/side costs, same calibrated zone+Fib structure (`k=3`, `M=2.0`, adjacency `0.25×ATR`). **$0 new Databento spend** (`volume_filters.py` and `run_zones_fib_volume.py` never import or call the Databento client; only already-cached processed bars were read). Unfiltered bases were replayed first and matched the published trade counts and base-cost nets exactly.

Two in-sample fills — a VWAP-filtered MNQ limit entry on 2019-05-14 and a rejection-close entry on 2019-08-19 — were hand-checked against 5-minute and 1-minute bars after IS and before OOS. Notes are in `AUDIT_SAMPLES_ZONES_FIB_VOLUME.md`. No correction.

## Compact table
Retention is filtered trades / unfiltered base trades in that period. Bonferroni threshold is 0.05/15 = 0.003333. "Beats ctrl?" is the pre-specified OOS random-drop test (filtered expectancy > median of 1,000 same-count draws from the unfiltered trade list, and control p < 0.05). Unfiltered bases are reference rows only and are not in the 15 official trials.

| Trial | IS n | IS ret% | IS WR | IS exp | IS PF | IS net | IS 2x | OOS n | OOS ret% | OOS WR | OOS exp | OOS PF | OOS net | OOS 2x | OOS maxDD | boot p | Ctrl OOS exp | Beats ctrl? | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ZF_MNQ_5m_GP_T40 (unfiltered ref) | 3558 | 100 | 0.566 | +0.51 | 1.024 | +1797.80 | -6006.11 | 2227 | 100 | 0.649 | +2.96 | 1.135 | +6581.77 | +1695.25 | -1709.28 | 0.00290 | n/a | n/a | ref |
| ZFV_MNQ_5m_GP_T40_PB | 1053 | 29.60 | 0.567 | -0.14 | 0.994 | -146.89 | -2434.98 | 662 | 29.73 | 0.686 | +5.21 | 1.247 | +3446.23 | +2118.05 | -629.80 | 0.00335 | +2.95 | no | REJECT |
| ZFV_MNQ_5m_GP_T40_IMP | 102 | 2.87 | 0.559 | +0.40 | 1.020 | +40.66 | -142.94 | 82 | 3.68 | 0.671 | +4.25 | 1.199 | +348.76 | +214.16 | -558.03 | 0.22304 | +3.38 | no | MARGINAL |
| ZFV_MNQ_5m_GP_T40_REJ | 78 | 2.19 | 0.551 | +1.03 | 1.059 | +80.60 | -64.80 | 41 | 1.84 | 0.659 | -1.20 | 0.955 | -49.30 | -116.60 | -278.90 | 1.00000 | +3.03 | no | REJECT |
| ZFV_MNQ_5m_GP_T40_VWAP | 1474 | 41.43 | 0.553 | +1.58 | 1.084 | +2334.50 | -985.26 | 854 | 38.35 | 0.608 | +0.01 | 1.000 | +7.48 | -2010.72 | -1522.94 | 0.49888 | +3.02 | no | MARGINAL |
| ZFV_MNQ_5m_GP_T40_COMBO (PB+VWAP) | 281 | 7.90 | 0.562 | +2.37 | 1.126 | +664.85 | +43.77 | 176 | 7.90 | 0.636 | +1.32 | 1.057 | +231.45 | -136.22 | -755.87 | 0.37073 | +2.80 | no | MARGINAL |
| ZF_MNQ_5m_F618_T40 (unfiltered ref) | 3741 | 100 | 0.572 | +0.61 | 1.029 | +2268.67 | -5968.29 | 2315 | 100 | 0.648 | +2.56 | 1.115 | +5933.60 | +894.67 | -1684.09 | 0.00800 | n/a | n/a | ref |
| ZFV_MNQ_5m_F618_T40_PB | 1103 | 29.48 | 0.568 | -0.35 | 0.984 | -390.45 | -2765.54 | 684 | 29.55 | 0.689 | +5.12 | 1.241 | +3499.04 | +2135.26 | -629.80 | 0.00495 | +2.56 | no | REJECT |
| ZFV_MNQ_5m_F618_T40_IMP | 113 | 3.02 | 0.558 | +1.01 | 1.053 | +113.73 | -89.17 | 88 | 3.80 | 0.670 | +3.41 | 1.156 | +299.82 | +154.42 | -558.03 | 0.27679 | +3.13 | no | MARGINAL |
| ZFV_MNQ_5m_F618_T40_REJ | 89 | 2.38 | 0.551 | +0.97 | 1.056 | +86.30 | -65.80 | 42 | 1.81 | 0.667 | -0.25 | 0.990 | -10.60 | -79.20 | -278.90 | 1.00000 | +3.00 | no | REJECT |
| ZFV_MNQ_5m_F618_T40_VWAP | 1595 | 42.64 | 0.560 | +1.63 | 1.086 | +2603.06 | -925.00 | 901 | 38.92 | 0.602 | -0.88 | 0.963 | -794.49 | -2898.78 | -2030.41 | 1.00000 | +2.33 | no | REJECT |
| ZFV_MNQ_5m_F618_T40_COMBO (VWAP) | 1595 | 42.64 | 0.560 | +1.63 | 1.086 | +2603.06 | -925.00 | 901 | 38.92 | 0.602 | -0.88 | 0.963 | -794.49 | -2898.78 | -2030.41 | 1.00000 | +2.61 | no | REJECT |
| ZF_MES_15m_F618_T40 (unfiltered ref) | 547 | 100 | 0.554 | +0.72 | 1.040 | +391.75 | -1191.33 | 359 | 100 | 0.602 | +1.55 | 1.079 | +555.87 | -680.75 | -1123.00 | 0.26154 | n/a | n/a | ref |
| ZFV_MES_15m_F618_T40_PB | 228 | 41.68 | 0.570 | +1.72 | 1.093 | +392.12 | +7.51 | 143 | 39.83 | 0.636 | +4.17 | 1.226 | +596.45 | +253.05 | -805.75 | 0.13534 | +1.50 | no | MARGINAL |
| ZFV_MES_15m_F618_T40_IMP | 17 | 3.11 | 0.412 | -14.56 | 0.432 | -247.48 | -146.63 | 12 | 3.34 | 0.667 | +10.58 | 1.695 | +126.92 | +101.32 | -128.52 | 0.20529 | +2.28 | no | REJECT |
| ZFV_MES_15m_F618_T40_REJ | 4 | 0.73 | 0.750 | -12.55 | 0.577 | -50.20 | -62.90 | 5 | 1.39 | 0.800 | +22.70 | 4.358 | +113.50 | +102.00 | -33.80 | 0.00005 | +3.87 | no | REJECT |
| ZFV_MES_15m_F618_T40_VWAP | 108 | 19.74 | 0.546 | +1.62 | 1.103 | +174.98 | -130.42 | 88 | 24.51 | 0.455 | -9.77 | 0.616 | -859.51 | -1157.98 | -1092.37 | 1.00000 | +1.62 | no | REJECT |
| ZFV_MES_15m_F618_T40_COMBO (PB) | 228 | 41.68 | 0.570 | +1.72 | 1.093 | +392.12 | +7.51 | 143 | 39.83 | 0.636 | +4.17 | 1.226 | +596.45 | +253.05 | -805.75 | 0.13534 | +1.53 | no | MARGINAL |

Exact values are in `results_zonesfibvol_IS.csv`, `results_zonesfibvol_OOS.csv`, and `extras_zonesfibvol.json`. The MNQ Fib-only COMBO trial is identical to its VWAP single, and the MES COMBO trial is identical to its PB single, as the frozen IS rule required; both copies still count toward N = 15.

## Does volume help, filter by filter?

**Pullback volume (PB; retracement bars quieter than the impulse, ratio < 0.70).** This was the only filter that consistently raised holdout expectancy versus the unfiltered base: MNQ golden-pocket went from +$2.96 to +$5.21 per trade (662 of 2,227 trades kept, about 30%); MNQ Fib-only from +$2.56 to +$5.12; MES 15-minute from +$1.55 to +$4.17. Holdout profit factors cleared 1.2 on all three, and both MNQ versions stayed profitable at doubled costs. That is the hopeful-looking part.

It does not pass. On both MNQ bases the same rule was slightly *unprofitable* in-sample (−$147 and −$390), so the first promotion gate fails and the official verdict is REJECT. The MES version was profitable in both periods, even at doubled costs, but kept only 143 holdout trades (the gate is 200) and had bootstrap p = 0.135. Against the random-drop control, MNQ golden-pocket PB's +$5.21 compared with a +$2.95 median random subset (p = 0.094); MNQ Fib-only was +$5.12 vs +$2.56 (p = 0.052). Both are in the direction of a real lift, and both miss the pre-specified p < 0.05 bar, so officially they do **not** beat chance. A quiet pullback may be doing a little work, but this test cannot treat that as a validated edge.

**Impulse-strength volume (≥ 1.5× the prior 20-bar average).** This kept only about 3% of trades. The two MNQ versions were barely green in both periods and still failed trade-count, profit-factor, doubled-cost, and significance gates. Expectancy was no better than a random subset of the same size.

**Entry-bar rejection (high relative volume plus a ≥50% rejection wick, entering at that bar's close).** This almost never triggered (4–89 in-sample trades). MNQ holdouts lost a little money. The MES version's five holdout trades have a high dollars-per-trade figure and a tiny bootstrap p, but the in-sample net was negative, the sample is far too small, and it did not beat the random-drop control (p = 0.153). It is not usable.

**VWAP side (longs only above session VWAP, shorts only below).** This is the cautionary result. In-sample it looked like the winner: it kept about 40% of MNQ trades and lifted in-sample expectancy from about +$0.50–$0.60 to about +$1.60, with the largest in-sample nets in the study (+$2,335 and +$2,603). In the holdout it collapsed: the MNQ golden-pocket version was essentially flat (+$7.48, or +$0.01 per trade, versus a +$3.02 random-drop median), and the MNQ Fib-only / COMBO version lost $794. Trading only on the "right" side of VWAP did not improve the already-published rule; it gave back the in-sample gain.

**Best IS-chosen combination of at most two filters.** The frozen rule picked `PB+VWAP` on the MNQ golden-pocket base (in-sample +$2.37 per trade, and the only official trial with a positive in-sample 2×-cost net, +$44). In the holdout that pair kept 176 trades, made +$231 (+$1.32 per trade), and was *worse* than a random subset of the same size (median +$2.80). Adding VWAP on top of the quiet-pullback filter erased most of the holdout lift that PB alone had shown. The other two COMBO trials simply copied a single filter, as the rule allowed, and inherited those singles' failures.

## Lucky two-month windows and +500% odds
The pre-specified "best official trial" is the one with the highest holdout expectancy, `ZFV_MES_15m_F618_T40_REJ`. That is a five-trade curiosity, not a working rule: no 40-session window even had 10 trades, so the lucky-window share is **0%**, and the +500% bootstrap from $2,000 over 40 sessions is **0.0%** at 1, 2, and 3 contracts, with a median ending equity of $2,000. That is what a rule that almost never trades looks like.

For disclosure only, and not a path to promotion, the same statistics on the more active pullback rules are still not a +500% story. `ZFV_MNQ_5m_GP_T40_PB` has a lucky-window share of 28.7% over the full sample (51.1% of windows wholly inside the holdout), and its 40-session +500% probability is **0.0%** at 1, 2, and 3 contracts (median ending equity about $2,193 / $2,387 / $2,580 from $2,000; ruin risk 0.0% / 0.5% / 4.0%). `ZFV_MNQ_5m_F618_T40_PB` is almost the same (27.0% lucky windows; 0.0% +500% odds). A busy, high-win-rate two-month stretch can happen often on these $40-target pullback subsets, especially in the holdout, without implying a durable edge or a +500% two-month result at 1–3 contracts.

## What this does and does not say
This addendum tests four frozen volume filters, plus one in-sample-chosen pair, applied to three already-published zone+Fibonacci $40-target rules, on real CME MES and MNQ, regular hours, after realistic costs. It does not test discretionary volume reading, footprint or order-flow tools, a different ratio than 0.70 / 1.5×, or a new entry rule other than the preregistered rejection-close variant.

The honest result of *this* test is that adding volume does not get these rules over the promotion gates. The quiet-pullback idea is the only one that looked better in the holdout than the unfiltered bases, and even that failed in-sample, missed Bonferroni, and missed the random-drop test. The filters you would have chosen from 2019–2023 performance, especially VWAP, did not hold up. Nothing is eligible for review or live use.

Next permitted action remains research only.
