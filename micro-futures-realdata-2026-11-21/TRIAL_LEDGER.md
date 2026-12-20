# TRIAL LEDGER — real CME re-test, all 16/16 preregistered trials (none added)

Frozen specification: `PREREGISTRATION.md` (2026-11-21 10:40 America/Los_Angeles, before any price data was loaded). sha256 in `PREREGISTRATION.sha256`, verified unchanged after the test.

Costs base: $1.30 RT commissions+fees + 1 tick slippage/side (MES $3.80 RT all-in friction, MNQ $2.30). 2x stress: $2.60 RT + 2 ticks/side. One contract. RTH 09:30–16:00 ET, flat at the 15:55 bar close. 5-minute bars resampled from Databento `GLBX.MDP3` ohlcv-1m continuous front-month (`MES.v.0`, `MNQ.v.0`).

IS = 2019-05-06 .. 2023-12-29 (MES 1,162 sessions; MNQ 1,163). OOS = 2024-01-02 .. 2026-11-20 (MES 719; MNQ 720). Bootstrap p is the pre-specified one-sided zero-edge test on OOS mean trade $ (20,000 resamples, seed 20261121). Bonferroni threshold: 0.05/16 = 0.003125. DSR is the Bailey & López de Prado 2014 deflated-Sharpe probability on OOS daily Sharpe with N=16 (supportive only if >0.95; not sufficient alone).

Primary trial for illustrations, frozen from IS only in `SELECTION_FROZEN.json` at 2026-11-21 11:00:52 America/Los_Angeles, before OOS ran: **R2_MNQ_NF**.

| Trial | IS trades | IS PF | IS net $ | IS net $ 2x | IS exp $ | OOS trades | OOS PF | OOS net $ | OOS net $ 2x | OOS exp $ | OOS t | OOS maxDD $ | OOS boot p | OOS DSR | Primary? | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| R2_MES_NF | 1076 | 0.934 | -2,227.55 | -5,631.35 | -2.07 | 684 | 1.055 | 1,209.55 | -720.90 | 1.77 | 0.65 | -961.05 | 0.256 | 0.000 | no | REJECT |
| R2_MES_TOD | 584 | 0.896 | -1,940.45 | -3,768.40 | -3.32 | 411 | 1.015 | 195.70 | -1,052.35 | 0.48 | 0.14 | -1,248.95 | 0.441 | 0.000 | no | REJECT |
| R2_MES_RV | 938 | 0.957 | -1,246.90 | -3,953.80 | -1.33 | 626 | 0.993 | -135.05 | -1,855.10 | -0.22 | -0.08 | -1,326.25 | 1.000 | 0.000 | no | REJECT |
| R2_MNQ_NF | 1062 | 1.039 | 2,024.90 | -539.20 | 1.91 | 662 | 1.063 | 2,145.90 | 812.80 | 3.24 | 0.74 | -2,794.10 | 0.232 | 0.000 | yes | MARGINAL |
| R2_MNQ_TOD | 542 | 1.029 | 757.40 | -1,152.20 | 1.40 | 357 | 0.936 | -1,230.60 | -1,823.70 | -3.45 | -0.59 | -2,388.70 | 1.000 | 0.000 | no | REJECT |
| R2_MNQ_RV | 939 | 1.031 | 1,433.30 | -432.40 | 1.53 | 585 | 0.995 | -140.00 | -1,348.50 | -0.24 | -0.05 | -2,975.40 | 1.000 | 0.000 | no | REJECT |
| R5_MES_NF | 521 | 0.986 | -198.55 | -1,824.70 | -0.38 | 351 | 0.807 | -2,285.05 | -3,690.20 | -6.51 | -1.82 | -2,388.50 | 1.000 | 0.000 | no | REJECT |
| R5_MES_RV12 | 376 | 1.035 | 351.20 | -985.20 | 0.93 | 221 | 0.804 | -1,458.55 | -2,192.10 | -6.60 | -1.48 | -1,728.15 | 1.000 | 0.000 | no | REJECT |
| R5_MES_RV10 | 443 | 1.030 | 360.35 | -1,211.90 | 0.81 | 272 | 0.899 | -876.10 | -1,863.45 | -3.22 | -0.79 | -1,419.90 | 1.000 | 0.000 | no | REJECT |
| R5_MNQ_NF | 719 | 1.014 | 380.30 | -1,128.40 | 0.53 | 460 | 0.964 | -805.50 | -1,654.00 | -1.75 | -0.35 | -2,523.60 | 1.000 | 0.000 | no | REJECT |
| R5_MNQ_RV12 | 475 | 0.968 | -581.00 | -1,698.10 | -1.22 | 268 | 0.804 | -2,613.90 | -3,091.80 | -9.75 | -1.62 | -3,103.90 | 1.000 | 0.000 | no | REJECT |
| R5_MNQ_RV10 | 595 | 1.022 | 493.00 | -875.00 | 0.83 | 356 | 0.881 | -2,090.80 | -2,760.60 | -5.87 | -1.07 | -2,889.00 | 1.000 | 0.000 | no | REJECT |
| R7_MES_T30 | 2878 | 0.875 | -6,505.15 | -15,685.00 | -2.26 | 1964 | 0.857 | -5,218.20 | -12,409.40 | -2.66 | -3.34 | -5,495.35 | 1.000 | 0.000 | no | REJECT |
| R7_MES_T20 | 3032 | 0.752 | -10,520.35 | -20,105.40 | -3.47 | 2012 | 0.744 | -7,294.35 | -14,197.55 | -3.63 | -6.40 | -7,389.25 | 1.000 | 0.000 | no | REJECT |
| R7_MNQ_T30 | 3022 | 0.882 | -6,476.60 | -11,930.20 | -2.14 | 1941 | 0.651 | -14,511.30 | -18,767.00 | -7.48 | -9.34 | -14,557.50 | 1.000 | 0.000 | no | REJECT |
| R7_MNQ_T20 | 3081 | 0.707 | -13,025.80 | -18,946.20 | -4.23 | 1943 | 0.461 | -18,660.40 | -22,733.40 | -9.60 | -16.89 | -18,722.10 | 1.000 | 0.000 | no | REJECT |

Variant key: R2 NF = opening-range breakout, no volume filter; TOD = prior frozen TOD-RV >= 1.5; RV = RV20 >= 1.0. R5 NF / RV12 / RV10 = mechanical double top/bottom and H&S with no volume filter, RV20 >= 1.2 (prior frozen), or RV20 >= 1.0. R7 T30/T20 = small-target OR scalp, targets $30/$20, stops $40/$30, RV20 >= 1.0, max 3/day.

Pass gates (all required): IS net > 0 at base and at 2x; OOS net > 0 at base and at 2x; OOS PF > 1.2; OOS trades >= 200; bootstrap p < 0.003125. No trial met all of them. R2_MNQ_NF is MARGINAL because both periods were positive at base costs, but it failed IS 2x (net -$539), OOS PF 1.063, and the Bonferroni bootstrap (p = 0.232). It did have 662 OOS trades and OOS 2x net +$813.

No unselected trial is promoted by looking at OOS. Unselected rules with a positive OOS net (R2_MES_NF, R2_MES_TOD) had clearly negative in-sample results.

## Errata / process log
- E1 (11:02 America/Los_Angeles): after all 16 OOS trial P&Ls, bootstrap p-values, DSR, and verdicts had been computed and `results_OOS.csv` written, the script crashed while serializing `dsr_params.json` (numpy `bool_` is not JSON-serializable). No rule, parameter, data, cost, or trade result was changed. `dsr_params.json` was then written from the already-saved CSV with native Python types. The OOS stage was not rerun.
- Implementation audit (after IS, before OOS): six IS trades (two R2_MES_TOD, two R5_MES_RV12, two R7_MES_T30) were hand-checked against 5-minute bars. Entries were next-bar open ± 1 tick; stop fills were stop ± 1 tick; targets filled at the target price. Notes are in `AUDIT_SAMPLES.md`. No correction.

## Evidence states
15 of 16 trials: REJECTED. R2_MNQ_NF: MARGINAL (not eligible for Independent Review). Nothing is REVIEW PENDING or PAPER CANDIDATE. This study grants no trading, paper-alert, or live-rule authority.

---

# ADDENDUM LEDGER — wide stop / $40 target (12/12 preregistered; none added)

Frozen specification: `PREREG_ADDENDUM_WIDESTOP.md` (2026-11-21 ~11:40 America/Los_Angeles, before any wide-stop result was computed). sha256 `ed2a7820c638eae59c52b38fa122d716b1f24e78f331c9d5aaeaff96059c6f2b`, verified unchanged after the test. Data: already-cached processed 5-minute bars only. New Databento spend: $0.

Costs and split inherited from the parent study. Target $40 (MES 8 pts, MNQ 20 pts). S100 / S120 = $100 / $120 stops. Bonferroni threshold for this addendum: 0.05/12 = 0.004167. All 12 OOS results logged; no trial was selected or discarded by looking at the holdout.

| Trial | IS n | IS WR | IS BE | IS PF | IS net $ | IS 2x | IS exp | IS DD | IS streak | IS worst | OOS n | OOS WR | OOS BE | OOS PF | OOS net $ | OOS 2x | OOS exp | OOS DD | OOS streak | OOS worst | OOS t | boot p | lucky full | P500 1/2/3 ct | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| W_ORB_MES_S100 | 1076 | 0.675 | 0.679 | 0.981 | -518.80 | -3,215.10 | -0.48 | -2,915.10 | 8 | -102.55 | 684 | 0.716 | 0.708 | 1.041 | 739.55 | -1,412.15 | 1.08 | -1,255.25 | 4 | -102.55 | — | 0.326 | 0.4235 | 0/0/0 | REJECT |
| W_ORB_MES_S120 | 1076 | 0.691 | 0.693 | 0.987 | -376.30 | -3,082.60 | -0.35 | -2,822.75 | 8 | -122.55 | 684 | 0.751 | 0.735 | 1.089 | 1,605.80 | -700.90 | 2.35 | -945.70 | 4 | -122.55 | — | 0.173 | 0.4582 | 0/0/0 | REJECT |
| W_ORB_MNQ_S100 | 1062 | 0.717 | 0.714 | 1.014 | 406.90 | -1,574.70 | 0.38 | -2,401.50 | 6 | -101.80 | 662 | 0.705 | 0.724 | 0.914 | -1,701.60 | -2,801.20 | -2.57 | -2,697.40 | 4 | -101.80 | — | 1.000 | 0.4892 | 0/0/0 | REJECT |
| W_ORB_MNQ_S120 | 1062 | 0.751 | 0.742 | 1.050 | 1,466.90 | -724.20 | 1.38 | -2,149.20 | 6 | -121.80 | 662 | 0.751 | 0.758 | 0.962 | -766.60 | -2,354.20 | -1.16 | -3,053.40 | 4 | -121.80 | — | 1.000 | 0.5618 | 0/0/0 | REJECT |
| W_PAT_MES_S100 | 370 | 0.643 | 0.624 | 1.086 | 692.75 | -774.40 | 1.87 | -1,074.25 | 5 | -102.55 | 218 | 0.642 | 0.642 | 1.000 | -2.15 | -468.05 | -0.01 | -1,349.20 | 4 | -205.10 | — | 1.000 | 0.2557 | 0/0/0 | REJECT |
| W_PAT_MES_S120 | 369 | 0.653 | 0.630 | 1.107 | 850.30 | -783.05 | 2.30 | -865.50 | 4 | -122.55 | 217 | 0.654 | 0.655 | 0.997 | -15.85 | -619.20 | -0.07 | -1,382.90 | 4 | -245.10 | — | 1.000 | 0.2503 | 0/0/0 | REJECT |
| W_PAT_MNQ_S100 | 476 | 0.697 | 0.665 | 1.163 | 1,771.20 | 803.40 | 3.72 | -1,070.00 | 6 | -203.60 | 270 | 0.696 | 0.707 | 0.949 | -391.00 | -976.50 | -1.45 | -873.90 | 6 | -203.60 | — | 1.000 | 0.4344 | 0/0/0 | REJECT |
| W_PAT_MNQ_S120 | 473 | 0.702 | 0.687 | 1.074 | 875.60 | -163.80 | 1.85 | -1,329.40 | 6 | -243.60 | 268 | 0.720 | 0.733 | 0.935 | -517.40 | -1,070.30 | -1.93 | -1,225.50 | 5 | -210.10 | — | 1.000 | 0.4154 | 0/0/0 | REJECT |
| W_ORBV_MES_S100 | 938 | 0.694 | 0.679 | 1.073 | 1,650.60 | -722.55 | 1.76 | -1,786.45 | 7 | -102.55 | 626 | 0.696 | 0.710 | 0.937 | -1,120.05 | -2,951.35 | -1.79 | -1,520.95 | 4 | -102.55 | — | 1.000 | 0.4560 | 0/0/0 | REJECT |
| W_ORBV_MES_S120 | 938 | 0.705 | 0.695 | 1.049 | 1,159.35 | -1,158.80 | 1.24 | -2,204.35 | 7 | -122.55 | 626 | 0.732 | 0.739 | 0.964 | -660.05 | -2,491.35 | -1.05 | -1,154.55 | 3 | -122.55 | — | 1.000 | 0.4446 | 0/0/0 | REJECT |
| W_ORBV_MNQ_S100 | 939 | 0.711 | 0.711 | 1.002 | 42.30 | -1,524.90 | 0.05 | -2,172.20 | 6 | -101.80 | 585 | 0.701 | 0.723 | 0.897 | -1,828.50 | -2,677.50 | -3.13 | -2,544.40 | 4 | -101.80 | — | 1.000 | 0.4826 | 0/0/0 | REJECT |
| W_ORBV_MNQ_S120 | 939 | 0.748 | 0.740 | 1.039 | 1,022.80 | -551.90 | 1.09 | -2,135.70 | 6 | -121.80 | 585 | 0.740 | 0.757 | 0.913 | -1,597.00 | -2,595.50 | -2.73 | -2,711.20 | 4 | -121.80 | — | 1.000 | 0.5184 | 0/0/0 | REJECT |

