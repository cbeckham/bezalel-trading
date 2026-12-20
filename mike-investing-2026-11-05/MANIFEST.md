# Mike Investing (@MrMikeInvesting) — Recommendation Manifest
**For:** quant backtest workstream (do NOT re-run VIX panic-buy numerical work here)  
**Prepared:** 2026-11-05 America/Los_Angeles  
**Handle:** @MrMikeInvesting (id `1260552306782810112`)  
**Seed post:** https://x.com/MrMikeInvesting/status/2118138990662688996  
**Scope requested:** trailing 12 months through 2026-11-05; original posts; up to 500  
**This package:** evidence extraction + rule inventory ONLY — **no numerical backtests**

---

## 1. Scan coverage (exact)

| Item | Value |
|------|-------|
| Tools | Built-in public `x` namespace only: `get_users_by_username`, `get_users_posts`, `search_posts_all`, `get_posts_by_id(s)`. No `user-X`, no browser, no direct API keys. |
| Limits observed | max_results 25/call; ~30 reads/min; ~1000/day |
| Unique posts in corpus | **262** |
| Chronological timeline pages | **7** pages × 25 = **175** original posts (`exclude=retweets,replies`) |
| Timeline date span | **2026-07-30 → 2026-11-05** (newest first; `next_token` still available — not exhausted) |
| Targeted-search fill | Posts back to **2025-11-12**; rule/TA keyword searches largely exhausted (`result_count:0` on further pages) |
| Full-window unique span | **2025-11-12T03:51:35Z → 2026-11-05T17:38:48Z** |
| Cap vs request | **Did not reach 500** originals; timeline only covers ~3 months continuously; earlier months via keyword/search + id fetches |
| Media | Many posts have charts; **note_tweet used when present**. Chart OCR / alt_text generally empty — image-only claims without note_tweet may be incomplete |
| Truncation | Seed VIX claim restored from primary `note_tweet` on `get_posts_by_id`. Never invented truncated endings |
| Missing | Full year continuous timeline; replies/QTs; deleted posts; private Discord “account challenge” trade feeds (promo links only) |

### Search queries used
1. `from:MrMikeInvesting (VIX OR RSI OR "moving average" OR SMA OR EMA OR breadth OR seasonality OR "buy the dip" OR "sell when") -is:retweet -is:reply`
2. `from:MrMikeInvesting ("buy $" OR "buying $" OR "sell $" OR "selling $" OR "add $" OR "loading $" OR "long $" OR "short $" OR "top pick" OR "must buy" OR "calling") -is:retweet -is:reply` (+ later variants with `no brainer`, `bear trap`, `bottom`, `don't chase`, `avoid`)
3. `from:MrMikeInvesting (RSI OR "200 day" OR "50 day" OR "moving average" OR MACD OR "put call" OR AAII OR fear OR greed OR seasonality OR Santa OR "sell in May") -is:retweet -is:reply`
4. `from:MrMikeInvesting ("overnight" OR "2-3 PM" OR "9:30" OR "time periods" OR SPCX OR "don't miss these" OR "7 stocks" OR "5 stocks" OR "8 stocks" OR McClellan OR "200EMA" OR "200SMA") -is:retweet -is:reply`
5. Timeline: `get_users_posts` id=1260552306782810112, `start_time=2025-11-05`, `end_time≈2026-11-05`, exclude retweets+replies

### Raw artifacts
- `mike-investing-2026-11-05/raw/*.json` (+ `*.clean.json`)
- `mike-investing-2026-11-05/inventory/posts_corpus.json` (+ `.ndjson`)
- `mike-investing-2026-11-05/inventory/stock_call_candidates.json`
- `mike-investing-2026-11-05/inventory/rule_families.json`

---

## 2. Rule families (deduped; ~8 distinct — no padding)

### F1 — VIX panic / cycle buy-sell *(KNOWN — classify only; other quant owns numerical test)*
- **Type:** (a) mechanical strategy  
- **Canonical claim (seed note_tweet):** Buy stocks when VIX **$25–$30**; buy more at **$45+**; sell when VIX **back under $14**; repeat.  
  Source: https://x.com/MrMikeInvesting/status/2118138990662688996 (2026-11-05)  
