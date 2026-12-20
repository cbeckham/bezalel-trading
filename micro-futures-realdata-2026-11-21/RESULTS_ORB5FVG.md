# RESULTS — Video 1: 5-minute opening candle + 1-minute FVG breakout (ORB5FVG)

Written: 2026-11-21 18:54 America/Los_Angeles.

Correction (2026-11-21 18:56 America/Los_Angeles): after these results were first written against 0.05/46, and after `PREREG_AMENDMENT_ORB5_BONFERRONI_N46.md` was hashed at 18:55 (before these holdout figures were viewed), promotion uses **N = 46**, threshold **0.05/46 ≈ 0.0010870**. Trade lists and bootstrap p-values are unchanged; only the multiplicity gate was updated.

Video 1: first 5-minute RTH candle range (wicks included) and a 1-minute FVG-defined break (not a close, not a wick alone), entered at candle 3's close in the primary, stop at the breakout candle wick, 2R primary. Shorts are an extrapolation. The 11:00 ET cutoff and one-trade-per-day cap are our assumptions. Close-based breakout and random-entry trials are controls.

Status: RESEARCH ONLY. No trading authority. Combined official program N = 46; Bonferroni threshold 0.05/46 ≈ 0.0010870. New Databento spend: $0.

IS primary (illustrations only), frozen before OOS: **ORB5FVG_MNQ_MKT_C1_2R_1100** — highest IS net $ among promotable trials with IS trades>=200 and IS net>0.

## Official results

