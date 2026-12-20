# RESULTS — Overnight high/low day-trading rules (MES / MNQ)

Status: RESEARCH ONLY. No trading authority. No live-rule changes.
Frozen addenda sha256: ONH `72e673c263cbe7410906da83626605cb342a7ac54d793aec2aba2dc756dcc0d5`; Brandon `21e46c3d9ed79fc8fb6aa38196630a23589b44445f8c9f13aa6e519cd5aa587d`; Filter protocol `79312bda925581f8832e620ec6a86c42db0ca88e797239b477927814d9fec1b5` (filter scores are not in this file).
New Databento spend: **$0**. Cached 1-minute DBN only. Combined official family N = 68; Bonferroni threshold 0.05/68 = 0.0007353.

## Verdict

**REJECT all official trials for promotion.** 67 REJECT, 1 MARGINAL, 0 SURVIVES. None met every promotion gate (positive IS and OOS at base and 2x costs, OOS profit factor above 1.2, at least 200 OOS trades, and Bonferroni-significant OOS mean).

## Best OOS results (descriptive; not a promotion)

| Trial | OOS n | OOS wr | OOS PF | OOS net $ | OOS 2x $ | OOS exp $ | OOS maxDD | OOS boot p | IS net $ | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| ONH_MNQ_5m_CONT_VOL_R1_BRANDON | 220 | 0.500 | 1.118 | 3,006.20 | 685.40 | 13.66 | -6,474.90 | 0.278936 | -10,800.90 | REJECT |
| ONH_MNQ_2m_FAIL_VOL_R3 | 517 | 0.240 | 1.097 | 1,661.90 | 688.80 | 3.21 | -1,321.00 | 0.236588 | -3,113.70 | REJECT |
| ONH_MNQ_5m_CONT_VOL_R3 | 220 | 0.255 | 1.106 | 943.50 | 544.00 | 4.29 | -1,318.60 | 0.289636 | -2,603.00 | REJECT |
| ONH_MNQ_2m_FAIL_NF_R1 | 426 | 0.491 | 1.072 | 730.20 | 3.90 | 1.71 | -1,195.70 | 0.273836 | -1,331.40 | REJECT |
| ONH_MNQ_2m_CONT_VOL_R3 | 253 | 0.257 | 1.037 | 279.10 | -145.30 | 1.10 | -1,329.20 | 0.418229 | 975.30 | MARGINAL |

## Volume filter vs no-volume (R1, OOS expectancy)

- MES 2m CONT R1 OOS: VOL exp -2.66 / PF 0.776 / n=263 vs NF exp -2.39 / PF 0.803 / n=379 — no-volume better or equal
- MES 2m FAIL R1 OOS: VOL exp -3.61 / PF 0.742 / n=520 vs NF exp -3.59 / PF 0.756 / n=426 — no-volume better or equal
- MES 5m CONT R1 OOS: VOL exp -4.90 / PF 0.728 / n=263 vs NF exp -4.45 / PF 0.764 / n=374 — no-volume better or equal
- MES 5m FAIL R1 OOS: VOL exp -4.44 / PF 0.762 / n=515 vs NF exp -4.98 / PF 0.758 / n=414 — volume better
- MNQ 2m CONT R1 OOS: VOL exp -1.22 / PF 0.940 / n=253 vs NF exp -0.30 / PF 0.986 / n=348 — no-volume better or equal
- MNQ 2m FAIL R1 OOS: VOL exp 0.17 / PF 1.007 / n=520 vs NF exp 1.71 / PF 1.072 / n=426 — no-volume better or equal
- MNQ 5m CONT R1 OOS: VOL exp -0.44 / PF 0.984 / n=220 vs NF exp -2.27 / PF 0.924 / n=304 — volume better
- MNQ 5m FAIL R1 OOS: VOL exp -4.07 / PF 0.868 / n=488 vs NF exp -4.83 / PF 0.856 / n=398 — volume better

Random-entry controls (OOS): official expectancy beat the matched random control in **68%** of the non-sizing official trials.