- **Repeated variants (thresholds drift):** buy at **$30** (not 25–30); add at **$40+ / $45+ / $50**; sell at **$14**. Examples:  
  - https://x.com/MrMikeInvesting/status/2110903364049674308 (2026-10-16)  
  - https://x.com/MrMikeInvesting/status/2031558313062654067 (2026-03-11) — add at **$50**  
  - https://x.com/MrMikeInvesting/status/2039114434992361514 (2026-03-31) — add at **$40+**  
- **Author-stated:** assets = “stocks” (unspecified basket); entry/exit = VIX levels; sizing = “buy even more” at panic; timeframe = cycle/repeat; no stop.  
- **Missing:** which stocks/ETF; exact trigger (close vs intraday); lag; position size %.  
- **OUR ASSUMPTION (frozen for later worker, not optimized):** Use seed thresholds 25–30 / 45+ / <14 on VIX close; proxy portfolio = SPY; equal weight; no leverage; signal on daily close.  
- **Testability:** full historical backtest feasible; **holdout** = post-date of each post vs pre-sample. **Other worker already covering — do not duplicate.**  
- **Readiness:** CLASSIFY ONLY.

### F2 — Fear/greed slogan (“buy fearful / sell greedy”)
- **Type:** (c) vague / non-testable without proxy  
- Claim: https://x.com/MrMikeInvesting/status/2111854096898724348 (2026-10-18)  
- Missing: measurable fear/greed input.  
- **OUR ASSUMPTION (if forced):** map to CNN Fear&Greed or VIX z-score — **labeled assumption**, not author-stated.  
- **Testability:** only with assumed proxy → event/mech hybrid; low fidelity. Prefer skip or sensitivity only.

### F3 — VIX>40 → +30% SPY 12m forward “95% accuracy”
- **Type:** (a) mechanical historical claim / event-stat  
- Claim: when VIX above $40, 12m forward SPY return 30%+ with “95% accuracy”.  
  https://x.com/MrMikeInvesting/status/2032880266260394170 (2026-03-14)  
- Also calendar claim: April relief; May–late June VIX to $44+ top.  
- **Missing:** entry lag, sample period for “95%”, sell rule beyond 12m hold.  
- **OUR ASSUMPTION:** On first daily VIX close ≥40, buy SPY, hold 252 trading days; count hit rate of ≥+30%; separate pre-2026-03-14 history vs post holdout.  
- **Testability:** backtestable claim audit + dated calendar subclaims = event study.

### F4 — McClellan + RSI “most oversold” → SPY bounce / ATH then collapse
- **Type:** (a)/(b) hybrid — mechanical setup + dated event  
- https://x.com/MrMikeInvesting/status/2032871478534844830 (2026-03-14): McClellan & RSI most oversold since Apr 2025; next 30 days wealth; prior → ATH then collapse.  
- Related: https://x.com/MrMikeInvesting/status/1992637343141114335 (2025-11-23) put-volume + RSI/McClellan → SPY $702+.  
- **Missing:** exact McClellan/RSI thresholds; which McClellan series.  
- **OUR ASSUMPTION:** Use common McClellan Oscillator daily; RSI(14) on SPY; treat “most oversold since DATE” as relative min since that date; forward returns 5/20/60d from post date as **event study** (primary), optional mechanical rebuild as secondary.  
- **Testability:** event study high; clean mechanical rebuild medium (threshold not stated).

### F5 — Intraday time-of-day focus windows
- **Type:** (a) mechanical (session filter)  
- https://x.com/MrMikeInvesting/status/2112319946499956846 (2026-10-19): trade only Overnight, **2–3 PM**, **9:30–10 AM**; “less is more”.  
- **Missing:** instrument, long/short, entry logic inside window, timezone (assume US equity RTH ET).  
- **OUR ASSUMPTION:** SPY or ES; compare mean return / volatility of returns realized in those windows vs rest of day; no directional edge claimed beyond “focus” — interpret as **when to trade**, not what.  
- **Testability:** session-return descriptive study; weak as alpha rule without direction.