| Trial | IS n | IS WR | IS PF | IS net $ | IS 2x | IS exp $ | OOS n | OOS WR | OOS PF | OOS net $ | OOS 2x | OOS exp $ | OOS DD $ | boot p | lucky frac | P500 1/2/3 | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ORB5FVG_MES_MKT_BO_2R_1100 | 697 | 0.307 | 0.861 | -2,146.10 | -4,510.95 | -3.08 | 409 | 0.35 | 0.923 | -819.20 | -2,350.90 | -2.00 | -2,342.35 | 1.00000 | 0.0244 | 0.0/0.0/0.0 | REJECT |
| ORB5FVG_MNQ_MKT_BO_2R_1100 | 713 | 0.311 | 0.888 | -2,739.90 | -4,259.30 | -3.84 | 368 | 0.342 | 1.022 | +389.60 | -336.30 | +1.06 | -2,069.00 | 0.42203 | 0.0466 | 0.0/0.0/0.0 | REJECT |
| ORB5FVG_MES_MKT_BO_1R_1100 | 697 | 0.463 | 0.818 | -2,176.10 | -4,605.95 | -3.12 | 409 | 0.487 | 0.803 | -1,661.70 | -2,967.15 | -4.06 | -2,281.45 | 1.00000 | 0.0923 | 0.0/0.0/0.0 | REJECT |
| ORB5FVG_MNQ_MKT_BO_1R_1100 | 713 | 0.487 | 0.991 | -164.90 | -1,378.30 | -0.23 | 368 | 0.492 | 0.935 | -877.40 | -1,494.30 | -2.38 | -2,479.80 | 1.00000 | 0.1670 | 0.0/0.0/0.0 | REJECT |
| ORB5FVG_MES_MKT_BO_3R_1100 | 697 | 0.245 | 0.886 | -1,908.60 | -4,303.45 | -2.74 | 409 | 0.293 | 1.0 | +3.30 | -1,282.15 | +0.01 | -2,411.65 | 0.49488 | 0.0521 | 0.0/0.0/0.0 | REJECT |
| ORB5FVG_MNQ_MKT_BO_3R_1100 | 713 | 0.261 | 0.981 | -495.40 | -2,233.30 | -0.69 | 368 | 0.269 | 1.011 | +204.60 | -416.80 | +0.56 | -2,314.50 | 0.46473 | 0.0792 | 0.0/0.0/0.0 | REJECT |
| ORB5FVG_MES_LMT_BO_2R_1100 | 599 | 0.326 | 0.826 | -1,523.70 | -3,676.15 | -2.54 | 341 | 0.323 | 0.737 | -1,675.80 | -2,819.10 | -4.91 | -1,878.05 | 1.00000 | 0.0407 | 0.0/0.0/0.0 | REJECT |
| ORB5FVG_MNQ_LMT_BO_2R_1100 | 592 | 0.323 | 0.924 | -991.10 | -2,129.20 | -1.67 | 333 | 0.345 | 1.009 | +98.10 | -492.80 | +0.29 | -836.60 | 0.46773 | 0.0575 | 0.0/0.0/0.0 | REJECT |
| ORB5FVG_MES_MKT_C1_2R_1100 | 697 | 0.331 | 0.948 | -1,022.35 | -3,737.20 | -1.47 | 409 | 0.355 | 0.942 | -779.20 | -2,123.40 | -1.91 | -2,481.30 | 1.00000 | 0.0592 | 0.0/0.0/0.0 | REJECT |
| ORB5FVG_MNQ_MKT_C1_2R_1100 | 700 | 0.357 | 1.033 | +982.00 | -256.90 | +1.40 | 335 | 0.352 | 1.046 | +886.50 | +496.10 | +2.65 | -1,607.70 | 0.35663 | 0.0748 | 0.0/0.0/0.0 | MARGINAL (net>0 both periods at base, failed other gate) |
| ORB5FVG_MES_MKT_BO_2R_FULL | 912 | 0.306 | 0.889 | -2,125.60 | -5,153.70 | -2.33 | 527 | 0.34 | 0.926 | -946.35 | -2,898.95 | -1.80 | -2,110.40 | 1.00000 | 0.0060 | 0.0/0.0/0.0 | REJECT |
| ORB5FVG_MNQ_MKT_BO_2R_FULL | 894 | 0.313 | 0.884 | -3,383.20 | -5,210.90 | -3.78 | 491 | 0.344 | 0.997 | -64.30 | -994.60 | -0.13 | -2,159.10 | 1.00000 | 0.0358 | 0.0/0.0/0.0 | REJECT |
| ORB5FVG_MES_LMT_BO_2R_FULL | 785 | 0.324 | 0.855 | -1,583.00 | -4,411.00 | -2.02 | 440 | 0.307 | 0.743 | -1,999.50 | -3,451.50 | -4.54 | -2,146.50 | 1.00000 | 0.0136 | 0.0/0.0/0.0 | REJECT |
| ORB5FVG_MNQ_LMT_BO_2R_FULL | 751 | 0.322 | 0.884 | -1,844.30 | -3,420.10 | -2.46 | 435 | 0.349 | 0.987 | -173.00 | -924.50 | -0.40 | -1,055.70 | 1.00000 | 0.0407 | 0.0/0.0/0.0 | REJECT |
| ORB5FVG_MES_CLS_BO_2R_1100 | 1161 | 0.295 | 0.743 | -4,810.55 | -9,156.10 | -4.14 | 718 | 0.29 | 0.785 | -2,879.65 | -5,193.05 | -4.01 | -3,406.90 | 1.00000 | 0.0005 | 0.0/0.0/0.0 | REJECT |
| ORB5FVG_MNQ_CLS_BO_2R_1100 | 1163 | 0.332 | 0.949 | -1,453.40 | -3,902.30 | -1.25 | 719 | 0.328 | 0.965 | -904.20 | -2,613.40 | -1.26 | -2,890.90 | 1.00000 | 0.0098 | 0.0/0.0/0.0 | REJECT |
| ORB5FVG_MES_CLS_BO_2R_FULL | 1162 | 0.295 | 0.744 | -4,799.35 | -9,143.70 | -4.13 | 719 | 0.289 | 0.784 | -2,888.45 | -5,205.65 | -4.02 | -3,415.70 | 1.00000 | 0.0005 | 0.0/0.0/0.0 | REJECT |
| ORB5FVG_MNQ_CLS_BO_2R_FULL | 1163 | 0.332 | 0.949 | -1,453.40 | -3,902.30 | -1.25 | 720 | 0.328 | 0.965 | -913.00 | -2,624.50 | -1.27 | -2,890.90 | 1.00000 | 0.0098 | 0.0/0.0/0.0 | REJECT |
| ORB5FVG_MES_RND_BO_2R_1100 | 697 | 0.362 | 1.069 | +975.15 | -1,268.45 | +1.40 | 409 | 0.345 | 0.927 | -771.70 | -2,258.40 | -1.89 | -2,511.10 | 1.00000 | 0.0814 | 0.0/0.0/0.0 | CONTROL (RND REJECT bookkeeping; cannot promote) |
| ORB5FVG_MNQ_RND_BO_2R_1100 | 713 | 0.388 | 1.218 | +4,743.60 | +3,595.20 | +6.65 | 368 | 0.356 | 1.133 | +2,249.60 | +1,614.20 | +6.11 | -2,285.80 | 0.15199 | 0.1285 | 0.0/0.0/0.0 | CONTROL (RND MARGINAL bookkeeping; cannot promote) |

