# FILTER STUDY — go/no-go conditions on base ONH/ONL volume-filter R1 entries

Status: RESEARCH ONLY. Second-stage study. Does not change official trial verdicts and grants no trading authority.
Protocol sha256: `79312bda925581f8832e620ec6a86c42db0ca88e797239b477927814d9fec1b5`. Selection frozen at 2026-11-21T19:29:40.369769-08:00 in `FILTER_SELECTION_ONH.json` before official OOS filter lifts were written.
Base set B: 8 official 1-contract trials `ONH_{MES,MNQ}_{2m,5m}_{CONT,FAIL}_VOL_R1`. IS trades=4918, OOS trades=3042.
K = 17 non-skipped candidates. Filter-study Bonferroni threshold 0.05/K = 0.00294.
Skipped: F_NOT_EVENT, F_EVENT.
VIX: daily FRED VIXCLS, cached after the protocol was hashed, no Databento request; prior-session close only.
CPI/FOMC/NFP event-day candidates were skipped because a complete free calendar for 2019-05 through 2026-11 was not easily available.
New Databento spend: $0.

## IS unfiltered base
n=4918, win rate=0.453, expectancy=-2.4897, PF=0.842, net=$-12244.15

## IS candidate table

| Candidate | kept | ret | wr | exp | PF | net | lift | eligible |
|---|---|---|---|---|---|---|---|---|
| F_GAP_AGREE | 2293 | 0.466 | 0.471 | -1.071 | 0.925 | -2455.90 | 1.419 | yes |
| F_VWAP_STRETCH | 3760 | 0.764 | 0.460 | -1.862 | 0.878 | -7000.00 | 0.628 | yes |
| F_BREAK_LATE | 1549 | 0.315 | 0.459 | -2.004 | 0.845 | -3103.70 | 0.486 | no |
| F_OR15_AGREE | 1680 | 0.342 | 0.451 | -2.018 | 0.856 | -3390.00 | 0.472 | no |
| F_VIX_LT20 | 2470 | 0.502 | 0.451 | -2.052 | 0.841 | -5069.25 | 0.437 | no |
| F_TREND_AGREE | 2460 | 0.500 | 0.455 | -2.071 | 0.869 | -5096.00 | 0.418 | yes |
| F_ON_GE_MED | 2166 | 0.440 | 0.468 | -2.109 | 0.877 | -4569.05 | 0.380 | yes |
| F_MON | 834 | 0.170 | 0.462 | -2.131 | 0.860 | -1777.70 | 0.358 | no |
| F_BRK_RV10 | 4477 | 0.910 | 0.451 | -2.699 | 0.831 | -12084.10 | -0.209 | no |
| F_GAP_LARGE | 2308 | 0.469 | 0.451 | -2.712 | 0.836 | -6260.15 | -0.223 | no |
| F_BREAK_AM | 3369 | 0.685 | 0.450 | -2.713 | 0.840 | -9140.45 | -0.223 | no |
| F_RET_RV_LE1 | 1274 | 0.259 | 0.447 | -2.778 | 0.778 | -3538.70 | -0.288 | no |
| F_VIX_GE20 | 2448 | 0.498 | 0.455 | -2.931 | 0.842 | -7174.90 | -0.441 | no |
| F_ON_LT_MED | 2673 | 0.543 | 0.438 | -2.988 | 0.798 | -7986.65 | -0.498 | no |
| F_RET_WICK | 936 | 0.190 | 0.483 | -3.234 | 0.793 | -3027.30 | -0.745 | no |
| F_VWAP_SIDE | 2430 | 0.494 | 0.470 | -3.409 | 0.819 | -8283.25 | -0.919 | no |
| F_TUE_THU | 3136 | 0.638 | 0.445 | -3.460 | 0.786 | -10851.80 | -0.971 | no |

## Selection (IS only)

**Selected: ['F_GAP_AGREE'].** top eligible by expectancy lift (1.4187); second F_VWAP_STRETCH not added (lift=0.628, Jaccard=0.44)
- F_GAP_AGREE IS shuffled-label p (lift as extreme as observed) = 0.0071; IS random-keep p = 0.006; OOS random-keep p = 0.33507.

## OOS results

Unfiltered OOS: n=3042, wr=0.454, exp=-2.7783, PF=0.865, net=$-8451.6

| Candidate | pre-selected? | kept | ret | wr | exp | PF | net | lift | boot p | PASS? |
|---|---|---|---|---|---|---|---|---|---|---|
| F_ON_GE_MED | no | 1416 | 0.466 | 0.460 | -1.629 | 0.925 | -2307.30 | 1.149 | — | not pre-selected |
| F_ON_LT_MED | no | 1626 | 0.534 | 0.448 | -3.779 | 0.807 | -6144.30 | -1.000 | — | not pre-selected |
| F_GAP_AGREE | yes | 1511 | 0.497 | 0.458 | -2.391 | 0.881 | -3612.80 | 0.387 | 0.49262 | no |
| F_GAP_LARGE | no | 1425 | 0.468 | 0.447 | -3.371 | 0.842 | -4803.75 | -0.593 | — | not pre-selected |
| F_OR15_AGREE | no | 1064 | 0.350 | 0.451 | -4.847 | 0.753 | -5157.45 | -2.069 | — | not pre-selected |
| F_BRK_RV10 | no | 2778 | 0.913 | 0.456 | -2.759 | 0.869 | -7665.15 | 0.019 | — | not pre-selected |
| F_RET_RV_LE1 | no | 746 | 0.245 | 0.462 | -1.622 | 0.884 | -1210.30 | 1.156 | — | not pre-selected |
| F_RET_WICK | no | 545 | 0.179 | 0.486 | -2.365 | 0.887 | -1288.75 | 0.414 | — | not pre-selected |
| F_VIX_GE20 | no | 532 | 0.175 | 0.457 | -4.094 | 0.845 | -2177.85 | -1.315 | — | not pre-selected |
| F_VIX_LT20 | no | 2510 | 0.825 | 0.453 | -2.499 | 0.871 | -6273.75 | 0.279 | — | not pre-selected |
| F_TREND_AGREE | no | 1556 | 0.511 | 0.440 | -3.636 | 0.823 | -5657.05 | -0.857 | — | not pre-selected |
| F_BREAK_AM | no | 2030 | 0.667 | 0.448 | -2.332 | 0.896 | -4734.00 | 0.446 | — | not pre-selected |
| F_BREAK_LATE | no | 1012 | 0.333 | 0.465 | -3.674 | 0.782 | -3717.60 | -0.895 | — | not pre-selected |
| F_VWAP_SIDE | no | 1423 | 0.468 | 0.484 | -1.051 | 0.954 | -1496.15 | 1.727 | — | not pre-selected |
| F_VWAP_STRETCH | no | 2374 | 0.780 | 0.450 | -3.076 | 0.850 | -7302.95 | -0.298 | — | not pre-selected |
| F_MON | no | 537 | 0.176 | 0.454 | -1.988 | 0.899 | -1067.35 | 0.791 | — | not pre-selected |
| F_TUE_THU | no | 1899 | 0.624 | 0.453 | -3.382 | 0.836 | -6422.70 | -0.604 | — | not pre-selected |

Unselected candidates' OOS numbers are reported for honesty and cannot pass, even if they look strong.

## Verdict

**No go/no-go filter passed OOS.** Any IS benefit is labeled data-mined. No checklist is published.
The IS-selected filter(s) ['F_GAP_AGREE'] did not meet the pre-specified OOS pass conditions.

New Databento spend: $0. Research only.

