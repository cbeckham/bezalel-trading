# Results addendum: looser supply/demand zones + Fibonacci retracement, 2026-11-21

**Verdict: no official trial is eligible for Independent Review or paper alerts (research only).** All 24 preregistered trials fail the promotion gates. Twenty are **REJECT**. Four are **MARGINAL** only because both the in-sample and holdout periods were profitable at base costs: `ZF_MNQ_5m_GP_T40`, `ZF_MNQ_5m_F618_T40`, `ZF_MES_15m_F618_T40`, and `ZF_MES_15m_GP_T40`. Every one of those four fails at least one other gate (in-sample 2× costs, out-of-sample profit factor above 1.2, and/or Bonferroni-adjusted bootstrap). No trading authority is granted, and no live rule is changed.

Unlike the earlier tight-zone study, this rule trades often. After an in-sample-only frequency calibration (no P&L viewed) chose the tightest frozen candidate — fractal half-width `k=3` and impulse multiple `M=2.0` — official 5-minute trials still took about 2,800–3,700 in-sample trades and 1,500–2,300 holdout trades. Sample size is not the problem this time. After realistic costs, most versions lose money, and the best ones do not clear the pre-specified gates.

Frozen addendum: `PREREG_ADDENDUM_ZONES_FIB.md` (sha256 `ccb4c16112ad8004d00f19a8b61ab5c8b941e751c610fdde7f1f1839fbbde54b`, hashed at 17:59 America/Los_Angeles on 2026-11-21, before any frequency calibration or trial was computed; verified unchanged after). Calibration is in `CALIBRATION_ZONES_FIB.md`. Same cached Databento bars, same IS/OOS split (IS 2019-05-06..2023-12-29, OOS 2024-01-02..2026-11-20), same $1.30 RT + 1 tick/side costs. Signals on 5-minute or 15-minute bars; fills on 1-minute bars with stop-first if both levels trade in the same minute. **$0 new Databento spend** (`calibrate_zones_fib.py`, `fib_engine.py`, and `run_zones_fib.py` never import or call the Databento client; only already-cached processed bars were read).

A compact algebraic typo in the addendum's Fibonacci formula was implemented as the clearly intended measurement (0% = impulse extreme, 100% = leg origin, so `fib(r) = extreme − r × (extreme − origin)`). That is a clarification of the frozen meaning, not a change of the rule after results.

## How the rule was calibrated
The prior tight-zone test almost never triggered, so this addendum allowed one in-sample-only frequency choice from five frozen `(k, M)` candidates. The default `k=2`, `M=1.5` produced about 37 first-touch opportunities per week per symbol on 5-minute charts — far above the 2–8 target band. Every candidate was still above 8. The preregistered rule then picked the smallest `r`, which is candidate 5: **`k=3`, `M=2.0`**, with adjacency left at **0.25×ATR**. Even that "tightest" 5-minute rate was about 20.6 first touches per week before the one-position cap; official fills were still about two to three trades per session. 15-minute F618 frequency landed near 2.5 per week, inside the target band. Golden-pocket confluence was a weak filter (GP first touches were more than 90% of F618), so adjacency was not widened, as pre-specified.

## Compact table
WR is the realized win rate; BE is the breakeven win rate from actual average win and average loss after costs. Exp is expectancy in dollars per trade. "Z" is setups armed in that period (qualifying impulses, or confluence-filtered setups for GP). Official n is trades taken. Bonferroni threshold is 0.05/24 = 0.002083.