## Directional slices (descriptive, cannot promote)

| Trial | IS long n / net | IS short n / net | OOS long n / net / WR / PF | OOS short n / net / WR / PF |
|---|---|---|---|---|
| ORB5FVG_MES_MKT_BO_2R_1100 | 345 / +402.75 | 352 / -2,548.85 | 200 / -236.25 / 0.335 / 0.95 | 209 / -582.95 / 0.364 / 0.9 |
| ORB5FVG_MNQ_MKT_BO_2R_1100 | 374 / -1,818.70 | 339 / -921.20 | 188 / -675.40 / 0.346 / 0.922 | 180 / +1,065.00 / 0.339 / 1.122 |
| ORB5FVG_MES_MKT_BO_1R_1100 | 345 / -178.50 | 352 / -1,997.60 | 200 / -155.00 / 0.495 / 0.956 | 209 / -1,506.70 / 0.478 / 0.694 |
| ORB5FVG_MNQ_MKT_BO_1R_1100 | 374 / -188.20 | 339 / +23.30 | 188 / -692.40 / 0.495 / 0.896 | 180 / -185.00 / 0.489 / 0.973 |
| ORB5FVG_MES_MKT_BO_3R_1100 | 345 / +640.25 | 352 / -2,548.85 | 200 / -272.50 / 0.275 / 0.948 | 209 / +275.80 / 0.311 / 1.044 |
| ORB5FVG_MNQ_MKT_BO_3R_1100 | 374 / +193.30 | 339 / -688.70 | 188 / -918.90 / 0.282 / 0.903 | 180 / +1,123.50 / 0.256 / 1.113 |
| ORB5FVG_MES_LMT_BO_2R_1100 | 287 / -218.10 | 312 / -1,305.60 | 172 / -193.60 / 0.36 / 0.931 | 169 / -1,482.20 / 0.284 / 0.586 |
| ORB5FVG_MNQ_LMT_BO_2R_1100 | 311 / -663.30 | 281 / -327.80 | 165 / -118.50 / 0.339 / 0.978 | 168 / +216.60 / 0.351 / 1.037 |
| ORB5FVG_MES_MKT_C1_2R_1100 | 345 / +967.75 | 352 / -1,990.10 | 200 / -466.25 / 0.35 / 0.924 | 209 / -312.95 / 0.359 / 0.958 |
| ORB5FVG_MNQ_MKT_C1_2R_1100 | 365 / +597.50 | 335 / +384.50 | 175 / +285.00 / 0.36 / 1.029 | 160 / +601.50 / 0.344 / 1.063 |
| ORB5FVG_MES_MKT_BO_2R_FULL | 452 / +1,154.90 | 460 / -3,280.50 | 262 / -611.85 / 0.317 / 0.897 | 265 / -334.50 / 0.362 / 0.951 |
| ORB5FVG_MNQ_MKT_BO_2R_FULL | 465 / -1,845.50 | 429 / -1,537.70 | 252 / -973.60 / 0.341 / 0.911 | 239 / +909.30 / 0.347 / 1.082 |
| ORB5FVG_MES_LMT_BO_2R_FULL | 375 / -42.50 | 410 / -1,540.50 | 229 / -457.70 / 0.328 / 0.872 | 211 / -1,541.80 / 0.284 / 0.631 |
| ORB5FVG_MNQ_LMT_BO_2R_FULL | 394 / -1,439.20 | 357 / -405.10 | 212 / -642.60 / 0.33 / 0.904 | 223 / +469.60 / 0.368 / 1.066 |
| ORB5FVG_MES_CLS_BO_2R_1100 | 588 / -1,599.40 | 573 / -3,211.15 | 351 / -1,532.55 / 0.276 / 0.76 | 367 / -1,347.10 / 0.302 / 0.808 |
| ORB5FVG_MNQ_CLS_BO_2R_1100 | 603 / +195.60 | 560 / -1,649.00 | 350 / -879.00 / 0.326 / 0.928 | 369 / -25.20 / 0.331 / 0.998 |
| ORB5FVG_MES_CLS_BO_2R_FULL | 589 / -1,588.20 | 573 / -3,211.15 | 352 / -1,541.35 / 0.276 / 0.759 | 367 / -1,347.10 / 0.302 / 0.808 |
| ORB5FVG_MNQ_CLS_BO_2R_FULL | 603 / +195.60 | 560 / -1,649.00 | 351 / -887.80 / 0.325 / 0.927 | 369 / -25.20 / 0.331 / 0.998 |
| ORB5FVG_MES_RND_BO_2R_1100 | 345 / +894.00 | 352 / +81.15 | 200 / -1,435.00 / 0.305 / 0.72 | 209 / +663.30 / 0.383 / 1.122 |
| ORB5FVG_MNQ_RND_BO_2R_1100 | 374 / +2,403.30 | 339 / +2,340.30 | 188 / -129.90 / 0.319 / 0.985 | 180 / +2,379.50 / 0.394 / 1.287 |

