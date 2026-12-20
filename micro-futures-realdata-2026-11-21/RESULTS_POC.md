# RESULTS — BOS Leg Fixed-Range Volume Profile POC Pullback (MES / MNQ)

Written: 2026-11-22 15:32 America/Los_Angeles.

Source: Facebook reel `1779474144182202` (watermark ABDIKANI). The reel did not specify instrument (example chart was a ~$65-priced asset), timeframe, session, or trade management; **every operational choice here is our assumption, and MES/MNQ is a SUBSTITUTE test.** Shorts are mirrored from the reel's uptrend rule.

Status: RESEARCH ONLY. No trading authority. Cumulative program N = 122 (prior 114 across ORB5 46 + ONH 68, plus 8 official trials here); Bonferroni threshold `0.05 / 122 ≈ 0.0004098`. Frozen preregistration sha256: `61be0f2cadf43488b18a6672bd2fbcf090e2e4b63142acdf4412166ce7e3bc22`. New Databento spend: **$0**.

IS primary (illustrations only, frozen before OOS): **POC_MNQ_5m_HL** (no IS-eligible trial; highest IS net $ among promotable trades>=200 (descriptive only)).

## Verdict Summary: 0 SURVIVES, 0 MARGINAL, 8 REJECT (0/8 survived)

## Official Trials (8/8)

| Trial | IS n | IS WR | IS PF | IS net $ | IS 2x $ | OOS n | OOS WR | OOS PF | OOS net $ | OOS 2x $ | OOS exp $ | OOS DD $ | boot p | lucky frac | P500 1/2/3ct | Ruin 1/2/3ct | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| POC_MES_5m_HL | 267 | 0.266 | 0.53 | -2,732.10 | -3,416.45 | 179 | 0.358 | 0.781 | -872.70 | -1,417.55 | -4.88 | -1,127.95 | 1.00000 | 0.0852 | 0.0/0.0/0.0 | 0.0/0.0/0.002 | REJECT |
| POC_MNQ_5m_HL | 397 | 0.332 | 0.847 | -1,559.10 | -2,468.50 | 210 | 0.386 | 1.046 | +338.00 | +61.70 | +1.61 | -1,065.00 | 0.39343 | 0.2641 | 0.0/0.0/0.0 | 0.0/0.0032/0.0458 | REJECT |
| POC_MES_15m_HL | 8 | 0.125 | 0.018 | -130.40 | -160.80 | 4 | 0.75 | 7.509 | +73.55 | +58.35 | +18.39 | -11.30 | 0.07490 | 0.0 | 0.0/0.0/0.0 | 0.0/0.0/0.0 | REJECT |
| POC_MNQ_15m_HL | 21 | 0.476 | 0.935 | -31.80 | -79.10 | 9 | 0.222 | 1.006 | +1.80 | -18.40 | +0.20 | -275.80 | 0.46558 | 0.0 | 0.0/0.0/0.0 | 0.0/0.0/0.0 | REJECT |
| POC_MES_5m_PB | 417 | 0.235 | 0.629 | -2,157.10 | -3,234.95 | 261 | 0.226 | 0.607 | -1,564.30 | -2,367.10 | -5.99 | -1,600.45 | 1.00000 | 0.032 | 0.0/0.0/0.0 | 0.0/0.0/0.0004 | REJECT |
| POC_MNQ_5m_PB | 561 | 0.246 | 0.675 | -3,448.30 | -4,574.90 | 340 | 0.276 | 0.973 | -217.50 | -753.50 | -0.64 | -1,324.30 | 1.00000 | 0.0531 | 0.0/0.0/0.0 | 0.0/0.0015/0.0403 | REJECT |
| POC_MES_15m_PB | 9 | 0.0 | 0.0 | -119.20 | -153.40 | 4 | 0.75 | 8.08 | +62.30 | +47.10 | +15.58 | -8.80 | 0.05995 | 0.0 | 0.0/0.0/0.0 | 0.0/0.0/0.0 | REJECT |
| POC_MNQ_15m_PB | 21 | 0.286 | 0.788 | -90.30 | -130.00 | 11 | 0.273 | 0.538 | -112.30 | -136.60 | -10.21 | -235.10 | 1.00000 | 0.0 | 0.0/0.0/0.0 | 0.0/0.0/0.0 | REJECT |

