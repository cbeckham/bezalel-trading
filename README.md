# Bezalel Trading

Public archive of quantitative trading strategy backtests: preregistrations, specs, data fetchers, backtest engines, trade logs and results.

Everything here is **research only**. Nothing in this repository is investment advice, and past backtest results do not predict future returns. Most studies below ended in a REJECT verdict; they are published so the methods and results can be checked and reproduced.

## Projects

| Folder | Strategy / question | Asset & timeframe | Verdict (short) |
|---|---|---|---|
| [`strategies-batch1-2026-10-16`](strategies-batch1-2026-10-16/) | Six systematic ETF strategies (real-yield switch, vol-targeted QQQ, XLK trend, sector momentum, XLF rate tilt, dual momentum) | US sector/index ETFs, daily, 2004–2026 | Nothing statistically significant; S1 (real-yield switch) is the only rule beating SPY on Sharpe in IS, OOS and walk-forward. Paper-track only. |
| [`strategy-survey-options-sector-2026-10-24`](strategy-survey-options-sector-2026-10-24/) | Survey of trend, momentum, RSI(2), sector, crypto-range and defined-risk options strategies for a small (~$1k) account | ETFs, BTC/ETH, CBOE option indexes, daily, 2010/2018–2026 | No strategy approaches the surveyed income target; buy-and-hold led most sector rows. |
| [`income-ladder-backtest`](income-ladder-backtest/) | Income ladder: dividend ETFs plus modeled option-income / put-spread overlays, with variants | SPY, SCHD, DVY, VIX, CBOE PUT/BXM indexes, 2005–2026 | See `summary.csv` / `r3_results.json`; overlays show deep drawdowns (about −50%) in the base case. |
| [`bear-market-2026-11-05`](bear-market-2026-11-05/) | Bear-market defenses: trend core, 200-day filters, SH hedges, monthly SPY/IEF/cash rotation vs cash proxies | SPY, QQQ, sectors, SH, IEF, T-bill ETFs, daily, 2008–2026 | v1 and audited v2 results in `results/` and `results_v2/`. |
| [`crossover-monitor-2026-11-05`](crossover-monitor-2026-11-05/) | Moving-average crossover rules (20/50, 50/200, price vs 200-day) and crossover event studies | SPY, QQQ daily, 1993/1999–2026 | Buy-and-hold led on SPY; crossover variants mostly cut drawdown at the cost of return. |
| [`mike-investing-2026-11-05`](mike-investing-2026-11-05/) | Quantitative tests of publicly posted trading rules/calls from a social-media investing account (VIX panic buys, fear/greed, overnight, ATH ladders, etc.) | SPY, single stocks, daily | Most rules failed to beat simple benchmarks or failed after costs. See `quant/results_final/`. |
| [`vix-panic-2026-11-05`](vix-panic-2026-11-05/) | VIX panic-buy rules (buy when VIX ≥ 25/30/45, exit on VIX decline) | SPY, VIX, daily | See `results/` and audited `results_v2/`. |
| [`bottom-timing-2026-11-23`](bottom-timing-2026-11-23/) | Post-correction bottom-timing / staged cash deployment vs immediate deployment and DCA | SPY, VTI, VIX, daily | **REJECT**: timing rules did not improve expected return over deploying immediately. |
| [`micro-futures-proxy-2026-11-21`](micro-futures-proxy-2026-11-21/) | Intraday micro-futures day-trading rules (opening range, VWAP/value area, spreads) on index-CFD proxies | MES/MNQ proxies (Dukascopy, Yahoo), 5-minute, 2023–2026 | **REJECT, all rules.** |
| [`micro-futures-realdata-2026-11-21`](micro-futures-realdata-2026-11-21/) | Re-test of intraday micro-futures rules on real CME data, with many preregistered addenda (ORB+FVG, zones, fibs, overnight high/low, POC, volume filters) | MES/MNQ, 1/2/5/15-minute | **REJECT, all rules**; one MNQ opening-range trial MARGINAL. |
| [`rsi2-ira-2026-11-24`](rsi2-ira-2026-11-24/) | Connors RSI(2) mean reversion on SPY in a tax-advantaged (IRA) account, vs buy-and-hold and a monthly 200-day filter | SPY daily, 1993–2026 | **REJECT**: lagged both benchmarks out of sample. |
| [`fb-scalping-strategy-2026-11-28`](fb-scalping-strategy-2026-11-28/) | 10-year test of a social-media "EMA channel" scalping strategy | EURUSD, SPX/NDX proxies, MES/MNQ, 5/15-minute | **REJECT**: lost money after realistic costs in every market. |
| [`hmm-spy-2026-11-30`](hmm-spy-2026-11-30/) | Walk-forward Hidden Markov Model regime rule vs monthly 200-day filter | SPY daily, 1993–2026 | **REJECT**: OOS Sharpe not distinguishable from random switching (Gate B). |
| [`micro-futures-trend-daily-2026-12-01`](micro-futures-trend-daily-2026-12-01/) | Daily trend-following on futures with an account-size sweep | ES, NQ, RTY, 6E, GC, CL daily, 2010–2026 | **REJECTED**, all variants at every account size. |
| [`davidd-7-indicator-btc-2026-12-20`](davidd-7-indicator-btc-2026-12-20/) | Seven-indicator trend stack (McGinley, ADX, Supertrend, RSI, BB-width, ATR stop, Donchian exit) | BTC-USD daily (2018–2026) and 4-hour (2021–2026) | **RESEARCH ONLY**: profitable after base costs but trailed a plain 20/100-day SMA rule; fragile to costs and to removing top trades. |

