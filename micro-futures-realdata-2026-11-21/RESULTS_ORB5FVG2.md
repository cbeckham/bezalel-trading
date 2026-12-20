# RESULTS — Video 2: FVG retest + engulfing (ORB5FVG2)

Written: 2026-11-21 18:55 America/Los_Angeles.

Correction (2026-11-21 18:56 America/Los_Angeles): after these results were first written against 0.05/46, and after `PREREG_AMENDMENT_ORB5_BONFERRONI_N46.md` was hashed at 18:55 (before these holdout figures were viewed), promotion uses **N = 46**, threshold **0.05/46 ≈ 0.0010870**. Trade lists and bootstrap p-values are unchanged; only the multiplicity gate was updated.

Video 2: FVG retest + engulfing. Same 09:30 ET 5-minute wick range and the same FVG-through-the-level definition as Video 1's primary. Then wait for a 1-minute retrace into the gap and a next-bar engulfing candle in the breakout direction; enter at that close; stop at FVG candle 1's wick; 3R primary. The video showed a short; longs are the exact mirror. The 15:55 window variant is our assumption. Retest-without-engulfing and random-entry trials are controls.

Status: RESEARCH ONLY. No trading authority. Combined official program N = 46; Bonferroni threshold 0.05/46 ≈ 0.0010870. New Databento spend: $0.

IS primary (illustrations only), frozen before OOS: **ORB5FVG2_MNQ_ENGB_C1_3R_1100** — highest IS net $ among promotable trials with IS trades>=200 and IS net>0.

## Official results

| Trial | IS n | IS WR | IS PF | IS net $ | IS 2x | IS exp $ | OOS n | OOS WR | OOS PF | OOS net $ | OOS 2x | OOS exp $ | OOS DD $ | boot p | lucky frac | P500 1/2/3 | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ORB5FVG2_MES_ENGW_C1_3R_1100 | 19 | 0.211 | 0.43 | -270.95 | -336.90 | -14.26 | 5 | 0.2 | 0.711 | -31.50 | -50.50 | -6.30 | -87.65 | 1.00000 | 0.0000 | 0.0/0.0/0.0 | REJECT |
| ORB5FVG2_MNQ_ENGW_C1_3R_1100 | 4 | 0.25 | 0.149 | -129.20 | -135.90 | -32.30 | 1 | 1.0 | inf | +340.70 | +340.90 | +340.70 | +0.00 | 0.00005 | 0.0000 | 0.0/0.0/0.0 | REJECT |
| ORB5FVG2_MES_ENGW_C1_2R_1100 | 19 | 0.211 | 0.365 | -302.20 | -359.40 | -15.91 | 5 | 0.2 | 0.711 | -31.50 | -50.50 | -6.30 | -87.65 | 1.00000 | 0.0000 | 0.0/0.0/0.0 | REJECT |
| ORB5FVG2_MNQ_ENGW_C1_2R_1100 | 4 | 0.5 | 1.298 | +28.30 | +23.10 | +7.07 | 1 | 1.0 | inf | +226.70 | +226.40 | +226.70 | +0.00 | 0.00005 | 0.0000 | 0.0/0.0/0.0 | MARGINAL (net>0 both periods at base, failed other gate) |
| ORB5FVG2_MES_ENGB_C1_3R_1100 | 324 | 0.299 | 1.066 | +578.80 | -192.40 | +1.79 | 158 | 0.266 | 0.82 | -1,004.15 | -1,229.45 | -6.36 | -1,187.90 | 1.00000 | 0.1341 | 0.0/0.0/0.0 | REJECT |
| ORB5FVG2_MNQ_ENGB_C1_3R_1100 | 264 | 0.288 | 1.113 | +1,253.30 | +593.10 | +4.75 | 113 | 0.292 | 1.052 | +356.10 | +163.70 | +3.15 | -1,355.10 | 0.40813 | 0.0743 | 0.0/0.0/0.0 | MARGINAL (net>0 both periods at base, failed other gate) |
| ORB5FVG2_MES_ENGW_C1_3R_FULL | 48 | 0.271 | 0.488 | -553.65 | -704.80 | -11.53 | 16 | 0.125 | 0.335 | -387.05 | -447.85 | -24.19 | -405.65 | 1.00000 | 0.0000 | 0.0/0.0/0.0 | REJECT |
| ORB5FVG2_MNQ_ENGW_C1_3R_FULL | 13 | 0.231 | 0.246 | -291.40 | -316.30 | -22.42 | 3 | 0.333 | 2.702 | +214.60 | +210.20 | +71.53 | -126.10 | 0.26354 | 0.0000 | 0.0/0.0/0.0 | REJECT |
| ORB5FVG2_MES_NOENG_C1_3R_1100 | 611 | 0.26 | 0.951 | -729.30 | -3,201.10 | -1.19 | 346 | 0.243 | 0.779 | -2,267.30 | -3,400.85 | -6.55 | -2,742.70 | 1.00000 | 0.1031 | 0.0/0.0/0.0 | CONTROL (NOENG REJECT bookkeeping) |
| ORB5FVG2_MNQ_NOENG_C1_3R_1100 | 604 | 0.275 | 1.043 | +990.30 | -328.90 | +1.64 | 304 | 0.25 | 0.908 | -1,519.20 | -2,343.20 | -5.00 | -2,663.60 | 1.00000 | 0.0911 | 0.0/0.0/0.0 | CONTROL (NOENG REJECT bookkeeping) |
| ORB5FVG2_MES_RND_C1_3R_1100 | 19 | 0.211 | 0.644 | -159.70 | -213.15 | -8.41 | 5 | 0.2 | 0.363 | -96.50 | -109.25 | -19.30 | -102.65 | 1.00000 | 0.0000 | 0.0/0.0/0.0 | CONTROL (RND REJECT bookkeeping; cannot promote) |
| ORB5FVG2_MNQ_RND_C1_3R_1100 | 4 | 0.5 | 1.96 | +91.30 | +87.10 | +22.82 | 1 | 0.0 | 0.0 | -115.80 | -118.10 | -115.80 | -115.80 | 1.00000 | 0.0000 | 0.0/0.0/0.0 | CONTROL (RND REJECT bookkeeping; cannot promote) |