OOS t-stats are in `results_widestop_OOS.csv`. No trial was positive in both IS and OOS at base costs, so none is MARGINAL. Evidence state for all 12: REJECTED. This addendum grants no trading, paper-alert, or live-rule authority.

Process note: IS results were written to `results_widestop_IS.csv` before the OOS loop ran. No rule, parameter, cost, or threshold was changed after OOS was viewed. No new Databento request was made.

---

# ADDENDUM LEDGER — supply/demand zones (16/16 preregistered; none added)

Frozen specification: `PREREG_ADDENDUM_ZONES.md` (2026-11-21 12:48 America/Los_Angeles, before any zone trial was computed). sha256 `000fa8951f8f73b380c30127cc1b7cba635b915f2e8dbc8cb0095e340fb4ad79`, verified unchanged after the test. Data: already-cached Databento 1-minute DBN, rebuilt to 1-minute and 15-minute RTH bars that match the parent 5-minute OHLC. New Databento spend: $0.

Costs and split inherited from the parent study. Signals on 5-minute or 15-minute bars; fills on 1-minute bars, stop-first. Targets: T40 = $40 gross (MES 8 pts, MNQ 20 pts); R1 / R2 = 1R / 2R from the slipped entry to the distal stop plus one tick; IMP = prior impulse extreme. Same-session zones only for official trials. Bonferroni threshold for this addendum: 0.05/16 = 0.003125. All 16 OOS results logged; no trial was selected or discarded by looking at the holdout. A matched random-entry control and a prior-session carry check were pre-specified as non-promotable.

| Trial | IS n | IS Z | IS WR | IS BE | IS PF | IS net $ | IS 2x | IS exp | OOS n | OOS Z | OOS WR | OOS BE | OOS PF | OOS net $ | OOS 2x | OOS exp | boot p | ctrl OOS exp | beats ctrl | lucky full | P500 1/2/3 ct | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Z_MES_5m_T40 | 2 | 4 | 0.500 | 0.697 | 0.434 | -11.35 | -18.95 | -5.68 | 1 | 1 | 0.000 | 1.000 | 0.000 | -23.80 | -27.60 | -23.80 | 1.000 | +38.70 | no | 0.000 | 0/0/0 | REJECT |
| Z_MES_5m_R1 | 2 | 4 | 0.500 | 0.891 | 0.122 | -17.60 | -21.45 | -8.80 | 1 | 1 | 0.000 | 1.000 | 0.000 | -23.80 | -27.60 | -23.80 | 1.000 | +19.95 | no | 0.000 | 0/0/0 | REJECT |
| Z_MES_5m_R2 | 2 | 4 | 0.500 | 0.764 | 0.309 | -13.85 | -16.45 | -6.93 | 1 | 1 | 0.000 | 1.000 | 0.000 | -23.80 | -27.60 | -23.80 | 1.000 | +41.20 | no | 0.000 | 0/0/0 | REJECT |
| Z_MES_5m_IMP | 2 | 4 | 0.500 | 0.764 | 0.309 | -13.85 | -20.20 | -6.93 | 1 | 1 | 0.000 | 1.000 | 0.000 | -23.80 | -27.60 | -23.80 | 1.000 | -23.80 | no | 0.000 | 0/0/0 | REJECT |
| Z_MES_15m_T40 | 0 | 1 | — | — | — | 0.00 | 0.00 | — | 0 | 3 | — | — | — | 0.00 | 0.00 | — | 1.000 | +6.20 | no | 0.000 | 0/0/0 | REJECT |
| Z_MES_15m_R1 | 0 | 1 | — | — | — | 0.00 | 0.00 | — | 0 | 3 | — | — | — | 0.00 | 0.00 | — | 1.000 | -6.93 | no | 0.000 | 0/0/0 | REJECT |
| Z_MES_15m_R2 | 0 | 1 | — | — | — | 0.00 | 0.00 | — | 0 | 3 | — | — | — | 0.00 | 0.00 | — | 1.000 | -0.05 | no | 0.000 | 0/0/0 | REJECT |
| Z_MES_15m_IMP | 0 | 1 | — | — | — | 0.00 | 0.00 | — | 0 | 3 | — | — | — | 0.00 | 0.00 | — | 1.000 | +3.08 | no | 0.000 | 0/0/0 | REJECT |
| Z_MNQ_5m_T40 | 3 | 5 | 0.333 | 0.358 | 0.898 | -4.40 | -10.30 | -1.47 | 2 | 3 | 0.500 | 0.405 | 1.471 | +12.40 | +8.80 | +6.20 | 0.256 | +17.03 | no | 0.000 | 0/0/0 | REJECT |
| Z_MNQ_5m_R1 | 3 | 5 | 0.667 | 0.594 | 1.368 | +10.60 | +6.70 | +3.53 | 2 | 3 | 0.500 | 0.492 | 1.034 | +0.90 | -2.20 | +0.45 | 0.256 | +10.70 | no | 0.000 | 0/0/0 | MARGINAL |
| Z_MNQ_5m_R2 | 3 | 5 | 0.333 | 0.272 | 1.339 | +14.60 | +9.70 | +4.87 | 2 | 3 | 0.500 | 0.321 | 2.118 | +29.40 | +26.80 | +14.70 | 0.256 | +31.03 | no | 0.000 | 0/0/0 | MARGINAL |
| Z_MNQ_5m_IMP | 3 | 5 | 0.333 | 0.123 | 3.566 | +110.60 | +104.20 | +36.87 | 2 | 3 | 0.500 | 0.167 | 4.989 | +104.90 | +100.80 | +52.45 | 0.256 | +69.70 | no | 0.000 | 0/0/0 | MARGINAL |
| Z_MNQ_15m_T40 | 0 | 1 | — | — | — | 0.00 | 0.00 | — | 1 | 1 | 1.000 | 0.000 | inf | +35.20 | +32.90 | +35.20 | 0.00005 | -40.30 | yes | 0.000 | 0/0/0 | REJECT |
| Z_MNQ_15m_R1 | 0 | 1 | — | — | — | 0.00 | 0.00 | — | 1 | 1 | 1.000 | 0.000 | inf | +37.20 | +32.90 | +37.20 | 0.00005 | -40.30 | yes | 0.000 | 0/0/0 | REJECT |
| Z_MNQ_15m_R2 | 0 | 1 | — | — | — | 0.00 | 0.00 | — | 1 | 1 | 1.000 | 0.000 | inf | +35.20 | +32.90 | +35.20 | 0.00005 | -40.30 | yes | 0.000 | 0/0/0 | REJECT |
| Z_MNQ_15m_IMP | 0 | 1 | — | — | — | 0.00 | 0.00 | — | 1 | 1 | 1.000 | 0.000 | inf | +35.20 | +32.90 | +35.20 | 0.00005 | -40.30 | yes | 0.000 | 0/0/0 | REJECT |

"Z" is zones formed in that period. The 0.00005 bootstrap p-values on the four MNQ 15-minute trials are from a single winning holdout trade and are not treated as a passed significance gate; those trials had no in-sample official trades and are REJECT. Lucky-window fractions are 0 because no 40-session window had 10 trades. Evidence state: 13 REJECTED, 3 MARGINAL (Z_MNQ_5m_R1, Z_MNQ_5m_R2, Z_MNQ_5m_IMP) — not eligible for Independent Review. This addendum grants no trading, paper-alert, or live-rule authority.

Process note: IS results were written to `results_zones_IS.csv` and two MES plus one MNQ in-sample fills were hand-checked (`AUDIT_SAMPLES_ZONES.md`) before the OOS loop ran. No rule, parameter, cost, or threshold was changed after OOS was viewed. An empty-CSV reload error on zero-trade in-sample files was fixed before OOS (header-only files); no trial result was changed by that fix. No new Databento request was made.

Exploratory prior-session carry (cannot pass) is in `results_zones_PCarry_exploratory.csv`. It added a few trades and did not change the promotion decision.


## ONH / overnight-high family — preregistration frozen (2026-11-21 18:11 America/Los_Angeles)

Three addenda were hashed before any ONH/ONL trial, filter score, or overnight trading P&L was computed. New Databento spend: $0 (cached 1-minute DBN only). Combined official Bonferroni family N = 68; threshold 0.05/68 = 0.0007353. Filter-study candidates have a separate multiplicity adjustment (0.05/K) and are not in the 68.

| File | sha256 |
|------|--------|
| PREREG_ADDENDUM_ONH.md | 72e673c263cbe7410906da83626605cb342a7ac54d793aec2aba2dc756dcc0d5 |
| PREREG_ADDENDUM_ONH_BRANDON.md | 21e46c3d9ed79fc8fb6aa38196630a23589b44445f8c9f13aa6e519cd5aa587d |
| PREREG_ADDENDUM_ONH_FILTER.md | 79312bda925581f8832e620ec6a86c42db0ca88e797239b477927814d9fec1b5 |

This section is a freeze note only; IS/OOS trial rows will be appended later. Research only; no trading authority.

# Addendum 4 — looser zones + Fibonacci retracement (24 official trials; none added)

Frozen specification: `PREREG_ADDENDUM_ZONES_FIB.md` (2026-11-21 17:59 America/Los_Angeles, before any frequency calibration or trial P&L). sha256 `ccb4c16112ad8004d00f19a8b61ab5c8b941e751c610fdde7f1f1839fbbde54b`, verified unchanged after the test. IS-only frequency calibration (no P&L) chose `k=3`, `M=2.0`, adjacency `0.25×ATR` (`CALIBRATION_ZONES_FIB.md`).

Same cached CME bars, costs, split, 1-contract sizing, and RTH/flat-by-close rules as the parent study. Bonferroni threshold for this family: 0.05/24 = 0.002083. Passing remains eligibility for Independent Review only.