| Trial | IS net | IS n | IS Z | IS WR / BE | IS PF | IS exp | IS 2x | OOS net | OOS n | OOS Z | OOS WR / BE | OOS PF | OOS exp | OOS 2x | boot p | Ctrl OOS exp | Beats ctrl? | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ZF_MES_5m_F50_IMP | -10178.42 | 3031 | 8718 | 0.49 / 0.53 | 0.854 | -3.36 | -20169.87 | -7786.20 | 1849 | 5430 | 0.49 / 0.53 | 0.851 | -4.21 | -13971.67 | 1.00000 | -3.37 | no | REJECT |
| ZF_MES_5m_F50_T40 | -10968.77 | 3138 | 8718 | 0.50 / 0.55 | 0.838 | -3.50 | -20784.12 | -8444.55 | 2066 | 5430 | 0.54 / 0.59 | 0.831 | -4.09 | -15054.83 | 1.00000 | -1.50 | no | REJECT |
| ZF_MES_5m_F618_IMP | -14017.53 | 3013 | 8718 | 0.39 / 0.45 | 0.796 | -4.65 | -23929.80 | -8459.33 | 1882 | 5430 | 0.39 / 0.44 | 0.836 | -4.49 | -14873.43 | 1.00000 | -3.90 | no | REJECT |
| ZF_MES_5m_F618_T40 | -10848.12 | 3328 | 8718 | 0.45 / 0.49 | 0.832 | -3.26 | -21465.37 | -5268.79 | 2246 | 5430 | 0.50 / 0.53 | 0.887 | -2.35 | -12851.51 | 1.00000 | -1.80 | no | REJECT |
| ZF_MES_5m_GP_IMP | -13992.32 | 2922 | 7876 | 0.39 / 0.45 | 0.785 | -4.79 | -23572.53 | -7167.75 | 1805 | 4879 | 0.40 / 0.44 | 0.851 | -3.97 | -13283.00 | 1.00000 | -3.22 | no | REJECT |
| ZF_MES_5m_GP_T40 | -11270.53 | 3162 | 7876 | 0.43 / 0.48 | 0.815 | -3.56 | -21119.82 | -5035.74 | 2101 | 4879 | 0.49 / 0.52 | 0.884 | -2.40 | -12089.35 | 1.00000 | -3.07 | yes | REJECT |
| ZF_MES_15m_F50_IMP | -1472.77 | 568 | 1402 | 0.47 / 0.50 | 0.891 | -2.59 | -3402.42 | -460.58 | 349 | 968 | 0.50 / 0.51 | 0.949 | -1.32 | -1684.17 | 1.00000 | -0.34 | no | REJECT |
| ZF_MES_15m_F50_T40 | -350.70 | 589 | 1402 | 0.55 / 0.56 | 0.969 | -0.60 | -2550.67 | +17.80 | 369 | 968 | 0.59 / 0.59 | 1.002 | +0.05 | -1152.95 | 0.49368 | +0.66 | no | REJECT |
| ZF_MES_15m_F618_IMP | -2331.71 | 515 | 1402 | 0.43 / 0.48 | 0.816 | -4.53 | -3987.02 | +678.39 | 328 | 968 | 0.47 / 0.45 | 1.080 | +2.07 | -485.51 | 0.28434 | -2.88 | yes | REJECT |
| ZF_MES_15m_F618_T40 | +391.75 | 547 | 1402 | 0.55 / 0.54 | 1.040 | +0.72 | -1191.33 | +555.87 | 359 | 968 | 0.60 / 0.58 | 1.079 | +1.55 | -680.75 | 0.26154 | +0.39 | yes | MARGINAL |
| ZF_MES_15m_GP_IMP | -2189.50 | 500 | 1323 | 0.43 / 0.48 | 0.822 | -4.38 | -3789.06 | +705.22 | 320 | 911 | 0.47 / 0.45 | 1.086 | +2.20 | -428.28 | 0.28034 | -4.23 | yes | REJECT |
| ZF_MES_15m_GP_T40 | +229.60 | 531 | 1323 | 0.55 / 0.54 | 1.024 | +0.43 | -1313.85 | +578.14 | 350 | 911 | 0.60 / 0.58 | 1.085 | +1.65 | -636.78 | 0.24659 | -3.23 | yes | MARGINAL |
| ZF_MNQ_5m_F50_IMP | -3538.45 | 2809 | 8535 | 0.51 / 0.52 | 0.962 | -1.26 | -9611.00 | -5717.50 | 1505 | 5300 | 0.49 / 0.52 | 0.912 | -3.80 | -8577.15 | 1.00000 | -1.55 | no | REJECT |
| ZF_MNQ_5m_F50_T40 | -730.90 | 3403 | 8535 | 0.61 / 0.61 | 0.991 | -0.21 | -7582.00 | +1450.40 | 1957 | 5300 | 0.67 / 0.67 | 1.029 | +0.74 | -2597.00 | 0.28314 | -2.41 | yes | REJECT |
| ZF_MNQ_5m_F618_IMP | -6718.71 | 2852 | 8535 | 0.41 / 0.43 | 0.929 | -2.36 | -13044.92 | -2753.17 | 1607 | 5300 | 0.41 / 0.41 | 0.961 | -1.71 | -5943.96 | 1.00000 | -1.90 | yes | REJECT |
| ZF_MNQ_5m_F618_T40 | +2268.67 | 3741 | 8535 | 0.57 / 0.56 | 1.029 | +0.61 | -5968.29 | +5933.60 | 2315 | 5300 | 0.65 / 0.62 | 1.115 | +2.56 | +894.67 | 0.00800 | -2.16 | yes | MARGINAL |
| ZF_MNQ_5m_GP_IMP | -7822.68 | 2771 | 7769 | 0.41 / 0.43 | 0.914 | -2.82 | -13968.09 | -1947.88 | 1568 | 4810 | 0.41 / 0.42 | 0.971 | -1.24 | -5048.47 | 1.00000 | -1.86 | yes | REJECT |
| ZF_MNQ_5m_GP_T40 | +1797.80 | 3558 | 7769 | 0.57 / 0.56 | 1.024 | +0.51 | -6006.11 | +6581.77 | 2227 | 4810 | 0.65 / 0.62 | 1.135 | +2.96 | +1695.25 | 0.00290 | -0.70 | yes | MARGINAL |
| ZF_MNQ_15m_F50_IMP | -3737.65 | 428 | 1371 | 0.44 / 0.51 | 0.757 | -8.73 | -4622.70 | -1478.25 | 165 | 897 | 0.47 / 0.53 | 0.785 | -8.96 | -1684.15 | 1.00000 | +2.49 | no | REJECT |
| ZF_MNQ_15m_F50_T40 | -2779.95 | 454 | 1371 | 0.57 / 0.64 | 0.774 | -6.12 | -3539.80 | -674.65 | 178 | 897 | 0.65 / 0.68 | 0.866 | -3.79 | -1010.45 | 1.00000 | +1.97 | no | REJECT |
| ZF_MNQ_15m_F618_IMP | -1724.41 | 458 | 1371 | 0.42 / 0.45 | 0.894 | -3.77 | -2778.11 | -607.19 | 214 | 897 | 0.43 / 0.45 | 0.934 | -2.84 | -1081.39 | 1.00000 | +2.18 | no | REJECT |
| ZF_MNQ_15m_F618_T40 | -2240.58 | 499 | 1371 | 0.58 / 0.63 | 0.825 | -4.49 | -3346.96 | +340.60 | 236 | 897 | 0.68 / 0.67 | 1.060 | +1.44 | -48.20 | 0.33848 | +3.27 | no | REJECT |
| ZF_MNQ_15m_GP_IMP | -1572.06 | 453 | 1315 | 0.42 / 0.45 | 0.902 | -3.47 | -2614.26 | -560.90 | 213 | 856 | 0.43 / 0.45 | 0.938 | -2.63 | -1032.80 | 1.00000 | -1.04 | no | REJECT |
| ZF_MNQ_15m_GP_T40 | -2093.38 | 494 | 1315 | 0.58 / 0.63 | 0.834 | -4.24 | -3189.25 | +301.90 | 235 | 856 | 0.68 / 0.67 | 1.053 | +1.28 | -85.60 | 0.36243 | -1.39 | yes | REJECT |