## Layout of a project

Typical files: `PREREGISTRATION.md` (rules and pass/fail gates frozen before results), `TRIAL_LEDGER.md` (every trial run), `RESULTS.md` / `REPORT.md` (verdict and tables), `DATA_MANIFEST.*` (data sources and checksums), `*.py` (fetch, engine, backtest, audit scripts), `data/` (inputs where redistributable), `results/` or `outputs/` (metrics, equity curves, trade logs).

## Reproducing

```bash
python -m venv .venv && . .venv/bin/activate
pip install numpy pandas scipy matplotlib requests yfinance databento hmmlearn scikit-learn pytest
```

Most scripts expect to be run **from the repository root** (paths are relative to it), e.g.

```bash
python bottom-timing-2026-11-23/backtest_bottom_timing.py
cd davidd-7-indicator-btc-2026-12-20 && python fetch.py && python backtest.py && python audit.py
```

Each project's own README/RESULTS file describes its exact commands.

### Data

- **Public data included:** Yahoo Finance, FRED, CBOE, Coinbase public candles and similar free sources are included where reasonably sized.
- **Paid Databento data is NOT included** (raw `.dbn.zst` files and Databento-derived processed bars/parquet), because it is licensed. The download/quote scripts are included. To reproduce those studies, create your own Databento account and set your key in the environment:

  ```bash
  export DATABENTO_KEY="your-key"   # never commit keys
  python micro-futures-realdata-2026-11-21/download_data.py
  python micro-futures-trend-daily-2026-12-01/download.py
  ```

  Then run the project's `prep_*.py` scripts to rebuild `data/processed/`.
- **Large free data not included:** Dukascopy monthly index-CFD files and processed 5-minute proxy bars (`micro-futures-proxy-2026-11-21`), HistData.com M1 archives and processed bars (`fb-scalping-strategy-2026-11-28`), and the Coinbase 1-hour BTC file (`davidd-7-indicator-btc-2026-12-20`). Fetch scripts are included (`fetch_dukascopy.js`, `fetch_histdata.py`, `fetch.py`).
- **Omitted derived outputs:** per-trade logs of the real-data micro-futures study (`trades/`, ~100 MB) and regenerable daily equity-path CSVs of the RSI(2) study are omitted for size; the scripts regenerate them.
- **Binary artifacts** (PNG charts, pickle/npz caches) are not included; chart scripts regenerate charts where present.

See [DATA_AND_LICENSE.md](DATA_AND_LICENSE.md) for details.

## Privacy and sanitization notes

Personal information (account identifiers, balances, names and local machine paths) was removed or generalized before publication. API-key file paths were replaced with an environment variable. Because some preregistration documents were lightly edited for this, the stored `*.sha256` files record the hashes of the original, unpublished documents and will not match the published copies.
