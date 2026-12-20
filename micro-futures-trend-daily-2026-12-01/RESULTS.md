# RESULTS — Daily micro-futures trend following (55/20 Donchian + 3×ATR stop)

Run: 2026-12-01, ~20:10 PT. Preregistration: `PREREG.md` (v1.0 hash `8281922026ac…`, final v1.2 with pre-results
clarifications C1–C6, sha256 `81b01f6595d4…`). Research only: no accounts, orders, or rule changes.
Authorized by the researcher:  ("Run it.") and  (account-size sweep).

## Verdict: REJECTED (all 4 variants, at every account size)

- **No variant passed the in-sample gate at any size.** The key failure is the random-entry control. Across
  2010–2023, random entries with the same count, direction, holding times and sizing earned about as much
  as the breakout rule. The best IS random p was 0.12 (LS_F at $50k); the preregistered bar was < 0.0125.
- **Returns are tiny even where positive.** 0.5% risk over a 3×ATR(20) stop makes positions very small.
  Primary LS_F excess CAGR was 0.5–1.5% at $50k–$1M, with margin use averaging 0.2–1.9% of equity.
  Adding T-bill interest on idle cash (hypothetical) gives 4.7–5.7% OOS. T-bills alone were 4.3%,
  SPY with the 200-day rule 13.0%, and buy-and-hold MES 11.6% excess / 16.6% with T-bills.
- **Small accounts can't trade it at all.** Every signal rounds down to 0 contracts at $5k–$25k, and at
  $35k only 1 IS trade was possible. At today's volatility, one contract carries $900–$3,300 of stop risk
  (OOS median: MES $1,180, MNQ $2,314, MGC $1,578). That is far above the $250 risk budget a $50k
  account has at 0.5%.

### Minimum account size , stated plainly
- **Break-even minimum (OOS net P&L > 0 at that size and every larger swept size):** $50k for LS_F and
  LS_noF, $100k for LO_F and LO_noF. "Profitable" here means only a few hundred to a few thousand dollars
  over 2.9 years, less than T-bills on the same cash. In the exploratory $250k run, all three variants
  except LO_noF lost money OOS (LO_noF made +$123), so this "break-even" does not hold up as sizes grow.
- **Robust minimum (IS > 0, OOS > 0, OOS random p < 0.10, OOS > 0 at 2× costs, margin ≤ 50%, at that size
  and all larger swept sizes):** the mechanical answer is $100k for LS_F, LS_noF and LO_noF, and none for
  LO_F. **This is not a real robust minimum.** $100k is the largest preregistered size, so the "all larger
  sizes" condition is empty. The pass rests on 17 OOS trades. The exploratory $250k, $500k and $1M runs
  all fail the random test (OOS p 0.46–0.90), and the IS gate fails everywhere.
- **Bottom line: no account size makes this system validated-profitable.** A larger account removes the
  round-down problem, but it does not create an edge over random entries.

## Data
- Databento GLBX.MDP3 ohlcv-1d, parent symbology (ES, NQ, RTY, GC, CL, 6E .FUT), 2010-06-07..2026-11-30
  (RTY from 2017-07). Outrights only. Sunday Globex bars merged into Monday (C6). Signals come from
  full-size parent prices; P&L uses micro point values (MES 5, MNQ 2, M2K 5, MGC 10, MCL 100, M6E 12,500).
  This is a proxy: micro fills are assumed equal to parent prices.
- Rolls: by volume shift, or 5 trading days before the last trade, plus a GC first-notice guard.
  ES 66, NQ 66, RTY 37, 6E 65, GC 100, CL 198 rolls. No forward-filled days. Log: `data/processed/roll_log.json`.
- Corroboration (`results/corroboration.csv`): Databento UTC-day closes vs Yahoo front-month closes,
  last 4 sessions. ES, CL and 6E are within 0.5%. GC is 0.4–1.9% off: Yahoo's GC=F was still the Dec
  contract while we hold Feb (contango), and the close times differ. Representative, not exhaustive.
- SPY and ^IRX reuse the 2026-11-30 Yahoo snapshot from `research/hmm-spy-2026-11-30`. ^IRX is a
  fallback for DTB3 and labeled hypothetical.

