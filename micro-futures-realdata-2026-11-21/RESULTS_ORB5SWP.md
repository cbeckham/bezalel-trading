# RESULTS — Video 3: sweep, structure break, retest (ORB5SWP)

Written: 2026-11-21 18:59 America/Los_Angeles.

Video 3: sweep, structure break, retest. The source video was abstract and gave no timeframe, session, or instrument; every operational choice here is our assumption. Official trials use 5-minute swing/sweep/break detection and 1-minute limit fills, a 3-bar fractal, RTH 09:30–15:55 ET, at most two trades per day, a $150 risk cap, a 3R primary target and a 2R variant. Shorts are an extrapolation. 1-minute signal trials are pre-specified exploratory and cannot pass.

Status: RESEARCH ONLY. No trading authority. Combined official program N = 46; Bonferroni threshold 0.05/46 ≈ 0.0010870. New Databento spend: $0.

IS primary (illustrations only), frozen before OOS: **ORB5SWP_MNQ_5m_SWP_3R** — highest IS net $ among promotable trials with IS trades>=200 and IS net>0.

## Official results

| Trial | IS n | IS WR | IS PF | IS net $ | IS 2x | IS exp $ | OOS n | OOS WR | OOS PF | OOS net $ | OOS 2x | OOS exp $ | OOS DD $ | boot p | lucky frac | P500 1/2/3 | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ORB5SWP_MES_5m_SWP_3R | 666 | 0.374 | 0.805 | -3,667.05 | -6,087.75 | -5.51 | 371 | 0.423 | 1.017 | +192.70 | -1,262.00 | +0.52 | -1,736.70 | 0.45058 | 0.3659 | 0.0/0.0/0.0 | REJECT |
| ORB5SWP_MNQ_5m_SWP_3R | 624 | 0.434 | 1.169 | +3,629.80 | +2,309.60 | +5.82 | 282 | 0.429 | 1.054 | +660.40 | +59.00 | +2.34 | -2,352.90 | 0.36343 | 0.5211 | 0.0/0.0/0.0 | MARGINAL (net>0 both periods at base, failed other gate) |
| ORB5SWP_MES_5m_SWP_2R | 673 | 0.383 | 0.839 | -3,003.65 | -5,274.60 | -4.46 | 372 | 0.435 | 0.997 | -36.10 | -1,460.85 | -0.10 | -1,547.80 | 1.00000 | 0.1710 | 0.0/0.0/0.0 | REJECT |
| ORB5SWP_MNQ_5m_SWP_2R | 627 | 0.442 | 1.089 | +1,899.90 | +658.80 | +3.03 | 283 | 0.442 | 1.036 | +435.10 | -730.60 | +1.54 | -1,853.90 | 0.39233 | 0.3335 | 0.0/0.0/0.0 | MARGINAL (net>0 both periods at base, failed other gate) |
| ORB5SWP_MES_5m_NOSWEEP_3R | 1615 | 0.404 | 1.014 | +713.00 | -4,694.85 | +0.44 | 995 | 0.402 | 0.947 | -1,983.50 | -5,530.45 | -1.99 | -3,610.75 | 1.00000 | 0.3941 | 0.0/0.0/0.0 | CONTROL (NOSWEEP REJECT bookkeeping) |
| ORB5SWP_MNQ_5m_NOSWEEP_3R | 1570 | 0.41 | 1.016 | +1,079.00 | -2,409.30 | +0.69 | 819 | 0.403 | 0.964 | -1,551.20 | -3,238.90 | -1.89 | -3,245.20 | 1.00000 | 0.4306 | 0.0/0.0/0.0001 | CONTROL (NOSWEEP REJECT bookkeeping) |
| ORB5SWP_MES_5m_RND_3R | 646 | 0.401 | 1.028 | +495.20 | -1,739.40 | +0.77 | 355 | 0.431 | 1.243 | +2,497.25 | +1,340.85 | +7.03 | -1,336.10 | 0.05850 | 0.4984 | 0.0/0.0/0.0 | CONTROL (RND MARGINAL bookkeeping; cannot promote) |
| ORB5SWP_MNQ_5m_RND_3R | 597 | 0.482 | 1.495 | +9,916.90 | +8,641.30 | +16.61 | 269 | 0.413 | 1.166 | +2,138.30 | +1,290.80 | +7.95 | -1,345.60 | 0.15689 | 0.5407 | 0.0/0.0/0.0 | CONTROL (RND MARGINAL bookkeeping; cannot promote) |

## Directional slices (descriptive, cannot promote)

