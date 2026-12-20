# VIX panic audit

## Post
https://x.com/MrMikeInvesting/status/2118138990662688996
Created 2026-11-05T00:31:03Z ≈ Nov 4 4:31 PM PT.
API text 280 chars; `note_tweet` absent. Chart `post-chart.jpg`: buy≈28–30 / extreme≈54; sell≈14–15.

## Data QA
- SPY/VIX OHLC violations: 0
- Nov 4 SPY raw close 766.81; VIX 16.61
- Cutoff 2026-11-04; Nov 5 excluded
- Adjusted SPY via AdjClose/Close; VIX Close (no dividends)
- Common window 1993-01-29 → 2026-11-04 for all series in this test

## Execution QA
- First primary buy fill equals that day's adjusted SPY open
- Regime-only trades after fix (72 vs 3644 drift trades)
- Stop/TP N/A (VIX-level exits, not price stops)

## Result integrity
- Primary loses to SPY buy&hold and to hypothetical 6% over full sample
- Event study VIX≥25 12m median slightly **below** unconditional baseline; VIX≥45 looks better but n=8
- Crash paths: GFC primary max DD ≈−41% while invested