Exact values are in `results_zonesfib_IS.csv` and `results_zonesfib_OOS.csv`. After IS was written, three in-sample fills (a later-bar stop, a 15:59 time exit, and a target fill) were hand-checked against 5-minute and 1-minute bars. Notes are in `AUDIT_SAMPLES_ZONES_FIB.md`. No correction.

## Best-looking official trials (still not promotable)
The only trials with profits in both periods at base costs are the four MARGINAL $40-target versions:

- **ZF_MNQ_5m_GP_T40** (61.8% entry only if it sits in or near the zone; $40 target): IS +$1,797.80 (3,558 trades, PF 1.024, win rate 56.6%); OOS +$6,581.77 (2,227 trades, PF 1.135, win rate 64.9%, expectancy +$2.96). Holdout 2× costs also positive (+$1,695.25), but in-sample 2× costs are −$6,006.11. Bootstrap p = 0.00290, just above 0.05/24 = 0.002083. Median planned stop risk was about $51 in-sample and $68 out of sample — closer to the friend's "over $100" stop than the earlier tight-zone test, but still under the $150 cap.
- **ZF_MNQ_5m_F618_T40** (Fib-only 61.8%, $40 target): IS +$2,268.67 (3,741 trades, PF 1.029); OOS +$5,933.60 (2,315 trades, PF 1.115, win rate 64.8%). Holdout 2× costs +$894.67; in-sample 2× costs −$5,968.29. Bootstrap p = 0.00800.
- **ZF_MES_15m_F618_T40** and **ZF_MES_15m_GP_T40**: small profits in both periods (IS +$392 / +$230; OOS +$556 / +$578), but both fail 2× costs in both periods, and the holdout profit factors (1.079 and 1.085) and bootstrap p-values (~0.25) are far from the gates.

