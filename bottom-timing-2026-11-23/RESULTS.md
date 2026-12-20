# Post-Correction Bottom-Timing Study & Concrete Cash Plan (Nov 23, 2026)

- **Verdict:** **REJECT** bottom-timing rules as an expected-return improvement over immediate deployment (`BL_NOW`). If the researcher chooses to stage the idle cash anyway for drawdown protection / event risk (Nov 25 GDP/PCE, Dec 8–9 FOMC), **`R4_DD_LADDER` (Drawdown Ladder) with a 20-trading-day backstop (Mon Dec 21, 2026)** or **`BL_DCA3` (3-tranche DCA)** are the two least-costly structured options (`RESEARCH ONLY` — requires the researcher's explicit yes and Trade Advisor's pre-trade check; no trades placed).
- **Pre-registration SHA-256:** `5cc71c859cc468ae6b8188431390c910d60c770629728253e44ed59c9b029833`

---

## 1. Summary Backtest Results (18 Independent 10%+ SPY Corrections, 1993–2026)

Data: Yahoo Finance daily `SPY` (1993-01-29 to 2026-11-20, 8,512 bars) and `^VIX`. Signals evaluated at close $t$, filled at $t+1$ open with 2 bps slippage ($0 commission), 0% cash return while waiting, hard backstop $T_{max}=30$ trading days. Forward total returns are measured on a **common clock** from $t_0+1$ open (including cash drag while waiting).

| Rule | Mean vs Recovery Bottom | Mean vs 126d Bottom | Mean Edge vs `BL_NOW` | Median Edge vs `BL_NOW` | Paid More Than `BL_NOW` | Avg Days in Cash | Backstop Hit % | 3m Fwd Return | 6m Fwd Return | 12m Fwd Return |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **`BL_NOW` (Deploy Now)** | **+16.23%** | **+8.30%** | **0.00%** | **0.00%** | **0.0%** | **0.0** | **0.0%** | **+7.05%** | **+11.92%** | **+15.31%** |
| `BL_DCA3` (3x ~4w DCA) | +17.02% | +9.19% | -1.03% | -1.67% | 66.7% | 10.0 | 0.0% | +5.93% | +10.78% | +14.15% |
| `R4_DD_LADDER` (10/15/20) | +17.14% | +9.44% | -1.26% | -0.91% | 61.1% | 17.1 | 94.4% | +5.61% | +10.40% | +13.68% |
| `R3B_SMA10_RECLAIM` (>10d SMA) | +17.43% | +9.61% | -1.51% | -2.40% | 66.7% | 5.6 | 0.0% | +5.58% | +10.42% | +13.90% |
| `R5_RSI2_HL` (RSI2<=15 + HL) | +18.35% | +10.38% | -1.95% | -1.21% | 77.8% | 4.7 | 0.0% | +5.04% | +9.73% | +13.07% |
| `R3_SMA20_RECLAIM` (>20d SMA) | +19.42% | +11.48% | -3.15% | -3.37% | 77.8% | 11.2 | 0.0% | +3.74% | +8.46% | +11.81% |
| `R2_VIX_DROP20` (VIX -20%) | +19.59% | +11.62% | -3.26% | -1.56% | 83.3% | 16.0 | 33.3% | +3.67% | +8.37% | +11.55% |
| `R1_VIX_LT25` (VIX < 25) | +20.34% | +12.37% | -4.07% | -1.84% | 77.8% | 22.9 | 55.6% | +2.75% | +7.41% | +10.60% |

### Key Takeaways & Why Waiting Lost
1. **None of the 5 bottom-timing rules beat `BL_NOW`.** All 5 had negative mean and median price edge vs deploying immediately, paid a higher price than `BL_NOW` in 61%–83% of corrections, and trailed on 3m, 6m, and 12m common-window total returns.
2. **Waiting for "confirmation" (`R1_VIX_LT25`, `R2_VIX_DROP20`, `R3_SMA20_RECLAIM`) was the worst approach** (-3.15% to -4.07% worse entry price; $p \le 0.01$ worse than `BL_NOW`). When VIX cools or SPY reclaims its 20-day moving average, the bounce has already occurred.
3. **Even in the 8 episodes with `VIX >= 30` at $t_0$ (like Fri Nov 20, 2026 VIX=35.89):** `BL_NOW` still led at **+19.20%** 12m return. In 4 of those 8 panic episodes (1997-10, 2000-04, 2015-08, 2018-02), the initial -10% / VIX>=30 close *was* the bottom (or within 1 day of it). Only **`R4_DD_LADDER`** stayed close (+0.45% median edge, 50% miss rate, +18.86% 12m return) because it put 1/3 to work immediately and reserved 2/3 for genuine -15% / -20% crashes (1998-08, 2010-05, 2011-08, 2020-02).
4. **Sensitivities don't rescue timing:** Shortening the backstop to $T_{max}=20$ trading days improved `R4_DD_LADDER` slightly (-1.08% edge vs `BL_NOW`, +14.00% 12m return) and `R1_VIX_LT25` (-2.00% edge) by getting cash into the market sooner. Adding a hypothetical 4% annual cash yield reduces the drag by only ~0.15–0.37% over these short windows. Cost stress (10 bps) shifts all strategies down by ~0.09% uniformly.

---

