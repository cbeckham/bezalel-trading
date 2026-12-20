# Trial ledger — FB "Dumbest Scalping Strategy" (all variants, winners and losers)
Preregistration: PREREGISTRATION.md (sha256 in PREREGISTRATION.sha256, frozen 2026-11-28 17:05 PST). Status: **REJECTED** (see RESULTS.md).

| ID | Variant | Markets | Costs | Preregistered | Outcome (base costs, IS / OOS) |
|----|---------|---------|-------|---------------|-------------------------------|
| T1 | 5m, touch exit, stop-first on ambiguous 5m bars | EURUSD, SPX proxy, NDX proxy, MES, MNQ | zero/base/2x | yes (primary verdict input) | Lost money in every market and split. PF 0.32–0.83. Below the random-entry median everywhere. |
| S1 | 5m, close-through-C exit | same | zero/base/2x | yes (sensitivity) | Lost money in every market and split after costs (PF 0.42–0.89) |
| S2 | 15m, touch exit | same | zero/base/2x | yes (sensitivity) | Lost money after costs except NDX proxy OOS (PF 1.005, +$1.2k on 486 trades, i.e. noise). EURUSD PF ~0.5. |
| S3 | T1 with ambiguous 5m bars replayed on 1-minute bars (ties inside 1m still stop-first) | EURUSD, SPX proxy, NDX proxy | zero/base/2x | **NO — post-hoc**, added after T1 showed ~18% of trades stopped on the fill bar under the conservative rule. That rule only penalises the strategy, not the random control. | Lost money after costs in every market and split (PF 0.35–0.90). Gross (zero-cost) edge ≈ 0: EURUSD +0.14 pip/trade, SPX +0.03 pt, NDX −0.03 pt. Roughly level with random entries. |

## Errata / implementation notes
- E1 (before any results): HistData timezone convention corrected (see DATA_CHECKS.md). Processed bars were rebuilt, and the manifest hashes are the rebuilt ones.
- E2 (S3 only): the first S3 run mixed datetime units (s vs ns) when mapping 5m bars to 1m bars, so it replayed the wrong minutes. Its output was discarded, the bug was fixed (`as_unit('ns')`, plus an assert), and S3 was rerun. The current `metrics_S3_M1resolved.csv` is from the fixed run.
- prep_data.py was accidentally re-executed once on import. The outputs were byte-identical (manifest sha256 re-verified).