## Matched Random-Entry Controls (`_RND`, cannot promote)

| Official Trial | Official OOS n / exp / net | RND OOS n / exp / net / PF | Official beats RND (OOS exp)? | RND IS net $ |
|---|---|---|---|---|
| POC_MES_5m_HL | 179 / -4.88 / -872.70 | 176 / +1.30 / +228.70 / 1.075 | no | -1,350.80 |
| POC_MNQ_5m_HL | 210 / +1.61 / +338.00 | 204 / +2.12 / +432.80 / 1.072 | no | -4,511.80 |
| POC_MES_15m_HL | 4 / +18.39 / +73.55 | 4 / +10.89 / +43.55 / 3.31 | YES | -140.40 |
| POC_MNQ_15m_HL | 9 / +0.20 / +1.80 | 9 / -2.91 / -26.20 / 0.919 | YES | -220.30 |
| POC_MES_5m_PB | 261 / -5.99 / -1,564.30 | 256 / -4.03 / -1,031.55 / 0.709 | no | -1,944.35 |
| POC_MNQ_5m_PB | 340 / -0.64 / -217.50 | 333 / -6.94 / -2,309.90 / 0.707 | YES | -2,220.50 |
| POC_MES_15m_PB | 4 / +15.58 / +62.30 | 4 / +0.26 / +1.05 / 1.026 | YES | -36.70 |
| POC_MNQ_15m_PB | 11 / -10.21 / -112.30 | 11 / -2.75 / -30.30 / 0.848 | no | -70.80 |

## Long vs Short Split (descriptive only)

| Trial | IS Long n / net | IS Short n / net | OOS Long n / WR / PF / net | OOS Short n / WR / PF / net |
|---|---|---|---|---|
| POC_MES_5m_HL | 141 / -1,290.80 | 126 / -1,441.30 | 81 / 0.358 / 0.67 / -577.80 | 98 / 0.357 / 0.868 / -294.90 |
| POC_MNQ_5m_HL | 210 / -1,417.00 | 187 / -142.10 | 99 / 0.404 / 1.092 / +291.80 | 111 / 0.369 / 1.011 / +46.20 |
| POC_MES_15m_HL | 6 / -106.55 | 2 / -23.85 | 0 / nan / None / +0.00 | 4 / 0.75 / 7.509 / +73.55 |
| POC_MNQ_15m_HL | 14 / +91.30 | 7 / -123.10 | 1 / 1.0 / inf / +91.20 | 8 / 0.125 / 0.718 / -89.40 |
| POC_MES_5m_PB | 232 / -1,219.10 | 185 / -938.00 | 133 / 0.226 / 0.533 / -929.15 | 128 / 0.227 / 0.681 / -635.15 |
| POC_MNQ_5m_PB | 301 / -2,347.30 | 260 / -1,101.00 | 182 / 0.291 / 0.878 / -494.10 | 158 / 0.259 / 1.068 / +276.60 |
| POC_MES_15m_PB | 6 / -79.05 | 3 / -40.15 | 0 / nan / None / +0.00 | 4 / 0.75 / 8.08 / +62.30 |
| POC_MNQ_15m_PB | 14 / -62.70 | 7 / -27.60 | 5 / 0.6 / 2.086 / +68.00 | 6 / 0.0 / 0.0 / -180.30 |

## Promotion Gates
A non-control trial SURVIVES only if IS and OOS nets > $0 at base and 2x costs, OOS PF > 1.2, OOS trades >= 200, and OOS zero-edge bootstrap p < 0.05/122 (0.0004098). Passing is eligibility for Independent Review only.

## Next Permitted Action
Research only. No trading, no sign-ups, no paper alerts, no live-rule changes.
