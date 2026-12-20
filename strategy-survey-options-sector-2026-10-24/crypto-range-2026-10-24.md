# Crypto range strategy: BTC / ETH, small retail brokerage account, 2026-10-24
Data: Coinbase public candles (daily from 2025-03-03 to 2026-10-24; 6h from 2026-03-13). Scripts: strategy-survey-options-sector-2026-10-24/{an,bt,bt2}.py, raw data in strategy-survey-options-sector-2026-10-24/data/.
Robinhood quotes at 1:37 PM PT: BTC mark 80,479 (bid 79,717 / ask 81,242, spread 1.9%); ETH mark 2,342 (bid 2,320 / ask 2,364, spread 1.9%).

## Was it actually sideways? Mostly no.
BTC monthly lows and highs: May 72.4–82.8k, Jun 58.0–74.0k (crash), Jul 57.7–66.9k, Aug 62.2–81.5k (rally), Sep 74.9–87.4k, Oct 79.1–87.2k. The 90-day range is 40% wide. That is a trend, then a rally. Only the last ~60 days look like a range.
ETH: Jun 1,505–2,018, Aug 1,820–2,567, Sep 2,355–2,807, Oct 2,276–2,777.

## Current ranges (last ~60 days)
- BTC: resistance 86.7–87.4k (touched Sep 20/21/22, Oct 1/3/4, so 6 touches). Support 74.9–76.0k (Sep 10/14/15/16). 60-day width 16.7%. Inner floor 79.1k (today's low). Right now BTC is in the lower-middle and making lower highs (84.9k on 10/19, then 81.1k).
- ETH: resistance 2,743–2,807 (6 touches). Support 2,313–2,325 (Oct 14/17, Aug 20), already pierced today at 2,276. Width 23%. ETH is at or under support, so it is breaking down rather than ranging.
- ATR14: BTC 2,185 (2.7%), ETH 103 (4.4%). Median 90-day daily high-low: BTC 2.5% (over 3% on 31 of 90 days, over 5% on 8, over 8% on 3); ETH 3.25% (over 3% on 50, over 5% on 22, over 8% on 4).

## Rules (tested)
1. Range = high and low of the prior N days. It only counts if the width is between 8% and 30% (it has to beat the 1.9% spread several times over).
2. Regime filter: the 50-day SMA must not be falling more than 2% (the 20d-vs-30d slope must be flat). Off otherwise.
3. Entry: a limit buy in the bottom 25% of the range. Variant B instead waits for a reclaim, meaning a daily close in the upper half of that day's candle while inside the bottom zone.
4. Stop: range low minus 0.5×ATR, set as a GTC stop at the same time as the entry.
5. Target: 70–75% of the range (sell near resistance; don't hold out for a breakout).
6. Size: a ~$450 position. Risk = entry-to-stop distance plus 1.9% cost, about 8–12% of the position (~$40–55), which is under the 20% cap.
7. Breakdown (a daily close below the stop line): stand aside, no flipping, since Robinhood has no shorting. Breakout above resistance: also stand aside, because this strategy doesn't chase.

## Backtest, net of 1.9% round trip, $450 per trade (daily bars, Mar 2025 to Oct 2026)
| Variant | BTC trades / wins / net / max DD | ETH trades / wins / net / max DD |
|---|---|---|
| Limit buy, N=20 | 35 / 11 / -$366 / $441 | 24 / 8 / -$208 / $269 |
| Limit buy, N=30 | 24 / 5 / -$298 / $352 | 18 / 4 / -$264 / $264 |
| Limit buy, N=45 | 14 / 4 / -$144 / $246 | 8 / 1 / -$200 / $250 |
| Reclaim, N=20, trend filter | 16 / 6 / -$214 / $236 | 16 / 6 / -$171 / $193 |
| Reclaim, N=30, trend filter | 10 / 2 / -$222 / $222 | 11 / 1 / -$296 / $296 |
| 6h bars, N=120 (30 days) | 11 / 1 / -$93 / $148 | 8 / 0 / -$169 / $169 |

**Verdict: no edge. Every variant lost money.** Win rates were 10–35%. In a market that fell from 120k to 58k, buying the bottom of the range mostly caught falling knives: the June 2026 breakdown alone produced 4 stopped trades. The winners (Aug 2025, Mar 2026, Jun 26 2026, +$35–69) came only after a real base formed. The 1.9% spread costs about $8.50 per trade, which is roughly a third of a typical loss. The sample is small (10–35 trades), so the edge isn't proven negative, but it is clearly not positive.

## What I'd actually do
- No resting buys right now. BTC is mid-range and drifting toward support. ETH has broken support.
- Only arm a BTC trade if all of these happen: (a) BTC tests 75–76k and holds, meaning a daily close back above 76.5k; (b) a stop at 73.5k (under the 73.0–74.9k lows minus a buffer); (c) a target at 85.5–86.5k. On a ~$450 position that's about $44 risk and $55 reward, a ratio of about 1.2:1 after spread, which is marginal.
- ETH: off until it reclaims 2,400 on a daily close or bases near 2,000–2,050.
- Check schedule, daily including weekends: 6 AM, 10 AM, 2 PM, 6 PM, and 10 PM PT (every 4 hours while awake), plus the existing 5:10 PM close check folded into the 6 PM slot. Do the 10 AM and 2 PM checks on weekends too.
- Can GTC orders stand in for checks? Partly. A resting GTC stop protects an open position 24/7 (it did today). A resting limit buy at support is exactly the knife-catching entry the backtest shows losing, so I wouldn't leave one unattended. Use checks to confirm a reclaim, then enter. After entry, rest a GTC stop and a GTC limit sell at the target. Robinhood may not allow both to rest on the same coins (no OCO), so the stop stays and a check moves to the take-profit.

## Orders I'd set right now: none.
Watch-only alerts: BTC 76.0k (support test), 76.5k daily close (arm entry), 84.9k (lower-high break). ETH 2,276 (today's low), 2,400 reclaim.
