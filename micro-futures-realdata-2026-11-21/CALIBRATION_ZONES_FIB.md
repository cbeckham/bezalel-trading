# IS-only frequency calibration — loose zones + Fibonacci

Written after `PREREG_ADDENDUM_ZONES_FIB.md` was hashed and before any official or exploratory trial P&L was computed.
Prereg sha256: `ccb4c16112ad8004d00f19a8b61ab5c8b941e751c610fdde7f1f1839fbbde54b` (verified unchanged).
Period: IS only (2019-05-06 through 2023-12-29). OOS data were not used, even for counts.
This note reports setup and first-touch counts only. No win rate, average win or loss, net P&L, or profit factor was computed during calibration.
Cached processed bars only. Databento was not imported. New spend: $0.

## Candidates (adjacency 0.25 × ATR unless noted)

Weekly rates are first touches / (IS sessions / 5). `r` is the mean of MES 5-minute and MNQ 5-minute F618 weekly first-touch rates.

| ID | k | M | r (5m F618) | r GP (5m) | r F618 (15m) | MES 5m F618 wk / n | MNQ 5m F618 wk / n | MES 15m F618 wk / n | MNQ 15m F618 wk / n |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 2 | 1.5 | 36.609 | 35.136 | 6.447 | 37.014 / 8602 | 36.204 / 8421 | 6.579 / 1529 | 6.316 / 1469 |
| 2 | 3 | 1.5 | 26.155 | 24.886 | 3.813 | 26.454 / 6148 | 25.856 / 6014 | 3.959 / 920 | 3.667 / 853 |
| 3 | 2 | 2.0 | 25.446 | 23.973 | 3.923 | 25.762 / 5987 | 25.129 / 5845 | 4.071 / 946 | 3.775 / 878 |
| 4 | 2 | 1.25 | 41.056 | 39.583 | 7.714 | 41.48 / 9640 | 40.632 / 9451 | 7.861 / 1827 | 7.567 / 1760 |
| 5 | 3 | 2.0 | 20.561 | 19.293 | 2.54 | 20.83 / 4841 | 20.292 / 4720 | 2.629 / 611 | 2.451 / 570 |

## Choice

- Chosen fractal half-width `k` = **3**
- Chosen impulse multiple `M` = **2.0**
- Chosen adjacency = **0.25 × ATR**
- 5-minute mean F618 weekly first-touch rate `r` = 20.561
- Decision rule: candidate 1 r=36.609 > 8, and every candidate still has r>8; chose candidate 5 (k=3, M=2.0) with the smallest r=20.561
- Adjacency rule: 5m mean GP weekly rate 19.293 is > 90% of F618 rate 20.561; keep 0.25 × ATR and disclose that confluence is a weak filter

The same `(k, M, adjacency)` is used for both symbols and both timeframes, as preregistered.
No candidate landed inside the 2–8 target band on 5-minute F618 first-touch frequency. Even the tightest frozen candidate (k=3, M=2.0) is about 20.6 first touches per week per symbol on 5-minute charts, before the one-position-at-a-time cap, so official 5-minute trade counts should still be high. 15-minute F618 frequency at the chosen parameters is about 2.5 per week, inside the target band. GP first-touch counts are nearly the same as F618 (confluence is a weak filter at 0.25×ATR); that is disclosed, not retuned.
Official trials may now be computed with these frozen structural values. They may not be changed after official IS P&L is viewed.

## Full cell counts for the chosen candidate

| Cell | Sessions | Impulses | F50 touches (wk) | F618 touches (wk) | GP touches (wk) |
|---|---|---|---|---|---|
| MES_5m | 1162 | 8718 | 5121 (22.035) | 4841 (20.83) | 4525 (19.471) |
| MNQ_5m | 1163 | 8535 | 5020 (21.582) | 4720 (20.292) | 4446 (19.114) |
| MES_15m | 1162 | 1402 | 701 (3.016) | 611 (2.629) | 594 (2.556) |
| MNQ_15m | 1163 | 1371 | 660 (2.837) | 570 (2.451) | 560 (2.408) |
