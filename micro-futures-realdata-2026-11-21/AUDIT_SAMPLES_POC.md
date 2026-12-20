# Implementation Audit Samples — POC Pullback (IS, before OOS)

Verifies zero look-ahead, independent 1-minute volume profile POC match, conservative touch-through, and PB causal stop.

## POC_MES_5m_HL (5m MES HL long)
- date=2019-05-09 dir=1 leg=[13:20, 13:50) t_bos=13:45 first_watch=14:05 entry_time=15:00 exit_time=15:01 reason=stop
- poc=2865.00 (recheck=2865.00) inval=2862.50 entry=2865.25 stop=2862.25 target=2876.75 exit=2862.00 pts=-3.25 risk_usd=$15.00 RR=3.83
- checks: no_lookahead_time=True poc_match=True conservative_touch=True rr_ge_1=True risk_le_150=True pb_causal=True
                              open     high      low    close  volume
ts_event                                                             
2019-05-09 14:57:00-04:00  2869.00  2869.50  2868.25  2868.50     340
2019-05-09 14:58:00-04:00  2868.50  2868.50  2866.50  2866.50     471
2019-05-09 14:59:00-04:00  2866.50  2867.25  2865.00  2866.00     638
2019-05-09 15:00:00-04:00  2865.75  2867.25  2863.25  2863.50    1903
2019-05-09 15:01:00-04:00  2863.25  2863.50  2862.00  2862.25     680
2019-05-09 15:02:00-04:00  2862.25  2864.25  2861.75  2864.00     904
2019-05-09 15:03:00-04:00  2864.00  2865.75  2863.75  2864.75     919

## POC_MES_5m_HL (5m MES HL short)
- date=2019-06-19 dir=-1 leg=[12:25, 13:25) t_bos=13:10 first_watch=13:40 entry_time=13:51 exit_time=13:59 reason=stop
- poc=2922.00 (recheck=2922.00) inval=2923.50 entry=2921.75 stop=2923.75 target=2919.00 exit=2924.00 pts=-2.25 risk_usd=$10.00 RR=1.38
- checks: no_lookahead_time=True poc_match=True conservative_touch=True rr_ge_1=True risk_le_150=True pb_causal=True
                              open     high      low    close  volume
ts_event                                                             
2019-06-19 13:48:00-04:00  2919.75  2920.00  2919.50  2919.75      87
2019-06-19 13:49:00-04:00  2919.75  2920.25  2919.75  2920.25      94
2019-06-19 13:50:00-04:00  2920.25  2922.00  2920.00  2921.75     176
2019-06-19 13:51:00-04:00  2921.75  2923.50  2921.50  2923.00     681
2019-06-19 13:52:00-04:00  2923.25  2923.25  2922.50  2922.50     139
2019-06-19 13:53:00-04:00  2922.50  2922.50  2922.00  2922.00      41
2019-06-19 13:54:00-04:00  2922.25  2922.25  2921.50  2922.00      88

## POC_MNQ_5m_HL (5m MNQ HL long)
- date=2019-05-21 dir=1 leg=[14:10, 14:35) t_bos=14:15 first_watch=14:50 entry_time=14:51 exit_time=14:52 reason=stop
- poc=7475.00 (recheck=7475.00) inval=7471.50 entry=7475.25 stop=7471.25 target=7485.25 exit=7471.00 pts=-4.25 risk_usd=$8.00 RR=2.50
- checks: no_lookahead_time=True poc_match=True conservative_touch=True rr_ge_1=True risk_le_150=True pb_causal=True
                              open     high      low    close  volume
ts_event                                                             
2019-05-21 14:48:00-04:00  7481.50  7482.75  7481.25  7481.50      18
2019-05-21 14:49:00-04:00  7481.25  7481.25  7477.75  7478.25     104
2019-05-21 14:50:00-04:00  7478.00  7479.25  7477.50  7479.00      73
2019-05-21 14:51:00-04:00  7479.25  7480.75  7473.75  7475.75     314
2019-05-21 14:52:00-04:00  7475.50  7475.50  7471.00  7471.00     227
2019-05-21 14:53:00-04:00  7471.50  7473.00  7470.00  7472.00     202
2019-05-21 14:54:00-04:00  7471.75  7472.00  7468.00  7468.25     368

