# Pre-Registration: Post-Correction Cash Bottom-Timing Rules

- **Date Frozen:** 2026-11-23 (prior to running historical backtests)
- **Author:** Research Desk (for the researcher, research-only / ideas-only)
- **Research Standard:** `strategy-validation-and-promotion`
- **Account Context:** a taxable brokerage account holding idle cash; no trades, no rule changes, no options.

## 1. Hypothesis & Economic Rationale
Following an initial 10%+ S&P 500 (SPY) correction close, investor forced selling and volatility spikes frequently produce secondary retests or deeper troughs over the next 2–6 weeks. However, waiting in cash also risks missing rapid V-shaped rebounds (dead-cat bounces that turn into V-recoveries). We test whether simple, objective entry rules with a hard backstop deadline can achieve a lower average purchase price and higher common-window forward returns than deploying 100% immediately (`BL_NOW`) or a mechanical 3-tranche DCA (`BL_DCA3`).

## 2. Data & Zero-Leakage Conventions
- **Universe / Proxy:** `SPY` daily OHLCV + `adjclose` (1993-01-29 through 2026-11-20 completed closes; 2026-11-23 partial intraday bar excluded from historical backtest and used only for live trigger table). `^VIX` daily OHLC (1990-01-02 through 2026-11-20). Secondary vehicle comparison: `VTI` (2001–2026) for correlation/vehicle note.
- **Signal Timing:** Signals evaluated at close of trading day $t$. Orders execute at the **open of trading day $t+1$**.
- **Costs:** Base = 2 bps (0.02%) one-way slippage/spread ($0 commission). Stress = 10 bps (0.10%) one-way.
- **Uninvested Cash:** 0.0% return during wait window (primary, conservative). Hypothetical 4.0% annualized cash yield reported separately as a labeled sensitivity check.

## 3. Episode Definition (Independent Corrections)
- **Drawdown metric:** $DD_t = \frac{\text{Close}_t}{\max_{s \in [\max(0, t-251), t]} \text{Close}_s} - 1$ (close-to-252-trading-day peak close).
- **Episode start ($t_0$):** First trading day where $DD_{t_0} \le -0.10$ ($-10.0\%$) while not in an active cooldown.
- **Independence / Cooldown:** Once $t_0$ triggers, no new episode can trigger until SPY recovers to $DD_t \ge -0.03$ (within 3% of its trailing 252-day closing high), ensuring each episode represents a distinct correction cycle rather than overlapping re-entries within the same bear leg.
- **Episode Bottom ($P_{bot,i}$):** Minimum SPY unadjusted close from $t_0$ through recovery ($DD_t \ge -0.03$), and also reported over $[t_0, t_0+126]$ trading days.

## 4. Frozen Strategies (Trial Budget: 2 Baselines + 5 Rules, K=5)
All candidate rules use a hard **backstop deadline of $T_{max} = 30$ trading days** after $t_0$ (any undeployed cash buys at $t_0 + 30$ open).
*(Pre-registered sensitivity checks: $T_{max} = 20$ and $T_{max} = 40$ trading days, and `SMA(10)` variant for R3, logged in trial ledger.)*

1. **`BL_NOW` (Baseline 1 — Deploy Now):** 100% at $t_0 + 1$ open.
2. **`BL_DCA3` (Baseline 2 — 3-Tranche DCA ~4 weeks):** 1/3 at $t_0 + 1$ open, 1/3 at $t_0 + 11$ open, 1/3 at $t_0 + 21$ open.
3. **`R1_VIX_LT25` (VIX Spike & Close < 25):** Track whether VIX closed $\ge 30.0$ on any day in $[t_0 - 5, t]$. Once satisfied, buy 100% at $t+1$ open on first day $t \ge t_0$ with VIX close $< 25.0$. Backstop: $t_0 + 30$ open.
4. **`R2_VIX_DROP20` (VIX Spike & 20% Retreat from Peak Close):** Track $V_{peak} = \max_{s \in [t_0 - 5, t]} \text{VIX Close}_s$. Once $V_{peak} \ge 30.0$, buy 100% at $t+1$ open on first day $t \ge t_0$ with VIX close $\le 0.80 \times V_{peak}$. Backstop: $t_0 + 30$ open.
5. **`R3_SMA20_RECLAIM` (Trend Reclaim > 20d SMA):** Buy 100% at $t+1$ open on first day $t > t_0$ where SPY close $> \text{SMA}_{20}(\text{close})$. Backstop: $t_0 + 30$ open.
6. **`R4_DD_LADDER` (Drawdown Ladder 10/15/20):** 1/3 at $t_0 + 1$ open; 1/3 at $t+1$ open on first day $t > t_0$ with $DD_t \le -0.15$; 1/3 at $t+1$ open on first day $t > t_0$ with $DD_t \le -0.20$. Backstop: any remaining tranche(s) at $t_0 + 30$ open.
7. **`R5_RSI2_HL` (RSI(2) Oversold + Higher-Low Confirmation):** Using 2-period Wilder RSI on SPY close, find first day $t_a \ge t_0$ with $\text{RSI}(2)_{t_a} \le 15.0$. Track running episode intraday low $L_{min, t} = \min_{s \in [t_0, t]} \text{Low}_s$. On first day $t > t_a$ where $\text{Low}_t > L_{min, t}$ AND $\text{Low}_t > \text{Low}_{t-1}$ AND $\text{Close}_t > \text{Close}_{t-1}$, buy 100% at $t+1$ open. Backstop: $t_0 + 30$ open.

## 5. Primary Metrics & Pass/Fail Gates
- **Price vs Eventual Bottom (%):** $(P_{entry} / P_{bot} - 1) \times 100$.
- **Price Edge vs Deploy-Now (%):** $(1 - P_{entry} / P_{now}) \times 100$ (positive = cheaper fill than `BL_NOW`).
- **Miss Rate:** Share of episodes where $P_{entry} > P_{now}$ (paid more than deploying immediately).
- **Dollar-Weighted Days in Cash:** Average trading days from $t_0 + 1$ to deployment.
- **Common-Window Forward Total Returns (3m=63td, 6m=126td, 12m=252td from $t_0+1$):** Value of $1 invested per strategy from $t_0+1$ open through $t_0 + 1 + H$ close (using total-return adjusted SPY; cash sits at 0% before deployment).
- **Promotion Gate (to PAPER/RECOMMENDED CANDIDATE):** Must achieve (1) positive mean AND positive median Price Edge vs `BL_NOW`, (2) Miss Rate $< 50\%$, (3) positive mean 12m common-window excess return over `BL_NOW` at both 2 bps and 10 bps cost, and (4) paired bootstrap $p < 0.01$ (Bonferroni $\alpha = 0.05 / 5$). Failing statistical significance downgrades verdict to `RESEARCH ONLY` or `REJECT`.
