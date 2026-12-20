# Results brief: intraday micro-futures rules (MES/MNQ) backtest, 2026-11-21

**Verdict: REJECT, all rules (research only).** None of the 5 rule sets or the spread rule passed the preregistered in-sample gate. None qualifies for Independent Review or paper alerts. No trading authority is granted, and no live rule or account changed.

Files: `PREREGISTRATION.md` (frozen 09:50 PT before any test; sha256 in `PREREGISTRATION.sha256`, verified unchanged), `TRIAL_LEDGER.md` (all 33 trials), `SELECTION_FROZEN.json` (in-sample picks, written before the holdout ran), `results_IS.csv`, `results_OOS.csv`, `extras_results.json`, `trades/` (every trade), code in `engine.py`, `run_backtest.py`, `extras.py`, `prep_data.py`, `fetch_dukascopy.js`, and `DATA_MANIFEST.json`.

## What was tested (5-minute bars, regular trading hours only, flat by 15:55 ET, fixed hard stop)
| Rule | Idea | Best in-sample variant | IS net $ (1 ct) | IS PF | Holdout net $ | Holdout PF | Holdout t |
|---|---|---|---|---|---|---|---|
| R1 | VWAP pullback in trend, volume confirmation | MES V1 | -1,178 | 0.67 | -619 | 0.74 | -1.5 |
| R2 | Opening-range breakout with relative-volume filter | MES V0 | -588 | 0.92 | **+820** | 1.20 | 1.0 |
| R3 | VWAP 2-sigma band fade | MES V1 / MNQ V2 | -4,214 / -492 | 0.81 / 0.99 | -4,376 / -3,376 | 0.68 / 0.90 | -4.3 / -1.1 |
| R4 | Prior-day value area rejection, target POC | MES V1 / MNQ V0 | -1,175 / -151 | 0.82 / 0.99 | -1,702 / -1,858 | 0.55 / 0.73 | -3.3 / -1.6 |
| R5 | Mechanical double top/bottom and head-and-shoulders with volume on break | MES V1 | +6 | 1.00 | +558 | 1.40 | 1.2 |
| R6 | MNQ vs MES ratio z-score spread | z 2.5 | -4,974 | 0.67 | -3,385 | 0.71 | -2.0 |

In-sample (IS) is 2023-01 to 2025-06. The holdout is 2025-07 to 2026-11-20 (349 sessions). Costs are $1.40 round trip plus 1 tick of slippage per side. MNQ R1, R2 and R5 had too few in-sample trades (fewer than 100) to select.

- **Closest calls:** R2 opening-range breakout and R5 head-and-shoulders/double patterns on MES. Both were positive in the holdout but about breakeven or negative in-sample.
  - R2 MES over the whole 2023–2026 period: about +$230 on 342 trades, roughly **$0.70 per trade**. That is indistinguishable from zero.
  - Holdout t-stats were 1.0–1.2 against a 2.0 requirement. Deflated-Sharpe probabilities were 0.24–0.29; above 0.95 would be needed to claim skill.
  - At 2× costs, the R2 holdout profit factor drops to 1.09.
- **Real-futures cross-check (ES=F/NQ=F, 50 sessions, Sep–Nov 2026):**
  - R2 MES: +$161 on 26 trades.
  - R5 MES: -$149 on 12 trades.
  - This window overlaps the holdout and is far too short to be evidence.
- **Benchmark:** holding 1 contract long intraday every day, from the open to 15:55 ET.
  - In-sample: MES +$3,118, MNQ +$9,102.
  - Holdout: MES -$5,276, MNQ -$7,536.
  - The holdout was hostile to intraday longs. No rule beat cash (flat = $0) with statistical confidence.
- **Pattern of failure:** mean-reversion rules lost (R3, R4, R6). Their many small wins were outweighed by stops, and costs on 2-leg spreads (R6 pays commission on about 5 contracts per unit) are punishing. Trend and breakout rules hovered around zero.

## Account illustration (descriptive; best selected MES trial, R2 holdout trades)
- **Fixed 1 MES contract:**
  - On $2,000: +41% over 16 months, with a -$721 drawdown (**-36%** of starting equity).
  - On $5,000: +16.4%, with a -14% drawdown.
  - These are the results of a rule that failed its in-sample test, so treat them as luck-dominated.
- **Aggressive sizing (Monte Carlo, 40 sessions, ruin = equity under $500):**

| Risk per trade | R2 trades: ruin | R2 trades: +500% | Zero edge: ruin | Zero edge: +500% |
|---|---|---|---|---|
| 25% | 30% | 4.4% | 44% | 2.1% |
| 50% | 82% | 4.2% | 90% | 1.9% |

  - Risk of 2% per trade can't even buy 1 MES on $2,000 with a $50 stop.
  - Post-hoc illustration, not preregistered: zero edge, 2 trades a day at 25% risk gives 96% ruin.
- **What this means for the +500% claim:** about 2% of traders who size this aggressively will show a +500% two-month P&L by luck alone, and most of the rest blow up. A +500% sheet is what survivorship looks like.

## Data caveats (material)
- **Primary data is a proxy, not CME futures.** I used Dukascopy 1-minute index CFDs (USA500, USATECH), resampled to 5 minutes.
  - Prices track well: 5-minute return correlation vs ES=F is 0.98 and vs NQ=F is 0.99.
  - **Volume is the dealer's own volume, not exchange volume.** Correlation with real ES/NQ volume is only 0.64 / 0.81 in log terms, and 0.60 / 0.74 for relative volume.
  - The Nasdaq series rarely spikes, which suppressed the volume-filtered MNQ rules (5 dk trades vs 20 real-futures trades for R2 in the same window). **Volume-filtered results, especially MNQ, are unreliable.**
- **Intraday basis noise:** the CFD-vs-future gap moved 4.5 pt (SPX) and 20 pt (NDX) within a day. This is unexplained (possibly roll or quote construction) and is noted, not resolved.
- **Free real-futures intraday data is only about 60 days** (Yahoo 5-minute). Polygon and Alpaca need keys (none on the box). Databento and CME DataMine are paid or need an account, so nothing was purchased.
- **Fill assumptions:** bar-level fills (stop assumed first when stop and target hit in the same bar) and limit target fills at the target price. Real queue and latency effects would likely make results worse, and no order-flow or tape data was used.
- **Multiple testing:** 33 trials. The Bonferroni threshold is p < 0.0015 per trial; nothing came close.

## Strongest objection to this verdict
The friend's actual edge may be discretionary or rest on real exchange volume or order flow, which these proxies can't capture. This test rejects these codified rules on this data. It doesn't prove his method fails, but it means the burden of proof is on his full statements.

## Recommended next step (requires the researcher's choice; none started)
1. Ask the friend for his exact entry/exit rules (and what "zomi" means) plus full broker statements. Then preregister and test **his** rules the same way.
2. If the researcher wants hands-on learning, use a free simulator/paper journal for mechanics only. It is not validation, and no rule here qualifies for paper alerts.
3. Optional, the researcher must approve: get real CME 1-minute data with exchange volume (e.g., Databento's free signup credit, which needs an account) and re-run R2 and R5 once as a **new** preregistered test. The current holdout has now been viewed.
