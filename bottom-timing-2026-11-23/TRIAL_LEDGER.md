# Trial Ledger: Bottom-Timing Cash Deployment (2026-11-23)

- **Pre-registration file:** `bottom-timing-2026-11-23/PREREGISTRATION.md`
- **Pre-registration SHA-256:** `5cc71c859cc468ae6b8188431390c910d60c770629728253e44ed59c9b029833`
- **Data snapshots:**
  - `bottom-timing-2026-11-23/data/SPY_daily_1993_2026.json` (1993-01-29 to 2026-11-20 evaluated; 8,512 completed bars)
  - `bottom-timing-2026-11-23/data/VIX_daily_1990_2026.json` (1990-01-02 to 2026-11-20 evaluated)
  - `bottom-timing-2026-11-23/data/VTI_daily_2001_2026.json` (correlation check: 0.99067 vs SPY)
  - `bottom-timing-2026-11-23/data/ITOT_1y_1d.json`, `QQQM_1y_1d.json` (current 2026 trigger levels)
- **Unit & reconciliation tests:** `test_backtest.py` — 4/4 passed.

| Trial ID | Strategy | Backstop ($T_{max}$) | Cost (bps) | Cash Yield | Mean Edge vs `BL_NOW` | Miss Rate (> `BL_NOW`) | 12m Common-Window Return | Status |
|---|---|---|---|---|---|---|---|---|
| B1 | `BL_NOW` (Deploy 100% $t_0+1$ open) | N/A | 2 | 0% | 0.00% | 0.0% | **+15.31%** | **BENCHMARK WINNER** |
| B2 | `BL_DCA3` (3x DCA $t_0+1, +11, +21$) | 21 td | 2 | 0% | -1.03% | 66.7% | +14.15% | BASELINE 2 |
| T1 | `R1_VIX_LT25` (VIX>=30 then <25) | 30 td | 2 | 0% | -4.07% (p=0.00) | 77.8% | +10.60% | **REJECTED** |
| T2 | `R2_VIX_DROP20` (VIX>=30 then -20%) | 30 td | 2 | 0% | -3.26% (p=0.01) | 83.3% | +11.55% | **REJECTED** |
| T3 | `R3_SMA20_RECLAIM` (Close > 20d SMA) | 30 td | 2 | 0% | -3.15% (p=0.00) | 77.8% | +11.81% | **REJECTED** |
| T4 | `R4_DD_LADDER` (1/3 @ -10, -15, -20%) | 30 td | 2 | 0% | -1.26% (p=0.22) | 61.1% | +13.68% | **RESEARCH ONLY** (failed promotion gate; best staged rule) |
| T5 | `R5_RSI2_HL` (RSI(2)<=15 + higher low) | 30 td | 2 | 0% | -1.95% (p=0.01) | 77.8% | +13.07% | **REJECTED** |
| T6 | `R3B_SMA10_RECLAIM` (Close > 10d SMA, logged variant) | 30 td | 2 | 0% | -1.51% (p=0.21) | 66.7% | +13.90% | **REJECTED** |
| S1 | Sensitivity: $T_{max}=20$ td (Dec 21) | 20 td | 2 | 0% | `R4_DD_LADDER`: -1.08% | 61.1% | +14.00% | Logged sensitivity |
| S2 | Sensitivity: $T_{max}=40$ td (Jan 20) | 40 td | 2 | 0% | `R4_DD_LADDER`: -1.25% | 61.1% | +13.69% | Logged sensitivity |
| S3 | Sensitivity: 10 bps cost stress | 30 td | 10 | 0% | `R4_DD_LADDER`: -1.26% | 61.1% | +13.59% | Logged sensitivity |
| S4 | Sensitivity: 4% hypothetical cash yield | 30 td | 2 | 4% (hyp.) | `R4_DD_LADDER`: -1.00% | 61.1% | +13.98% | Logged sensitivity |
