# FROZEN SPEC (written before any results, 2026-11-05 ~6:40 PM PT)
All trading actions below are OUR hypothetical test policies, not authorized rules.
Data: Yahoo daily (provenance: mike-investing-2026-11-05/quant/raw/SPY.csv, QQQ.csv, IRX/SHV/BIL). Cutoff 2026-11-04 close (Nov 5 bars ignored).
Signals: split-adjusted (non-dividend) raw Close; SMA20/50/100/200 simple. Performance: dividend-adjusted Open/Close; decision at close t, trade at open t+1. Strict '>' comparisons; equality -> counts as not-above (no separate hold-previous rule needed except ties are measure-zero).
Cash: IRX->SHV->BIL daily (existing engine). Costs 10 bps/side; 25 bps sensitivity. Rebalance only when target weight changes (50% state drifts; no periodic rebalance). Start $10,000 (also $930.66 scaling identical).
Start: first session with SMA200 available (warmup excluded), policy enters at next open in whatever state is signalled (BH buys at same first open).
Policies: P1 BH; P2 close>SMA200 100/0; P3 SMA50>SMA200 100/0; P4 SMA20>SMA50 100/0; P5 close>SMA50; P6 close>SMA100; P7 overlay: 0 if close<=SMA200, else 50% if SMA20<SMA50 else 100%; P8 close>SMA200 AND SMA50>SMA200.
Robustness (predeclared only): P2c = 3 consecutive closes on the new side of SMA200 to switch.
Windows: full (SPY ~1993-11 start, QQQ ~1999-12 start), common QQQ window, 2000-2016 vs 2017-cutoff (retrospective split, not unseen), regimes: dotcom 2000-03-24..2002-10-09, GFC 2007-10-09..2009-03-09 (+ to 2010-12-31 recovery), COVID 2020-02-19..2020-12-31, 2022 2022-01-03..2023-06-30.
Metrics: end value, CAGR, maxDD, trades, % time invested, Sharpe (excess over cash, daily*sqrt252), Calmar, worst calendar year. Flat 6% hypothetical.
Bootstrap: stationary block bootstrap (block 63d, 1000 reps) of daily P7-P2 and P8-P2 return differences for CAGR-diff CI.
Event study: SMA20<SMA50 downcross and SMA50<SMA200 death cross on SPY & QQQ. Forward asset return 20/60/126 sessions from next open. False alarm (predeclared): opposite cross within 20 sessions AND asset return from next open to that re-cross >= 0 (i.e., exiting would have lost). Also report: % downcrosses where close<=SMA200 occurs within 20 sessions; lead days from 20/50 downcross to next price<SMA200 break.
Nasdaq Composite: not run (no local history file); QQQ = Nasdaq-100 proxy only.
Scope: ETF-level only; NOT a full multi-sleeve or retirement-account setup.
