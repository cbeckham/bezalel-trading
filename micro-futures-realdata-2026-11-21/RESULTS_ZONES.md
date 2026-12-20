# Results addendum: supply/demand zone day-trading rule, 2026-11-21

**Verdict: no official trial is eligible for Independent Review or paper alerts (research only).** All 16 preregistered trials fail the promotion gates, mainly because a tight base plus a 2×ATR impulse almost never appears. Across about 1,880 regular-hours sessions per symbol (May 2019–November 2026), the frozen rule formed only 5 MES 5-minute zones, 4 MES 15-minute zones, 8 MNQ 5-minute zones, and 2 MNQ 15-minute zones. Official out-of-sample trade counts were 0, 1, or 2 — far short of the 200-trade gate. No trading authority is granted, and no live rule is changed.

Three MNQ 5-minute trials (1R, 2R, and the impulse-extreme target) were **MARGINAL** only in the narrow sense that both the in-sample and holdout periods were profitable at base costs. They still fail sample size and the Bonferroni bootstrap, and none of them beat a random-entry control that used the same stop and target distances. The other 13 trials are **REJECT**.

Frozen addendum: `PREREG_ADDENDUM_ZONES.md` (sha256 `000fa8951f8f73b380c30127cc1b7cba635b915f2e8dbc8cb0095e340fb4ad79`, hashed at 12:48 America/Los_Angeles on 2026-11-21, before any zone trial was computed; verified unchanged after). Same cached Databento bars, same IS/OOS split (IS 2019-05-06..2023-12-29, OOS 2024-01-02..2026-11-20), same $1.30 RT + 1 tick/side costs. Signals on 5-minute or 15-minute bars; fills on 1-minute bars with stop-first if both levels trade in the same minute. **$0 new Databento spend** (`run_zones.py` never imports or calls the Databento client; 1-minute and 15-minute bars were rebuilt from the already-cached local DBN and matched the existing 5-minute OHLC exactly).

## Why so few trades
The STPX reel never gave a numerical definition, so the addendum froze a standard quantitative reading: a 2–6 bar base whose total range is at most 0.8×ATR(14), each bar at most 0.5×ATR, immediately followed by 1–3 strong-bodied bars whose close is at least 2×ATR beyond the box. That impulse filter is the bottleneck. On MES 5-minute bars there were hundreds of overlapping tight bases, but only about 16 of those (counting overlaps) had a 2×ATR close displacement in the next 1–3 bars, and only 5 non-overlapping official zones survived the body and close-outside-the-box rules. Typical 5-minute ATR is about 5 points on MES and 24 points on MNQ, so the rule is asking for an 8–10 point (MES) or ~50 point (MNQ) close displacement in 5–15 minutes after a squeeze. That is rare. Parameters were not loosened after this count was seen.

A few late 15-minute confirmations (for example 15:45) are untradeable under the frozen rule, because the first 1-minute watch bar would start at 16:00. That is why all four official 15-minute in-sample trials have zero trades despite one zone forming on each symbol in-sample. No zone was skipped by the $150 stop-risk cap; typical planned stop risk was about $11 (MES 5-minute, in-sample) to $28–$39 (MNQ).

This frozen rule therefore cannot be the friend's "many trades, risk $100+ to make about $40" operation. It barely trades, and the stops are small, not wide.

## Compact table
WR is the realized win rate; BE is the breakeven win rate from actual average win and average loss after costs. Exp is expectancy in dollars per trade. DD is max drawdown on 1-contract session P&L. "Z" is the number of zones formed in that period. Official n is trades taken, not zones formed.

