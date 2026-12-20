# VIX panic-buy backtest

Post: https://x.com/MrMikeInvesting/status/2118138990662688996 (2026-11-04 ~4:31 PM PT)
Text truncated at 280 chars; chart sell zone ~14-15.
**Interpretation, not author's exact algorithm. Big-money flow claim NOT tested.**

## Common window
1993-01-29 → 2026-11-04 (cutoff excludes incomplete Nov 5; VIX Nov5≈28.18 known but unused)

## Execution
VIX close signal (after SPY cash close) → next regular SPY open.
Costs 10 bps one-way (25 bps sensitivity). Pretax. Idle cash = IRX/SHV/BIL proxy, not 6%.
Flat 6% is hypothetical constant APY counterfactual only.

## Primary rule (latched)
- Flat → VIX close ≥25: target 50% SPY; ≥45: 100% SPY
- Long until VIX close ≤15 → flat
- Jump from <25 to >45 same day → 100% (no upper cap on entry)

## Caveats
- VIX methodology changes (esp. ~2003)
- VIX not tradable here (no VIXY/UVXY)
- Fractionals assumed; settlement not modeled
- Chronological early/late split = retrospective sanity, not true OOS