## Primary variant LS_F (long/short, 200-day filter) — account-size sweep
### Out-of-sample 2024-01-01 → 2026-11-30
| Start equity | Net P&L | Net P&L @2x costs | CAGR (excess) | CAGR +T-bill (hyp.) | Max DD | Sharpe | PF | Trades / signals | Skipped: 0 contracts | Markets held avg / max | Margin/equity avg / peak | Random median P&L | Random p |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| $5,000 | 0 | 0 | 0.00% | 4.23% | 0.0% | 0.00 | — | 0 / 80 | 100% | 0.00 / 0 | 0.0% / 0.0% | 0 | 1.000 |
| $10,000 | 0 | 0 | 0.00% | 4.23% | 0.0% | 0.00 | — | 0 / 80 | 100% | 0.00 / 0 | 0.0% / 0.0% | 0 | 1.000 |
| $15,000 | 0 | 0 | 0.00% | 4.23% | 0.0% | 0.00 | — | 0 / 80 | 100% | 0.00 / 0 | 0.0% / 0.0% | 0 | 1.000 |
| $25,000 | 0 | 0 | 0.00% | 4.23% | 0.0% | 0.00 | — | 0 / 80 | 100% | 0.00 / 0 | 0.0% / 0.0% | 0 | 1.000 |
| $35,000 | 0 | 0 | 0.00% | 4.23% | 0.0% | 0.00 | — | 0 / 80 | 100% | 0.00 / 0 | 0.0% / 0.0% | 0 | 0.995 |
| $50,000 | 673 | 631 | 0.46% | 4.66% | -1.1% | 0.49 | 2.34 | 8 / 80 | 90% | 0.29 / 1 | 0.2% / 0.9% | 72 | 0.225 |
| $75,000 | 1,141 | 1,065 | 0.52% | 4.71% | -1.6% | 0.51 | 2.12 | 13 / 80 | 84% | 0.48 / 1 | 0.3% / 1.1% | 41 | 0.185 |
| $100,000 | 4,408 | 4,251 | 1.49% | 5.64% | -2.7% | 0.60 | 3.45 | 17 / 80 | 79% | 0.73 / 2 | 0.5% / 1.6% | 38 | 0.060 |
| $250,000 (exploratory) | -293 | -1,479 | -0.04% | 4.15% | -3.9% | 0.00 | 0.99 | 54 / 80 | 32% | 1.99 / 5 | 1.2% / 3.7% | 4,785 | 0.675 |
| $500,000 (exploratory) | 16,902 | 15,333 | 1.15% | 5.32% | -3.4% | 0.29 | 1.29 | 68 / 80 | 11% | 2.62 / 6 | 1.6% / 4.1% | 15,767 | 0.465 |
| $1,000,000 (exploratory) | 44,604 | 41,581 | 1.51% | 5.68% | -4.0% | 0.34 | 1.35 | 76 / 80 | 0% | 2.89 / 6 | 1.8% / 4.4% | 39,301 | 0.455 |

### In-sample 2010-06 → 2023-12-31
| Start equity | Net P&L | Net P&L @2x costs | CAGR (excess) | CAGR +T-bill (hyp.) | Max DD | Sharpe | PF | Trades / signals | Skipped: 0 contracts | Markets held avg / max | Margin/equity avg / peak | Random median P&L | Random p |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| $5,000 | 0 | 0 | 0.00% | 0.93% | 0.0% | 0.00 | — | 0 / 322 | 100% | 0.00 / 0 | 0.0% / 0.0% | 0 | 1.000 |
| $10,000 | 0 | 0 | 0.00% | 0.93% | 0.0% | 0.00 | — | 0 / 322 | 100% | 0.00 / 0 | 0.0% / 0.0% | 0 | 1.000 |
| $15,000 | 0 | 0 | 0.00% | 0.93% | 0.0% | 0.00 | — | 0 / 322 | 100% | 0.00 / 0 | 0.0% / 0.0% | 0 | 1.000 |
| $25,000 | 0 | 0 | 0.00% | 0.93% | 0.0% | 0.00 | — | 0 / 322 | 100% | 0.00 / 0 | 0.0% / 0.0% | 0 | 1.000 |
| $35,000 | 66 | 62 | 0.01% | 0.94% | -0.7% | 0.08 | ∞ | 1 / 322 | 100% | 0.01 / 1 | 0.0% / 1.2% | 0 | 0.390 |
| $50,000 | 4,147 | 3,814 | 0.59% | 1.52% | -2.8% | 0.53 | 2.50 | 33 / 322 | 90% | 0.33 / 2 | 0.3% / 2.6% | 2,090 | 0.120 |
| $75,000 | 5,424 | 4,832 | 0.52% | 1.44% | -4.3% | 0.34 | 1.51 | 99 / 322 | 69% | 0.89 / 4 | 0.6% / 3.7% | 4,829 | 0.430 |
| $100,000 | 12,158 | 11,134 | 0.85% | 1.76% | -7.0% | 0.39 | 1.42 | 182 / 322 | 43% | 1.57 / 5 | 1.0% / 4.2% | 8,575 | 0.290 |
| $250,000 (exploratory) | 45,233 | 36,400 | 1.23% | 2.15% | -7.5% | 0.39 | 1.35 | 299 / 322 | 5% | 2.52 / 6 | 1.7% / 5.5% | 27,723 | 0.265 |
| $500,000 (exploratory) | 95,987 | 81,841 | 1.30% | 2.21% | -8.0% | 0.38 | 1.33 | 312 / 322 | 0% | 2.65 / 6 | 1.8% / 5.5% | 64,227 | 0.310 |
| $1,000,000 (exploratory) | 193,206 | 166,200 | 1.31% | 2.22% | -8.6% | 0.37 | 1.32 | 314 / 322 | 0% | 2.65 / 6 | 1.9% / 5.6% | 112,722 | 0.230 |

