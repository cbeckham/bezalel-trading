# TRIAL LEDGER — every variant tried (33/33 preregistered; none added)

Costs base: $1.40 RT commission/fees + 1 tick slippage/side. 2x stress: $2.80 + 2 ticks/side. $ per 1 contract (R6: per spread unit 2 MNQ + k MES).
IS = 2023-01-03..2025-06-30 (Dukascopy proxy). OOS = 2025-07-01..2026-11-20. DSR prob = deflated-Sharpe probability (N=33); >0.95 would be needed to claim skill.

| Trial | IS trades | IS PF | IS net $ | IS net $ 2x | OOS trades | OOS PF | OOS net $ | OOS net $ 2x | OOS t | OOS maxDD $ | OOS DSR | Selected? | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| R1_MES_V0 | 164 | 0.752 | -1,268 | -1,718 | 104 | 0.65 | -1,339 | -1,904 | -2.07 | -1,539 | 0.0 | no | not selected (logged) |
| R1_MES_V1 | 156 | 0.672 | -1,178 | -1,717 | 104 | 0.739 | -619 | -955 | -1.47 | -752 | 0.002 | yes | REJECT (failed IS) |
| R1_MES_V2 | 176 | 0.737 | -1,762 | -2,353 | 106 | 0.654 | -1,700 | -2,108 | -1.93 | -2,161 | 0.0 | no | not selected (logged) |
| R1_MNQ_V0 | 60 | 0.815 | -553 | -666 | 20 | 0.566 | -491 | -528 | -1.13 | -602 | 0.009 | no | not selected (logged) |
| R1_MNQ_V1 | 61 | 0.699 | -637 | -748 | 21 | 0.446 | -470 | -508 | -1.76 | -515 | 0.003 | no | not selected (logged) |
| R1_MNQ_V2 | 64 | 1.1 | 396 | 269 | 18 | 1.329 | 294 | 257 | 0.46 | -390 | 0.109 | no | not selected (logged) |
| R2_MES_V0 | 214 | 0.919 | -588 | -1,418 | 128 | 1.204 | 820 | 386 | 0.99 | -721 | 0.24 | yes | REJECT (failed IS) |
| R2_MES_V1 | 214 | 0.716 | -1,421 | -2,097 | 128 | 1.113 | 292 | 14 | 0.58 | -511 | 0.133 | no | not selected (logged) |
| R2_MES_V2 | 214 | 0.932 | -698 | -1,442 | 128 | 1.101 | 630 | 323 | 0.5 | -1,511 | 0.117 | no | not selected (logged) |
| R2_MNQ_V0 | 32 | 0.758 | -456 | -513 | 26 | 1.42 | 516 | 472 | 0.84 | -251 | 0.187 | no | not selected (logged) |
| R2_MNQ_V1 | 32 | 0.632 | -441 | -643 | 26 | 0.698 | -286 | -332 | -0.86 | -380 | 0.008 | no | not selected (logged) |
| R2_MNQ_V2 | 32 | 1.132 | 328 | 271 | 26 | 1.68 | 1,237 | 1,193 | 1.24 | -405 | 0.312 | no | not selected (logged) |
| R3_MES_V0 | 1134 | 0.807 | -5,539 | -9,283 | 625 | 0.764 | -4,174 | -5,665 | -3.07 | -4,318 | 0.0 | no | not selected (logged) |
| R3_MES_V1 | 1163 | 0.807 | -4,214 | -7,567 | 637 | 0.678 | -4,376 | -6,484 | -4.26 | -4,540 | 0.0 | yes | REJECT (failed IS) |
| R3_MES_V2 | 1033 | 0.86 | -4,522 | -7,603 | 586 | 0.79 | -4,523 | -5,997 | -2.58 | -4,876 | 0.0 | no | not selected (logged) |
| R3_MNQ_V0 | 1095 | 0.979 | -886 | -3,538 | 567 | 0.923 | -2,066 | -3,304 | -0.84 | -4,279 | 0.006 | no | not selected (logged) |
| R3_MNQ_V1 | 1112 | 0.976 | -769 | -3,322 | 574 | 0.878 | -2,406 | -3,979 | -1.28 | -3,772 | 0.002 | no | not selected (logged) |
| R3_MNQ_V2 | 1032 | 0.991 | -492 | -2,435 | 544 | 0.902 | -3,376 | -4,492 | -1.09 | -4,928 | 0.003 | yes | REJECT (failed IS) |
| R4_MES_V0 | 284 | 0.817 | -1,485 | -2,101 | 146 | 0.742 | -1,199 | -2,216 | -1.64 | -1,676 | 0.001 | no | not selected (logged) |
| R4_MES_V1 | 319 | 0.817 | -1,175 | -2,083 | 160 | 0.554 | -1,702 | -2,414 | -3.31 | -1,834 | 0.0 | yes | REJECT (failed IS) |
| R4_MES_V2 | 218 | 0.811 | -1,626 | -2,117 | 125 | 0.759 | -1,267 | -1,725 | -1.43 | -1,943 | 0.001 | no | not selected (logged) |
| R4_MNQ_V0 | 267 | 0.987 | -151 | -602 | 133 | 0.727 | -1,858 | -2,087 | -1.64 | -2,099 | 0.001 | yes | REJECT (failed IS) |
| R4_MNQ_V1 | 306 | 0.969 | -276 | -1,039 | 154 | 0.528 | -2,685 | -2,958 | -3.4 | -2,814 | 0.0 | no | not selected (logged) |
| R4_MNQ_V2 | 208 | 0.944 | -699 | -1,266 | 118 | 0.635 | -3,216 | -3,420 | -2.3 | -3,479 | 0.0 | no | not selected (logged) |
| R5_MES_V0 | 129 | 0.91 | -342 | -804 | 65 | 1.087 | 172 | 45 | 0.3 | -415 | 0.08 | no | not selected (logged) |
| R5_MES_V1 | 129 | 1.002 | 6 | -382 | 67 | 1.397 | 558 | 166 | 1.21 | -322 | 0.292 | yes | REJECT (failed IS) |
| R5_MES_V2 | 125 | 0.831 | -775 | -1,120 | 64 | 1.033 | 82 | -142 | 0.12 | -615 | 0.059 | no | not selected (logged) |
| R5_MNQ_V0 | 80 | 0.76 | -916 | -1,062 | 22 | 0.626 | -460 | -585 | -0.93 | -919 | 0.009 | no | not selected (logged) |
| R5_MNQ_V1 | 80 | 0.779 | -614 | -760 | 22 | 0.792 | -178 | -218 | -0.47 | -694 | 0.02 | no | not selected (logged) |
| R5_MNQ_V2 | 79 | 0.735 | -1,281 | -1,433 | 22 | 0.654 | -549 | -592 | -0.81 | -1,225 | 0.011 | no | not selected (logged) |
| R6_SPRD_V0 | 589 | 0.66 | -6,661 | -16,212 | 331 | 0.976 | -331 | -5,642 | -0.17 | -2,433 | 0.033 | no | not selected (logged) |
| R6_SPRD_V1 | 618 | 0.697 | -6,016 | -16,201 | 348 | 0.889 | -1,778 | -7,648 | -0.84 | -2,825 | 0.006 | no | not selected (logged) |
| R6_SPRD_V2 | 449 | 0.67 | -4,974 | -12,204 | 242 | 0.71 | -3,385 | -7,133 | -2.04 | -3,918 | 0.0 | yes | REJECT (failed IS) |

