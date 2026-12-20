# AUDIT — Mike Investing final quant (supersedes quant/results/RUNDOWN_PRELIM.md)
Code: quant/code/run_final.py (F1–F9, F6), quant/code/run_calls_final.py (call book). Cutoff 2026-11-04 close (Nov 5 bar in raw files is ignored). $930.66 start, pretax, 10 bps/side (25 bps sensitivity), signal close -> next regular open, cash = IRX->SHV->BIL daily, split/div-adjusted prices; nominal targets checked on raw (unadjusted) prices.
Scan integrated: SCAN_DELTA.md (500 newest originals continuous 2026-02-11 7:40 PM PT -> 2026-11-05 9:38 AM PT; 531 unique incl. search back to 2025-11-12; 500 cap hit, not full 12 months).

## Fixes vs preliminary
- F6: ATH now seeded from full pre-start price history (Yahoo split-adjusted, incl. SPAC era) + "operating history" sensitivity (de-SPAC/IPO dates: RKLB 2021-08-25, ASTS 2021-04-07, OUST 2021-03-12, IREN IPO 2021-11-17, ONDS Nasdaq series starts 2020-12-04; ONDS OTC history absent). RSI14 warmed on full history. Tier budget = 1/3 of sleeve cash frozen at cycle start (fixed-initial-budget sensitivity reported). Each tier once per cycle, multi-tier same-day = separate next-open buys, cash capped (assert no negative cash). T-bill interest on idle cash. Both sell variants: text "sell every new ATH" (full exit next open) and image "Trim 1/2" (half of position next open after EVERY new record close). Fresh-cash and already-owned starts. Post window starts 2026-07-27 open (post Sat 2026-07-25 9:49 AM PT); NOT annualized.
- F1: exact text exit "back under $14" = strict VIX close <14 is primary; <=15 and <=15.5 chart-band sensitivities.
- F2: CNN Fear & Greed history retrieved (public CNN dataviz endpoint, 2020-09-01 -> cutoff, saved raw/CNN_fear_greed_graphdata_20200901.json); first point (50.0 placeholder) skipped. Buy on CNN "extreme fear" label, sell on "extreme greed" (CNN numeric bands <=25 / >=75 give identical trades). Zones are from author's image; numbers are CNN's, labelled assumption.
- F3: strict >40 and >=40 identical; 252-session non-overlap; all 9 events pre-post (2025-04-04 event's outcome realized after the 2026-03-14 post); no post-claim events (max 2026 VIX close 31.05).
- Events: post timestamps from corpus created_at, converted to ET; entry = first regular open strictly after post (same-day open only if posted before 9:30 ET). Horizon N = close of session entry_index+N. F4 30 calendar days scored as such (exit last close <= entry+30d), not 21 sessions.
- Path calls: rules frozen two-sided (+/-2%) with date windows before checking.
- Call book: rebuilt from ALL 177 corpus posts with cashtags (674 post-ticker rows), per-asset stance: prospective_long 354 rows/81 posts; conditional_priced_level 45; conditional_undefined 87; retro_brag 64; avoid_or_negative 9; unclear_excluded 61; macro/index 54. Promo posts excluded. 36 missing tickers fetched from Yahoo chart API (2025-01-02+); 0 missing now, 0 incomplete baskets. Headline = prospective unconditional long baskets (equal weight within post). Conditional levels scored as limit fills (fill = min(open, level) within 60 sessions). Avoid != short. Targets listed in CALLS_targets.csv; none with deadline Dec 2026+ counted.
- SPCX identity: SEC company_tickers.json maps SPCX -> CIK 1181412 "SPACE EXPLORATION TECHNOLOGIES CORP"; Yahoo series begins 2026-06-12.

## Known limitations (honest)
- Per-asset stance is rule-based regex (code), not hand-labelled for all 674 rows; spot check of ~20 rows found residual errors (e.g. 2026-05-28 "Trump called DELL at $230" retro reference labelled conditional level). 395/531 corpus texts are long-form; some may be truncated (flag likely_truncated).
- Repeated overlapping baskets are not independent; not investable all at once with $930. 126-session results cover only posts before ~May 2026.
- F6 universe chosen by author in Jul 2026 = survivorship/look-ahead for the 2021-start test.
- F5 intraday windows untested (no minute data); "& so on" tiers beyond -60% not modelled; RSI threshold (30) is our assumption.
- F2 sample ~6y, 13 trades.
- 2026-11-05 (after cutoff) SPY low 732.71 broke the Oct 30 low 750.36 — outside cutoff, noted only.