Cluster-cap skips were 0% up to $100k, and 2–5% at the exploratory sizes. Notional-cap skips were 0% everywhere.
Peak margin never exceeded 6% of equity. The 2× notional cap never bound because positions are that small.

## All four variants at $50k (preregistered reference) and $100k
### IS
| Variant | $50k net | $50k PF | $50k Sharpe | $50k random p | $100k net | $100k Sharpe | $100k random p |
|---|---|---|---|---|---|---|---|
| LS_F | 4,147 | 2.50 | 0.53 | 0.120 | 12,158 | 0.39 | 0.290 |
| LS_noF | 3,570 | 2.11 | 0.45 | 0.250 | 10,417 | 0.33 | 0.215 |
| LO_F | 338 | 1.25 | 0.08 | 0.890 | 4,449 | 0.22 | 0.790 |
| LO_noF | 136 | 1.09 | 0.04 | 0.920 | 3,869 | 0.19 | 0.745 |
### OOS
| Variant | $50k net | $50k PF | $50k Sharpe | $50k random p | $100k net | $100k Sharpe | $100k random p |
|---|---|---|---|---|---|---|---|
| LS_F | 673 | 2.34 | 0.49 | 0.225 | 4,408 | 0.60 | 0.060 |
| LS_noF | 495 | 1.73 | 0.36 | 0.300 | 4,201 | 0.57 | 0.040 |
| LO_F | -387 | 0.13 | -0.60 | 0.645 | 2,254 | 0.36 | 0.100 |
| LO_noF | -564 | 0.09 | -0.82 | 0.740 | 2,237 | 0.35 | 0.085 |
Full grid: `results/grid.csv`; gate decisions: `results/gates.csv`; minimums: `results/min_account.json`.

## Benchmarks
### IS
| Benchmark | CAGR | Max DD | Sharpe |
|---|---|---|---|
| BH_MES_1x_excess | 12.47% | -32.5% | 0.76 |
| BH_MES_1x_plus_tbill | 13.57% | -32.5% | 0.82 |
| SPY_buyhold_TR | 13.79% | -33.7% | 0.84 |
| SPY_200d_rule | 9.33% | -19.0% | 0.83 |
| Tbill_IRX (hypothetical accrual) | 0.95% | 0% | n/a |
### OOS
| Benchmark | CAGR | Max DD | Sharpe |
|---|---|---|---|
| BH_MES_1x_excess | 11.60% | -20.4% | 0.74 |
| BH_MES_1x_plus_tbill | 16.63% | -19.8% | 1.01 |
| SPY_buyhold_TR | 17.34% | -18.8% | 1.08 |
| SPY_200d_rule | 12.96% | -9.6% | 1.06 |
| Tbill_IRX (hypothetical accrual) | 4.34% | 0% | n/a |
The SPY 200-day rule matched to 4 decimals against a separately written loop. BH MES is 1× notional with
fractional contracts and no roll costs.

