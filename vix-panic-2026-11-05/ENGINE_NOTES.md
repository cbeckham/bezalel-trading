# Reusable engine notes (for later Mike Investing batch)

## What this folder owns
- `raw/SPY.csv`, `VIX.csv`, `BIL.csv`, `SHV.csv`, `IRX.csv`, `QQQ.csv` — Yahoo daily through research pull
- `backtest_vix_panic.py` — SPY total-return adj OHLC, VIX close→next SPY open, cash proxy IRX→SHV→BIL
- `results/` — equities, trades, event study, summaries
- Cutoff **2026-11-04** (exclude partial Nov 5). VIX Nov 5 close ≈28.18 known but unused.

## Patterns to reuse
1. Signal at close, fill next regular open (no same-bar gap capture).
2. Trade only on **regime weight change**, not daily drift top-ups.
3. One-way bps costs on traded notional; pretax.
4. Idle cash = historical T-bill proxy; flat 6% is separate hypothetical series.
5. Common calendar assert across strategies.
6. Event study: first cross + cooldown (63) for non-overlap; report n, median, worst, baseline.
7. Segments rescaled to $930.66; no CAGR if window <~1y.
8. Chronological early/late = retrospective sanity, **not** true OOS.

## Do not claim
- Author's exact algorithm (post truncated; chart-interpreted sell 14–15)
- "Big money is buying" (not inferable from VIX)
- True prospective out-of-sample edge


## v2 corrections (2026-11-05)
- **Primary = severity latch** (`results_v2/`, `backtest_vix_panic_v2.py`): panic 100% holds until VIX<=exit.
- Dynamic resize moved to explicit `V_dynamic_resize_*` variant.
- VIX from official CBOE CSV (not Yahoo-as-primary).
- Event study: `independent_cd_ge_horizon` vs `overlapping_descriptive_cd63` labeled separately; rolling baseline + phase sensitivity.