## Lucky 40-session windows and +500% odds

Share of rolling ~40-session windows that looked 'lucky' (≥10 trades, ≥70% wins, profitable), across official trials: min 0.0%, median 0.1%, max 20.8% of all windows.
Monte Carlo P(+500% in 40 sessions from $2,000 at the trial's own OOS daily P&L, 1-contract or already-sized): min 0.00%, median 0.00%, max 0.12%. Ruin odds and per-trial figures are in `extras_onh.json` and the tables below.

## Full official table (OOS + IS net)

| Trial | IS n | IS PF | IS net | IS 2x | OOS n | OOS wr | OOS PF | OOS net | OOS 2x | OOS exp | OOS maxDD | boot p | P(+500%) | P(ruin) | lucky | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ONH_MES_2m_CONT_VOL_R1 | 423 | 0.720 | -1,104.90 | -2,389.80 | 263 | 0.456 | 0.776 | -699.40 | -1,386.30 | -2.66 | -699.40 | 1.000000 | 0.0000 | 0.0000 | 0.0559 | REJECT |
| ONH_MES_2m_CONT_NF_R1 | 609 | 0.758 | -1,426.70 | -3,308.40 | 379 | 0.459 | 0.803 | -906.45 | -2,062.90 | -2.39 | -1,063.15 | 1.000000 | 0.0000 | 0.0000 | 0.0162 | REJECT |
| ONH_MES_2m_CONT_VOL_R3 | 423 | 0.923 | -419.90 | -1,802.30 | 263 | 0.243 | 0.902 | -439.40 | -1,373.80 | -1.67 | -1,007.50 | 1.000000 | 0.0000 | 0.0000 | 0.0000 | REJECT |
| ONH_MES_2m_CONT_VOL_T40 | 423 | 0.865 | -671.15 | -2,116.05 | 263 | 0.297 | 0.820 | -658.15 | -1,517.55 | -2.50 | -820.95 | 1.000000 | 0.0000 | 0.0000 | 0.0015 | REJECT |
| ONH_MES_2m_FAIL_VOL_R1 | 755 | 0.662 | -3,222.75 | -5,989.25 | 520 | 0.429 | 0.742 | -1,876.00 | -3,724.50 | -3.61 | -1,902.20 | 1.000000 | 0.0000 | 0.0000 | 0.0000 | REJECT |
| ONH_MES_2m_FAIL_NF_R1 | 627 | 0.711 | -2,371.35 | -4,727.70 | 426 | 0.437 | 0.756 | -1,530.05 | -3,105.10 | -3.59 | -1,556.25 | 1.000000 | 0.0000 | 0.0000 | 0.0000 | REJECT |
| ONH_MES_2m_FAIL_VOL_R3 | 749 | 0.822 | -2,291.20 | -4,747.30 | 517 | 0.224 | 0.804 | -1,979.60 | -3,785.45 | -3.83 | -1,949.55 | 1.000000 | 0.0000 | 0.0000 | 0.0000 | REJECT |
| ONH_MES_2m_FAIL_VOL_T40 | 755 | 0.673 | -3,567.75 | -6,303.00 | 520 | 0.310 | 0.787 | -1,678.50 | -3,383.25 | -3.23 | -1,755.90 | 1.000000 | 0.0000 | 0.0000 | 0.0000 | REJECT |
| ONH_MES_5m_CONT_VOL_R1 | 441 | 0.822 | -985.80 | -2,490.35 | 263 | 0.437 | 0.728 | -1,289.40 | -2,060.05 | -4.90 | -1,386.70 | 1.000000 | 0.0000 | 0.0000 | 0.0279 | REJECT |
| ONH_MES_5m_CONT_NF_R1 | 593 | 0.856 | -1,160.90 | -3,054.30 | 374 | 0.449 | 0.764 | -1,663.70 | -2,657.40 | -4.45 | -1,789.20 | 1.000000 | 0.0000 | 0.0000 | 0.0000 | REJECT |
| ONH_MES_5m_CONT_VOL_R3 | 441 | 0.933 | -530.80 | -2,011.60 | 263 | 0.247 | 0.816 | -1,204.40 | -2,267.55 | -4.58 | -1,400.10 | 1.000000 | 0.0000 | 0.0000 | 0.0000 | REJECT |
| ONH_MES_5m_CONT_VOL_T40 | 441 | 0.851 | -958.30 | -2,535.35 | 263 | 0.373 | 0.795 | -969.40 | -1,891.30 | -3.69 | -1,052.95 | 1.000000 | 0.0000 | 0.0000 | 0.0191 | REJECT |
| ONH_MES_5m_FAIL_VOL_R1 | 731 | 0.815 | -2,027.80 | -4,671.85 | 515 | 0.449 | 0.762 | -2,284.50 | -3,936.50 | -4.44 | -2,311.90 | 1.000000 | 0.0000 | 0.0000 | 0.0000 | REJECT |
| ONH_MES_5m_FAIL_NF_R1 | 611 | 0.831 | -1,666.80 | -3,923.60 | 414 | 0.444 | 0.758 | -2,060.70 | -3,347.65 | -4.98 | -2,087.00 | 1.000000 | 0.0000 | 0.0000 | 0.0000 | REJECT |
| ONH_MES_5m_FAIL_VOL_R3 | 719 | 0.877 | -1,860.95 | -4,145.65 | 502 | 0.239 | 0.778 | -2,826.35 | -4,506.45 | -5.63 | -3,263.40 | 1.000000 | 0.0000 | 0.0000 | 0.0000 | REJECT |
| ONH_MES_5m_FAIL_VOL_T40 | 730 | 0.757 | -2,857.75 | -5,495.50 | 515 | 0.377 | 0.832 | -1,513.25 | -3,360.25 | -2.94 | -1,586.65 | 1.000000 | 0.0000 | 0.0000 | 0.0000 | REJECT |
| ONH_MNQ_2m_CONT_VOL_R1 | 444 | 0.858 | -877.20 | -1,685.90 | 253 | 0.482 | 0.940 | -307.90 | -817.80 | -1.22 | -843.70 | 1.000000 | 0.0000 | 0.0000 | 0.0117 | REJECT |
| ONH_MNQ_2m_CONT_NF_R1 | 588 | 0.944 | -488.40 | -1,578.80 | 348 | 0.491 | 0.986 | -104.90 | -759.80 | -0.30 | -1,655.30 | 1.000000 | 0.0000 | 0.0000 | 0.0059 | REJECT |
| ONH_MNQ_2m_CONT_VOL_R3 | 444 | 1.114 | 975.30 | -159.40 | 253 | 0.257 | 1.037 | 279.10 | -145.30 | 1.10 | -1,329.20 | 0.418229 | 0.0000 | 0.0000 | 0.0000 | MARGINAL |
| ONH_MNQ_2m_CONT_VOL_T40 | 444 | 0.902 | -653.70 | -1,518.90 | 253 | 0.443 | 0.927 | -339.40 | -809.30 | -1.34 | -747.10 | 1.000000 | 0.0000 | 0.0000 | 0.0132 | REJECT |
| ONH_MNQ_2m_FAIL_VOL_R1 | 869 | 0.893 | -1,529.20 | -3,280.90 | 520 | 0.456 | 1.007 | 86.50 | -814.00 | 0.17 | -1,289.20 | 0.473326 | 0.0000 | 0.0000 | 0.0015 | REJECT |
| ONH_MNQ_2m_FAIL_NF_R1 | 733 | 0.898 | -1,331.40 | -2,774.80 | 426 | 0.491 | 1.072 | 730.20 | 3.90 | 1.71 | -1,195.70 | 0.273836 | 0.0000 | 0.0000 | 0.0176 | REJECT |
| ONH_MNQ_2m_FAIL_VOL_R3 | 864 | 0.852 | -3,113.70 | -5,174.20 | 517 | 0.240 | 1.097 | 1,661.90 | 688.80 | 3.21 | -1,321.00 | 0.236588 | 0.0000 | 0.0003 | 0.0000 | REJECT |
| ONH_MNQ_2m_FAIL_VOL_T40 | 869 | 0.853 | -2,105.70 | -3,864.90 | 520 | 0.460 | 1.002 | 16.00 | -1,006.00 | 0.03 | -1,016.00 | 0.487426 | 0.0000 | 0.0000 | 0.0015 | REJECT |
| ONH_MNQ_5m_CONT_VOL_R1 | 455 | 0.764 | -2,391.00 | -3,513.00 | 220 | 0.500 | 0.984 | -96.00 | -681.00 | -0.44 | -1,366.30 | 1.000000 | 0.0000 | 0.0000 | 0.1145 | REJECT |
| ONH_MNQ_5m_CONT_NF_R1 | 572 | 0.799 | -2,619.60 | -3,925.20 | 304 | 0.477 | 0.924 | -689.70 | -1,415.40 | -2.27 | -1,728.20 | 1.000000 | 0.0000 | 0.0000 | 0.0191 | REJECT |
| ONH_MNQ_5m_CONT_VOL_R3 | 455 | 0.817 | -2,603.00 | -3,981.50 | 220 | 0.255 | 1.106 | 943.50 | 544.00 | 4.29 | -1,318.60 | 0.289636 | 0.0000 | 0.0000 | 0.0000 | REJECT |
| ONH_MNQ_5m_CONT_VOL_T40 | 455 | 0.862 | -1,200.50 | -2,169.50 | 220 | 0.523 | 0.938 | -295.00 | -686.00 | -1.34 | -1,396.00 | 1.000000 | 0.0000 | 0.0000 | 0.1351 | REJECT |
| ONH_MNQ_5m_FAIL_VOL_R1 | 800 | 0.994 | -105.50 | -1,802.50 | 488 | 0.455 | 0.868 | -1,984.90 | -2,828.30 | -4.07 | -2,808.20 | 1.000000 | 0.0000 | 0.0001 | 0.0044 | REJECT |
| ONH_MNQ_5m_FAIL_NF_R1 | 689 | 1.014 | 217.30 | -1,297.90 | 398 | 0.465 | 0.856 | -1,921.40 | -2,613.30 | -4.83 | -2,726.30 | 1.000000 | 0.0000 | 0.0001 | 0.0088 | REJECT |
| ONH_MNQ_5m_FAIL_VOL_R3 | 776 | 1.179 | 4,136.70 | 2,352.40 | 478 | 0.262 | 0.924 | -1,581.90 | -2,448.80 | -3.31 | -3,593.40 | 1.000000 | 0.0000 | 0.0032 | 0.0000 | REJECT |
| ONH_MNQ_5m_FAIL_VOL_T40 | 802 | 1.038 | 516.90 | -1,162.20 | 490 | 0.500 | 0.856 | -1,593.50 | -2,558.50 | -3.25 | -2,043.90 | 1.000000 | 0.0000 | 0.0000 | 0.0264 | REJECT |
| ONH_MES_5m_CONT_VOL_R1_PRO | 441 | 0.923 | -1,819.20 | -7,774.65 | 263 | 0.437 | 0.916 | -1,842.95 | -4,804.65 | -7.01 | -4,745.45 | 1.000000 | 0.0000 | 0.0862 | 0.0279 | REJECT |
| ONH_MES_5m_CONT_VOL_R1_BRANDON | 441 | 0.737 | -7,276.80 | -14,899.85 | 263 | 0.437 | 0.550 | -10,084.95 | -14,398.65 | -38.35 | -10,182.25 | 1.000000 | 0.0000 | 0.1058 | 0.0279 | REJECT |
| ONH_MES_5m_FAIL_VOL_R1_PRO | 731 | 0.911 | -4,282.85 | -14,518.20 | 515 | 0.449 | 0.714 | -14,369.30 | -21,959.85 | -27.90 | -14,615.90 | 1.000000 | 0.0000 | 0.3986 | 0.0000 | REJECT |
| ONH_MES_5m_FAIL_VOL_R1_BRANDON | 731 | 0.712 | -16,060.05 | -30,102.60 | 515 | 0.449 | 0.787 | -8,938.90 | -16,729.05 | -17.36 | -10,693.95 | 1.000000 | 0.0000 | 0.2404 | 0.0000 | REJECT |
| ONH_MNQ_5m_CONT_VOL_R1_PRO | 455 | 0.729 | -12,731.30 | -18,813.10 | 220 | 0.500 | 0.855 | -4,574.60 | -7,908.20 | -20.79 | -7,977.70 | 1.000000 | 0.0000 | 0.2469 | 0.1131 | REJECT |
| ONH_MNQ_5m_CONT_VOL_R1_BRANDON | 455 | 0.781 | -10,800.90 | -15,464.30 | 220 | 0.500 | 1.118 | 3,006.20 | 685.40 | 13.66 | -6,474.90 | 0.278936 | 0.0000 | 0.1256 | 0.1145 | REJECT |
| ONH_MNQ_5m_FAIL_VOL_R1_PRO | 800 | 1.122 | 9,026.10 | 483.70 | 488 | 0.455 | 0.876 | -8,108.70 | -11,459.40 | -16.62 | -12,192.40 | 1.000000 | 0.0000 | 0.4391 | 0.0044 | REJECT |
| ONH_MNQ_5m_FAIL_VOL_R1_BRANDON | 800 | 0.879 | -10,057.90 | -17,476.30 | 488 | 0.455 | 0.895 | -7,727.10 | -12,328.20 | -15.83 | -13,648.40 | 1.000000 | 0.0000 | 0.4418 | 0.0044 | REJECT |
| ONH_MES_2m_REJ_CLOSE_R3 | 861 | 0.824 | -2,006.80 | -5,182.35 | 586 | 0.369 | 0.778 | -2,133.05 | -4,323.60 | -3.64 | -2,221.90 | 1.000000 | 0.0000 | 0.0000 | 0.0000 | REJECT |
| ONH_MES_2m_REJ_CLOSE_SCALE | 861 | 0.646 | -4,854.85 | -11,433.45 | 586 | 0.567 | 0.720 | -3,192.35 | -7,863.45 | -5.45 | -3,824.65 | 1.000000 | 0.0000 | 0.0000 | 0.1015 | REJECT |
| ONH_MES_2m_REJ_HARD_R3 | 861 | 0.695 | -2,745.55 | -5,932.35 | 586 | 0.193 | 0.621 | -2,766.80 | -4,987.35 | -4.72 | -2,855.80 | 1.000000 | 0.0000 | 0.0000 | 0.0000 | REJECT |
| ONH_MES_2m_REJ_HARD_SCALE | 861 | 0.527 | -6,104.85 | -12,439.70 | 586 | 0.372 | 0.579 | -4,436.10 | -8,670.95 | -7.57 | -4,723.90 | 1.000000 | 0.0000 | 0.0000 | 0.0000 | REJECT |
| ONH_MES_5m_REJ_CLOSE_R3 | 743 | 0.870 | -1,653.40 | -4,099.30 | 480 | 0.396 | 0.888 | -1,200.25 | -2,658.00 | -2.50 | -1,927.75 | 1.000000 | 0.0000 | 0.0000 | 0.0000 | REJECT |
| ONH_MES_5m_REJ_CLOSE_SCALE | 743 | 0.843 | -2,308.05 | -7,281.10 | 480 | 0.596 | 0.722 | -3,814.25 | -7,131.00 | -7.95 | -4,572.85 | 1.000000 | 0.0000 | 0.0021 | 0.1647 | REJECT |
| ONH_MES_5m_REJ_HARD_R3 | 743 | 0.787 | -2,060.90 | -4,705.55 | 480 | 0.208 | 0.758 | -1,849.00 | -3,609.25 | -3.85 | -2,167.45 | 1.000000 | 0.0000 | 0.0000 | 0.0000 | REJECT |
| ONH_MES_5m_REJ_HARD_SCALE | 743 | 0.674 | -4,605.55 | -10,271.10 | 480 | 0.375 | 0.594 | -4,651.75 | -8,188.50 | -9.69 | -4,858.25 | 1.000000 | 0.0000 | 0.0000 | 0.0000 | REJECT |
| ONH_MES_5m_BO_CLOSE_R3 | 1150 | 0.882 | -2,581.25 | -6,028.75 | 763 | 0.448 | 0.929 | -1,210.65 | -3,886.30 | -1.59 | -2,358.20 | 1.000000 | 0.0000 | 0.0001 | 0.0000 | REJECT |
| ONH_MES_5m_BO_CLOSE_SCALE | 1150 | 0.757 | -6,487.50 | -14,507.50 | 763 | 0.641 | 0.864 | -2,795.05 | -7,821.35 | -3.66 | -4,054.20 | 1.000000 | 0.0000 | 0.0042 | 0.0897 | REJECT |
| ONH_MES_5m_BO_HARD_R3 | 1150 | 0.786 | -3,488.75 | -7,080.00 | 763 | 0.245 | 0.887 | -1,420.65 | -4,426.30 | -1.86 | -2,673.35 | 1.000000 | 0.0000 | 0.0000 | 0.0000 | REJECT |
| ONH_MES_5m_BO_HARD_SCALE | 1150 | 0.663 | -7,937.50 | -16,072.50 | 763 | 0.431 | 0.789 | -3,742.55 | -8,723.85 | -4.91 | -4,992.20 | 1.000000 | 0.0000 | 0.0001 | 0.0000 | REJECT |
| ONH_MES_5m_REJ_CLOSE_SCALE_PRO | 743 | 0.738 | -18,320.90 | -37,325.55 | 480 | 0.596 | 0.802 | -13,911.50 | -28,346.75 | -28.98 | -21,328.80 | 1.000000 | 0.0000 | 0.4937 | 0.1779 | REJECT |
| ONH_MES_5m_REJ_CLOSE_SCALE_BRANDON | 743 | 0.955 | -3,106.10 | -29,585.95 | 480 | 0.596 | 0.632 | -22,021.90 | -38,817.55 | -45.88 | -22,920.95 | 1.000000 | 0.0000 | 0.5186 | 0.1529 | REJECT |
| ONH_MNQ_2m_REJ_CLOSE_R3 | 922 | 0.830 | -3,023.60 | -5,876.20 | 539 | 0.440 | 0.885 | -1,660.70 | -2,831.40 | -3.08 | -2,208.10 | 1.000000 | 0.0000 | 0.0000 | 0.0000 | REJECT |
| ONH_MNQ_2m_REJ_CLOSE_SCALE | 922 | 0.714 | -6,309.20 | -10,438.40 | 539 | 0.610 | 0.946 | -894.40 | -2,872.80 | -1.66 | -1,595.10 | 1.000000 | 0.0000 | 0.0021 | 0.1116 | REJECT |
| ONH_MNQ_2m_REJ_HARD_R3 | 922 | 0.774 | -2,720.60 | -5,339.70 | 539 | 0.221 | 0.831 | -1,696.70 | -2,902.90 | -3.15 | -2,009.20 | 1.000000 | 0.0000 | 0.0000 | 0.0000 | REJECT |
| ONH_MNQ_2m_REJ_HARD_SCALE | 922 | 0.667 | -5,816.20 | -9,893.40 | 539 | 0.397 | 0.871 | -1,788.40 | -4,128.80 | -3.32 | -2,515.60 | 1.000000 | 0.0000 | 0.0001 | 0.0000 | REJECT |
| ONH_MNQ_5m_REJ_CLOSE_R3 | 751 | 0.840 | -3,173.80 | -4,409.60 | 444 | 0.464 | 0.969 | -539.70 | -1,157.40 | -1.22 | -1,848.10 | 1.000000 | 0.0000 | 0.0012 | 0.0059 | REJECT |
| ONH_MNQ_5m_REJ_CLOSE_SCALE | 751 | 0.864 | -3,111.60 | -5,990.20 | 444 | 0.631 | 0.890 | -2,209.40 | -4,080.80 | -4.98 | -4,448.80 | 1.000000 | 0.0000 | 0.0224 | 0.2085 | REJECT |
| ONH_MNQ_5m_REJ_HARD_R3 | 751 | 0.763 | -3,201.80 | -4,624.10 | 444 | 0.223 | 0.946 | -608.70 | -1,608.40 | -1.37 | -1,941.00 | 1.000000 | 0.0000 | 0.0000 | 0.0000 | REJECT |
| ONH_MNQ_5m_REJ_HARD_SCALE | 751 | 0.751 | -4,775.10 | -7,819.20 | 444 | 0.405 | 0.851 | -2,354.90 | -4,224.80 | -5.30 | -2,850.40 | 1.000000 | 0.0000 | 0.0005 | 0.0000 | REJECT |
| ONH_MNQ_5m_BO_CLOSE_R3 | 1236 | 1.012 | 435.20 | -1,916.60 | 730 | 0.471 | 0.896 | -3,508.50 | -4,539.90 | -4.81 | -5,680.10 | 1.000000 | 0.0000 | 0.0541 | 0.0000 | REJECT |
| ONH_MNQ_5m_BO_CLOSE_SCALE | 1236 | 0.871 | -5,787.60 | -10,782.20 | 730 | 0.647 | 0.897 | -4,035.00 | -6,996.80 | -5.53 | -5,775.50 | 1.000000 | 0.0000 | 0.1391 | 0.1689 | REJECT |
| ONH_MNQ_5m_BO_HARD_R3 | 1236 | 0.991 | -213.80 | -2,614.60 | 730 | 0.223 | 0.881 | -2,647.50 | -3,779.90 | -3.63 | -3,962.30 | 1.000000 | 0.0000 | 0.0044 | 0.0000 | REJECT |
| ONH_MNQ_5m_BO_HARD_SCALE | 1236 | 0.827 | -6,415.60 | -11,278.20 | 730 | 0.418 | 0.859 | -4,325.50 | -7,309.80 | -5.93 | -5,820.20 | 1.000000 | 0.0000 | 0.0441 | 0.0000 | REJECT |
| ONH_MNQ_5m_REJ_CLOSE_SCALE_PRO | 751 | 0.818 | -19,824.30 | -32,997.60 | 444 | 0.631 | 0.886 | -11,436.00 | -19,638.50 | -25.76 | -31,019.50 | 1.000000 | 0.0012 | 0.5764 | 0.1982 | REJECT |
| ONH_MNQ_5m_REJ_CLOSE_SCALE_BRANDON | 751 | 0.928 | -7,634.70 | -21,446.40 | 444 | 0.631 | 0.907 | -7,866.40 | -17,135.30 | -17.72 | -11,118.50 | 1.000000 | 0.0001 | 0.5209 | 0.1909 | REJECT |

## Sizing layer (5-minute VOL R1, and Brandon REJ CLOSE SCALE)

| Trial | OOS net | maxDD | $/trade | ret/DD | worst day | P(+500%) | P(ruin) | Verdict |
|---|---|---|---|---|---|---|---|---|
| ONH_MES_5m_CONT_VOL_R1_PRO | -1,842.95 | -4,745.45 | -7.01 | -0.388 | -866.70 | 0.0000 | 0.0862 | REJECT |
| ONH_MES_5m_CONT_VOL_R1_BRANDON | -10,084.95 | -10,182.25 | -38.35 | -0.990 | -832.95 | 0.0000 | 0.1058 | REJECT |
| ONH_MES_5m_FAIL_VOL_R1_PRO | -14,369.30 | -14,615.90 | -27.90 | -0.983 | -1,226.70 | 0.0000 | 0.3986 | REJECT |
| ONH_MES_5m_FAIL_VOL_R1_BRANDON | -8,938.90 | -10,693.95 | -17.36 | -0.836 | -1,271.70 | 0.0000 | 0.2404 | REJECT |
| ONH_MNQ_5m_CONT_VOL_R1_PRO | -4,574.60 | -7,977.70 | -20.79 | -0.573 | -1,321.20 | 0.0000 | 0.2469 | REJECT |
| ONH_MNQ_5m_CONT_VOL_R1_BRANDON | 3,006.20 | -6,474.90 | 13.66 | 0.464 | -1,355.40 | 0.0000 | 0.1256 | REJECT |
| ONH_MNQ_5m_FAIL_VOL_R1_PRO | -8,108.70 | -12,192.40 | -16.62 | -0.665 | -2,192.40 | 0.0000 | 0.4391 | REJECT |
| ONH_MNQ_5m_FAIL_VOL_R1_BRANDON | -7,727.10 | -13,648.40 | -15.83 | -0.566 | -1,791.90 | 0.0000 | 0.4418 | REJECT |
| ONH_MES_5m_REJ_CLOSE_SCALE_PRO | -13,911.50 | -21,328.80 | -28.98 | -0.652 | -3,466.80 | 0.0000 | 0.4937 | REJECT |
| ONH_MES_5m_REJ_CLOSE_SCALE_BRANDON | -22,021.90 | -22,920.95 | -45.88 | -0.961 | -3,443.40 | 0.0000 | 0.5186 | REJECT |
| ONH_MNQ_5m_REJ_CLOSE_SCALE_PRO | -11,436.00 | -31,019.50 | -25.76 | -0.369 | -4,811.40 | 0.0012 | 0.5764 | REJECT |
| ONH_MNQ_5m_REJ_CLOSE_SCALE_BRANDON | -7,866.40 | -11,118.50 | -17.72 | -0.708 | -3,020.40 | 0.0001 | 0.5209 | REJECT |

BRANDON = volatility-targeted (more contracts when the overnight range is in a lower trailing tercile). PRO = the opposite comparison.

## 2026-02-02 spot-check

This is descriptive only and cannot retune or promote any trial. 2026-02-02 is inside OOS. The researcher's ES example was a long about 6,967.50 around 09:36–09:40 ET, stop 6.00 points below (~6,961.50), target about 19 points (~6,986.75, ~3.17R), filled around 09:52.

MES overnight high was 6,965.50 and the low was 6,864.25 (Sunday 18:00 ET start). Price opened at 6,943.50 and ran through the overnight high in the first minutes. The frozen 2-minute volume-continuation rule did take a similar long: entry 6,968.00 at 09:40 ET, planned stop 5.50 points (retest-bar extreme plus one tick, not a fixed 6-point stop). The 1R version exited at 6,973.50 at 09:44. The 3R version exited at 6,984.50 at 09:50, 16.50 points in about ten minutes — close to the example's 19-point target around 09:52, but not the same trade. Brandon's 2-minute rejection-candle rule also went long at 6,967.25 at 09:40, but its planned risk was only 2.00 points (one tick below the overnight high), so the 3R target was just 6 points and it was out at 6,973.25 at 09:42. The 5-minute rejection rule did not fill. The 5-minute close-beyond breakout went long at 6,967.25; the close-through version caught 6 points, while the hard-stop version was stopped out on the entry bar (−2.25 points) after a wick through the level. MNQ continuation and rejection rules did not fill that morning (price broke the 25,646.00 overnight high and did not give a qualifying retest). The 5-minute MNQ breakout did go long at 25,698.00 at 09:40 and hit its 3R target (156.75 points) at 10:12.

Bar-by-bar detail is in `SPOTCHECK_ONH_2026-02-02.md`. One similar winning MES morning does not change the promotion decision.

## Process notes

IS results were written to `results_onh_IS.csv` and two-plus fills were hand-checked (`AUDIT_SAMPLES_ONH.md`) before the OOS loop was treated as final. No rule, parameter, cost, or threshold was changed after OOS was viewed. No new Databento request was made. The separately hashed filter study is in `FILTER_STUDY_ONH.md`. It selected F_GAP_AGREE on in-sample data only; that filter did not pass OOS, and no go/no-go checklist was published.