The closest call, MNQ 5-minute golden-pocket $40, still fails three ways: in-sample robustness to doubled costs, a 1.135 holdout profit factor against a 1.2 gate, and a Bonferroni-adjusted bootstrap just short of significance. A family-wide 0.05/68 cutoff would be stricter still. These numbers are not a pass.

## Confluence versus Fib-only, and versus the random-entry control
Golden-pocket confluence (GP) beat same-target Fib-only 61.8% (F618) on out-of-sample expectancy in **6 of 8** matched pairs. The gaps are small. On the best pair, MNQ 5-minute $40, GP expectancy was +$2.96 versus +$2.56 for Fib-only. That is consistent with calibration: most 61.8% levels already sat in or near the loose 1–4 bar base, so confluence barely filters anything. It is not evidence of a reliable extra edge.

The random-entry control used the same armed setups, direction, stop distance, and target distance, but entered at a random later 1-minute time instead of waiting for the Fibonacci touch. **11 of 24** official trials beat their control on out-of-sample expectancy, including all four MARGINAL trials. The other 13 did not. Waiting for the Fib retracement therefore is not consistently better than taking the same payoff geometry at a random later time, even though the best MNQ $40 versions did beat a losing control.

## Lucky two-month windows
A rolling 40-session window "looks like mostly wins and profitable" if it has at least 10 trades, a win rate of at least 70%, and positive net P&L. This time the statistic is usable, because the rule actually trades.

Shares of all such windows: 0% on the losing 5-minute impulse-target rules, rising to **11.0–11.4%** for the two best MNQ 5-minute $40 trials (and **24–25%** of windows that sit wholly inside the holdout). The highest official share is **26.6%** for `ZF_MNQ_15m_GP_T40` (49.0% of active windows). In other words, a busy two-month stretch that is profitable with a high win rate can happen fairly often on the $40-target versions, especially in the holdout, even though the full-sample and promotion-gate results do not support an edge. That can look like a friend's good run without implying +500% or a durable rule.

## +500% in ~40 sessions from $2,000
10,000 bootstrap paths from each official trial's OOS daily P&L, seed 20261121, fixed 1 / 2 / 3 contracts (no margin haircut; labeled as such). **P(end ≥ $12,000) was 0.0% for every official trial at 1 and 2 contracts, and 0.0% at 3 contracts except a 0.01% blip on the losing `ZF_MNQ_5m_GP_IMP` rule.** Even the best official trial, `ZF_MNQ_5m_GP_T40`, has a median 40-session ending equity of about $2,358 at 1 contract, $2,716 at 2, and $3,036 at 3, starting from $2,000 — not $12,000. Ruin risk at 3 contracts is 17.7% on that same trial. This frozen rule, at 1–3 contracts, cannot produce a +500% two-month result.

## Exploratory 1R targets (cannot pass)
The pre-specified 8-trial R1 family (`{MES, MNQ} × {5m, 15m} × {F618, GP} × {R1}`) was run after official results and cannot promote a trial. All eight have a negative in-sample net. Four have a positive holdout net, all with profit factors at or below 1.069 and negative 2×-cost holdouts. None would have passed the official gates.

## What this does and does not say
This addendum tests one frozen, mechanical reading of looser supply/demand bases plus Fibonacci retracement entries: swing impulses of at least 2×ATR confirmed with a 3-bar fractal, a 1–4 bar origin zone, first-touch limits at 50% or 61.8% (and 61.8% only when it also sits in or near the zone), a stop just beyond the 100% origin, and pre-specified $40 or impulse-extreme targets, on real CME MES and MNQ, regular hours, flat by the close, after realistic costs. It does not test a discretionary drawing of zones or Fibs, order-flow or footprint tools, wider stops above $150, overnight holds, or whatever "zomi/zumi" might mean if it is not this. It also does not test the friend's exact rules, if those differ.

The honest result of *this* test is that a looser zone-and-Fib rule *does* trade often, a $40 target can post a high win rate and some profitable windows, the best MNQ 5-minute $40 versions were profitable in both periods at base costs — and still none of them pass the promotion gates or can explain a +500% two-month result at 1–3 contracts. Nothing is eligible for review or live use.

Next permitted action remains research only.
