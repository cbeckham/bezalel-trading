# SCAN_DELTA.md — timeline completion + classification delta
**Date:** 2026-11-05 America/Los_Angeles  
**Authorizes:** user **Prior manifest:** MANIFEST.md (quant may use in parallel) — **integrate this delta**

## 1. Chronological completion result

| Metric | Value |
|--------|-------|
| Prior timeline pages/originals | 7 pages / 175 |
| Final timeline pages saved | **21** (`users_posts_p01`…`p21`) |
| Unique timeline originals retrieved | **521** (all pages) |
| **Inventory continuous sample** | **`timeline_500.json` = 500** (cap hit) |
| Cap vs exhaustion | **HIT 500 CAP** — `next_token` still present on p21 (`7140dibdnow9c7btwoxgfkm9f0979yh3z4rvq7qfk7y9g`); trailing-12-month start 2025-11-05 **not** reached by continuous timeline |
| Continuous date range (500 newest originals) | **UTC 2026-02-12T03:40:47.000Z → 2026-11-05T17:38:48.000Z** |
| Same range PT | **2026-02-11 19:40 PST → 2026-11-05 09:38 PST** |
| Total unique corpus (timeline+prior search) | **531** |
| New unique ids vs prior 262 corpus | **269** |
| Rate limit | Honored via ~15–20s pauses; 25/call |

**Stop reason:** user-authorized **500 timeline originals cap** (not API block). Remaining token available if quant wants pre-2026-02 continuous depth.

## 2. VIX seed provenance (retain exact)

- **URL:** https://x.com/MrMikeInvesting/status/2118138990662688996  
- **created_at UTC:** `2026-11-05T00:31:03.000Z`  
- **America/Los_Angeles:** **2026-11-04 16:31:03 PST** (calendar **Nov 4 PT**, not Nov 5 local)  
- **Full note_tweet (locked):** includes **sell stocks when $VIX is back under $14** — see `raw/vix_seed_get_posts_by_id.json` + corpus `note_tweet_locked`  
- **Source tool path:** `x.get_posts_by_id` → saved `raw/vix_seed_get_posts_by_id.json`  
- **Image:** `raw/images/vix_seed_HWUkL5lWYAAsok1.jpg` — chart bands ~**28–30 buy stocks**, ~**14–15.5 sell stocks**, spike **>50 buy as much as possible**. Text canonical remains under-$14 / 25–30 / 45+.

## 3. Delta families (quant must merge)

| ID | Change | Detail |
|----|--------|--------|
| **F1** | Image nuance | Exit band on chart ~14–15.5; buy zone ~28–30; PT date fix Nov4. Still classify-only for numerical (other worker). |
| **F2** | **UPGRADED** vague→mechanical | CNN Fear&Greed image annotates **Extreme Fear=BUY**, **Extreme Greed=SELL** (`raw/images/fear_greed_HU7QG7cWcAAVCqS.jpg`). Frozen: ≤25 buy / ≥75 sell SPY. |
| **F6** | Image nuance | ATH action = **Trim 1/2** not full exit (`ath_script_HOFoYZnWkAAwPwd.jpg`). Update assumption. |
| **F9** | **NEW** | Drawdown taxonomy −5/−10/−20/−30/−50 + 2–3wk V-shape to SPY ATH claim (2026-06-11). Taxonomy untestable as alpha; dated V-shape = event study. |

No other new mechanical families found in continuous delta (no AAII/put-call/seasonality engines).

## 4. Call book delta (continuous timeline_500)

File: `inventory/callbook_classified_timeline500.json` + appended `stock_call_candidates.json`

| | Count |
|--|--|
| Timeline call-like posts | 174 |
| **Promoted prospective** (buy_now / conditional_wait / priced watchlist) | **107** |
| **Excluded** (retro_brag / unclear / negative-only) with reasons | **67** |
| New candidates appended vs prior 67 | **111** (file now 178) |
| New promoted among timeline | see `is_new_vs_prior_manifest` in callbook |

**Policy retained:** promote only prospective; preserve exclusions+reason; keep negative/avoid (e.g. don’t chase) as non-long calls.

### Notable new priced prospective examples (from continuous pages)
- 2026-07-28 [208193564…](https://x.com/MrMikeInvesting/status/2081935644763296109): NOW 105, PLTR 131, NBIS 180, … GOOGL 320 (buy below fair value list)
- 2026-07-15 [207752046…](https://x.com/MrMikeInvesting/status/2077520465044619704): silent-correction basket NBIS 199 … PATH 12
- 2026-07-29 timeline watchlist: MRVL/NBIS/MU/AMD priced (p08)
- Conditional: SPCX every pullback; F6 ATH trim still primary mechanical stock script

## 5. Images read (critical only)
- `vix_seed_*.jpg` — F1 bands  
- `fear_greed_*.jpg` — F2 upgrade  
- `ath_script_*.jpg` — F6 trim 1/2  
- `downside_levels_*.jpg` — SPY path chart accompanying F9 text  
- `silent_corr_*.jpg` — NBIS wave PT (call support, not new family)  
- `vix_rule_HUtva.jpg` — same F1 family confirmation  

## 6. Files touched (append/preserve)
- `raw/users_posts_p08`…`p21` (+clean)  
- `inventory/timeline_500.json` **NEW**  
- `inventory/posts_corpus.json` / `.ndjson` updated  
- `inventory/rule_families.json` updated (F1/F2/F6/F9)  
- `inventory/callbook_classified_timeline500.json` **NEW**  
- `inventory/stock_call_candidates.json` appended  
- `raw/vix_seed_get_posts_by_id.json`, `raw/images/*`  
- **This file** `SCAN_DELTA.md`  
- Prior `MANIFEST.md` left in place for parallel quant; treat SCAN_DELTA as mandatory merge patch.

## 7. Still not done / caveats
- Continuous timeline does **not** cover Nov 2025–Feb 11 2026 (cap). Earlier window only via prior keyword sample.  
- No numerical backtests.  
- Not every chart OCR’d.  