## Directional slices (descriptive, cannot promote)

| Trial | IS long n / net | IS short n / net | OOS long n / net / WR / PF | OOS short n / net / WR / PF |
|---|---|---|---|---|
| ORB5FVG2_MES_ENGW_C1_3R_1100 | 10 / +38.25 | 9 / -309.20 | 1 / -21.30 / 0.0 / 0.0 | 4 / -10.20 / 0.25 / 0.884 |
| ORB5FVG2_MNQ_ENGW_C1_3R_1100 | 3 / -113.40 | 1 / -15.80 | 0 / +0.00 / nan / nan | 1 / +340.70 / 1.0 / inf |
| ORB5FVG2_MES_ENGW_C1_2R_1100 | 10 / +7.00 | 9 / -309.20 | 1 / -21.30 / 0.0 / 0.0 | 4 / -10.20 / 0.25 / 0.884 |
| ORB5FVG2_MNQ_ENGW_C1_2R_1100 | 3 / +44.10 | 1 / -15.80 | 0 / +0.00 / nan / nan | 1 / +226.70 / 1.0 / inf |
| ORB5FVG2_MES_ENGB_C1_3R_1100 | 150 / -283.75 | 174 / +862.55 | 77 / -152.60 / 0.273 / 0.937 | 81 / -851.55 / 0.259 / 0.73 |
| ORB5FVG2_MNQ_ENGB_C1_3R_1100 | 134 / +1,054.30 | 130 / +199.00 | 51 / +84.20 / 0.314 / 1.027 | 62 / +271.90 / 0.274 / 1.073 |
| ORB5FVG2_MES_ENGW_C1_3R_FULL | 19 / -143.45 | 29 / -410.20 | 5 / -171.50 / 0.0 / 0.0 | 11 / -215.55 / 0.182 / 0.475 |
| ORB5FVG2_MNQ_ENGW_C1_3R_FULL | 9 / -249.20 | 4 / -42.20 | 0 / +0.00 / nan / nan | 3 / +214.60 / 0.333 / 2.702 |
| ORB5FVG2_MES_NOENG_C1_3R_1100 | 292 / -999.60 | 319 / +270.30 | 172 / -944.85 / 0.262 / 0.806 | 174 / -1,322.45 / 0.224 / 0.754 |
| ORB5FVG2_MNQ_NOENG_C1_3R_1100 | 315 / +1,290.50 | 289 / -300.20 | 149 / -704.70 / 0.268 / 0.909 | 155 / -814.50 / 0.232 / 0.907 |
| ORB5FVG2_MES_RND_C1_3R_1100 | 10 / -186.75 | 9 / +27.05 | 1 / -21.30 / 0.0 / 0.0 | 4 / -75.20 / 0.25 / 0.422 |
| ORB5FVG2_MNQ_RND_C1_3R_1100 | 3 / +107.10 | 1 / -15.80 | 0 / +0.00 / nan / nan | 1 / -115.80 / 0.0 / 0.0 |