## Why round-down dominates: dollar risk of ONE micro contract at 3×ATR(20) on each LS_F signal
| Micro | Period | Signals | Min $ | Median $ | Max $ |
|---|---|---|---|---|---|
| M2K | IS | 30 | 306 | 543 | 982 |
| M2K | OOS | 16 | 498 | 635 | 1,020 |
| M6E | IS | 57 | 170 | 320 | 663 |
| M6E | OOS | 13 | 186 | 219 | 375 |
| MCL | IS | 56 | 348 | 548 | 1,546 |
| MCL | OOS | 13 | 453 | 613 | 1,204 |
| MES | IS | 65 | 244 | 459 | 1,560 |
| MES | OOS | 13 | 894 | 1,180 | 1,727 |
| MGC | IS | 57 | 317 | 613 | 1,557 |
| MGC | OOS | 12 | 687 | 1,578 | 3,358 |
| MNQ | IS | 57 | 194 | 413 | 2,561 |
| MNQ | OOS | 13 | 1,280 | 2,314 | 3,340 |

## Concentration (LS_F $100k)
IS P&L by market: {'MES': -838.15, 'MNQ': 705.7, 'M6E': 3611.33, 'MCL': 6533.8, 'MGC': 579.2, 'M2K': 1565.7}
OOS P&L by market: {'M6E': 1154.1, 'M2K': -276.7, 'MCL': 3530.3}
OOS net excluding the best market: see `net_ex_best_mkt` in grid.csv. At $100k OOS this was +$877, with only
17 trades. OOS P&L comes from a handful of gold and euro trades, too few to separate skill from luck.

## Gate scorecard (preregistered, decided at $50k)
| Variant | IS: CAGR>0 | IS: PF>1.2 | IS: Sharpe>0.4 | IS: random p<0.0125 | OOS net>0 | Verdict |
|---|---|---|---|---|---|---|
| LS_F | ✓ (0.59%) | ✓ (2.50) | ✓ (0.53) | ✗ (0.120) | ✓ (673) | REJECTED |
| LS_noF | ✓ (0.51%) | ✓ (2.11) | ✓ (0.45) | ✗ (0.250) | ✓ (495) | REJECTED |
| LO_F | ✓ (0.05%) | ✓ (1.25) | ✗ (0.08) | ✗ (0.890) | ✗ (-387) | REJECTED |
| LO_noF | ✓ (0.02%) | ✗ (1.09) | ✗ (0.04) | ✗ (0.920) | ✗ (-564) | REJECTED |

## Validation limits and the strongest objection
- **Strongest objection to the rejection:** at 0.5% risk and a 3×ATR stop, the test has little power.
  Positions are so small that any edge is a rounding error, and random controls with the same long/short
  mix pick up the same equity and gold drift. A higher-risk version might look different. That would be
  a NEW hypothesis, needing its own preregistration. Prereg §13 forbids changing risk% after seeing these results.
- 2010–2023 is retrospective: the 55/20 Turtle system is long published. OOS 2024–2026 is only 2.9 years,
  with 8–17 trades at the sizes the researcher could fund.
- Bars are UTC-day aggregates, not settlement sessions (C2). Stops trigger on closes and fill at the next
  open. Intraday stop hits and limit moves are not modeled. Margin fractions are approximate fixed shares of notional.
- No independent reviewer has examined this yet. Since the result is REJECTED, there is nothing to promote.
- Trial count: 4 variants × 2 periods. Size sweep and cost stress are capacity checks, not selection.
  Every variant is logged in `TRIAL_LEDGER.md`; none was dropped.

## Next permitted action
None required. Status: **REJECTED** (ledger). No paper trial. The existing 200-day ETF rules stay as they are.

## Databento spend
Quoted this study: **$10.435** (ES 0.302, NQ 0.198, RTY 0.085, 6E 0.477, GC 1.571, CL 7.802). No other billed calls.
Estimated remaining credit: **≈ $95.09** ($105.52 − $10.43). Databento's API has no balance endpoint. Confirm on the
Databento billing page (needs sign-in). The pending "lower limit to $25 when credit runs out" item is unchanged.

## Files
PREREG.md (+ .sha256 files), COST_LOG.md, DATA_MANIFEST.md, TRIAL_LEDGER.md, AUDIT.md, prep.py, engine.py, run_all.py,
benchmarks.py, gates.py, audit.py, download.py, quote.py, results/ (grid, gates, trades, equity_curves, benchmarks,
corroboration, risk_per_contract, episode_counts, min_account), data/raw (6 .dbn.zst), data/processed (held-contract
parquet + roll log).
Reproduce: `python3 prep.py && python3 run_all.py && python3 benchmarks.py && python3 gates.py && python3 audit.py`.
