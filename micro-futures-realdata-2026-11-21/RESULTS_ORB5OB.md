# RESULTS — Video 4: order block + FVG limit entry (ORB5OB)

Written: 2026-11-21 19:04 America/Los_Angeles.

Video 4: order block + FVG limit entry. The source video gave no timeframe, session, instrument, or stop; every such choice here is our assumption. Official trials use 5-minute FVG and order-block detection and 1-minute limit fills, a stop one tick beyond the order-block extreme, a swing-high/low target at least 1R away (with a fixed 2R variant), RTH 09:30–15:55 ET, at most two trades per day, and a $150 risk cap. Shorts are an extrapolation. 1-minute signal trials and the candle1-wick stop variant are pre-specified exploratory and cannot pass.

Status: RESEARCH ONLY. No trading authority. Combined official program N = 46; Bonferroni threshold 0.05/46 ≈ 0.0010870. New Databento spend: $0.

IS primary (illustrations only), frozen before OOS: **ORB5OB_MNQ_5m_OB_SWING** — highest IS net $ among promotable trials with IS trades>=200 and IS net>0.

## Official results

| Trial | IS n | IS WR | IS PF | IS net $ | IS 2x | IS exp $ | OOS n | OOS WR | OOS PF | OOS net $ | OOS 2x | OOS exp $ | OOS DD $ | boot p | lucky frac | P500 1/2/3 | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ORB5OB_MES_5m_OB_SWING | 600 | 0.32 | 1.067 | +630.00 | -1,344.75 | +1.05 | 405 | 0.301 | 0.97 | -235.25 | -1,509.50 | -0.58 | -1,009.65 | 1.00000 | 0.2177 | 0.0/0.0/0.0 | REJECT |
| ORB5OB_MNQ_5m_OB_SWING | 765 | 0.311 | 1.117 | +1,929.00 | +222.30 | +2.52 | 494 | 0.277 | 0.848 | -2,536.20 | -3,558.50 | -5.13 | -3,602.80 | 1.00000 | 0.1529 | 0.0/0.0/0.0 | REJECT |
| ORB5OB_MES_5m_OB_2R | 830 | 0.42 | 1.115 | +1,514.75 | -1,297.80 | +1.82 | 532 | 0.35 | 0.831 | -1,974.10 | -3,939.35 | -3.71 | -2,467.45 | 1.00000 | 0.1374 | 0.0/0.0/0.0 | REJECT |
| ORB5OB_MNQ_5m_OB_2R | 983 | 0.374 | 1.06 | +1,443.10 | -596.20 | +1.47 | 625 | 0.363 | 0.921 | -1,754.50 | -3,205.60 | -2.81 | -2,637.10 | 1.00000 | 0.0456 | 0.0/0.0/0.0 | REJECT |
| ORB5OB_MES_5m_NOOB_SWING | 1988 | 0.344 | 0.941 | -1,931.90 | -8,892.45 | -0.97 | 1268 | 0.356 | 1.033 | +844.10 | -3,416.95 | +0.67 | -2,066.00 | 0.32583 | 0.2074 | 0.0/0.0/0.0 | CONTROL (NOOB REJECT bookkeeping) |
| ORB5OB_MNQ_5m_NOOB_SWING | 2085 | 0.355 | 1.13 | +6,467.00 | +2,043.60 | +3.10 | 1279 | 0.361 | 1.035 | +1,596.80 | -1,043.90 | +1.25 | -3,764.00 | 0.31053 | 0.2533 | 0.0/0.0/0.0 | CONTROL (NOOB MARGINAL bookkeeping; cannot promote order-block) |

## Directional slices (descriptive, cannot promote)