| Trial | IS long n / net | IS short n / net | OOS long n / net / WR / PF | OOS short n / net / WR / PF |
|---|---|---|---|---|
| ORB5SWP_MES_5m_SWP_3R | 354 / -2,505.20 | 312 / -1,161.85 | 197 / -221.10 / 0.416 / 0.963 | 174 / +413.80 / 0.431 / 1.078 |
| ORB5SWP_MNQ_5m_SWP_3R | 321 / +3,270.20 | 303 / +359.60 | 157 / +1,459.90 / 0.465 / 1.234 | 125 / -799.50 / 0.384 / 0.868 |
| ORB5SWP_MES_5m_SWP_2R | 358 / -1,565.40 | 315 / -1,438.25 | 198 / -28.65 / 0.424 / 0.995 | 174 / -7.45 / 0.448 / 0.999 |
| ORB5SWP_MNQ_5m_SWP_2R | 323 / +2,690.60 | 304 / -790.70 | 158 / +1,160.10 / 0.475 / 1.19 | 125 / -725.00 / 0.4 / 0.879 |
| ORB5SWP_MES_5m_NOSWEEP_3R | 857 / -535.35 | 758 / +1,248.35 | 516 / +437.95 / 0.432 / 1.023 | 479 / -2,421.45 / 0.37 / 0.872 |
| ORB5SWP_MNQ_5m_NOSWEEP_3R | 832 / +1,473.40 | 738 / -394.40 | 437 / -94.60 / 0.432 / 0.996 | 382 / -1,456.60 / 0.369 / 0.934 |
| ORB5SWP_MES_5m_RND_3R | 349 / -84.95 | 297 / +580.15 | 185 / +1,030.75 / 0.422 / 1.19 | 170 / +1,466.50 / 0.441 / 1.303 |
| ORB5SWP_MNQ_5m_RND_3R | 305 / +5,878.00 | 292 / +4,038.90 | 149 / +2,050.80 / 0.43 / 1.291 | 120 / +87.50 / 0.392 / 1.015 |

## Did the sweep beat the no-sweep and random controls?

- ORB5SWP_MES_5m_SWP_3R OOS exp +0.52 (n=371); vs NOSWEEP -1.99 (n=995): sweep beats no-sweep? YES; vs RND +7.03 (n=355): sweep beats RND? no.
- ORB5SWP_MES_5m_SWP_2R OOS exp -0.10 (n=372); vs NOSWEEP -1.99 (n=995): sweep beats no-sweep? YES; vs RND +7.03 (n=355): sweep beats RND? no.
- ORB5SWP_MNQ_5m_SWP_3R OOS exp +2.34 (n=282); vs NOSWEEP -1.89 (n=819): sweep beats no-sweep? YES; vs RND +7.95 (n=269): sweep beats RND? no.
- ORB5SWP_MNQ_5m_SWP_2R OOS exp +1.54 (n=283); vs NOSWEEP -1.89 (n=819): sweep beats no-sweep? YES; vs RND +7.95 (n=269): sweep beats RND? no.

All timeframe, session, and swing definitions are our assumptions; the source video did not specify them.


## Closest official trials by OOS expectancy (excluding RND)

- **ORB5SWP_MNQ_5m_SWP_3R**: IS 624 trades, net +3,629.80 (+5.82/trade, PF 1.169); OOS 282 trades, net +660.40 (+2.34/trade, PF 1.054, WR 0.429), 2x +59.00, max DD -2,352.90, boot p = 0.36343, lucky-window share 0.5211, +500% odds at 1/2/3 contracts 0.0/0.0/0.0, median 40-session end (1 ct) $2,009. Verdict: MARGINAL (net>0 both periods at base, failed other gate).
- **ORB5SWP_MNQ_5m_SWP_2R**: IS 627 trades, net +1,899.90 (+3.03/trade, PF 1.089); OOS 283 trades, net +435.10 (+1.54/trade, PF 1.036, WR 0.442), 2x -730.60, max DD -1,853.90, boot p = 0.39233, lucky-window share 0.3335, +500% odds at 1/2/3 contracts 0.0/0.0/0.0, median 40-session end (1 ct) $2,007. Verdict: MARGINAL (net>0 both periods at base, failed other gate).
- **ORB5SWP_MES_5m_SWP_3R**: IS 666 trades, net -3,667.05 (-5.51/trade, PF 0.805); OOS 371 trades, net +192.70 (+0.52/trade, PF 1.017, WR 0.423), 2x -1,262.00, max DD -1,736.70, boot p = 0.45058, lucky-window share 0.3659, +500% odds at 1/2/3 contracts 0.0/0.0/0.0, median 40-session end (1 ct) $1,996. Verdict: REJECT.

## Promotion gates
A non-control trial SURVIVES only if IS and OOS nets are positive at base and 2x costs, OOS PF > 1.2, OOS trades >= 200, and bootstrap p < 0.0010870. Passing is eligibility for Independent Review only.

Prior related result, for comparison only: `R2_MNQ_NF` (30-minute opening range, 5-minute close breakout, fixed 40-point stop, 2R) was MARGINAL in the parent study (IS +$2,025, OOS +$2,146, OOS PF 1.06, p = 0.23). That is a different rule.

## Next permitted action
Research only. No paper alerts, no live rule, no sizing change.