## 2. Sample Size & Overfitting Caveat
- **Only 18 independent 10%+ correction cycles exist in 33+ years of SPY history (1993–2026)**, and only **8** with `VIX >= 30` at the trigger.
- That is far too few independent observations to validate parameter-tuned timing rules (e.g., optimizing VIX thresholds like 25 vs 28 or RSI cutoffs like 10 vs 15). Doing so would almost certainly overfit past crashes (e.g., 2008, 2020, 2025) that had very different macro causes.
- Furthermore, because we tested 6 rules (5 primary + 1 logged SMA10 variant) plus 4 sensitivity grids, any apparent "winner" on a subset must clear multiple-testing skepticism. Here, even without penalty, **zero** timing rules beat `BL_NOW` on full-sample mean return or entry price.

---

## 3. Current Market Levels (Nov 23, 2026, ~8:30 AM PT)

- **SPY:** 52-week/all-time peak close **$779.09** (Oct 6, 2026). Fri Nov 20 close: **$689.81 (-11.46%)**, `RSI(2)` = **0.33**, `VIX` close = **35.89** (40.03 high). Live Mon Nov 23: **~$723.88 (-7.09%)**, up ~4.9% on Jensen Huang's reinstatement as NVDA CEO.
  - `-10%` close trigger = **$701.18** (already hit Fri Nov 20)
  - `-15%` close trigger = **$662.23**
  - `-20%` close trigger = **$623.27**
  - `10d SMA` = **$738.22** | `20d SMA` = **$747.81**
- **VIX:** Fri close **35.89**; live Mon Nov 23 **~27.42** (-23.6% off peak close; `R2_VIX_DROP20` triggers on a close $\le 28.71$).
- **Candidate Vehicles (SPY vs VTI daily return corr = 0.9907):**
  - **VTI** (broad US index, not yet adopted): peak **$384.30** (Aug 13), Fri **$340.02 (-11.52%)**, live **~$356.08 (-7.34%)** | `-10%` = $345.87, `-15%` = **$326.65**, `-20%` = **$307.44**.
  - **ITOT** (broad US index, not yet adopted): peak **$170.70** (Aug 13), Fri **$150.71 (-11.71%)**, live **~$157.96 (-7.46%)** | `-10%` = $153.63, `-15%` = **$145.09**, `-20%` = **$136.56**.
  - **QQQM** (existing adopted path step; adds tech/TSLA exposure): peak **$312.76** (Oct 6), Fri **$251.23 (-19.67%)**, live **~$268.77 (-14.07%)** | `-10%` = $281.48, `-15%` = **$265.85**, `-20%` = **$250.21**.
  - *Note:* VXUS is ineligible until ~Dec 21, 2026 due to the Nov 20 wash-sale window.

---

## 4. Concrete Recommended Plan for the researcher (idle cash)

1. **Primary Data-Backed Option (`BL_NOW` / Immediate or Short Post-Gap Deploy):** History says deploying the the idle cash into a broad US index (VTI/ITOT if adopted, else QQQM) beats waiting rules on average.
2. **If the researcher Wants to Time a Retest (`R4_DD_LADDER` with 20-Trading-Day Backstop = Mon Dec 21, 2026):**
   Based on the least-damaging staged rule from the study (`R4_DD_LADDER` with $T_{max}=20$ td, which trailed `BL_NOW` by only -1.08% on average and performed best in `VIX>=30` crashes), allocate **the idle cash** into 3 equal tranches (**~$540 each**):
   - **Tranche 1 (~$540):** Due at the `-10%` tier (**SPY $\le \$701.18$**, which already triggered Friday at $689.81). Can either deploy now (~$540) OR set a limit/close trigger to buy if SPY closes back below **$701.18** (or at the backstop). *(Note: waiting to re-hit $701.18 risks missing a V-bounce if Friday was the low.)*
   - **Tranche 2 (~$540):** Buy next trading day's open if SPY closes **$\le \$662.23$** (`-15%` from $779.09 high) — roughly **VTI $\le \$326.65$** / **ITOT $\le \$145.09$** / **QQQM $\le \$265.85$** (or QQQM's own `-20%` at $250.21).
   - **Tranche 3 (~$540):** Buy next trading day's open if SPY closes **$\le \$623.27$** (`-20%` from $779.09 high) — roughly **VTI $\le \$307.44$** / **ITOT $\le \$136.56$**.
   - **Hard Backstop Date — Monday, Dec 21, 2026 ($t_0 + 20$ trading days):** Deploy any remaining cash at market open on **Mon Dec 21, 2026** (or Tue Dec 22 open if triggered on Dec 21 close). This clears Nov 25 GDP/PCE, the Dec 8–9 FOMC meeting, and the Dec 21 VXUS wash-sale window without leaving cash idle indefinitely.

3. **Governance & Independent Reviewer Note:**
   - **Independent Reviewer's view:** Holding cash because credit spreads widened (`HY OAS` 352/376) is market timing; the adopted sub-regime keeps the index deploy path, and an explicit end date should be set. 
   - **Gates required before any order:** (a) the researcher's explicit **yes** on the vehicle (adopting VTI/ITOT vs using QQQM) and tranche schedule, and (b) **Trade Advisor's pre-trade gate**. No orders placed and no live rules changed.