## POC_MNQ_5m_HL (5m MNQ HL short)
- date=2019-05-30 dir=-1 leg=[14:00, 14:40) t_bos=14:20 first_watch=14:55 entry_time=14:55 exit_time=15:28 reason=stop
- poc=7232.25 (recheck=7232.25) inval=7242.50 entry=7232.00 stop=7242.75 target=7209.00 exit=7243.00 pts=-11.00 risk_usd=$21.50 RR=2.14
- checks: no_lookahead_time=True poc_match=True conservative_touch=True rr_ge_1=True risk_le_150=True pb_causal=True
                              open     high      low    close  volume
ts_event                                                             
2019-05-30 14:52:00-04:00  7224.25  7225.50  7222.50  7223.25     309
2019-05-30 14:53:00-04:00  7223.25  7231.25  7223.25  7230.75    1353
2019-05-30 14:54:00-04:00  7230.75  7232.25  7229.75  7230.50     509
2019-05-30 14:55:00-04:00  7230.75  7233.75  7230.75  7233.25     415
2019-05-30 14:56:00-04:00  7234.00  7237.00  7233.00  7236.00     371
2019-05-30 14:57:00-04:00  7235.75  7236.25  7231.75  7231.75     252
2019-05-30 14:58:00-04:00  7232.25  7233.25  7231.25  7233.25     292

## POC_MES_5m_PB (5m MES PB long)
- date=2019-06-10 dir=1 leg=[11:00, 12:00) t_bos=11:10 first_watch=12:15 entry_time=12:20 exit_time=12:24 reason=stop
- poc=2900.00 (recheck=2900.00) inval=2896.50 entry=2900.25 stop=2898.00 target=2905.75 exit=2897.75 pts=-2.50 risk_usd=$11.25 RR=2.44
- checks: no_lookahead_time=True poc_match=True conservative_touch=True rr_ge_1=True risk_le_150=True pb_causal=True
                              open     high      low    close  volume
ts_event                                                             
2019-06-10 12:17:00-04:00  2901.75  2902.00  2901.25  2901.25     315
2019-06-10 12:18:00-04:00  2901.25  2901.50  2900.75  2900.75     210
2019-06-10 12:19:00-04:00  2901.00  2901.00  2900.25  2900.25     307
2019-06-10 12:20:00-04:00  2900.50  2900.50  2899.75  2900.00     263
2019-06-10 12:21:00-04:00  2900.00  2900.25  2898.50  2899.00     493
2019-06-10 12:22:00-04:00  2899.00  2900.00  2899.00  2899.50     306
2019-06-10 12:23:00-04:00  2899.25  2899.50  2898.50  2898.50     153

## POC_MES_5m_PB (5m MES PB short)
- date=2019-06-20 dir=-1 leg=[11:55, 12:20) t_bos=12:10 first_watch=12:35 entry_time=13:24 exit_time=13:24 reason=stop
- poc=2948.75 (recheck=2948.75) inval=2951.25 entry=2948.50 stop=2949.00 target=2935.75 exit=2949.25 pts=-0.75 risk_usd=$2.50 RR=25.50
- checks: no_lookahead_time=True poc_match=True conservative_touch=True rr_ge_1=True risk_le_150=True pb_causal=True
                              open     high      low    close  volume
ts_event                                                             
2019-06-20 13:21:00-04:00  2948.50  2948.75  2948.00  2948.00     207
2019-06-20 13:22:00-04:00  2948.25  2948.50  2947.50  2947.75     286
2019-06-20 13:23:00-04:00  2947.75  2948.25  2947.50  2948.25     218
2019-06-20 13:24:00-04:00  2948.25  2949.75  2948.25  2949.50     782
2019-06-20 13:25:00-04:00  2949.50  2949.75  2949.00  2949.50     531
2019-06-20 13:26:00-04:00  2949.50  2949.75  2949.25  2949.75     237
2019-06-20 13:27:00-04:00  2949.75  2950.75  2949.50  2950.00     699

## POC_MNQ_5m_PB (5m MNQ PB long)
- date=2019-06-07 dir=1 leg=[14:05, 14:25) t_bos=14:20 first_watch=14:40 entry_time=14:43 exit_time=14:45 reason=stop
- poc=7433.25 (recheck=7433.25) inval=7426.25 entry=7433.50 stop=7431.50 target=7440.50 exit=7431.25 pts=-2.25 risk_usd=$4.00 RR=3.50
- checks: no_lookahead_time=True poc_match=True conservative_touch=True rr_ge_1=True risk_le_150=True pb_causal=True
                              open     high      low    close  volume