### F6 — Volatile-name ATH-sell / deep-drawdown reload
- **Type:** (a) mechanical  
- https://x.com/MrMikeInvesting/status/2081059274281685405 (2026-07-25): On RKLB, ASTS, IREN, ONDS, OUST — sell every new ATH; buy back at −40/−50/−60% drawdowns; load when RSI extremely oversold; repeat. Explicitly anti-buy&hold.  
- **Missing:** “extremely oversold” RSI number; partial vs full size; what counts as ATH (daily close?).  
- **OUR ASSUMPTION:** Daily closes; ATH = prior max close since entry cycle start; sell 100% at ATH; scale in 1/3 at −40/−50/−60%; RSI(14)<30 optional filter; universe fixed to those 5 tickers as of post date.  
- **Testability:** backtestable per ticker; watch **corporate actions/delistings**; post-date holdout from 2026-07-25.

### F7 — Single-name technical “touch” buys (200SMA / 200EMA)
- **Type:** (b) timestamped event calls (+ weak mechanical family)  
- MSFT at 200SMA: https://x.com/MrMikeInvesting/status/2036628990551539765 (2026-03-25) — “generational buy”.  
- VST at 200EMA: https://x.com/MrMikeInvesting/status/2094623792488157457 (2026-09-01).  
- **Missing:** exit; hold period; whether rule generalizes beyond named tickers.  
- **OUR ASSUMPTION for event study:** buy at next open after post; hold 20/60/126 trading days; report path — **not** a fitted MA crossover system unless testing “first touch of 200SMA after −30% from ATH” as separate mech hypothesis (labeled assumption).  
- **Testability:** event study primary; generalized MA-touch secondary.

### F8 — Dated macro “bear trap / bottom” forecasts (calendar event studies)
- **Type:** (b) timestamped macro calls  
- Oct 30 2026 ultimate bear-trap bottom: https://x.com/MrMikeInvesting/status/2114035967598235819 (2026-10-24); confirmed narrative https://x.com/MrMikeInvesting/status/2115250383022940163 (2026-10-28).  
- Mar 20/21 2026 SPY bottom ~$645 then $696/$702: https://x.com/MrMikeInvesting/status/2034824079480389714 , https://x.com/MrMikeInvesting/status/2035132736331985344 .  
- SPY path Apr top ~$690 → early June ~$615: https://x.com/MrMikeInvesting/status/2035424288409317869 (2026-03-21).  
- Sep 2026: VIX spike $25–30 then rip by EOM; buy semis/energy/neo-cloud/defense on pullback: https://x.com/MrMikeInvesting/status/2094951501256872313 (2026-09-02).  
- Midterms face-ripper script: https://x.com/MrMikeInvesting/status/2105822922208108805 (2026-10-02).  
- **Testability:** **event study only** (forward returns from call date to named horizon); not a rolling mechanical rule. Include misses.

---

## 3. Timestamped individual-stock / basket calls (category b)

**Policy for quant:** Within sampled coverage, preserve **all** discoverable priced/list calls in `stock_call_candidates.json` (67 posts) — **do not cherry-pick winners**. Include neutral/negative (“don’t chase MU/SNDK”). Check delistings/issuer actions.

