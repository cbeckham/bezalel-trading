# Bear-market strategy backtests (2026-11-05)

Research only. No live trades or routine/strategy activation.

## Reproduce
```bash
cd bear-market-2026-11-05
# raw/*.csv already downloaded; re-download by re-running the download block if needed
python3 backtest_bear_strategies.py
# then fair-comparison postprocess was run inline in session (CHAT_summary_*.csv)
```

## Key outputs
- `results/CHAT_summary_FULL_fairflat6.csv` — primary chat table (same-start flat6)
- `results/CHAT_summary_SEGMENTS_fairflat6.csv` — GFC/COVID/2022/2023-24/FULL
- `results/equity_*.csv`, `results/trades_*.csv` — 10 bps primary
- `results/cost_sensitivity_FULL.csv` — 5/10/25 bps
- `results/METHODOLOGY.md`, `results/SOURCES.json`, `results/methodology.json`
- `raw/*.csv` — Yahoo OHLC downloads + `raw/download_meta.json`

## History
- Cutoff: **2026-11-04** (Nov 5 excluded as potentially incomplete session bar)
- Cash-era start: 2007-06-01; signal strategies warmup to ~2007-11 / 2008-01
- SH actual from 2006-06-21 (no synthetic inverse multi-day returns)