ts_event                                                             
2019-06-07 14:40:00-04:00  7436.00  7436.75  7433.25  7435.50     255
2019-06-07 14:41:00-04:00  7435.25  7437.25  7434.75  7436.50     136
2019-06-07 14:42:00-04:00  7436.75  7437.50  7434.75  7437.25     211
2019-06-07 14:43:00-04:00  7437.00  7437.00  7432.75  7433.00     118
2019-06-07 14:44:00-04:00  7433.25  7434.75  7431.75  7433.00     279
2019-06-07 14:45:00-04:00  7433.25  7434.50  7431.25  7433.25     175
2019-06-07 14:46:00-04:00  7433.25  7434.25  7431.25  7431.50     309

## POC_MES_15m_HL (15m MES HL long)
- date=2023-12-07 dir=1 leg=[13:15, 14:30) t_bos=14:15 first_watch=15:15 entry_time=15:16 exit_time=15:55 reason=time
- poc=4590.50 (recheck=4590.50) inval=4586.25 entry=4590.75 stop=4586.00 target=4596.00 exit=4589.25 pts=-1.50 risk_usd=$23.75 RR=1.11
- checks: no_lookahead_time=True poc_match=True conservative_touch=True rr_ge_1=True risk_le_150=True pb_causal=True
                              open     high      low    close  volume
ts_event                                                             
2023-12-07 15:13:00-05:00  4588.25  4589.25  4588.25  4589.25     469
2023-12-07 15:14:00-05:00  4589.25  4590.00  4589.00  4589.75     947
2023-12-07 15:15:00-05:00  4589.75  4590.25  4589.50  4590.00    1003
2023-12-07 15:16:00-05:00  4589.75  4590.75  4589.75  4590.75    1037
2023-12-07 15:17:00-05:00  4590.50  4591.00  4590.25  4590.75     659
2023-12-07 15:18:00-05:00  4590.75  4590.75  4590.00  4590.50     530
2023-12-07 15:19:00-05:00  4590.50  4590.75  4589.75  4590.50     784

## POC_MNQ_15m_HL (15m MNQ HL short)
- date=2023-05-10 dir=-1 leg=[11:30, 13:45) t_bos=13:15 first_watch=14:30 entry_time=14:30 exit_time=14:43 reason=stop
- poc=13351.75 (recheck=13351.75) inval=13393.00 entry=13351.50 stop=13393.25 target=13262.75 exit=13393.50 pts=-42.00 risk_usd=$83.50 RR=2.13
- checks: no_lookahead_time=True poc_match=True conservative_touch=True rr_ge_1=True risk_le_150=True pb_causal=True
                               open      high       low     close  volume
ts_event                                                                 
2023-05-10 14:27:00-04:00  13356.75  13359.50  13352.00  13354.50    1666
2023-05-10 14:28:00-04:00  13354.25  13361.50  13354.00  13359.25    1775
2023-05-10 14:29:00-04:00  13359.75  13359.75  13348.00  13348.75    1599
2023-05-10 14:30:00-04:00  13349.00  13357.00  13348.25  13354.75    1895
2023-05-10 14:31:00-04:00  13353.75  13356.00  13349.50  13350.25     891
2023-05-10 14:32:00-04:00  13349.75  13357.00  13347.00  13356.25    1472
2023-05-10 14:33:00-04:00  13356.25  13357.75  13353.25  13356.00     906

## POC_MNQ_15m_PB (15m MNQ PB long)
- date=2023-06-21 dir=1 leg=[13:00, 14:45) t_bos=13:45 first_watch=15:30 entry_time=15:38 exit_time=15:38 reason=stop
- poc=15061.50 (recheck=15061.50) inval=15041.25 entry=15061.75 stop=15061.25 target=15150.00 exit=15061.00 pts=-0.75 risk_usd=$1.00 RR=176.50
- checks: no_lookahead_time=True poc_match=True conservative_touch=True rr_ge_1=True risk_le_150=True pb_causal=True
                               open      high       low     close  volume
ts_event                                                                 
2023-06-21 15:35:00-04:00  15067.25  15069.75  15061.50  15065.75    1862
2023-06-21 15:36:00-04:00  15065.75  15068.75  15062.00  15066.50    1320
2023-06-21 15:37:00-04:00  15066.00  15069.75  15062.75  15065.00    1000
2023-06-21 15:38:00-04:00  15065.25  15067.50  15057.50  15058.25    1473
2023-06-21 15:39:00-04:00  15057.75  15059.25  15044.50  15058.75    4913
2023-06-21 15:40:00-04:00  15058.50  15069.50  15053.50  15066.50    2717
2023-06-21 15:41:00-04:00  15066.50  15069.75  15063.00  15068.50    1676