### Illustrative priced baskets (not exhaustive — see JSON)
| Date (UTC) | URL | Claim (concise) | Assets / prices | Exit/horizon stated | Gaps |
|------------|-----|-----------------|-----------------|---------------------|------|
| 2026-02-06 | [201961332…](https://x.com/MrMikeInvesting/status/2019613321922588872) | Dip buys; higher by Dec | AMZN 195, AMD 165, IBIT 34, ONDS 7, TSLA 380, MSFT 390, RKLB 60, ASTS 90 | By December | No stop |
| 2026-06-11 | [206521369…](https://x.com/MrMikeInvesting/status/2065213693374128518) | Load pullback + EOY targets | NOW 100→180+, MRVL 280→400+, ORCL 180→320+, INTC 115→180+, NVDA 205→255+, QCOM 200→340+, ASTS 100→180+, RKLB 120→210+ | EOY targets | Path dependency |
| 2026-07-18 | [207849936…](https://x.com/MrMikeInvesting/status/2078499360577376665) | Must buy on dip | NBIS, RKLB, OUST, BE, DOCN, NOW, ADBE | “2–3 months” lookback | No entries $ |
| 2026-07-08 | [207467915…](https://x.com/MrMikeInvesting/status/2074679159025000621) | **Don’t chase** MU & SNDK after huge runs; buy others | Avoid MU/SNDK; buy ZETA, FCEL, NBIS, NOW, OUST | Later thank-you | Negative call — keep |
| 2026-10-21 | [211304798…](https://x.com/MrMikeInvesting/status/2113047989086220603) | Buy SPCX every substantial pullback; $800–$1000 in 2–3y | SPCX | 2–3 years | “Substantial” undefined; **SPCX liquidity/listing caveats** |
| Recurring lists | many | “5/7/8 stocks to 10x / generational” | Heavy NBIS, BE, IREN, NOW, PLTR, VST, ZETA, RKLB, ASTS, CRWV… | Vague months/years | Marketing cadence; treat as **repeated long-bias basket**, not independent signals |

**OUR ASSUMPTION for call book:** Entry = next regular-session open after post `created_at` (ET); horizons = author horizon if stated else 20/60/126d + to EOY if EOY target; equal weight within basket; no options; corporate actions adjusted. **Holdout:** performance after post date only for “live” score; pre-history for context not alpha.

---

## 4. Vague / non-testable / unmatured (category c) — do not force-fit
- Discord/$100→$100k “account challenge” promo posts (no public trade log in X sample).  
- “Generational wealth”, “mark my words”, narrative geopolitics TACO/ceasefire scripts without numeric market rule.  
- White House / Trump / Jensen “telling you to buy” attribution posts (unless they name tickers+prices → then category b).  
- Breadth “S&P 500 $10,000+ 2027 PT” multi-step FED gameplan without entry (https://x.com/MrMikeInvesting/status/2111911861578875218).  
- Fear/greed without metric (F2).

---

## 5. What can be backtested vs event study vs untestable

| ID | Family | Backtest? | Event study? | Untestable? | Priority note |
|----|--------|-----------|--------------|-------------|---------------|
| F1 | VIX cycle | YES | also | — | **Owned by other quant — skip numerical here** |
| F2 | Fear/greed slogan | only w/ assumed proxy | — | mostly | Low |
| F3 | VIX>40 → +30% 12m | YES (claim audit) | calendar subclaims | — | Medium |
| F4 | McClellan/RSI oversold | medium (needs assumed thresholds) | YES | — | Medium |
| F5 | Time windows | descriptive YES | — | direction missing | Low |
| F6 | ATH sell / −40−60 reload | YES | — | — | **High new mechanical** |
| F7 | 200SMA/EMA touches | weak general | YES per ticker | — | Medium |
| F8 | Dated bottoms/paths | no rolling | YES | — | High for honesty (include fails) |
| Calls | Priced/list baskets | — | YES book | promo noise | High — full book in JSON |

---

## 6. Readiness & caveats for quant handoff
1. **Do not optimize** parameters to fit; use frozen assumptions labeled above.  
2. **Deduped** VIX family repetitions — one strategy, many posts; threshold drift documented.  
3. Coverage is **honestly incomplete** vs 500 full-year originals; extend timeline pagination with remaining `next_token` if fuller sample required (`users_posts_p07` next_token in raw).  
4. **SPCX** and any OTC/private-adjacent tickers need listing/survivorship checks.  
5. Charts without `note_tweet` may hide extra rules — flag media posts in corpus `has_media=true` if re-read needed.  
6. No trades/Pages/messages from this pass.

**Primary handoff path:** `mike-investing-2026-11-05/MANIFEST.md`  
**Machine inventory:** `inventory/rule_families.json`, `inventory/posts_corpus.json`, `inventory/stock_call_candidates.json`
