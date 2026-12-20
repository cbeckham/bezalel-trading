# PREREGISTRATION ADDENDUM — Wide stop / small target ("risk >$100 to make ~$40")

Frozen: 2026-11-21 ~11:40 America/Los_Angeles, BEFORE any wide-stop trial was computed.
Status: RESEARCH ONLY. No trading, paper alerts, or live-rule changes.
Parent study: PREREGISTRATION.md (sha256 d0f891c2575dca816421309945e0f30cadd43525a1427075014d11c61f2d5b0d). Everything not stated here is inherited unchanged: data, sessions, fill model, stop-first convention, flat at 15:55 bar close, 1 contract, costs.

## Hypothesis
a friend's reportedly risks more than $100 per trade to make about $40 (wide stop, small target, high win rate). Test whether that payoff shape on the frozen entry signals is profitable after costs.

## Data
ONLY the already-cached files under data/processed/ (built from data/raw/ Databento downloads). ZERO new Databento requests; the addendum code does not import or call the Databento client. New spend: $0.

## Split, costs, execution (inherited)
- IS 2019-05-06..2023-12-29; OOS 2024-01-02..2026-11-20.
- Base: $1.30 RT commissions+fees + 1 tick/side slippage in fills. Stress 2x: $2.60 RT + 2 ticks/side.
- Signal on 5m close, entry next 5m open ± 1 tick; stop/target on bar high/low, stop first if both; target fills at target price; time exit 15:55 bar close ∓ 1 tick.

## Exits (fixed grid)
- Target: MES 8 pts ($40), MNQ 20 pts ($40), in price terms before costs.
- Stop: S100 = MES 20 pts / MNQ 50 pts ($100); S120 = MES 24 pts / MNQ 60 pts ($120).

## Entry signals (frozen definitions from parent engine.py)
- ORB: R2 NF — 30-min opening range; first 5m close beyond OR high/low between 10:00 and 12:00; max 1 trade/day; no volume filter.
- PAT: R5 frozen pattern rule — double top/bottom + head-and-shoulders, fractal k=3, RV20 >= 1.2 on the neckline break, window 10:00-15:30, max 2 trades/day.
- ORBV: R2 RV — same as ORB but requires RV20 >= 1.0 on the breakout bar (frozen volume-confirmed variant).
Only the exit (target/stop) differs from the parent definitions.

## Trials (12; none may be added or dropped)
{ORB, PAT, ORBV} x {MES, MNQ} x {S100, S120}. IDs: W_<SIG>_<INST>_<STOP>.

## Promotion gates (all required)
1. IS net > 0 at base and at 2x stress.
2. OOS net > 0 at base and at 2x stress.
3. OOS profit factor > 1.2.
4. OOS trades >= 200.
5. One-sided zero-edge bootstrap p on OOS mean net trade (20,000 resamples, seed 20261121, method as parent §8) < 0.05/12 = 0.004167.
Secondary disclosure (not a gate): family-wide Bonferroni across parent + addendum, 0.05/28 = 0.001786.
Passing = eligibility for independent review only. Otherwise REJECT, or MARGINAL if net > 0 in both periods at base but another gate fails.

## Reported per trial (IS and OOS)
Net $ (base, 2x), trades, win rate, avg win, avg loss, breakeven win rate = |avg loss| / (avg win + |avg loss|) from actual net-of-cost trades, PF, expectancy $/trade, max drawdown (session P&L incl. flat days), longest losing streak (consecutive net-losing trades), worst single session $.

## "Lucky two-month window" statistic
Over the full sample's sessions (IS+OOS, calendar order, including no-trade days), every rolling 40-session window. A window is "looks like mostly wins and profitable" if: trades in window >= 10, win rate >= 70%, and window net P&L > 0 (base costs). Report fraction of all windows meeting it, and of windows with >= 10 trades; also report for IS and OOS separately (windows wholly inside each period).

## +500% bootstrap
From each trial's OOS daily net P&L (incl. no-trade days): 10,000 paths x 40 sessions, with replacement, seed 20261121, start $2,000, fixed 1, 2, and 3 contracts (daily P&L x n). Stop trading if equity < $500 (ruin). Report P(end >= $12,000) and P(ruin). Margin is ignored (labeled: intraday micro margins are ~$50-100/contract at many brokers). Descriptive only; cannot promote a trial.