| Trial | IS trades | IS PF | IS net $ | IS net $ 2x | IS exp $ | OOS trades | OOS PF | OOS net $ | OOS net $ 2x | OOS exp $ | OOS boot p | Ctrl OOS exp | Beats ctrl? | Lucky frac all | P500 1/2/3 ct | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ZF_MES_5m_F50_IMP | 3031 | 0.854 | -10,178.42 | -20,169.87 | -3.36 | 1849 | 0.851 | -7,786.20 | -13,971.67 | -4.21 | 1.00000 | -3.37 | no | 0.0000 | 0/0/0 | REJECT |
| ZF_MES_5m_F50_T40 | 3138 | 0.838 | -10,968.77 | -20,784.12 | -3.50 | 2066 | 0.831 | -8,444.55 | -15,054.83 | -4.09 | 1.00000 | -1.50 | no | 0.0000 | 0/0/0 | REJECT |
| ZF_MES_5m_F618_IMP | 3013 | 0.796 | -14,017.53 | -23,929.80 | -4.65 | 1882 | 0.836 | -8,459.33 | -14,873.43 | -4.49 | 1.00000 | -3.90 | no | 0.0000 | 0/0/0 | REJECT |
| ZF_MES_5m_F618_T40 | 3328 | 0.832 | -10,848.12 | -21,465.37 | -3.26 | 2246 | 0.887 | -5,268.79 | -12,851.51 | -2.35 | 1.00000 | -1.80 | no | 0.0016 | 0/0/0 | REJECT |
| ZF_MES_5m_GP_IMP | 2922 | 0.785 | -13,992.32 | -23,572.53 | -4.79 | 1805 | 0.851 | -7,167.75 | -13,283.00 | -3.97 | 1.00000 | -3.22 | no | 0.0000 | 0/0/0 | REJECT |
| ZF_MES_5m_GP_T40 | 3162 | 0.815 | -11,270.53 | -21,119.82 | -3.56 | 2101 | 0.884 | -5,035.74 | -12,089.35 | -2.40 | 1.00000 | -3.07 | yes | 0.0016 | 0/0/0 | REJECT |
| ZF_MES_15m_F50_IMP | 568 | 0.891 | -1,472.77 | -3,402.42 | -2.59 | 349 | 0.949 | -460.58 | -1,684.17 | -1.32 | 1.00000 | -0.34 | no | 0.0233 | 0/0/0 | REJECT |
| ZF_MES_15m_F50_T40 | 589 | 0.969 | -350.70 | -2,550.67 | -0.60 | 369 | 1.002 | +17.80 | -1,152.95 | +0.05 | 0.49368 | +0.66 | no | 0.1194 | 0/0/0 | REJECT |
| ZF_MES_15m_F618_IMP | 515 | 0.816 | -2,331.71 | -3,987.02 | -4.53 | 328 | 1.080 | +678.39 | -485.51 | +2.07 | 0.28434 | -2.88 | yes | 0.0185 | 0/0/0 | REJECT |
| ZF_MES_15m_F618_T40 | 547 | 1.040 | +391.75 | -1,191.33 | +0.72 | 359 | 1.079 | +555.87 | -680.75 | +1.55 | 0.26154 | +0.39 | yes | 0.1667 | 0/0/0 | MARGINAL |
| ZF_MES_15m_GP_IMP | 500 | 0.822 | -2,189.50 | -3,789.06 | -4.38 | 320 | 1.086 | +705.22 | -428.28 | +2.20 | 0.28034 | -4.23 | yes | 0.0185 | 0/0/0 | REJECT |
| ZF_MES_15m_GP_T40 | 531 | 1.024 | +229.60 | -1,313.85 | +0.43 | 350 | 1.085 | +578.14 | -636.78 | +1.65 | 0.24659 | -3.23 | yes | 0.1656 | 0/0/0 | MARGINAL |
| ZF_MNQ_5m_F50_IMP | 2809 | 0.962 | -3,538.45 | -9,611.00 | -1.26 | 1505 | 0.912 | -5,717.50 | -8,577.15 | -3.80 | 1.00000 | -1.55 | no | 0.0000 | 0/0/0 | REJECT |
| ZF_MNQ_5m_F50_T40 | 3403 | 0.991 | -730.90 | -7,582.00 | -0.21 | 1957 | 1.029 | +1,450.40 | -2,597.00 | +0.74 | 0.28314 | -2.41 | yes | 0.2256 | 0/0/0 | REJECT |
| ZF_MNQ_5m_F618_IMP | 2852 | 0.929 | -6,718.71 | -13,044.92 | -2.36 | 1607 | 0.961 | -2,753.17 | -5,943.96 | -1.71 | 1.00000 | -1.90 | yes | 0.0000 | 0/0/0 | REJECT |
| ZF_MNQ_5m_F618_T40 | 3741 | 1.029 | +2,268.67 | -5,968.29 | +0.61 | 2315 | 1.115 | +5,933.60 | +894.67 | +2.56 | 0.00800 | -2.16 | yes | 0.1106 | 0/0/0 | MARGINAL |
| ZF_MNQ_5m_GP_IMP | 2771 | 0.914 | -7,822.68 | -13,968.09 | -2.82 | 1568 | 0.971 | -1,947.88 | -5,048.47 | -1.24 | 1.00000 | -1.86 | yes | 0.0000 | 0/0/0.0001 | REJECT |
| ZF_MNQ_5m_GP_T40 | 3558 | 1.024 | +1,797.80 | -6,006.11 | +0.51 | 2227 | 1.135 | +6,581.77 | +1,695.25 | +2.96 | 0.00290 | -0.70 | yes | 0.1144 | 0/0/0 | MARGINAL |
| ZF_MNQ_15m_F50_IMP | 428 | 0.757 | -3,737.65 | -4,622.70 | -8.73 | 165 | 0.785 | -1,478.25 | -1,684.15 | -8.96 | 1.00000 | +2.49 | no | 0.0260 | 0/0/0 | REJECT |
| ZF_MNQ_15m_F50_T40 | 454 | 0.774 | -2,779.95 | -3,539.80 | -6.12 | 178 | 0.866 | -674.65 | -1,010.45 | -3.79 | 1.00000 | +1.97 | no | 0.1589 | 0/0/0 | REJECT |
| ZF_MNQ_15m_F618_IMP | 458 | 0.894 | -1,724.41 | -2,778.11 | -3.77 | 214 | 0.934 | -607.19 | -1,081.39 | -2.84 | 1.00000 | +2.18 | no | 0.0098 | 0/0/0 | REJECT |
| ZF_MNQ_15m_F618_T40 | 499 | 0.825 | -2,240.58 | -3,346.96 | -4.49 | 236 | 1.060 | +340.60 | -48.20 | +1.44 | 0.33848 | +3.27 | no | 0.2641 | 0/0/0 | REJECT |
| ZF_MNQ_15m_GP_IMP | 453 | 0.902 | -1,572.06 | -2,614.26 | -3.47 | 213 | 0.938 | -560.90 | -1,032.80 | -2.63 | 1.00000 | -1.04 | no | 0.0114 | 0/0/0 | REJECT |
| ZF_MNQ_15m_GP_T40 | 494 | 0.834 | -2,093.38 | -3,189.25 | -4.24 | 235 | 1.053 | +301.90 | -85.60 | +1.28 | 0.36243 | -1.39 | yes | 0.2657 | 0/0/0 | REJECT |

Evidence state: 20 REJECTED, 4 MARGINAL (`ZF_MES_15m_F618_T40`, `ZF_MES_15m_GP_T40`, `ZF_MNQ_5m_F618_T40`, `ZF_MNQ_5m_GP_T40`) — not eligible for Independent Review. This addendum grants no trading, paper-alert, or live-rule authority.

Process note: IS-only frequency calibration was written to `CALIBRATION_ZONES_FIB.md` before official P&L. IS results were written to `results_zonesfib_IS.csv` and three in-sample fills were hand-checked (`AUDIT_SAMPLES_ZONES_FIB.md`) before the OOS loop ran. No rule, parameter, cost, or threshold was changed after OOS was viewed. No new Databento request was made ($0 spend).

Exploratory R1 targets (cannot pass) are in `results_zonesfib_R1_exploratory.csv`. All eight have negative in-sample nets and cannot change a verdict.


# Addendum 5 — volume filters on frozen zone+Fibonacci $40 bases (15 official trials; none added)

Frozen specification: `PREREG_ADDENDUM_ZONES_FIB_VOLUME.md` (2026-11-21 18:20 America/Los_Angeles, hashed 18:21, before any volume feature or trial P&L). sha256 `f8c1066c6bc1d34d3d8aef2a62f8b0bd288478562ea73eec149f503f1200845c`, verified unchanged after the test. IS-only combo selection (written to `SELECTION_FROZEN_ZONES_FIB_VOLUME.json` before OOS) chose `PB+VWAP` on `ZF_MNQ_5m_GP_T40`, `VWAP` on `ZF_MNQ_5m_F618_T40`, and `PB` on `ZF_MES_15m_F618_T40`.

Same cached CME bars, costs, split, 1-contract sizing, and RTH/flat-by-close rules as the parent zone+Fib addendum. Bonferroni threshold for this family: 0.05/15 = 0.003333. A filter "beats ctrl" only if OOS expectancy exceeds the median of 1,000 same-count random drops from the unfiltered base and control p < 0.05 (descriptive, not a gate). Passing remains eligibility for Independent Review only. New Databento spend: $0.

| Trial | IS trades | IS ret% | IS PF | IS net $ | IS net $ 2x | IS exp $ | OOS trades | OOS ret% | OOS PF | OOS net $ | OOS net $ 2x | OOS exp $ | OOS boot p | Ctrl OOS exp | Beats ctrl? | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ZFV_MNQ_5m_GP_T40_PB | 1053 | 29.60 | 0.994 | -146.89 | -2,434.98 | -0.14 | 662 | 29.73 | 1.247 | +3,446.23 | +2,118.05 | +5.21 | 0.00335 | +2.95 | no | REJECT |
| ZFV_MNQ_5m_GP_T40_IMP | 102 | 2.87 | 1.020 | +40.66 | -142.94 | +0.40 | 82 | 3.68 | 1.199 | +348.76 | +214.16 | +4.25 | 0.22304 | +3.38 | no | MARGINAL |
| ZFV_MNQ_5m_GP_T40_REJ | 78 | 2.19 | 1.059 | +80.60 | -64.80 | +1.03 | 41 | 1.84 | 0.955 | -49.30 | -116.60 | -1.20 | 1.00000 | +3.03 | no | REJECT |
| ZFV_MNQ_5m_GP_T40_VWAP | 1474 | 41.43 | 1.084 | +2,334.50 | -985.26 | +1.58 | 854 | 38.35 | 1.000 | +7.48 | -2,010.72 | +0.01 | 0.49888 | +3.02 | no | MARGINAL |
| ZFV_MNQ_5m_GP_T40_COMBO | 281 | 7.90 | 1.126 | +664.85 | +43.77 | +2.37 | 176 | 7.90 | 1.057 | +231.45 | -136.22 | +1.32 | 0.37073 | +2.80 | no | MARGINAL |
| ZFV_MNQ_5m_F618_T40_PB | 1103 | 29.48 | 0.984 | -390.45 | -2,765.54 | -0.35 | 684 | 29.55 | 1.241 | +3,499.04 | +2,135.26 | +5.12 | 0.00495 | +2.56 | no | REJECT |
| ZFV_MNQ_5m_F618_T40_IMP | 113 | 3.02 | 1.053 | +113.73 | -89.17 | +1.01 | 88 | 3.80 | 1.156 | +299.82 | +154.42 | +3.41 | 0.27679 | +3.13 | no | MARGINAL |
| ZFV_MNQ_5m_F618_T40_REJ | 89 | 2.38 | 1.056 | +86.30 | -65.80 | +0.97 | 42 | 1.81 | 0.990 | -10.60 | -79.20 | -0.25 | 1.00000 | +3.00 | no | REJECT |
| ZFV_MNQ_5m_F618_T40_VWAP | 1595 | 42.64 | 1.086 | +2,603.06 | -925.00 | +1.63 | 901 | 38.92 | 0.963 | -794.49 | -2,898.78 | -0.88 | 1.00000 | +2.33 | no | REJECT |
| ZFV_MNQ_5m_F618_T40_COMBO | 1595 | 42.64 | 1.086 | +2,603.06 | -925.00 | +1.63 | 901 | 38.92 | 0.963 | -794.49 | -2,898.78 | -0.88 | 1.00000 | +2.61 | no | REJECT |
| ZFV_MES_15m_F618_T40_PB | 228 | 41.68 | 1.093 | +392.12 | +7.51 | +1.72 | 143 | 39.83 | 1.226 | +596.45 | +253.05 | +4.17 | 0.13534 | +1.50 | no | MARGINAL |
| ZFV_MES_15m_F618_T40_IMP | 17 | 3.11 | 0.432 | -247.48 | -146.63 | -14.56 | 12 | 3.34 | 1.695 | +126.92 | +101.32 | +10.58 | 0.20529 | +2.28 | no | REJECT |
| ZFV_MES_15m_F618_T40_REJ | 4 | 0.73 | 0.577 | -50.20 | -62.90 | -12.55 | 5 | 1.39 | 4.358 | +113.50 | +102.00 | +22.70 | 0.00005 | +3.87 | no | REJECT |
| ZFV_MES_15m_F618_T40_VWAP | 108 | 19.74 | 1.103 | +174.98 | -130.42 | +1.62 | 88 | 24.51 | 0.616 | -859.51 | -1,157.98 | -9.77 | 1.00000 | +1.62 | no | REJECT |
| ZFV_MES_15m_F618_T40_COMBO | 228 | 41.68 | 1.093 | +392.12 | +7.51 | +1.72 | 143 | 39.83 | 1.226 | +596.45 | +253.05 | +4.17 | 0.13534 | +1.53 | no | MARGINAL |

