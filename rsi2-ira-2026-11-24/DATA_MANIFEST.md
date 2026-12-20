# Data manifest — RSI(2) tax-advantaged IRA study

- Download timestamp (UTC): 2026-11-25T01:16:56Z
- Preregistration SHA-256 (frozen and verified): `19774b89c638527cd7c45321461825f3f162c3fbf128541b5740e89310e28a81`
- Common window: 1993-11-11 to 2026-11-24 (8315 trading days)
- Yahoo SPY chart SHA-256: `7d3e5e9fb42d5d77389244e3aafc5d83f1e1b92b6a6cf5ad973dea831627ca0d`
- Yahoo IRX chart SHA-256: `85c8f701101e51104848c39045568193ab75e71b85874719ec5158dabb34f994`
- Yahoo SGOV chart SHA-256: `4b7ee011c177ab23b316031e0e0d14a536e7bc9c9cc7a2bab4cf81562d85aeff`
- SPY first/last (from notes): 1993-01-29 to 2026-11-24, raw rows 8514
- Splits: none in Yahoo events
- Dividends: 136, last 2026-09-18 amount 1.889
- Last-bar patch: {'date': '2026-11-24', 'close_used': 718.78, 'source': 'Yahoo chart meta.regularMarketPrice; chart timeseries close was null. Corroborated by a contemporaneous market brief (SPY 718.78 vs Mon 722.29).'}
- Windows: {'full': ['1993-11-11', '2026-11-24'], 'is': ['1993-11-11', '2012-12-31'], 'oos': ['2013-01-01', '2026-11-24'], 'last5': ['2021-11-24', '2026-11-24']}

See `data/DATA_MANIFEST.json` for corroboration details (desk SPY overlap, IRX vs FRED, SGOV vs IRX, ex-dividend check, stress-day prices).