## Did the FVG beat the close-based and random controls?

- ORB5FVG_MES_MKT_BO_2R_1100 OOS exp -2.00 (n=409); vs ORB5FVG_MES_CLS_BO_2R_1100 -4.01 (n=718): FVG beats CLS? YES; vs ORB5FVG_MES_RND_BO_2R_1100 -1.89 (n=409): FVG beats RND? no.
- ORB5FVG_MNQ_MKT_BO_2R_1100 OOS exp +1.06 (n=368); vs ORB5FVG_MNQ_CLS_BO_2R_1100 -1.26 (n=719): FVG beats CLS? YES; vs ORB5FVG_MNQ_RND_BO_2R_1100 +6.11 (n=368): FVG beats RND? no.
- ORB5FVG_MES_MKT_BO_2R_FULL OOS exp -1.80 (n=527); vs ORB5FVG_MES_CLS_BO_2R_FULL -4.02 (n=719): FVG beats CLS? YES.
- ORB5FVG_MNQ_MKT_BO_2R_FULL OOS exp -0.13 (n=491); vs ORB5FVG_MNQ_CLS_BO_2R_FULL -1.27 (n=720): FVG beats CLS? YES.
- ORB5FVG_MES_LMT_BO_2R_1100 OOS exp -4.91 (n=341); vs ORB5FVG_MES_CLS_BO_2R_1100 -4.01 (n=718): FVG beats CLS? no; vs ORB5FVG_MES_RND_BO_2R_1100 -1.89 (n=409): FVG beats RND? no.
- ORB5FVG_MNQ_LMT_BO_2R_1100 OOS exp +0.29 (n=333); vs ORB5FVG_MNQ_CLS_BO_2R_1100 -1.26 (n=719): FVG beats CLS? YES; vs ORB5FVG_MNQ_RND_BO_2R_1100 +6.11 (n=368): FVG beats RND? no.

## Closest official trials by OOS expectancy (excluding RND)

- **ORB5FVG_MNQ_MKT_C1_2R_1100**: IS 700 trades, net +982.00 (+1.40/trade, PF 1.033); OOS 335 trades, net +886.50 (+2.65/trade, PF 1.046, WR 0.352), 2x +496.10, max DD -1,607.70, boot p = 0.35663, lucky-window share 0.0748, +500% odds at 1/2/3 contracts 0.0/0.0/0.0, median 40-session end (1 ct) $2,041. Verdict: MARGINAL (net>0 both periods at base, failed other gate).
- **ORB5FVG_MNQ_MKT_BO_2R_1100**: IS 713 trades, net -2,739.90 (-3.84/trade, PF 0.888); OOS 368 trades, net +389.60 (+1.06/trade, PF 1.022, WR 0.342), 2x -336.30, max DD -2,069.00, boot p = 0.42203, lucky-window share 0.0466, +500% odds at 1/2/3 contracts 0.0/0.0/0.0, median 40-session end (1 ct) $2,008. Verdict: REJECT.
- **ORB5FVG_MNQ_MKT_BO_3R_1100**: IS 713 trades, net -495.40 (-0.69/trade, PF 0.981); OOS 368 trades, net +204.60 (+0.56/trade, PF 1.011, WR 0.269), 2x -416.80, max DD -2,314.50, boot p = 0.46473, lucky-window share 0.0792, +500% odds at 1/2/3 contracts 0.0/0.0/0.0, median 40-session end (1 ct) $1,978. Verdict: REJECT.

## Promotion gates
A non-control trial SURVIVES only if IS and OOS nets are positive at base and 2x costs, OOS PF > 1.2, OOS trades >= 200, and bootstrap p < 0.0010870. Passing is eligibility for Independent Review only.

Prior related result, for comparison only: `R2_MNQ_NF` (30-minute opening range, 5-minute close breakout, fixed 40-point stop, 2R) was MARGINAL in the parent study (IS +$2,025, OOS +$2,146, OOS PF 1.06, p = 0.23). That is a different rule.

## Next permitted action
Research only. No paper alerts, no live rule, no sizing change.