Evidence state: 9 REJECTED, 6 MARGINAL (`ZFV_MNQ_5m_GP_T40_IMP`, `ZFV_MNQ_5m_GP_T40_VWAP`, `ZFV_MNQ_5m_GP_T40_COMBO`, `ZFV_MNQ_5m_F618_T40_IMP`, `ZFV_MES_15m_F618_T40_PB`, `ZFV_MES_15m_F618_T40_COMBO`) — not eligible for Independent Review. This addendum grants no trading, paper-alert, or live-rule authority.

Process note: Unfiltered bases were replayed and matched published counts/nets before official filtered P&L. Official IS, including all combo candidates, was written to `results_zonesfibvol_IS.csv` and the three COMBO selections were frozen before the OOS loop. Two in-sample fills were hand-checked (`AUDIT_SAMPLES_ZONES_FIB_VOLUME.md`) before OOS was treated as final. No rule, parameter, cost, or threshold was changed after OOS was viewed. No official trial beat its random-drop control. No new Databento request was made ($0 spend). Pre-specified lucky-window and +500% statistics for the highest-OOS-expectancy official trial (`ZFV_MES_15m_F618_T40_REJ`, n=5) are 0% lucky windows and 0.0% P(end ≥ $12,000) at 1/2/3 contracts.

# Addendum 6 — 5-minute opening candle + 1-minute FVG breakout (ORB5FVG) — preregistration frozen

Frozen specification: `PREREG_ADDENDUM_ORB5FVG.md` (2026-11-21 18:36 America/Los_Angeles, hashed 18:37, before any official, control, or exploratory P&L for this family). sha256 `47035398a4ca44dbb3a7d41923349b62b12f60414a27afbe6e5c1e81302d78b1`. New Databento spend: $0 (cached 1-minute DBN and existing processed RTH bars only). Official Bonferroni family N = 20; threshold 0.05/20 = 0.0025. Long-only slices are descriptive and are not extra official trials. RND controls are in the family for multiplicity but cannot be promoted as a trading rule.

This section is a freeze note only; IS/OOS trial rows will be appended later. Research only; no trading authority. Do not modify any *ONH* file.

# Addendum 7 — Video 2: FVG retest + engulfing (ORB5FVG2) — preregistration frozen, plus Bonferroni amendment

Frozen specifications, hashed 2026-11-21 18:42 America/Los_Angeles, before any official P&L for Video 1 or Video 2 was computed or viewed. New Databento spend: $0.

| File | sha256 |
|------|--------|
| PREREG_ADDENDUM_ORB5FVG.md (Video 1, unchanged) | 47035398a4ca44dbb3a7d41923349b62b12f60414a27afbe6e5c1e81302d78b1 |
| PREREG_AMENDMENT_ORB5FVG_BONFERRONI.md | 41edb4e11aebc998bc7e997a713cb323918a18c91ca2489d533801ec7877ae5e |
| PREREG_ADDENDUM_ORB5FVG2.md (Video 2) | 8a92418bb88db961e20d1ae2b90be33047214d603bd83f91bbf07fb4661c89e4 |

Combined official Bonferroni family N = 32 (20 Video 1 + 12 Video 2); threshold 0.05/32 = 0.0015625. Video 1 trial definitions are unchanged; only the promotion p-threshold is amended because this second family was added before any result was viewed. RND (both families) and Video 2 NOENG are official for multiplicity; RND cannot be promoted as a trading rule; NOENG cannot promote the engulfing rule.

This section is a freeze note only; IS/OOS trial rows will be appended later. Research only; no trading authority. Do not modify any *ONH* file.

# Addendum 8 — Video 3: sweep, structure break, retest (ORB5SWP) — preregistration frozen, plus N=40 Bonferroni amendment

Frozen specifications, hashed 2026-11-21 18:49 America/Los_Angeles, before any official IS summary or OOS P&L for Videos 1–3 was viewed, and before any Video 3 trial was computed. New Databento spend: $0. All Video 3 operational choices are our assumptions (the source video gave no timeframe, session, or instrument).

| File | sha256 |
|------|--------|
| PREREG_ADDENDUM_ORB5FVG.md (Video 1, unchanged) | 47035398a4ca44dbb3a7d41923349b62b12f60414a27afbe6e5c1e81302d78b1 |
| PREREG_ADDENDUM_ORB5FVG2.md (Video 2, unchanged) | 8a92418bb88db961e20d1ae2b90be33047214d603bd83f91bbf07fb4661c89e4 |
| PREREG_AMENDMENT_ORB5FVG_BONFERRONI.md (N=32, superseded for promotion) | 41edb4e11aebc998bc7e997a713cb323918a18c91ca2489d533801ec7877ae5e |
| PREREG_AMENDMENT_ORB5_BONFERRONI_N40.md | 385704a48a72ee17c43fae366d5b720c659099fd341a7e4f2b2c4285abebeaf5 |
| PREREG_ADDENDUM_ORB5SWP.md (Video 3) | 4787ecf49344d5bdf40c8ddda0244c37349a032e5d391965d50741d30ec1bacb |

Combined official Bonferroni family N = 40 (20 + 12 + 8); threshold 0.05/40 = 0.00125. Video 1 and 2 trial definitions are unchanged; only the promotion p-threshold is amended because this third family was added before any result was viewed. Video 3 1-minute variants are pre-specified exploratory (cannot pass, not in N). RND cannot be promoted; Video 3 NOSWEEP cannot promote the sweep rule.

This section is a freeze note only; IS/OOS trial rows will be appended later. Videos 1 and 2 will be finished first, then Video 3. Research only; no trading authority. Do not modify any *ONH* file.

# Addendum 6+7 results — Video 1 ORB5FVG (20/20) and Video 2 ORB5FVG2 (12/12); none added

Frozen specifications hashed before any official P&L (see freeze notes above). Combined Bonferroni N = 40; threshold 0.05/40 = 0.00125. New Databento spend: $0. IS for both families, selection files, and audit samples were written before either family's OOS loop. Video 1 IS primary: `ORB5FVG_MNQ_MKT_C1_2R_1100`. Video 2 IS primary: `ORB5FVG2_MNQ_ENGB_C1_3R_1100`.

## Video 1 — 5-minute opening candle + 1-minute FVG breakout

| Trial | IS n | IS WR | IS PF | IS net $ | IS 2x | IS exp | OOS n | OOS WR | OOS PF | OOS net $ | OOS 2x | OOS exp | boot p | lucky frac | P500 1/2/3 | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ORB5FVG_MES_MKT_BO_2R_1100 | 697 | 0.307 | 0.861 | -2,146.10 | -4,510.95 | -3.08 | 409 | 0.35 | 0.923 | -819.20 | -2,350.90 | -2.00 | 1.00000 | 0.0244 | 0.0/0.0/0.0 | REJECT |
| ORB5FVG_MNQ_MKT_BO_2R_1100 | 713 | 0.311 | 0.888 | -2,739.90 | -4,259.30 | -3.84 | 368 | 0.342 | 1.022 | +389.60 | -336.30 | +1.06 | 0.42203 | 0.0466 | 0.0/0.0/0.0 | REJECT |
| ORB5FVG_MES_MKT_BO_1R_1100 | 697 | 0.463 | 0.818 | -2,176.10 | -4,605.95 | -3.12 | 409 | 0.487 | 0.803 | -1,661.70 | -2,967.15 | -4.06 | 1.00000 | 0.0923 | 0.0/0.0/0.0 | REJECT |
| ORB5FVG_MNQ_MKT_BO_1R_1100 | 713 | 0.487 | 0.991 | -164.90 | -1,378.30 | -0.23 | 368 | 0.492 | 0.935 | -877.40 | -1,494.30 | -2.38 | 1.00000 | 0.1670 | 0.0/0.0/0.0 | REJECT |
| ORB5FVG_MES_MKT_BO_3R_1100 | 697 | 0.245 | 0.886 | -1,908.60 | -4,303.45 | -2.74 | 409 | 0.293 | 1.0 | +3.30 | -1,282.15 | +0.01 | 0.49488 | 0.0521 | 0.0/0.0/0.0 | REJECT |
| ORB5FVG_MNQ_MKT_BO_3R_1100 | 713 | 0.261 | 0.981 | -495.40 | -2,233.30 | -0.69 | 368 | 0.269 | 1.011 | +204.60 | -416.80 | +0.56 | 0.46473 | 0.0792 | 0.0/0.0/0.0 | REJECT |
| ORB5FVG_MES_LMT_BO_2R_1100 | 599 | 0.326 | 0.826 | -1,523.70 | -3,676.15 | -2.54 | 341 | 0.323 | 0.737 | -1,675.80 | -2,819.10 | -4.91 | 1.00000 | 0.0407 | 0.0/0.0/0.0 | REJECT |
| ORB5FVG_MNQ_LMT_BO_2R_1100 | 592 | 0.323 | 0.924 | -991.10 | -2,129.20 | -1.67 | 333 | 0.345 | 1.009 | +98.10 | -492.80 | +0.29 | 0.46773 | 0.0575 | 0.0/0.0/0.0 | REJECT |
| ORB5FVG_MES_MKT_C1_2R_1100 | 697 | 0.331 | 0.948 | -1,022.35 | -3,737.20 | -1.47 | 409 | 0.355 | 0.942 | -779.20 | -2,123.40 | -1.91 | 1.00000 | 0.0592 | 0.0/0.0/0.0 | REJECT |
| ORB5FVG_MNQ_MKT_C1_2R_1100 | 700 | 0.357 | 1.033 | +982.00 | -256.90 | +1.40 | 335 | 0.352 | 1.046 | +886.50 | +496.10 | +2.65 | 0.35663 | 0.0748 | 0.0/0.0/0.0 | MARGINAL (net>0 both periods at base, failed other gate) |
| ORB5FVG_MES_MKT_BO_2R_FULL | 912 | 0.306 | 0.889 | -2,125.60 | -5,153.70 | -2.33 | 527 | 0.34 | 0.926 | -946.35 | -2,898.95 | -1.80 | 1.00000 | 0.0060 | 0.0/0.0/0.0 | REJECT |
| ORB5FVG_MNQ_MKT_BO_2R_FULL | 894 | 0.313 | 0.884 | -3,383.20 | -5,210.90 | -3.78 | 491 | 0.344 | 0.997 | -64.30 | -994.60 | -0.13 | 1.00000 | 0.0358 | 0.0/0.0/0.0 | REJECT |
| ORB5FVG_MES_LMT_BO_2R_FULL | 785 | 0.324 | 0.855 | -1,583.00 | -4,411.00 | -2.02 | 440 | 0.307 | 0.743 | -1,999.50 | -3,451.50 | -4.54 | 1.00000 | 0.0136 | 0.0/0.0/0.0 | REJECT |
| ORB5FVG_MNQ_LMT_BO_2R_FULL | 751 | 0.322 | 0.884 | -1,844.30 | -3,420.10 | -2.46 | 435 | 0.349 | 0.987 | -173.00 | -924.50 | -0.40 | 1.00000 | 0.0407 | 0.0/0.0/0.0 | REJECT |
| ORB5FVG_MES_CLS_BO_2R_1100 | 1161 | 0.295 | 0.743 | -4,810.55 | -9,156.10 | -4.14 | 718 | 0.29 | 0.785 | -2,879.65 | -5,193.05 | -4.01 | 1.00000 | 0.0005 | 0.0/0.0/0.0 | REJECT |
| ORB5FVG_MNQ_CLS_BO_2R_1100 | 1163 | 0.332 | 0.949 | -1,453.40 | -3,902.30 | -1.25 | 719 | 0.328 | 0.965 | -904.20 | -2,613.40 | -1.26 | 1.00000 | 0.0098 | 0.0/0.0/0.0 | REJECT |
| ORB5FVG_MES_CLS_BO_2R_FULL | 1162 | 0.295 | 0.744 | -4,799.35 | -9,143.70 | -4.13 | 719 | 0.289 | 0.784 | -2,888.45 | -5,205.65 | -4.02 | 1.00000 | 0.0005 | 0.0/0.0/0.0 | REJECT |
| ORB5FVG_MNQ_CLS_BO_2R_FULL | 1163 | 0.332 | 0.949 | -1,453.40 | -3,902.30 | -1.25 | 720 | 0.328 | 0.965 | -913.00 | -2,624.50 | -1.27 | 1.00000 | 0.0098 | 0.0/0.0/0.0 | REJECT |
| ORB5FVG_MES_RND_BO_2R_1100 | 697 | 0.362 | 1.069 | +975.15 | -1,268.45 | +1.40 | 409 | 0.345 | 0.927 | -771.70 | -2,258.40 | -1.89 | 1.00000 | 0.0814 | 0.0/0.0/0.0 | CONTROL (RND REJECT bookkeeping; cannot promote) |
| ORB5FVG_MNQ_RND_BO_2R_1100 | 713 | 0.388 | 1.218 | +4,743.60 | +3,595.20 | +6.65 | 368 | 0.356 | 1.133 | +2,249.60 | +1,614.20 | +6.11 | 0.15199 | 0.1285 | 0.0/0.0/0.0 | CONTROL (RND MARGINAL bookkeeping; cannot promote) |

