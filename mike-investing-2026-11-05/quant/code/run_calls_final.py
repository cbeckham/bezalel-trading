#!/usr/bin/env python3
"""Final call book: every corpus post with cashtags, per-asset stance, next-open-after timestamp entry."""
import json, re, sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).parent))
from run_final import load, SPY, CAL, CUT, next_open, pt, flat6_ret, OUT, BASE, RAW
posts = json.load(open(BASE/'inventory/posts_corpus.json'))
tl = {p['id'] for p in json.load(open(BASE/'inventory/timeline_500.json'))} if isinstance(json.load(open(BASE/'inventory/timeline_500.json')), list) else set()
MACRO = {'SPY','SPX','QQQ','VIX','DXY','BTC','ES','NDX','IWM','DJI','TLT','KOSPI','USO','GLD','SLV','ETH','CL','BRENT','WTI','US10Y','TNX','SOX','SMH'}
PROMO = re.compile(r'challenge|private group|free group|join|like this post|discord', re.I)
RETRO = re.compile(r"\bcalled\b|\bmissed\b|\bran\b|went from|told you|if you (had )?(bought|missed|listened)|were up|congrat|thank|since I|alerted|nailed|first he|next he|\bwas at\b|already (up|ran)|\+\d+%|\d+% (gain|run)|exploded|ripped|I (said|posted|shared)", re.I)
AVOID = re.compile(r"don.?t chase|do not chase|avoid|stay away|\bsell\b|\bshort\b|bag ?hold|stage 4|declin|free fall|overvalued|bubble|dump", re.I)
COND = re.compile(r"pullback|pull back|\bdip\b|dips\b|correction|if .{0,40}(drop|fall|hit|correct|retrace)|buy (it )?at \$|buy more at|buy even more at|\bunder \$|\bbelow \$|on weakness|\bretest", re.I)
LONG = re.compile(r"\bbuy|load|\bown\b|must|10x|\d+x\b|generational|accumulat|bullish|don.?t miss|no brainer|no-brainer|undervalued|focus|breakout|break out|\brip\b|names you|stocks? to|before they|setup|set up|heavy|size|millionaire|wealth|cheap|discount|target|\$\d+\+", re.I)
TGT_DL = re.compile(r"(by|before|within|in|into) (EOY|end of (the )?year|year end|december|dec|20\d\d|\d+ ?(months?|years?|weeks?|days?)|mid[- ]\w+|early \w+|late \w+|q\d|summer|spring|fall)", re.I)
px_cache = {}
def P(t):
    if t not in px_cache:
        try: px_cache[t] = load(t)
        except Exception: px_cache[t] = None
    return px_cache[t]