| Trial | IS long n / net | IS short n / net | OOS long n / net / WR / PF | OOS short n / net / WR / PF |
|---|---|---|---|---|
| ORB5OB_MES_5m_OB_SWING | 286 / -61.80 | 314 / +691.80 | 195 / +277.75 / 0.349 / 1.07 | 210 / -513.00 / 0.257 / 0.872 |
| ORB5OB_MNQ_5m_OB_SWING | 371 / +949.20 | 394 / +979.80 | 244 / -1,735.70 / 0.299 / 0.812 | 250 / -800.50 / 0.256 / 0.892 |
| ORB5OB_MES_5m_OB_2R | 409 / +799.55 | 421 / +715.20 | 266 / -1,132.05 / 0.35 / 0.818 | 266 / -842.05 / 0.35 / 0.845 |
| ORB5OB_MNQ_5m_OB_2R | 496 / +666.20 | 487 / +776.90 | 319 / -1,457.70 / 0.367 / 0.886 | 306 / -296.80 / 0.359 / 0.968 |
| ORB5OB_MES_5m_NOOB_SWING | 911 / -409.30 | 1077 / -1,522.60 | 598 / -699.90 / 0.365 / 0.946 | 670 / +1,544.00 / 0.349 / 1.125 |
| ORB5OB_MNQ_5m_NOOB_SWING | 1029 / +2,499.80 | 1056 / +3,967.20 | 610 / -1,432.50 / 0.352 / 0.939 | 669 / +3,029.30 / 0.369 / 1.138 |

## Did the order-block filter beat the no-OB FVG control?

- ORB5OB_MES_5m_OB_SWING OOS exp -0.58 (n=405); vs NOOB +0.67 (n=1268): OB beats no-OB? no.
- ORB5OB_MES_5m_OB_2R OOS exp -3.71 (n=532); vs NOOB +0.67 (n=1268): OB beats no-OB? no.
- ORB5OB_MNQ_5m_OB_SWING OOS exp -5.13 (n=494); vs NOOB +1.25 (n=1279): OB beats no-OB? no.
- ORB5OB_MNQ_5m_OB_2R OOS exp -2.81 (n=625); vs NOOB +1.25 (n=1279): OB beats no-OB? no.

All timeframe, session, stop, and target choices not stated in the video are our assumptions.


## Closest official trials by OOS expectancy (excluding RND)

- **ORB5OB_MNQ_5m_NOOB_SWING**: IS 2085 trades, net +6,467.00 (+3.10/trade, PF 1.13); OOS 1279 trades, net +1,596.80 (+1.25/trade, PF 1.035, WR 0.361), 2x -1,043.90, max DD -3,764.00, boot p = 0.31053, lucky-window share 0.2533, +500% odds at 1/2/3 contracts 0.0/0.0/0.0, median 40-session end (1 ct) $2,075. Verdict: CONTROL (NOOB MARGINAL bookkeeping; cannot promote order-block).
- **ORB5OB_MES_5m_NOOB_SWING**: IS 1988 trades, net -1,931.90 (-0.97/trade, PF 0.941); OOS 1268 trades, net +844.10 (+0.67/trade, PF 1.033, WR 0.356), 2x -3,416.95, max DD -2,066.00, boot p = 0.32583, lucky-window share 0.2074, +500% odds at 1/2/3 contracts 0.0/0.0/0.0, median 40-session end (1 ct) $2,012. Verdict: CONTROL (NOOB REJECT bookkeeping).
- **ORB5OB_MES_5m_OB_SWING**: IS 600 trades, net +630.00 (+1.05/trade, PF 1.067); OOS 405 trades, net -235.25 (-0.58/trade, PF 0.97, WR 0.301), 2x -1,509.50, max DD -1,009.65, boot p = 1.00000, lucky-window share 0.2177, +500% odds at 1/2/3 contracts 0.0/0.0/0.0, median 40-session end (1 ct) $1,968. Verdict: REJECT.

## Promotion gates
A non-control trial SURVIVES only if IS and OOS nets are positive at base and 2x costs, OOS PF > 1.2, OOS trades >= 200, and bootstrap p < 0.0010870. Passing is eligibility for Independent Review only.

Prior related result, for comparison only: `R2_MNQ_NF` (30-minute opening range, 5-minute close breakout, fixed 40-point stop, 2R) was MARGINAL in the parent study (IS +$2,025, OOS +$2,146, OOS PF 1.06, p = 0.23). That is a different rule.

## Next permitted action
Research only. No paper alerts, no live rule, no sizing change.