Evidence state (Video 1 official bookkeeping, including RND controls): 0 SURVIVES, 2 MARGINAL, remainder REJECT or control-bookkeeping. RND cannot be promoted. This family grants no trading, paper-alert, or live-rule authority.

## Video 2 — FVG retest + engulfing

| Trial | IS n | IS WR | IS PF | IS net $ | IS 2x | IS exp | OOS n | OOS WR | OOS PF | OOS net $ | OOS 2x | OOS exp | boot p | lucky frac | P500 1/2/3 | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ORB5FVG2_MES_ENGW_C1_3R_1100 | 19 | 0.211 | 0.43 | -270.95 | -336.90 | -14.26 | 5 | 0.2 | 0.711 | -31.50 | -50.50 | -6.30 | 1.00000 | 0.0000 | 0.0/0.0/0.0 | REJECT |
| ORB5FVG2_MNQ_ENGW_C1_3R_1100 | 4 | 0.25 | 0.149 | -129.20 | -135.90 | -32.30 | 1 | 1.0 | inf | +340.70 | +340.90 | +340.70 | 0.00005 | 0.0000 | 0.0/0.0/0.0 | REJECT |
| ORB5FVG2_MES_ENGW_C1_2R_1100 | 19 | 0.211 | 0.365 | -302.20 | -359.40 | -15.91 | 5 | 0.2 | 0.711 | -31.50 | -50.50 | -6.30 | 1.00000 | 0.0000 | 0.0/0.0/0.0 | REJECT |
| ORB5FVG2_MNQ_ENGW_C1_2R_1100 | 4 | 0.5 | 1.298 | +28.30 | +23.10 | +7.07 | 1 | 1.0 | inf | +226.70 | +226.40 | +226.70 | 0.00005 | 0.0000 | 0.0/0.0/0.0 | MARGINAL (net>0 both periods at base, failed other gate) |
| ORB5FVG2_MES_ENGB_C1_3R_1100 | 324 | 0.299 | 1.066 | +578.80 | -192.40 | +1.79 | 158 | 0.266 | 0.82 | -1,004.15 | -1,229.45 | -6.36 | 1.00000 | 0.1341 | 0.0/0.0/0.0 | REJECT |
| ORB5FVG2_MNQ_ENGB_C1_3R_1100 | 264 | 0.288 | 1.113 | +1,253.30 | +593.10 | +4.75 | 113 | 0.292 | 1.052 | +356.10 | +163.70 | +3.15 | 0.40813 | 0.0743 | 0.0/0.0/0.0 | MARGINAL (net>0 both periods at base, failed other gate) |
| ORB5FVG2_MES_ENGW_C1_3R_FULL | 48 | 0.271 | 0.488 | -553.65 | -704.80 | -11.53 | 16 | 0.125 | 0.335 | -387.05 | -447.85 | -24.19 | 1.00000 | 0.0000 | 0.0/0.0/0.0 | REJECT |
| ORB5FVG2_MNQ_ENGW_C1_3R_FULL | 13 | 0.231 | 0.246 | -291.40 | -316.30 | -22.42 | 3 | 0.333 | 2.702 | +214.60 | +210.20 | +71.53 | 0.26354 | 0.0000 | 0.0/0.0/0.0 | REJECT |
| ORB5FVG2_MES_NOENG_C1_3R_1100 | 611 | 0.26 | 0.951 | -729.30 | -3,201.10 | -1.19 | 346 | 0.243 | 0.779 | -2,267.30 | -3,400.85 | -6.55 | 1.00000 | 0.1031 | 0.0/0.0/0.0 | CONTROL (NOENG REJECT bookkeeping) |
| ORB5FVG2_MNQ_NOENG_C1_3R_1100 | 604 | 0.275 | 1.043 | +990.30 | -328.90 | +1.64 | 304 | 0.25 | 0.908 | -1,519.20 | -2,343.20 | -5.00 | 1.00000 | 0.0911 | 0.0/0.0/0.0 | CONTROL (NOENG REJECT bookkeeping) |
| ORB5FVG2_MES_RND_C1_3R_1100 | 19 | 0.211 | 0.644 | -159.70 | -213.15 | -8.41 | 5 | 0.2 | 0.363 | -96.50 | -109.25 | -19.30 | 1.00000 | 0.0000 | 0.0/0.0/0.0 | CONTROL (RND REJECT bookkeeping; cannot promote) |
| ORB5FVG2_MNQ_RND_C1_3R_1100 | 4 | 0.5 | 1.96 | +91.30 | +87.10 | +22.82 | 1 | 0.0 | 0.0 | -115.80 | -118.10 | -115.80 | 1.00000 | 0.0000 | 0.0/0.0/0.0 | CONTROL (RND REJECT bookkeeping; cannot promote) |

Evidence state (Video 2 official bookkeeping, including NOENG/RND controls): 0 SURVIVES, 2 MARGINAL, remainder REJECT or control-bookkeeping. RND cannot be promoted; NOENG cannot promote the engulfing rule. This family grants no trading, paper-alert, or live-rule authority.

Process note: No rule, parameter, cost, or threshold was changed after OOS was viewed. No new Databento request was made ($0 spend). Do not modify any *ONH* file.

# Addendum 9 — Video 4: order block + FVG limit entry (ORB5OB) — preregistration frozen, plus N=46 Bonferroni amendment

Frozen specifications, hashed 2026-11-21 18:55 America/Los_Angeles, before any official OOS result for Videos 1–3 was viewed and before any Video 4 trial was computed. A Video 1/2 runner had already begun writing OOS trade lists and finished moments around this hash; those outputs had not been opened for P&L. New Databento spend: $0. Most Video 4 parameters are our assumptions (the source video gave no timeframe, session, instrument, or stop).

| File | sha256 |
|------|--------|
| PREREG_ADDENDUM_ORB5FVG.md (Video 1, unchanged) | 47035398a4ca44dbb3a7d41923349b62b12f60414a27afbe6e5c1e81302d78b1 |
| PREREG_ADDENDUM_ORB5FVG2.md (Video 2, unchanged) | 8a92418bb88db961e20d1ae2b90be33047214d603bd83f91bbf07fb4661c89e4 |
| PREREG_ADDENDUM_ORB5SWP.md (Video 3, unchanged) | 4787ecf49344d5bdf40c8ddda0244c37349a032e5d391965d50741d30ec1bacb |
| PREREG_AMENDMENT_ORB5_BONFERRONI_N40.md (superseded for promotion) | 385704a48a72ee17c43fae366d5b720c659099fd341a7e4f2b2c4285abebeaf5 |
| PREREG_AMENDMENT_ORB5_BONFERRONI_N46.md | dff376e47f2f7c57c539eca2498a7e9d4fdd24b82015bb01bc98901992430155 |
| PREREG_ADDENDUM_ORB5OB.md (Video 4) | 4acddd91818a1cd91d9f2689688f300775c89c9a90ef8d491e8f3d61db258cdf |

Combined official Bonferroni family N = 46 (20+12+8+6); threshold 0.05/46 ≈ 0.0010870. Video 1–3 trial definitions are unchanged; only the promotion p-threshold is amended. Any Video 1/2 verdicts written against 0.05/40 will be recomputed at 0.05/46 from frozen trade lists before they are treated as final. Video 4 1-minute and C1-stop variants are pre-specified exploratory (cannot pass, not in N). NOOB cannot promote the order-block rule.

This section is a freeze note only; Video 4 IS/OOS rows will be appended later. Priority remains Video 1, then 2, then 3, then 4. Research only; no trading authority. Do not modify any *ONH* file.

Correction to Addendum 6+7 results (2026-11-21 18:56 America/Los_Angeles): `PREREG_AMENDMENT_ORB5_BONFERRONI_N46.md` (sha256 `dff376e47f2f7c57c539eca2498a7e9d4fdd24b82015bb01bc98901992430155`) was hashed at 18:55, before those holdout figures were viewed. Promotion for Videos 1–4 uses N = 46, threshold 0.05/46 ≈ 0.0010870. Trade lists and bootstrap p-values are unchanged. Recomputing the multiplicity gate changed no Video 1 or Video 2 verdict.

# Addendum 8 results — Video 3 ORB5SWP (8/8 official; 2 exploratory 1m, cannot pass)

Frozen specification: `PREREG_ADDENDUM_ORB5SWP.md` sha256 `4787ecf49344d5bdf40c8ddda0244c37349a032e5d391965d50741d30ec1bacb`. Combined Bonferroni N = 40; threshold 0.05/40 = 0.00125 (`PREREG_AMENDMENT_ORB5_BONFERRONI_N40.md` sha256 `385704a48a72ee17c43fae366d5b720c659099fd341a7e4f2b2c4285abebeaf5`). New Databento spend: $0. All Video 3 rules are our assumptions. IS primary: `ORB5SWP_MNQ_5m_SWP_3R`.

| Trial | IS n | IS WR | IS PF | IS net $ | IS 2x | IS exp | OOS n | OOS WR | OOS PF | OOS net $ | OOS 2x | OOS exp | boot p | lucky frac | P500 1/2/3 | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ORB5SWP_MES_5m_SWP_3R | 666 | 0.374 | 0.805 | -3,667.05 | -6,087.75 | -5.51 | 371 | 0.423 | 1.017 | +192.70 | -1,262.00 | +0.52 | 0.45058 | 0.3659 | 0.0/0.0/0.0 | REJECT |
| ORB5SWP_MNQ_5m_SWP_3R | 624 | 0.434 | 1.169 | +3,629.80 | +2,309.60 | +5.82 | 282 | 0.429 | 1.054 | +660.40 | +59.00 | +2.34 | 0.36343 | 0.5211 | 0.0/0.0/0.0 | MARGINAL (net>0 both periods at base, failed other gate) |
| ORB5SWP_MES_5m_SWP_2R | 673 | 0.383 | 0.839 | -3,003.65 | -5,274.60 | -4.46 | 372 | 0.435 | 0.997 | -36.10 | -1,460.85 | -0.10 | 1.00000 | 0.1710 | 0.0/0.0/0.0 | REJECT |
| ORB5SWP_MNQ_5m_SWP_2R | 627 | 0.442 | 1.089 | +1,899.90 | +658.80 | +3.03 | 283 | 0.442 | 1.036 | +435.10 | -730.60 | +1.54 | 0.39233 | 0.3335 | 0.0/0.0/0.0 | MARGINAL (net>0 both periods at base, failed other gate) |
| ORB5SWP_MES_5m_NOSWEEP_3R | 1615 | 0.404 | 1.014 | +713.00 | -4,694.85 | +0.44 | 995 | 0.402 | 0.947 | -1,983.50 | -5,530.45 | -1.99 | 1.00000 | 0.3941 | 0.0/0.0/0.0 | CONTROL (NOSWEEP REJECT bookkeeping) |
| ORB5SWP_MNQ_5m_NOSWEEP_3R | 1570 | 0.41 | 1.016 | +1,079.00 | -2,409.30 | +0.69 | 819 | 0.403 | 0.964 | -1,551.20 | -3,238.90 | -1.89 | 1.00000 | 0.4306 | 0.0/0.0/0.0001 | CONTROL (NOSWEEP REJECT bookkeeping) |
| ORB5SWP_MES_5m_RND_3R | 646 | 0.401 | 1.028 | +495.20 | -1,739.40 | +0.77 | 355 | 0.431 | 1.243 | +2,497.25 | +1,340.85 | +7.03 | 0.05850 | 0.4984 | 0.0/0.0/0.0 | CONTROL (RND MARGINAL bookkeeping; cannot promote) |
| ORB5SWP_MNQ_5m_RND_3R | 597 | 0.482 | 1.495 | +9,916.90 | +8,641.30 | +16.61 | 269 | 0.413 | 1.166 | +2,138.30 | +1,290.80 | +7.95 | 0.15689 | 0.5407 | 0.0/0.0/0.0 | CONTROL (RND MARGINAL bookkeeping; cannot promote) |

