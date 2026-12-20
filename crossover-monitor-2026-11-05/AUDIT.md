# AUDIT
- SPEC.md frozen before results; no parameter changed after viewing. Code: code/run.py; outputs results/results.json, results/events_*.csv.
- Data: Yahoo SPY/QQQ (split-adj Close for signals; Adj for performance), cash IRX->SHV->BIL, cutoff 2026-11-04 (Nov 5 rows dropped; no Robinhood bars used).
- Engine: same next-open, target-change-only trading engine as the audited F1/F2 work (run_final.run_target logic re-implemented vectorless, cash accrues daily). 50% state is not rebalanced (drift documented).
- Spot checks: SPY P2 GFC exits 2007-12-27 (after whipsaws Dec 5-27), re-enters 2009-06-01, whipsaws to 2009-07-13; P3 death cross 2007-12-21 / golden 2009-06-23. COVID P2 exit 2020-02-27, re-entry 2020-05-27 after 4 whipsaws. Signals use day-t close, trades t+1 open: no leakage.
- Cost sanity: P2 SPY $136k@10bps vs $97k@25bps (223 trades) -> P2 is cost-sensitive; P3 31 trades barely affected.
- Bootstrap CI: stationary 63-day blocks, 1000 reps, CAGR difference vs P2 at 10 bps.
- Limits: ETF only, not a full multi-sleeve or retirement-account setup. Nasdaq Composite not tested (no tradable/full history file); QQQ is the Nasdaq-100 proxy. Retrospective split is not unseen data. Few death crosses (15 SPY / 17 QQQ) - regime dependent. P3's edge comes mainly from dotcom/2008; it lagged P2/BH in 2017+.
