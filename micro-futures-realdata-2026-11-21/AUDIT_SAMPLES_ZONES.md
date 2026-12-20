# Implementation audit samples — zone addendum (IS)

Checked after IS results were written and before OOS was treated as final.

## Z_MES_15m_T40
No IS trades.

## Z_MES_5m_T40 IS trade #1
dir=-1 entry=3228.5 exit=3226.5 pts=2.0 usd_gross_slip=10.0 reason=time entry_time=2019-12-23 14:02:00-05:00 exit_time=2019-12-23 15:59:00-05:00 confirm_time=2019-12-23 13:40:00-05:00 proximal=3228.75 distal=3229.0 stop=3229.25 target=3220.5 risk_usd=3.75
### 5m bars around confirmation
                              open     high      low    close  volume
ts_event                                                             
2019-12-23 13:00:00-05:00  3227.75  3228.50  3227.75  3228.25     289
2019-12-23 13:05:00-05:00  3228.25  3228.50  3228.00  3228.25     143
2019-12-23 13:10:00-05:00  3228.25  3228.75  3228.00  3228.50     300
2019-12-23 13:15:00-05:00  3228.75  3229.00  3228.25  3228.75     293
2019-12-23 13:20:00-05:00  3228.75  3229.00  3228.75  3229.00     421
2019-12-23 13:25:00-05:00  3229.00  3229.00  3228.75  3228.75      46
2019-12-23 13:30:00-05:00  3228.75  3228.75  3228.25  3228.25     315
2019-12-23 13:35:00-05:00  3228.25  3228.25  3227.75  3227.75     278
2019-12-23 13:40:00-05:00  3228.00  3228.00  3227.00  3227.25     345
2019-12-23 13:45:00-05:00  3227.25  3227.75  3227.00  3227.25     468
2019-12-23 13:50:00-05:00  3227.25  3227.75  3227.25  3227.75     186
2019-12-23 13:55:00-05:00  3227.50  3228.25  3227.50  3227.75     371
2019-12-23 14:00:00-05:00  3228.00  3228.75  3228.00  3228.75    1005
### 1m bars around entry
                              open     high      low    close  volume
ts_event                                                             
2019-12-23 13:57:00-05:00  3227.75  3228.00  3227.75  3227.75     164
2019-12-23 13:58:00-05:00  3227.75  3228.25  3227.75  3228.00     145
2019-12-23 13:59:00-05:00  3228.00  3228.00  3227.75  3227.75       8
2019-12-23 14:00:00-05:00  3228.00  3228.00  3228.00  3228.00     193
2019-12-23 14:01:00-05:00  3228.00  3228.25  3228.00  3228.25     151
2019-12-23 14:02:00-05:00  3228.25  3228.75  3228.25  3228.50     381
2019-12-23 14:03:00-05:00  3228.50  3228.75  3228.50  3228.50     195
2019-12-23 14:04:00-05:00  3228.25  3228.75  3228.25  3228.75      85
2019-12-23 14:05:00-05:00  3228.50  3228.75  3228.50  3228.50      65
2019-12-23 14:06:00-05:00  3228.50  3228.50  3228.25  3228.25      31
2019-12-23 14:07:00-05:00  3228.50  3228.75  3228.50  3228.50      49
2019-12-23 14:08:00-05:00  3228.50  3228.50  3228.50  3228.50      43
2019-12-23 14:09:00-05:00  3228.50  3228.50  3228.50  3228.50      24
2019-12-23 14:10:00-05:00  3228.75  3228.75  3228.50  3228.50      17
Check: planned entry proximal+1 tick = 3228.5; recorded entry 3228.5; match=True.

## Z_MES_5m_T40 IS trade #2 (second of two; added in the post-IS audit)

dir=-1 entry=4779.0 exit=4782.75 pts=-3.75 usd_gross_slip=-18.75 reason=stop entry_time=2023-12-21 15:20:00-05:00 exit_time=2023-12-21 15:27:00-05:00 confirm_time=2023-12-21 12:00:00-05:00 proximal=4779.25 distal=4782.25 stop=4782.50 target=4771.0 risk_usd=17.50

Base is the 11:40–11:45 bars (width 3.00 ≤ 0.8×ATR 5.01; each bar range 2.75 ≤ 0.5×ATR 3.13). Impulse is the next three 5-minute bars; close displacement 15.75 ≥ 2×ATR 12.54, all three bars have close < open, body ratio ≥ 0.50, and close at or below the base low. First watch 12:05. No 1-minute bar from 12:05 through 15:19 traded at or through 4779.25. The 15:20 bar high is 4779.50 (first touch); entry 4779.25 − 0.25 = 4779.0. The 15:27 bar high is 4782.50, exactly the stop; open 4780.50 is below the stop, so the later-bar fill is max(open, stop) + 1 tick = 4782.75. The target was not traded. Matches the engine.

## Z_MNQ_5m_T40 IS trade #2 (2023-01-04 long, target)

dir=+1 entry=10984.0 exit=11004.0 pts=20.0 usd_gross_slip=40.0 reason=target entry_time=2023-01-04 13:02:00-05:00 exit_time=2023-01-04 13:10:00-05:00 confirm_time=2023-01-04 11:35:00-05:00 proximal=10983.75 distal=10969.50 stop=10969.25 target=11004.0 risk_usd=29.50

Base is the 11:15–11:20 bars (width 14.25 ≤ 0.8×ATR 24.67). Impulse is the next three 5-minute bars; close displacement 73.25 ≥ 2×ATR 61.67, with strong bullish bodies and closes at or above the base high. First watch 11:40. No earlier 1-minute low traded at or through 10983.75. The 13:02 bar low is 10976.25 (first touch, still above the stop 10969.25); entry 10983.75 + 0.25 = 10984. The 13:10 bar high is exactly 11004, the $40 target, and its low stays above the stop. Target fills at 11004. Matches the engine.

## Time-exit check (Z_MES_5m_T40 IS trade #1)

The 2019-12-23 15:59 1-minute close is 3226.25. Short time-exit is close + 1 tick = 3226.50, which matches the recorded exit. Entry 3228.50 = proximal 3228.75 − 1 tick also matches. This was a pre-holiday session with ATR compressed to 0.74, so the 2×ATR impulse is only about 1.5 points; the rule still applies as frozen.

## Untradeable 15-minute confirmation

The only MES 15m in-sample zone confirms at 2022-06-24 15:45, so the first 1-minute watch bar would start at 16:00, which is outside RTH. The addendum says such zones expire unused. That is why all four MES/MNQ 15-minute in-sample official trials have zero trades despite one zone forming on each symbol.

## Implementation conclusion

No correction. Fills, first-touch, stop-first, later-bar stop convention, time exit, and zone geometry match the frozen addendum. The very small zone count is a consequence of requiring a 2×ATR close displacement in 1–3 bars after a tight base, not a coding error. Parameters were not changed after viewing these in-sample trades.