Evidence state (including NOSWEEP/RND bookkeeping): 0 SURVIVES, 4 MARGINAL, remainder REJECT or control-bookkeeping. RND cannot be promoted; NOSWEEP cannot promote the sweep rule. Exploratory 1-minute trials cannot pass and are in `results_orb5swp_*_exploratory.csv`. This family grants no trading, paper-alert, or live-rule authority.

Process note: IS, selection, and audit samples were written before OOS. No rule, parameter, cost, or threshold was changed after OOS was viewed. No new Databento request was made ($0 spend). Do not modify any *ONH* file.

## ONH family — in-sample results written before OOS (2026-11-21, America/Los_Angeles)

Primary illustration trial (volume 1-contract, IS only): **ONH_MNQ_5m_FAIL_VOL_R3** — highest IS net $ among volume 1-contract trials with IS trades>=200 and IS net>0

IS summary (net $ at base costs):

| Trial | trades | wr | PF | net $ | net $ 2x | exp $ | maxDD |
|---|---|---|---|---|---|---|---|
| ONH_MES_2m_CONT_VOL_R1 | 423 | 0.454 | 0.720 | -1,104.90 | -2,389.80 | -2.61 | -1,288.00 |
| ONH_MES_2m_CONT_NF_R1 | 609 | 0.450 | 0.758 | -1,426.70 | -3,308.40 | -2.34 | -1,560.90 |
| ONH_MES_2m_CONT_VOL_R3 | 423 | 0.265 | 0.923 | -419.90 | -1,802.30 | -0.99 | -1,011.45 |
| ONH_MES_2m_CONT_VOL_T40 | 423 | 0.267 | 0.865 | -671.15 | -2,116.05 | -1.59 | -1,241.00 |
| ONH_MES_2m_FAIL_VOL_R1 | 755 | 0.409 | 0.662 | -3,222.75 | -5,989.25 | -4.27 | -3,362.05 |
| ONH_MES_2m_FAIL_NF_R1 | 627 | 0.431 | 0.711 | -2,371.35 | -4,727.70 | -3.78 | -2,504.45 |
| ONH_MES_2m_FAIL_VOL_R3 | 749 | 0.206 | 0.822 | -2,291.20 | -4,747.30 | -3.06 | -2,846.95 |
| ONH_MES_2m_FAIL_VOL_T40 | 755 | 0.253 | 0.673 | -3,567.75 | -6,303.00 | -4.73 | -3,692.15 |
| ONH_MES_5m_CONT_VOL_R1 | 441 | 0.454 | 0.822 | -985.80 | -2,490.35 | -2.24 | -1,159.30 |
| ONH_MES_5m_CONT_NF_R1 | 593 | 0.467 | 0.856 | -1,160.90 | -3,054.30 | -1.96 | -1,366.10 |
| ONH_MES_5m_CONT_VOL_R3 | 441 | 0.252 | 0.933 | -530.80 | -2,011.60 | -1.20 | -1,302.95 |
| ONH_MES_5m_CONT_VOL_T40 | 441 | 0.327 | 0.851 | -958.30 | -2,535.35 | -2.17 | -1,307.10 |
| ONH_MES_5m_FAIL_VOL_R1 | 731 | 0.431 | 0.815 | -2,027.80 | -4,671.85 | -2.77 | -2,143.45 |
| ONH_MES_5m_FAIL_NF_R1 | 611 | 0.442 | 0.831 | -1,666.80 | -3,923.60 | -2.73 | -1,836.40 |
| ONH_MES_5m_FAIL_VOL_R3 | 719 | 0.238 | 0.877 | -1,860.95 | -4,145.65 | -2.59 | -2,292.25 |
| ONH_MES_5m_FAIL_VOL_T40 | 730 | 0.319 | 0.757 | -2,857.75 | -5,495.50 | -3.91 | -2,953.25 |
| ONH_MNQ_2m_CONT_VOL_R1 | 444 | 0.493 | 0.858 | -877.20 | -1,685.90 | -1.98 | -1,413.30 |
| ONH_MNQ_2m_CONT_NF_R1 | 588 | 0.500 | 0.944 | -488.40 | -1,578.80 | -0.83 | -1,220.40 |
| ONH_MNQ_2m_CONT_VOL_R3 | 444 | 0.277 | 1.114 | 975.30 | -159.40 | 2.20 | -777.80 |
| ONH_MNQ_2m_CONT_VOL_T40 | 444 | 0.351 | 0.902 | -653.70 | -1,518.90 | -1.47 | -1,201.50 |
| ONH_MNQ_2m_FAIL_VOL_R1 | 869 | 0.451 | 0.893 | -1,529.20 | -3,280.90 | -1.76 | -1,733.90 |
| ONH_MNQ_2m_FAIL_NF_R1 | 733 | 0.465 | 0.898 | -1,331.40 | -2,774.80 | -1.82 | -1,621.80 |
| ONH_MNQ_2m_FAIL_VOL_R3 | 864 | 0.215 | 0.852 | -3,113.70 | -5,174.20 | -3.60 | -3,989.20 |
| ONH_MNQ_2m_FAIL_VOL_T40 | 869 | 0.364 | 0.853 | -2,105.70 | -3,864.90 | -2.42 | -2,203.40 |
| ONH_MNQ_5m_CONT_VOL_R1 | 455 | 0.468 | 0.764 | -2,391.00 | -3,513.00 | -5.25 | -3,590.30 |
| ONH_MNQ_5m_CONT_NF_R1 | 572 | 0.474 | 0.799 | -2,619.60 | -3,925.20 | -4.58 | -4,108.80 |
| ONH_MNQ_5m_CONT_VOL_R3 | 455 | 0.242 | 0.817 | -2,603.00 | -3,981.50 | -5.72 | -4,112.80 |
| ONH_MNQ_5m_CONT_VOL_T40 | 455 | 0.424 | 0.862 | -1,200.50 | -2,169.50 | -2.64 | -2,405.10 |
| ONH_MNQ_5m_FAIL_VOL_R1 | 800 | 0.484 | 0.994 | -105.50 | -1,802.50 | -0.13 | -1,129.40 |
| ONH_MNQ_5m_FAIL_NF_R1 | 689 | 0.491 | 1.014 | 217.30 | -1,297.90 | 0.32 | -993.20 |
| ONH_MNQ_5m_FAIL_VOL_R3 | 776 | 0.269 | 1.179 | 4,136.70 | 2,352.40 | 5.33 | -1,101.40 |
| ONH_MNQ_5m_FAIL_VOL_T40 | 802 | 0.461 | 1.038 | 516.90 | -1,162.20 | 0.64 | -932.20 |
| ONH_MES_5m_CONT_VOL_R1_PRO | 441 | 0.454 | 0.923 | -1,819.20 | -7,774.65 | -4.13 | -4,458.80 |
| ONH_MES_5m_CONT_VOL_R1_BRANDON | 441 | 0.454 | 0.737 | -7,276.80 | -14,899.85 | -16.50 | -7,819.75 |
| ONH_MES_5m_FAIL_VOL_R1_PRO | 731 | 0.431 | 0.911 | -4,282.85 | -14,518.20 | -5.86 | -9,099.05 |
| ONH_MES_5m_FAIL_VOL_R1_BRANDON | 731 | 0.431 | 0.712 | -16,060.05 | -30,102.60 | -21.97 | -16,201.70 |
| ONH_MNQ_5m_CONT_VOL_R1_PRO | 455 | 0.468 | 0.729 | -12,731.30 | -18,813.10 | -27.98 | -18,931.70 |
| ONH_MNQ_5m_CONT_VOL_R1_BRANDON | 455 | 0.468 | 0.781 | -10,800.90 | -15,464.30 | -23.74 | -16,328.20 |
| ONH_MNQ_5m_FAIL_VOL_R1_PRO | 800 | 0.484 | 1.122 | 9,026.10 | 483.70 | 11.28 | -6,176.10 |
| ONH_MNQ_5m_FAIL_VOL_R1_BRANDON | 800 | 0.484 | 0.879 | -10,057.90 | -17,476.30 | -12.57 | -10,914.30 |
| ONH_MES_2m_REJ_CLOSE_R3 | 861 | 0.360 | 0.824 | -2,006.80 | -5,182.35 | -2.33 | -2,194.75 |
| ONH_MES_2m_REJ_CLOSE_SCALE | 861 | 0.566 | 0.646 | -4,854.85 | -11,433.45 | -5.64 | -4,909.25 |
| ONH_MES_2m_REJ_HARD_R3 | 861 | 0.224 | 0.695 | -2,745.55 | -5,932.35 | -3.19 | -2,895.60 |
| ONH_MES_2m_REJ_HARD_SCALE | 861 | 0.415 | 0.527 | -6,104.85 | -12,439.70 | -7.09 | -6,143.00 |
| ONH_MES_5m_REJ_CLOSE_R3 | 743 | 0.394 | 0.870 | -1,653.40 | -4,099.30 | -2.23 | -2,058.05 |
| ONH_MES_5m_REJ_CLOSE_SCALE | 743 | 0.610 | 0.843 | -2,308.05 | -7,281.10 | -3.11 | -2,686.20 |
| ONH_MES_5m_REJ_HARD_R3 | 743 | 0.222 | 0.787 | -2,060.90 | -4,705.55 | -2.77 | -2,199.60 |
| ONH_MES_5m_REJ_HARD_SCALE | 743 | 0.405 | 0.674 | -4,605.55 | -10,271.10 | -6.20 | -4,795.50 |
| ONH_MES_5m_BO_CLOSE_R3 | 1150 | 0.403 | 0.882 | -2,581.25 | -6,028.75 | -2.24 | -3,076.05 |
| ONH_MES_5m_BO_CLOSE_SCALE | 1150 | 0.600 | 0.757 | -6,487.50 | -14,507.50 | -5.64 | -7,032.85 |
| ONH_MES_5m_BO_HARD_R3 | 1150 | 0.229 | 0.786 | -3,488.75 | -7,080.00 | -3.03 | -3,730.15 |
| ONH_MES_5m_BO_HARD_SCALE | 1150 | 0.414 | 0.663 | -7,937.50 | -16,072.50 | -6.90 | -8,271.55 |
| ONH_MES_5m_REJ_CLOSE_SCALE_PRO | 743 | 0.610 | 0.738 | -18,320.90 | -37,325.55 | -24.66 | -21,561.75 |
| ONH_MES_5m_REJ_CLOSE_SCALE_BRANDON | 743 | 0.610 | 0.955 | -3,106.10 | -29,585.95 | -4.18 | -8,459.75 |
| ONH_MNQ_2m_REJ_CLOSE_R3 | 922 | 0.418 | 0.830 | -3,023.60 | -5,876.20 | -3.28 | -3,501.90 |
| ONH_MNQ_2m_REJ_CLOSE_SCALE | 922 | 0.581 | 0.714 | -6,309.20 | -10,438.40 | -6.84 | -6,419.10 |
| ONH_MNQ_2m_REJ_HARD_R3 | 922 | 0.211 | 0.774 | -2,720.60 | -5,339.70 | -2.95 | -2,749.30 |
| ONH_MNQ_2m_REJ_HARD_SCALE | 922 | 0.390 | 0.667 | -5,816.20 | -9,893.40 | -6.31 | -5,855.50 |
| ONH_MNQ_5m_REJ_CLOSE_R3 | 751 | 0.443 | 0.840 | -3,173.80 | -4,409.60 | -4.23 | -3,406.10 |
| ONH_MNQ_5m_REJ_CLOSE_SCALE | 751 | 0.636 | 0.864 | -3,111.60 | -5,990.20 | -4.14 | -3,275.50 |
| ONH_MNQ_5m_REJ_HARD_R3 | 751 | 0.220 | 0.763 | -3,201.80 | -4,624.10 | -4.26 | -3,481.00 |
| ONH_MNQ_5m_REJ_HARD_SCALE | 751 | 0.409 | 0.751 | -4,775.10 | -7,819.20 | -6.36 | -4,935.40 |
| ONH_MNQ_5m_BO_CLOSE_R3 | 1236 | 0.489 | 1.012 | 435.20 | -1,916.60 | 0.35 | -3,784.10 |
| ONH_MNQ_5m_BO_CLOSE_SCALE | 1236 | 0.645 | 0.871 | -5,787.60 | -10,782.20 | -4.68 | -7,671.40 |
| ONH_MNQ_5m_BO_HARD_R3 | 1236 | 0.255 | 0.991 | -213.80 | -2,614.60 | -0.17 | -3,221.40 |
| ONH_MNQ_5m_BO_HARD_SCALE | 1236 | 0.423 | 0.827 | -6,415.60 | -11,278.20 | -5.19 | -7,103.30 |
| ONH_MNQ_5m_REJ_CLOSE_SCALE_PRO | 751 | 0.636 | 0.818 | -19,824.30 | -32,997.60 | -26.40 | -21,666.80 |
| ONH_MNQ_5m_REJ_CLOSE_SCALE_BRANDON | 751 | 0.636 | 0.928 | -7,634.70 | -21,446.40 | -10.17 | -14,041.20 |

