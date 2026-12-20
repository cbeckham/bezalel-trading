# Data checks

- EURUSD_5min: bars/year {2016: 6112, 2017: 74483, 2018: 74707, 2019: 74544, 2020: 74744, 2021: 74611, 2022: 74860, 2023: 64857, 2024: 74888, 2025: 74663, 2026: 64962}; OHLC-inconsistent bars 0; doji share 0.030
-   5m bars built from <5 M1 bars: 1.478%
- SPX_5min_rth: bars/year {2016: 1628, 2017: 19346, 2018: 19734, 2019: 19807, 2020: 19832, 2021: 19833, 2022: 19837, 2023: 15347, 2024: 19770, 2025: 19690, 2026: 17325}; OHLC-inconsistent bars 0; doji share 0.025
-   5m bars built from <5 M1 bars: 4.427%
- NDX_5min_rth: bars/year {2016: 1638, 2017: 19411, 2018: 19736, 2019: 19814, 2020: 19833, 2021: 19833, 2022: 19838, 2023: 15406, 2024: 19713, 2025: 19690, 2026: 17321}; OHLC-inconsistent bars 0; doji share 0.005
-   5m bars built from <5 M1 bars: 0.128%
- MES_5min_rth: bars/year {2019: 12792, 2020: 19417, 2021: 19578, 2022: 19500, 2023: 19344, 2024: 19422, 2025: 19188, 2026: 17472}; OHLC-inconsistent bars 0; doji share 0.041
- MNQ_5min_rth: bars/year {2019: 12792, 2020: 19495, 2021: 19578, 2022: 19500, 2023: 19344, 2024: 19422, 2025: 19266, 2026: 17472}; OHLC-inconsistent bars 0; doji share 0.009
- SPX_5min_rth vs MES_5min_rth: overlap bars 141909, corr of 5m returns 0.9975, median |basis| pts 9.70
- NDX_5min_rth vs MNQ_5min_rth: overlap bars 142079, corr of 5m returns 0.9942, median |basis| pts 29.29

## Timezone finding (fixed before any strategy result was produced)
HistData.com says its stamps are "EST without DST". Checked against cached Databento MES 5m: correlation of 5m changes was 0.998 in winter but ~0.03 from April to October. Months in late March / late October failed under a US-DST reading too. The stamps follow **UTC-5 shifted by EUROPEAN DST** (Europe/London local minus 5h). After fixing that in prep_data.py, SPX proxy vs MES 5m change correlation = 0.9975 (NDX vs MNQ 0.9942), and the worst month was 0.98+. The same convention is assumed for EURUSD. FX trades 24h with no session filter, so a one-hour error there would only move year/split boundaries.

## Coverage gaps (material, disclosed)
- HistData M1 is missing a large share of bars in **Feb–Jul 2023** for every pair: SPX RTH 5m bars ran about 800–890/month in Mar–Jul 2023, vs a ~1,640 median. EURUSD ran about 4,000–4,700, vs a ~6,300 median. The EMAs bridge those gaps. This falls in-sample.
- The free HistData files end on **2026-11-13** (the Nov 2026 file is partial). The window is **2016-12-01 → 2026-11-13**, not to Nov 28.
- Real futures (MES/MNQ, cached Databento, $0 new spend) cover only **2019-05-06 → 2026-11-20**. Micro contracts launched in May 2019. That is about 7.5 years, not 10.
- Dukascopy (the other free source) refused access from this box today (HTTP 429/403), so it could not cross-check EURUSD.