rows = []
for p in posts:
    tick = list(dict.fromkeys(p.get('cashtags') or []))
    if not tick: continue
    txt = p['text']; ts = p['created_at']
    ent = next_open(ts)
    base = dict(post_id=p['id'], url=p['url'], created_utc=ts, created_pt=pt(ts), entry_session=str(ent.date()) if ent is not None else None,
                in_timeline500=p['id'] in tl, text_len=len(txt), likely_truncated=bool(len(txt) >= 270 and 't.co' in txt[-30:]))
    promo = bool(PROMO.search(txt))
    sents = re.split(r'(?<=[\.\!\?…])\s+|\n+', txt)
    for t in tick:
        r = dict(base, ticker=t)
        ss = ' '.join(s for s in sents if f'${t}' in s.upper() or f'${t}'.lower() in s.lower()) or txt
        prices = [float(x.replace(',', '')) for x in re.findall(r'\$' + t + r'[^\$\n]{0,25}?\$(\d[\d,]*\.?\d*)(?![\d%xX])', ss, re.I)]
        prices += [float(x.replace(',', '')) for x in re.findall(r'(?:at|is currently|currently|now) \$(\d[\d,]*\.?\d*)(?![\d%xX])', ss)]
        tgts = [float(x.replace(',', '')) for x in re.findall(r'\$(\d[\d,]*\.?\d*)\+', ss)]
        px = P(t) if t not in MACRO else None
        prev = None
        if px is not None and ent is not None:
            h = px.loc[:ent].iloc[:-1] if ent in px.index else px.loc[:ent]
            prev = float(h.raw_Close.iloc[-1]) if len(h) else None
        r['prev_raw_close'] = prev
        lvl = [x for x in prices if prev and 0.5*prev <= x < prev*0.95 and x not in tgts]
        far = [x for x in prices if prev and x < 0.5*prev]
        cur = [x for x in prices if prev and 0.95*prev <= x <= 1.05*prev]
        r['quoted_prices'] = ';'.join(str(x) for x in prices); r['targets'] = ';'.join(str(x) for x in tgts)
        dl = TGT_DL.search(ss); r['target_deadline_text'] = dl.group(0) if (dl and tgts) else ''
        if t in MACRO: st, why = 'excluded_macro_index', 'index/macro symbol; scored in F-events where dated'
        elif promo: st, why = 'excluded_promo', 'account-challenge/group promo'
        elif AVOID.search(ss) and not re.search(r"\bbuy", ss, re.I): st, why = 'avoid_or_negative', 'negative wording in ticker sentence'
        elif RETRO.search(ss) and not re.search(r"\b(buy|load|don.?t miss|next|now|currently|expect)", ss, re.I): st, why = 'retro_brag', 'past-performance wording, no forward instruction'
        elif far and not lvl and not cur and not COND.search(txt): st, why = 'unclear_excluded', f'quoted price {min(far)} <50% of prior close {prev}: historical reference, not an entry'
        elif COND.search(txt) and lvl: st, why = 'conditional_priced_level', f'buy level {min(lvl)} below prior close {prev}'
        elif COND.search(txt): st, why = 'conditional_undefined', 'pullback/dip/conditional wording without numeric level'
        elif lvl and not cur: st, why = 'conditional_priced_level', f'quoted level {min(lvl)} >5% below prior close {prev}: treated as limit, not market buy'
        elif LONG.search(txt): st, why = 'prospective_long', 'forward bullish/buy wording'
        else: st, why = 'unclear_excluded', 'no explicit forward buy/avoid wording (news/commentary)'
        r['stance'] = st; r['reason'] = why
        r['limit_level'] = min(lvl) if st == 'conditional_priced_level' else None
        r['data'] = 'ok' if px is not None else ('n/a' if t in MACRO else 'MISSING_PRICE_DATA')
        if px is not None and ent is not None and ent in px.index:
            i = px.index.get_loc(ent); si = SPY.index.get_loc(ent)
            for n in (20, 60, 126):
                if i+n < len(px) and px.index[i+n] <= CUT and si+n < len(SPY):
                    for bps in (10, 25):
                        a = px.Close.iat[i+n]*(1-bps/1e4)/(px.Open.iat[i]*(1+bps/1e4))-1
                        b = SPY.Close.iat[si+n]*(1-bps/1e4)/(SPY.Open.iat[si]*(1+bps/1e4))-1
                        r[f'r{n}_{bps}'] = a; r[f'spy{n}_{bps}'] = b
                    r[f'six{n}'] = flat6_ret(ent, px.index[i+n])
            r['r_to_cut'] = px.Close.iat[-1]/px.Open.iat[i]-1; r['spy_to_cut'] = SPY.Close.iat[-1]/SPY.Open.iat[si]-1
            r['days_to_cut'] = len(px)-1-i
            if tgts:
                mx = px.raw_High.iloc[i:].max(); r['max_high_to_cut'] = mx; r['any_target_touched'] = bool(mx >= min(tgts))
            if r['limit_level']:
                w = px.iloc[i:i+60]; f = w[w.raw_Low <= r['limit_level']]
                if len(f):
                    fd = f.index[0]; fi = px.index.get_loc(fd)
                    fill = min(px.raw_Open.iat[fi], r['limit_level'])*px.Close.iat[fi]/px.raw_Close.iat[fi]
                    r['limit_fill_date'] = str(fd.date())
                    if fi+20 < len(px):
                        r['limit_r20_10'] = px.Close.iat[fi+20]*0.999/(fill*1.001)-1
                        sfi = SPY.index.get_loc(fd); r['limit_spy20_10'] = SPY.Close.iat[sfi+20]*0.999/(SPY.Open.iat[sfi]*1.001)-1
                    r['limit_r_to_cut'] = px.Close.iat[-1]/fill-1
                else: r['limit_fill_date'] = 'not_filled_60s' if i+60 <= len(px) else 'not_filled_yet(censored)'
        rows.append(r)
df = pd.DataFrame(rows); df.to_csv(OUT/'CALLS_all_rows_per_asset.csv', index=False)
# post-level baskets: prospective longs only; incomplete if any long ticker lacks data
out = {}
out['n_posts_with_cashtags'] = int(df.post_id.nunique()); out['n_asset_rows'] = len(df)
out['stance_counts_rows'] = df.stance.value_counts().to_dict()
out['stance_counts_posts_any'] = {s: int(df[df.stance == s].post_id.nunique()) for s in df.stance.unique()}
L = df[df.stance == 'prospective_long']
bk = []
for pid, g in L.groupby('post_id'):
    rec = dict(post_id=pid, url=g.url.iat[0], created_pt=g.created_pt.iat[0], entry=g.entry_session.iat[0], tickers=','.join(g.ticker), n=len(g),
               complete=bool((g.data == 'ok').all()))
    for n in (20, 60, 126):
        for bps in (10, 25):
            c = f'r{n}_{bps}'
            if rec['complete'] and c in g and g[c].notna().all():
                rec[c] = g[c].mean(); rec[f'spy{n}_{bps}'] = g[f'spy{n}_{bps}'].iat[0]; rec[f'six{n}'] = g[f'six{n}'].iat[0]
    if rec['complete']: rec['r_to_cut'] = g.r_to_cut.mean(); rec['spy_to_cut'] = g.spy_to_cut.iat[0]
    bk.append(rec)