OOS has not been run at this append. Research only.


# Addendum 8 results — Video 4 ORB5OB (8/8 official; 2 exploratory 1m, cannot pass)

Frozen specification: `PREREG_ADDENDUM_ORB5OB.md` sha256 `4acddd91818a1cd91d9f2689688f300775c89c9a90ef8d491e8f3d61db258cdf`. Combined Bonferroni N = 46; threshold 0.05/46 ≈ 0.0010870 (`PREREG_AMENDMENT_ORB5_BONFERRONI_N46.md` sha256 `dff376e47f2f7c57c539eca2498a7e9d4fdd24b82015bb01bc98901992430155`). New Databento spend: $0. All Video 4 rules are our assumptions. IS primary: `ORB5OB_MNQ_5m_OB_SWING`.

| Trial | IS n | IS WR | IS PF | IS net $ | IS 2x | IS exp | OOS n | OOS WR | OOS PF | OOS net $ | OOS 2x | OOS exp | boot p | lucky frac | P500 1/2/3 | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ORB5OB_MES_5m_OB_SWING | 600 | 0.32 | 1.067 | +630.00 | -1,344.75 | +1.05 | 405 | 0.301 | 0.97 | -235.25 | -1,509.50 | -0.58 | 1.00000 | 0.2177 | 0.0/0.0/0.0 | REJECT |
| ORB5OB_MNQ_5m_OB_SWING | 765 | 0.311 | 1.117 | +1,929.00 | +222.30 | +2.52 | 494 | 0.277 | 0.848 | -2,536.20 | -3,558.50 | -5.13 | 1.00000 | 0.1529 | 0.0/0.0/0.0 | REJECT |
| ORB5OB_MES_5m_OB_2R | 830 | 0.42 | 1.115 | +1,514.75 | -1,297.80 | +1.82 | 532 | 0.35 | 0.831 | -1,974.10 | -3,939.35 | -3.71 | 1.00000 | 0.1374 | 0.0/0.0/0.0 | REJECT |
| ORB5OB_MNQ_5m_OB_2R | 983 | 0.374 | 1.06 | +1,443.10 | -596.20 | +1.47 | 625 | 0.363 | 0.921 | -1,754.50 | -3,205.60 | -2.81 | 1.00000 | 0.0456 | 0.0/0.0/0.0 | REJECT |
| ORB5OB_MES_5m_NOOB_SWING | 1988 | 0.344 | 0.941 | -1,931.90 | -8,892.45 | -0.97 | 1268 | 0.356 | 1.033 | +844.10 | -3,416.95 | +0.67 | 0.32583 | 0.2074 | 0.0/0.0/0.0 | CONTROL (NOOB REJECT bookkeeping) |
| ORB5OB_MNQ_5m_NOOB_SWING | 2085 | 0.355 | 1.13 | +6,467.00 | +2,043.60 | +3.10 | 1279 | 0.361 | 1.035 | +1,596.80 | -1,043.90 | +1.25 | 0.31053 | 0.2533 | 0.0/0.0/0.0 | CONTROL (NOOB MARGINAL bookkeeping; cannot promote order-block) |

Evidence state (including NOOB bookkeeping): 0 SURVIVES, 1 MARGINAL, remainder REJECT or control-bookkeeping. NOOB cannot promote the order-block rule. Exploratory 1-minute and C1-stop trials cannot pass and are in `results_orb5ob_*_exploratory.csv`. This family grants no trading, paper-alert, or live-rule authority.

Process note: IS, selection, and audit samples were written before OOS. No rule, parameter, cost, or threshold was changed after OOS was viewed. No new Databento request was made ($0 spend). Do not modify any *ONH* file.


# Correction — Video 4 results heading typo (2026-11-21 19:05 America/Los_Angeles)

The immediately preceding results heading mistakenly said "Addendum 8" and "8/8 official; 2 exploratory 1m". Video 4 is Addendum 9, with 6 official 5-minute trials (the table rows themselves are unchanged and remain the official record) plus pre-specified exploratory C1-stop and 1-minute variants that cannot pass and are not in N=46. No trial numbers, verdicts, hashes, or thresholds were altered. Research only; no trading authority. New Databento spend: $0.


## ONH family — official OOS results (all 68 trials; none added after freeze)

Bonferroni threshold 0.05/68 = 0.0007353. Verdicts: 0 SURVIVES, 1 MARGINAL, 67 REJECT.
New spend: $0.