## Did the engulfing trigger beat the retest-only and random controls?

- ORB5FVG2_MES_ENGW_C1_3R_1100 OOS exp -6.30 (n=5); vs NOENG -6.55 (n=346): engulfing beats retest-only? YES; vs RND -19.30 (n=5): engulfing beats RND? YES.
- ORB5FVG2_MNQ_ENGW_C1_3R_1100 OOS exp +340.70 (n=1); vs NOENG -5.00 (n=304): engulfing beats retest-only? YES; vs RND -115.80 (n=1): engulfing beats RND? YES.
- ORB5FVG2_MES_ENGB_C1_3R_1100 OOS exp -6.36 (n=158); vs NOENG -6.55 (n=346): engulfing beats retest-only? YES; vs RND -19.30 (n=5): engulfing beats RND? YES.
- ORB5FVG2_MNQ_ENGB_C1_3R_1100 OOS exp +3.15 (n=113); vs NOENG -5.00 (n=304): engulfing beats retest-only? YES; vs RND -115.80 (n=1): engulfing beats RND? YES.
- ORB5FVG2_MES_ENGW_C1_2R_1100 OOS exp -6.30 (n=5); vs NOENG -6.55 (n=346): engulfing beats retest-only? YES; vs RND -19.30 (n=5): engulfing beats RND? YES.
- ORB5FVG2_MNQ_ENGW_C1_2R_1100 OOS exp +226.70 (n=1); vs NOENG -5.00 (n=304): engulfing beats retest-only? YES; vs RND -115.80 (n=1): engulfing beats RND? YES.

## Closest official trials by OOS expectancy (excluding RND)

- **ORB5FVG2_MNQ_ENGW_C1_3R_1100**: IS 4 trades, net -129.20 (-32.30/trade, PF 0.149); OOS 1 trades, net +340.70 (+340.70/trade, PF inf, WR 1.0), 2x +340.90, max DD +0.00, boot p = 0.00005, lucky-window share 0.0, +500% odds at 1/2/3 contracts 0.0/0.0/0.0, median 40-session end (1 ct) $2,000. Verdict: REJECT.
- **ORB5FVG2_MNQ_ENGW_C1_2R_1100**: IS 4 trades, net +28.30 (+7.07/trade, PF 1.298); OOS 1 trades, net +226.70 (+226.70/trade, PF inf, WR 1.0), 2x +226.40, max DD +0.00, boot p = 0.00005, lucky-window share 0.0, +500% odds at 1/2/3 contracts 0.0/0.0/0.0, median 40-session end (1 ct) $2,000. Verdict: MARGINAL (net>0 both periods at base, failed other gate).
- **ORB5FVG2_MNQ_ENGW_C1_3R_FULL**: IS 13 trades, net -291.40 (-22.42/trade, PF 0.246); OOS 3 trades, net +214.60 (+71.53/trade, PF 2.702, WR 0.333), 2x +210.20, max DD -126.10, boot p = 0.26354, lucky-window share 0.0, +500% odds at 1/2/3 contracts 0.0/0.0/0.0, median 40-session end (1 ct) $2,000. Verdict: REJECT.

## Promotion gates
A non-control trial SURVIVES only if IS and OOS nets are positive at base and 2x costs, OOS PF > 1.2, OOS trades >= 200, and bootstrap p < 0.0010870. Passing is eligibility for Independent Review only.

Prior related result, for comparison only: `R2_MNQ_NF` (30-minute opening range, 5-minute close breakout, fixed 40-point stop, 2R) was MARGINAL in the parent study (IS +$2,025, OOS +$2,146, OOS PF 1.06, p = 0.23). That is a different rule.

## Next permitted action
Research only. No paper alerts, no live rule, no sizing change.