B = pd.DataFrame(bk).sort_values('created_pt'); B.to_csv(OUT/'CALLS_prospective_long_baskets.csv', index=False)
def stats(D, n, bps):
    c = f'r{n}_{bps}'
    if c not in D: return None
    d = D.dropna(subset=[c])
    if not len(d): return dict(n=0)
    ex = d[c]-d[f'spy{n}_{bps}']
    return dict(n=len(d), median=round(d[c].median(), 4), mean=round(d[c].mean(), 4), median_excess_spy=round(ex.median(), 4), mean_excess_spy=round(ex.mean(), 4),
                pct_positive=round((d[c] > 0).mean(), 3), pct_beat_spy=round((ex > 0).mean(), 3), pct_beat_6=round((d[c] > d[f'six{n}']).mean(), 3))
out['baskets_total'] = len(B); out['baskets_incomplete_excluded'] = int((~B.complete).sum())
out['basket_stats'] = {f'{n}s_{bps}bps': stats(B, n, bps) for n in (20, 60, 126) for bps in (10, 25)}
# dedup first long call per ticker
F = L[L.data == 'ok'].sort_values('created_utc').drop_duplicates('ticker')
out['first_call_per_ticker_stats'] = {f'{n}s_10bps': stats(F, n, 10) for n in (20, 60, 126)}
out['asset_level_long_stats'] = {f'{n}s_10bps': stats(L[L.data == 'ok'], n, 10) for n in (20, 60, 126)}
Bc = B[B.complete & B.r20_10.notna()] if 'r20_10' in B else B.iloc[:0]
Bc = Bc.assign(ex20=Bc.r20_10-Bc.spy20_10)
out['best3_20d'] = Bc.nlargest(3, 'ex20')[['url', 'created_pt', 'tickers', 'r20_10', 'spy20_10']].round(4).to_dict('records')
out['worst3_20d'] = Bc.nsmallest(3, 'ex20')[['url', 'created_pt', 'tickers', 'r20_10', 'spy20_10']].round(4).to_dict('records')
out['unmatured_20d_baskets'] = int((B.complete & B.get('r20_10', pd.Series(index=B.index)).isna()).sum())
A = df[df.stance == 'avoid_or_negative']
out['avoid_rows'] = A[['url', 'created_pt', 'ticker', 'r20_10', 'spy20_10', 'r_to_cut', 'spy_to_cut']].round(4).to_dict('records') if 'r20_10' in A else A[['url', 'ticker']].to_dict('records')
Cd = df[df.stance == 'conditional_priced_level']
out['conditional_priced'] = dict(n=len(Cd), filled=int(Cd.limit_fill_date.astype(str).str.match(r'\d{4}').sum()) if 'limit_fill_date' in Cd else 0,
    not_filled=int((Cd.get('limit_fill_date') == 'not_filled_60s').sum()), censored=int((Cd.get('limit_fill_date') == 'not_filled_yet(censored)').sum()),
    filled_r20_median=round(Cd['limit_r20_10'].median(), 4) if 'limit_r20_10' in Cd and Cd['limit_r20_10'].notna().any() else None,
    filled_excess20_median=round((Cd['limit_r20_10']-Cd['limit_spy20_10']).median(), 4) if 'limit_r20_10' in Cd and Cd['limit_r20_10'].notna().any() else None,
    n_filled_20_mature=int(Cd['limit_r20_10'].notna().sum()) if 'limit_r20_10' in Cd else 0)
out['missing_price_tickers'] = sorted(df[df.data == 'MISSING_PRICE_DATA'].ticker.unique().tolist())
T = df[(df.targets != '') & df.stance.isin(['prospective_long', 'conditional_priced_level', 'conditional_undefined'])]
T[['url', 'created_pt', 'ticker', 'targets', 'target_deadline_text', 'prev_raw_close', 'max_high_to_cut', 'any_target_touched']].to_csv(OUT/'CALLS_targets.csv', index=False)
out['targets_n'] = len(T)
json.dump(out, open(OUT/'CALLS_summary.json', 'w'), indent=1, default=str)
print(json.dumps(out, indent=1, default=str))