| Trial | IS n | IS PF | IS net | OOS n | OOS PF | OOS net | OOS 2x | OOS exp | boot p | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| ONH_MES_2m_CONT_VOL_R1 | 423 | 0.720 | -1,104.90 | 263 | 0.776 | -699.40 | -1,386.30 | -2.66 | 1.000000 | REJECT |
| ONH_MES_2m_CONT_NF_R1 | 609 | 0.758 | -1,426.70 | 379 | 0.803 | -906.45 | -2,062.90 | -2.39 | 1.000000 | REJECT |
| ONH_MES_2m_CONT_VOL_R3 | 423 | 0.923 | -419.90 | 263 | 0.902 | -439.40 | -1,373.80 | -1.67 | 1.000000 | REJECT |
| ONH_MES_2m_CONT_VOL_T40 | 423 | 0.865 | -671.15 | 263 | 0.820 | -658.15 | -1,517.55 | -2.50 | 1.000000 | REJECT |
| ONH_MES_2m_FAIL_VOL_R1 | 755 | 0.662 | -3,222.75 | 520 | 0.742 | -1,876.00 | -3,724.50 | -3.61 | 1.000000 | REJECT |
| ONH_MES_2m_FAIL_NF_R1 | 627 | 0.711 | -2,371.35 | 426 | 0.756 | -1,530.05 | -3,105.10 | -3.59 | 1.000000 | REJECT |
| ONH_MES_2m_FAIL_VOL_R3 | 749 | 0.822 | -2,291.20 | 517 | 0.804 | -1,979.60 | -3,785.45 | -3.83 | 1.000000 | REJECT |
| ONH_MES_2m_FAIL_VOL_T40 | 755 | 0.673 | -3,567.75 | 520 | 0.787 | -1,678.50 | -3,383.25 | -3.23 | 1.000000 | REJECT |
| ONH_MES_5m_CONT_VOL_R1 | 441 | 0.822 | -985.80 | 263 | 0.728 | -1,289.40 | -2,060.05 | -4.90 | 1.000000 | REJECT |
| ONH_MES_5m_CONT_NF_R1 | 593 | 0.856 | -1,160.90 | 374 | 0.764 | -1,663.70 | -2,657.40 | -4.45 | 1.000000 | REJECT |
| ONH_MES_5m_CONT_VOL_R3 | 441 | 0.933 | -530.80 | 263 | 0.816 | -1,204.40 | -2,267.55 | -4.58 | 1.000000 | REJECT |
| ONH_MES_5m_CONT_VOL_T40 | 441 | 0.851 | -958.30 | 263 | 0.795 | -969.40 | -1,891.30 | -3.69 | 1.000000 | REJECT |
| ONH_MES_5m_FAIL_VOL_R1 | 731 | 0.815 | -2,027.80 | 515 | 0.762 | -2,284.50 | -3,936.50 | -4.44 | 1.000000 | REJECT |
| ONH_MES_5m_FAIL_NF_R1 | 611 | 0.831 | -1,666.80 | 414 | 0.758 | -2,060.70 | -3,347.65 | -4.98 | 1.000000 | REJECT |
| ONH_MES_5m_FAIL_VOL_R3 | 719 | 0.877 | -1,860.95 | 502 | 0.778 | -2,826.35 | -4,506.45 | -5.63 | 1.000000 | REJECT |
| ONH_MES_5m_FAIL_VOL_T40 | 730 | 0.757 | -2,857.75 | 515 | 0.832 | -1,513.25 | -3,360.25 | -2.94 | 1.000000 | REJECT |
| ONH_MNQ_2m_CONT_VOL_R1 | 444 | 0.858 | -877.20 | 253 | 0.940 | -307.90 | -817.80 | -1.22 | 1.000000 | REJECT |
| ONH_MNQ_2m_CONT_NF_R1 | 588 | 0.944 | -488.40 | 348 | 0.986 | -104.90 | -759.80 | -0.30 | 1.000000 | REJECT |
| ONH_MNQ_2m_CONT_VOL_R3 | 444 | 1.114 | 975.30 | 253 | 1.037 | 279.10 | -145.30 | 1.10 | 0.418229 | MARGINAL |
| ONH_MNQ_2m_CONT_VOL_T40 | 444 | 0.902 | -653.70 | 253 | 0.927 | -339.40 | -809.30 | -1.34 | 1.000000 | REJECT |
| ONH_MNQ_2m_FAIL_VOL_R1 | 869 | 0.893 | -1,529.20 | 520 | 1.007 | 86.50 | -814.00 | 0.17 | 0.473326 | REJECT |
| ONH_MNQ_2m_FAIL_NF_R1 | 733 | 0.898 | -1,331.40 | 426 | 1.072 | 730.20 | 3.90 | 1.71 | 0.273836 | REJECT |
| ONH_MNQ_2m_FAIL_VOL_R3 | 864 | 0.852 | -3,113.70 | 517 | 1.097 | 1,661.90 | 688.80 | 3.21 | 0.236588 | REJECT |
| ONH_MNQ_2m_FAIL_VOL_T40 | 869 | 0.853 | -2,105.70 | 520 | 1.002 | 16.00 | -1,006.00 | 0.03 | 0.487426 | REJECT |
| ONH_MNQ_5m_CONT_VOL_R1 | 455 | 0.764 | -2,391.00 | 220 | 0.984 | -96.00 | -681.00 | -0.44 | 1.000000 | REJECT |
| ONH_MNQ_5m_CONT_NF_R1 | 572 | 0.799 | -2,619.60 | 304 | 0.924 | -689.70 | -1,415.40 | -2.27 | 1.000000 | REJECT |
| ONH_MNQ_5m_CONT_VOL_R3 | 455 | 0.817 | -2,603.00 | 220 | 1.106 | 943.50 | 544.00 | 4.29 | 0.289636 | REJECT |
| ONH_MNQ_5m_CONT_VOL_T40 | 455 | 0.862 | -1,200.50 | 220 | 0.938 | -295.00 | -686.00 | -1.34 | 1.000000 | REJECT |
| ONH_MNQ_5m_FAIL_VOL_R1 | 800 | 0.994 | -105.50 | 488 | 0.868 | -1,984.90 | -2,828.30 | -4.07 | 1.000000 | REJECT |
| ONH_MNQ_5m_FAIL_NF_R1 | 689 | 1.014 | 217.30 | 398 | 0.856 | -1,921.40 | -2,613.30 | -4.83 | 1.000000 | REJECT |
| ONH_MNQ_5m_FAIL_VOL_R3 | 776 | 1.179 | 4,136.70 | 478 | 0.924 | -1,581.90 | -2,448.80 | -3.31 | 1.000000 | REJECT |
| ONH_MNQ_5m_FAIL_VOL_T40 | 802 | 1.038 | 516.90 | 490 | 0.856 | -1,593.50 | -2,558.50 | -3.25 | 1.000000 | REJECT |
| ONH_MES_5m_CONT_VOL_R1_PRO | 441 | 0.923 | -1,819.20 | 263 | 0.916 | -1,842.95 | -4,804.65 | -7.01 | 1.000000 | REJECT |
| ONH_MES_5m_CONT_VOL_R1_BRANDON | 441 | 0.737 | -7,276.80 | 263 | 0.550 | -10,084.95 | -14,398.65 | -38.35 | 1.000000 | REJECT |
| ONH_MES_5m_FAIL_VOL_R1_PRO | 731 | 0.911 | -4,282.85 | 515 | 0.714 | -14,369.30 | -21,959.85 | -27.90 | 1.000000 | REJECT |
| ONH_MES_5m_FAIL_VOL_R1_BRANDON | 731 | 0.712 | -16,060.05 | 515 | 0.787 | -8,938.90 | -16,729.05 | -17.36 | 1.000000 | REJECT |
| ONH_MNQ_5m_CONT_VOL_R1_PRO | 455 | 0.729 | -12,731.30 | 220 | 0.855 | -4,574.60 | -7,908.20 | -20.79 | 1.000000 | REJECT |
| ONH_MNQ_5m_CONT_VOL_R1_BRANDON | 455 | 0.781 | -10,800.90 | 220 | 1.118 | 3,006.20 | 685.40 | 13.66 | 0.278936 | REJECT |
| ONH_MNQ_5m_FAIL_VOL_R1_PRO | 800 | 1.122 | 9,026.10 | 488 | 0.876 | -8,108.70 | -11,459.40 | -16.62 | 1.000000 | REJECT |
| ONH_MNQ_5m_FAIL_VOL_R1_BRANDON | 800 | 0.879 | -10,057.90 | 488 | 0.895 | -7,727.10 | -12,328.20 | -15.83 | 1.000000 | REJECT |
| ONH_MES_2m_REJ_CLOSE_R3 | 861 | 0.824 | -2,006.80 | 586 | 0.778 | -2,133.05 | -4,323.60 | -3.64 | 1.000000 | REJECT |
| ONH_MES_2m_REJ_CLOSE_SCALE | 861 | 0.646 | -4,854.85 | 586 | 0.720 | -3,192.35 | -7,863.45 | -5.45 | 1.000000 | REJECT |
| ONH_MES_2m_REJ_HARD_R3 | 861 | 0.695 | -2,745.55 | 586 | 0.621 | -2,766.80 | -4,987.35 | -4.72 | 1.000000 | REJECT |
| ONH_MES_2m_REJ_HARD_SCALE | 861 | 0.527 | -6,104.85 | 586 | 0.579 | -4,436.10 | -8,670.95 | -7.57 | 1.000000 | REJECT |
| ONH_MES_5m_REJ_CLOSE_R3 | 743 | 0.870 | -1,653.40 | 480 | 0.888 | -1,200.25 | -2,658.00 | -2.50 | 1.000000 | REJECT |
| ONH_MES_5m_REJ_CLOSE_SCALE | 743 | 0.843 | -2,308.05 | 480 | 0.722 | -3,814.25 | -7,131.00 | -7.95 | 1.000000 | REJECT |
| ONH_MES_5m_REJ_HARD_R3 | 743 | 0.787 | -2,060.90 | 480 | 0.758 | -1,849.00 | -3,609.25 | -3.85 | 1.000000 | REJECT |
| ONH_MES_5m_REJ_HARD_SCALE | 743 | 0.674 | -4,605.55 | 480 | 0.594 | -4,651.75 | -8,188.50 | -9.69 | 1.000000 | REJECT |
| ONH_MES_5m_BO_CLOSE_R3 | 1150 | 0.882 | -2,581.25 | 763 | 0.929 | -1,210.65 | -3,886.30 | -1.59 | 1.000000 | REJECT |
| ONH_MES_5m_BO_CLOSE_SCALE | 1150 | 0.757 | -6,487.50 | 763 | 0.864 | -2,795.05 | -7,821.35 | -3.66 | 1.000000 | REJECT |
| ONH_MES_5m_BO_HARD_R3 | 1150 | 0.786 | -3,488.75 | 763 | 0.887 | -1,420.65 | -4,426.30 | -1.86 | 1.000000 | REJECT |
| ONH_MES_5m_BO_HARD_SCALE | 1150 | 0.663 | -7,937.50 | 763 | 0.789 | -3,742.55 | -8,723.85 | -4.91 | 1.000000 | REJECT |
| ONH_MES_5m_REJ_CLOSE_SCALE_PRO | 743 | 0.738 | -18,320.90 | 480 | 0.802 | -13,911.50 | -28,346.75 | -28.98 | 1.000000 | REJECT |
| ONH_MES_5m_REJ_CLOSE_SCALE_BRANDON | 743 | 0.955 | -3,106.10 | 480 | 0.632 | -22,021.90 | -38,817.55 | -45.88 | 1.000000 | REJECT |
| ONH_MNQ_2m_REJ_CLOSE_R3 | 922 | 0.830 | -3,023.60 | 539 | 0.885 | -1,660.70 | -2,831.40 | -3.08 | 1.000000 | REJECT |
| ONH_MNQ_2m_REJ_CLOSE_SCALE | 922 | 0.714 | -6,309.20 | 539 | 0.946 | -894.40 | -2,872.80 | -1.66 | 1.000000 | REJECT |
| ONH_MNQ_2m_REJ_HARD_R3 | 922 | 0.774 | -2,720.60 | 539 | 0.831 | -1,696.70 | -2,902.90 | -3.15 | 1.000000 | REJECT |
| ONH_MNQ_2m_REJ_HARD_SCALE | 922 | 0.667 | -5,816.20 | 539 | 0.871 | -1,788.40 | -4,128.80 | -3.32 | 1.000000 | REJECT |
| ONH_MNQ_5m_REJ_CLOSE_R3 | 751 | 0.840 | -3,173.80 | 444 | 0.969 | -539.70 | -1,157.40 | -1.22 | 1.000000 | REJECT |
| ONH_MNQ_5m_REJ_CLOSE_SCALE | 751 | 0.864 | -3,111.60 | 444 | 0.890 | -2,209.40 | -4,080.80 | -4.98 | 1.000000 | REJECT |
| ONH_MNQ_5m_REJ_HARD_R3 | 751 | 0.763 | -3,201.80 | 444 | 0.946 | -608.70 | -1,608.40 | -1.37 | 1.000000 | REJECT |
| ONH_MNQ_5m_REJ_HARD_SCALE | 751 | 0.751 | -4,775.10 | 444 | 0.851 | -2,354.90 | -4,224.80 | -5.30 | 1.000000 | REJECT |
| ONH_MNQ_5m_BO_CLOSE_R3 | 1236 | 1.012 | 435.20 | 730 | 0.896 | -3,508.50 | -4,539.90 | -4.81 | 1.000000 | REJECT |
| ONH_MNQ_5m_BO_CLOSE_SCALE | 1236 | 0.871 | -5,787.60 | 730 | 0.897 | -4,035.00 | -6,996.80 | -5.53 | 1.000000 | REJECT |
| ONH_MNQ_5m_BO_HARD_R3 | 1236 | 0.991 | -213.80 | 730 | 0.881 | -2,647.50 | -3,779.90 | -3.63 | 1.000000 | REJECT |
| ONH_MNQ_5m_BO_HARD_SCALE | 1236 | 0.827 | -6,415.60 | 730 | 0.859 | -4,325.50 | -7,309.80 | -5.93 | 1.000000 | REJECT |
| ONH_MNQ_5m_REJ_CLOSE_SCALE_PRO | 751 | 0.818 | -19,824.30 | 444 | 0.886 | -11,436.00 | -19,638.50 | -25.76 | 1.000000 | REJECT |
| ONH_MNQ_5m_REJ_CLOSE_SCALE_BRANDON | 751 | 0.928 | -7,634.70 | 444 | 0.907 | -7,866.40 | -17,135.30 | -17.72 | 1.000000 | REJECT |

Research only. No trading authority. Filter study not included in this append.


## ONH filter study — IS selection frozen, then OOS evaluated

Selected on IS: ['F_GAP_AGREE'] (top eligible by expectancy lift (1.4187); second F_VWAP_STRETCH not added (lift=0.628, Jaccard=0.44)). OOS pass: NONE. K=17. $0 new spend. Research only.

Details: FILTER_STUDY_ONH.md and FILTER_SELECTION_ONH.json.

# Addendum 10 — Video 6 POC Pullback (8/8 official; cumulative N = 122)

Frozen specification: `PREREG_ADDENDUM_POC.md` sha256 `61be0f2cadf43488b18a6672bd2fbcf090e2e4b63142acdf4412166ce7e3bc22`. Substitute test on MES/MNQ RTH bars (source video used ~$65 asset, no TF/session/management). Cumulative Bonferroni N = 122; threshold `0.05/122 ≈ 0.0004098`. New Databento spend: $0. IS primary: `POC_MNQ_5m_HL`.

| Trial | IS n | IS PF | IS net | IS 2x | OOS n | OOS wr | OOS PF | OOS net | OOS 2x | OOS exp | boot p | lucky | P500 1/2/3 | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| POC_MES_5m_HL | 267 | 0.53 | -2,732.10 | -3,416.45 | 179 | 0.358 | 0.781 | -872.70 | -1,417.55 | -4.88 | 1.00000 | 0.0852 | 0.0/0.0/0.0 | REJECT |
| POC_MNQ_5m_HL | 397 | 0.847 | -1,559.10 | -2,468.50 | 210 | 0.386 | 1.046 | +338.00 | +61.70 | +1.61 | 0.39343 | 0.2641 | 0.0/0.0/0.0 | REJECT |
| POC_MES_15m_HL | 8 | 0.018 | -130.40 | -160.80 | 4 | 0.75 | 7.509 | +73.55 | +58.35 | +18.39 | 0.07490 | 0.0 | 0.0/0.0/0.0 | REJECT |
| POC_MNQ_15m_HL | 21 | 0.935 | -31.80 | -79.10 | 9 | 0.222 | 1.006 | +1.80 | -18.40 | +0.20 | 0.46558 | 0.0 | 0.0/0.0/0.0 | REJECT |
| POC_MES_5m_PB | 417 | 0.629 | -2,157.10 | -3,234.95 | 261 | 0.226 | 0.607 | -1,564.30 | -2,367.10 | -5.99 | 1.00000 | 0.032 | 0.0/0.0/0.0 | REJECT |
| POC_MNQ_5m_PB | 561 | 0.675 | -3,448.30 | -4,574.90 | 340 | 0.276 | 0.973 | -217.50 | -753.50 | -0.64 | 1.00000 | 0.0531 | 0.0/0.0/0.0 | REJECT |
| POC_MES_15m_PB | 9 | 0.0 | -119.20 | -153.40 | 4 | 0.75 | 8.08 | +62.30 | +47.10 | +15.58 | 0.05995 | 0.0 | 0.0/0.0/0.0 | REJECT |
| POC_MNQ_15m_PB | 21 | 0.788 | -90.30 | -130.00 | 11 | 0.273 | 0.538 | -112.30 | -136.60 | -10.21 | 1.00000 | 0.0 | 0.0/0.0/0.0 | REJECT |

Evidence state: 0 SURVIVES, 0 MARGINAL, 8 REJECT. Matched RND controls recorded in `results_poc_*.csv` and `RESULTS_POC.md`. Research only; no trading authority.

Process note: `PREREG_ADDENDUM_POC.md` hashed before any code/results; IS, `SELECTION_FROZEN_POC.json`, and `AUDIT_SAMPLES_POC.md` written before OOS; no rule, parameter, cost, or threshold changed after OOS. $0 new Databento spend.