| Trial | IS net | IS n | IS Z | IS WR / BE | IS PF | IS exp | IS 2x | OOS net | OOS n | OOS Z | OOS WR / BE | OOS PF | OOS exp | OOS 2x | boot p | Ctrl OOS exp | Beats ctrl? | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Z_MES_5m_T40 | -11.35 | 2 | 4 | 0.50 / 0.70 | 0.43 | -5.68 | -18.95 | -23.80 | 1 | 1 | 0.00 / 1.00 | 0.00 | -23.80 | -27.60 | 1.000 | +38.70 | no | REJECT |
| Z_MES_5m_R1 | -17.60 | 2 | 4 | 0.50 / 0.89 | 0.12 | -8.80 | -21.45 | -23.80 | 1 | 1 | 0.00 / 1.00 | 0.00 | -23.80 | -27.60 | 1.000 | +19.95 | no | REJECT |
| Z_MES_5m_R2 | -13.85 | 2 | 4 | 0.50 / 0.76 | 0.31 | -6.93 | -16.45 | -23.80 | 1 | 1 | 0.00 / 1.00 | 0.00 | -23.80 | -27.60 | 1.000 | +41.20 | no | REJECT |
| Z_MES_5m_IMP | -13.85 | 2 | 4 | 0.50 / 0.76 | 0.31 | -6.93 | -20.20 | -23.80 | 1 | 1 | 0.00 / 1.00 | 0.00 | -23.80 | -27.60 | 1.000 | -23.80 | no | REJECT |
| Z_MES_15m_T40 | 0.00 | 0 | 1 | — | — | — | 0.00 | 0.00 | 0 | 3 | — | — | — | 0.00 | 1.000 | +6.20 | no | REJECT |
| Z_MES_15m_R1 | 0.00 | 0 | 1 | — | — | — | 0.00 | 0.00 | 0 | 3 | — | — | — | 0.00 | 1.000 | -6.93 | no | REJECT |
| Z_MES_15m_R2 | 0.00 | 0 | 1 | — | — | — | 0.00 | 0.00 | 0 | 3 | — | — | — | 0.00 | 1.000 | -0.05 | no | REJECT |
| Z_MES_15m_IMP | 0.00 | 0 | 1 | — | — | — | 0.00 | 0.00 | 0 | 3 | — | — | — | 0.00 | 1.000 | +3.08 | no | REJECT |
| Z_MNQ_5m_T40 | -4.40 | 3 | 5 | 0.33 / 0.36 | 0.90 | -1.47 | -10.30 | +12.40 | 2 | 3 | 0.50 / 0.41 | 1.47 | +6.20 | +8.80 | 0.256 | +17.03 | no | REJECT |
| Z_MNQ_5m_R1 | +10.60 | 3 | 5 | 0.67 / 0.59 | 1.37 | +3.53 | +6.70 | +0.90 | 2 | 3 | 0.50 / 0.49 | 1.03 | +0.45 | -2.20 | 0.256 | +10.70 | no | MARGINAL |
| Z_MNQ_5m_R2 | +14.60 | 3 | 5 | 0.33 / 0.27 | 1.34 | +4.87 | +9.70 | +29.40 | 2 | 3 | 0.50 / 0.32 | 2.12 | +14.70 | +26.80 | 0.256 | +31.03 | no | MARGINAL |
| Z_MNQ_5m_IMP | +110.60 | 3 | 5 | 0.33 / 0.12 | 3.57 | +36.87 | +104.20 | +104.90 | 2 | 3 | 0.50 / 0.17 | 4.99 | +52.45 | +100.80 | 0.256 | +69.70 | no | MARGINAL |
| Z_MNQ_15m_T40 | 0.00 | 0 | 1 | — | — | — | 0.00 | +35.20 | 1 | 1 | 1.00 / 0.00 | inf | +35.20 | +32.90 | 0.00005* | -40.30 | yes* | REJECT |
| Z_MNQ_15m_R1 | 0.00 | 0 | 1 | — | — | — | 0.00 | +37.20 | 1 | 1 | 1.00 / 0.00 | inf | +37.20 | +32.90 | 0.00005* | -40.30 | yes* | REJECT |
| Z_MNQ_15m_R2 | 0.00 | 0 | 1 | — | — | — | 0.00 | +35.20 | 1 | 1 | 1.00 / 0.00 | inf | +35.20 | +32.90 | 0.00005* | -40.30 | yes* | REJECT |
| Z_MNQ_15m_IMP | 0.00 | 0 | 1 | — | — | — | 0.00 | +35.20 | 1 | 1 | 1.00 / 0.00 | inf | +35.20 | +32.90 | 0.00005* | -40.30 | yes* | REJECT |

\*The 0.00005 bootstrap p-value and the "beats control" flag on the four MNQ 15-minute trials are an artifact of a single winning holdout trade (the zero-edge bootstrap on one positive observation is about 1/20,001). The in-sample period had no official trades, so those trials fail the first promotion gate. They are not evidence of an edge.

