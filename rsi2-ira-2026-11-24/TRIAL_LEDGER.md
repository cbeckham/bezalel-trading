# Trial ledger — RSI(2) tax-advantaged IRA study, 2026-11-24

Preregistration SHA-256: `19774b89c638527cd7c45321461825f3f162c3fbf128541b5740e89310e28a81`

Every configuration that was run is listed. None were dropped. Only the primary rule can pass the gates. Sensitivities were logged for robustness and cannot be selected.

| Config | Role | Full trades | OOS CAGR | OOS Sharpe | OOS max DD | Notes |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| BH | Benchmark | 0 | 14.28% | 0.77 | −33.7% | Independent one-liner matched to machine precision |
| MONTHLY_200 | Benchmark (baseline monthly 200-day rule) | 21 | 9.49% | 0.65 | −24.2% | Month-end 200-day, next-day application |
| RSI2_p10_sma5_close_2bp | **Primary** | 268 | 5.90% | 0.68 | −8.1% | Failed gates A, B, C, D |
| RSI2_p5_sma5_close_2bp | Sensitivity (grid) | 130 | 4.31% | 0.52 | −8.1% | Did not beat BH Sharpe OOS |
| RSI2_p5_rsi70_close_2bp | Sensitivity (grid) | 126 | 4.28% | 0.46 | −8.1% | Did not beat BH Sharpe OOS |
| RSI2_p10_rsi70_close_2bp | Sensitivity (grid) | 254 | 6.05% | 0.63 | −8.1% | Did not beat BH Sharpe OOS |
| RSI2_p15_sma5_close_2bp | Sensitivity (grid) | 394 | 6.81% | 0.71 | −11.2% | Did not beat BH Sharpe OOS |
| RSI2_p15_rsi70_close_2bp | Sensitivity (grid) | 366 | 7.35% | 0.71 | −11.2% | Highest grid CAGR; still far below BH; not selectable |
| RSI2_p10_sma5_nextopen_2bp | Sensitivity (fill) | 268 | 4.81% | 0.50 | −8.8% | Weaker than close fills |
| RSI2_p10_sma5_close_4bp | Sensitivity (2× cost) | 268 | 5.54% | 0.62 | −8.8% | Failed cost-stress vs monthly 200 CAGR |
| RSI2_p10_sma5_close_2bp_rawsignals | Sensitivity (signal series) | 264 | 6.02% | 0.70 | −8.2% | Immaterial difference vs adjusted signals |
| COMBO_monthly_gate_rsi2 | Optional combo | 298 | 6.39% | 0.66 | −15.2% | Not selectable; primary failed |

No other RSI periods, SMA lengths, stops, tickers, or holding-period caps were tested.

**Verdict recorded:** REJECTED. Next permitted action: leave the baseline monthly 200-day rule unchanged.