Variant key: R1-R5 V0 = base stop (MES 10 pt / MNQ 40 pt), V1 = stop x0.6, V2 = stop x1.6. R6 V0/V1/V2 = z 2.0/1.5/2.5.
Selection rule (frozen in SELECTION_FROZEN.json before OOS ran): best IS net $ among variants with >=100 IS trades. R1_MNQ, R2_MNQ, R5_MNQ had no variant with >=100 IS trades -> no selection (largely because the Dukascopy Nasdaq volume series rarely produces relative-volume spikes; see RESULTS.md caveats).
Unselected variants with positive OOS (R1_MNQ_V2, R2_MNQ_V0/V2, R2_MES_V1/V2, R5_MES_V0/V2) are shown for transparency only; picking them now would be selecting on the holdout.

## Errata / process log
- E1 (09:5x-10:1x PT): OOS script crashed in the deflated-Sharpe reporting step (pandas name clash `row.skew`) BEFORE any OOS result was printed or saved. Fixed accessor only; no rule, parameter, data or cost changed; OOS then run once.
- E2: prep_data.py timestamp-index fix before any test (no results existed).
- Implementation audit before OOS: hand-checked R2_MES trade on 2023-01-26 (entry next-bar open -1 tick, stop +1 tick), R5 trades, and the largest outliers (2025-04-07 tariff-crash R3 trade +203 pts; 2024-08-08 R4 MNQ +331 pts) - consistent with the spec and real market moves.

## Evidence states
All 11 rule/instrument selections: REJECTED (failed in-sample gate). Nothing is REVIEW PENDING or PAPER CANDIDATE.