Exact values are in `results_zones_IS.csv` and `results_zones_OOS.csv`. After IS was written, two MES 5-minute trades and one MNQ 5-minute target fill were hand-checked against 5-minute and 1-minute bars (entry at the proximal limit plus one tick, first-touch only, later-bar stop at the worse of open and stop plus one tick, time exit at the 15:59 1-minute close plus or minus one tick). Notes are in `AUDIT_SAMPLES_ZONES.md`. No correction.

## Best-looking official trials (still not promotable)
The only trials with profits in both periods at base costs are the three MARGINAL MNQ 5-minute payoff variants, all on the same five in-sample and three holdout zones (three in-sample fills, two holdout fills):

- **Z_MNQ_5m_IMP** (target = prior impulse extreme): IS +$110.60 (3 trades, PF 3.57, also profitable at 2× costs: +$104.20); OOS +$104.90 (2 trades, PF 4.99, 2× +$100.80). Bootstrap p = 0.256, far above 0.05/16 = 0.003125.
- **Z_MNQ_5m_R2** (2R target): IS +$14.60; OOS +$29.40; both 2× costs also positive; OOS PF 2.12. Same two holdout trades, same p = 0.256.
- **Z_MNQ_5m_R1** (1R target): IS +$10.60; OOS +$0.90; holdout turns negative at 2× costs (−$2.20). OOS PF 1.03.

A handful of large impulse-target wins can make a 3-trade and 2-trade ledger look excellent. That is not a testable edge at this sample size.

## Zones versus the random-entry control
The control entered after the same confirmations, in the same direction, with the same stop and target distances, but at a random later 1-minute time instead of waiting for the first return to the box.

Among the eight official trials that had both in-sample and holdout trades (all four MES 5-minute and all four MNQ 5-minute payoffs), **none beat the control on out-of-sample expectancy**. On MNQ 5-minute, the control's holdout expectancy was higher than the zone-return rule for every target, including IMP ($69.70 vs $52.45) and 2R ($31.03 vs $14.70). In-sample, IMP and 2R did slightly beat their controls; that did not repeat out of sample. The four MNQ 15-minute "wins versus control" are each one official winner against one control loser and have no in-sample official trades.

There is no reliable evidence that waiting for the first return to the zone is better than taking a same-geometry entry at a random later time.

## Lucky two-month windows
A rolling 40-session window "looks like mostly wins and profitable" if it has at least 10 trades, a win rate of at least 70%, and positive net P&L. **Every official trial has 0 such windows** (0 / 1,842 on MES, 0 / 1,844 on MNQ), and no window even reaches the 10-trade minimum. That share is 0%, not because the rule never has a good month, but because it almost never trades. This statistic cannot explain a friend's busy two-month stretch.

## +500% in ~40 sessions from $2,000
10,000 bootstrap paths from each official trial's OOS daily P&L, seed 20261121, fixed 1 / 2 / 3 contracts (no margin haircut; labeled as such). **P(end ≥ $12,000) was 0.0% for every trial at 1, 2, and 3 contracts. Ruin (equity < $500) was also 0.0%.** With 0–2 holdout trades in a period of about 720 sessions, almost every 40-session path is a flat $2,000 account. This frozen zone rule cannot produce a +500% two-month result at 1–3 contracts.

## Exploratory prior-session carry (cannot pass)
Unused same-day zones were allowed into the next kept session unless the overnight gap exceeded 1%. This added a few trades — notably one losing MES 15-minute in-sample fill (about −$31) and one extra MNQ 5-minute in-sample fill, which lifted Z_MNQ_5m_IMP in-sample net from +$110.60 on 3 trades to +$176.30 on 4 trades. Holdout trade counts remained 0–2. These figures are descriptive only and cannot promote a trial.

## What this does and does not say
This addendum tests one frozen, mechanical reading of a short supply/demand reel: tight ATR-scaled bases, a 2×ATR impulse, first return only, stop just beyond the far side of the box, and four pre-specified targets, on real CME MES and MNQ, regular hours, flat by the close. It does not test a discretionary drawing of zones, a looser "zone" definition, order-flow or footprint tools, or whatever "zomi/zumi" might mean if it is not this. If the friend's actual rules form many more zones, use different timeframes, or risk more than $100 to make about $40, those rules have not been tested here. Testing a looser definition after seeing this count would be a new, separately preregistered study, not a pass of this one.

The honest result of *this* test is that the frozen rule almost never triggers, the few official trades do not beat a same-geometry random entry in the holdout, and nothing is eligible for review or live use.

Next permitted action remains research only.
