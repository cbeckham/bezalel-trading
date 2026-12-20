# Mike Investing quant rundown (preliminary — awaiting SCAN_DELTA)

Cutoff **2026-11-04**. Pretax. $930.66. No trades activated. Reuses CBOE VIX + audited severity engine.

## Coverage
- Corpus at start: 262 posts / 67 call candidates (scan may still extend).
- F2 skipped (no measurable fear/greed). F5 overnight only; intraday windows **not** tested (no minute data).
- Survivorship: F6 5-name list chosen in Jul 2026 from then-popular names — **ex-post universe bias**.

## F1 VIX cycle (note_tweet sell **under $14**)
- Strict **VIX < 14** severity 25/45: end **$6560**, CAGR 0.0595, MaxDD -0.5045, trades 25, illegal exits []
- Compare **VIX ≤ 15** (prior chart approx): end **$6945** (matches audited v2).
- Delta (lt14 − le15) end $: **-384.28** (stricter exit slightly worse).
- Still far behind SPY buy&hold (~$29.6k); ≈ ties / slightly under hypothetical 6% depending on exit.

## F3 VIX>40 → +30% SPY 12m “95% accuracy”
- **Independent** first cross >40, hold 252d: n=9, hit_rate **33.3%** (claim 95%), median 24.1%, worst -14.7%, all pre-author.
- **Claim fails** on official CBOE history under frozen rules.

## F6 ATH-sell / −40/−50/−60 reload (RKLB ASTS IREN ONDS OUST)
- Common window portfolio (cash until first −40% tier, 1/5 sleeves): end **$2350**, CAGR 0.2052, MaxDD -0.6806, vs flat6 $1243, vs SPY BH $1625.
- **Caveat:** universe selected Jul 2026; not a pre-specified investable set in 2021. Not true OOS.

## F4/F7/F8 dated events (next open after post; no same-day earlier open)
family             post_id asset entry_date  20d_ret   60d_ret  126d_ret  author_horizon_ret  named_date_ret hit_target_696 hit_target_702 path_2026-04-30_ok path_2026-06-10_ok
    F4 2032871478534844830   SPY 2026-03-16 0.041857  0.088320  0.139195            0.050079             NaN            NaN            NaN                NaN                NaN
    F7 2036628990551539765  MSFT 2026-03-25 0.103019 -0.023306  0.326403                 NaN             NaN            NaN            NaN                NaN                NaN
    F7 2094623792488157457   VST 2026-09-01 0.015213       NaN       NaN                 NaN             NaN            NaN            NaN                NaN                NaN
    F8 2114035967598235819   SPY 2026-10-26      NaN       NaN       NaN                 NaN       -0.008567            NaN            NaN                NaN                NaN
    F8 2035132736331985344   SPY 2026-03-23 0.069917  0.125959  0.181178                 NaN             NaN           True           True                NaN                NaN
    F8 2035424288409317869   SPY 2026-03-23 0.069917  0.125959  0.181178                 NaN             NaN            NaN            NaN               True              False
    F8 2094951501256872313   SPY 2026-09-02 0.004508       NaN       NaN                 NaN        0.002720            NaN            NaN                NaN                NaN

- F8 Jun~$615 path: **miss** (min near date ~725). Apr~$690 top: price traded above 690 (max~748) — “top near 690” not a clean hit.
- Oct 30 bottom call: from next open entry, ret to Oct 30 ≈ **−0.9%**.

## F5
{
  "n": 5494,
  "mean": 0.00034084726897423077,
  "median": 0.0005732882988824795,
  "pct_pos": 0.5573352748452858,
  "worst": -0.10448516595491886,
  "best": 0.06132545877938256,
  "naive_end": 5258.531722448412,
  "note": "Overnight close->next open on daily data. Intraday 9:30-10 and 14:00-15:00 ET NOT tested \u2014 no public minute data in this environment; do not fabricate."
}

## CALLS book
{
  "n_posts": 67,
  "n_with_20d": 37,
  "mean_20d": -0.055093381219060635,
  "median_20d": -0.021505454268615453,
  "mean_excess_20d": -0.06185427530344827,
  "stance_counts": {
    "priced_targets": 29,
    "conditional": 20,
    "buy_bias": 18
  },
  "spcx_posts": 4,
  "spcx_note": "Yahoo lists SPCX as Space Exploration Technologies Corp. equity NMS \u2014 verify issuer identity before any action; a standing exclusion may still apply"
}
- Mature 20d posts: 37
- Mean/median 20d eq-wt basket: -5.51% / -2.15%
- Mean excess vs SPY 20d: -6.19%
- Overlapping recurring tickers ⇒ signals not independent; cannot run all baskets at once on $930.
- SPCX: Yahoo NMS “Space Exploration Technologies Corp.” — verify identity; standing user ban may apply.

## Conclusion
No family produces a clean, robust edge suitable to activate on the MCP account. F3’s 95% claim is false under test. F1 remains inferior to buy&hold. F6 looks strong only with heavy survivorship caveats. Call book is mixed with large dispersion.

Awaiting SCAN_DELTA for incremental posts.