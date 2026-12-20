#!/usr/bin/env python3
"""Call book from MANUAL labels (quant/manual/labels.py). Horizon N = entry at open of session 1, exit at close of session N (entry session counts as 1).
Net 10 bps per buy and per sell (25 bps sensitivity). SPY same sessions same costs; 6% same calendar days, no cost."""
import json, re, sys
from pathlib import Path
import pandas as pd, numpy as np
sys.path.insert(0, str(Path(__file__).parent)); sys.path.insert(0, str(Path(__file__).parents[1]/'manual'))
from run_final import load, SPY, CUT, next_open, pt, flat6_ret, BASE
from labels import LAB
OUT = BASE/'quant/results_final/callbook_manual'; OUT.mkdir(exist_ok=True)
MAC = {'SPY','SPX','QQQ','VIX','DXY'}
posts = json.load(open(BASE/'inventory/posts_corpus.json'))
tl = {x['id'] if isinstance(x, dict) else x for x in json.load(open(BASE/'inventory/timeline_500.json'))}
cs = sorted([p for p in posts if p['cashtags']], key=lambda p: p['created_at'])
assert len(cs) == 177 and len(LAB) == 177
cache = {}
def P(t):
    if t not in cache:
        try: cache[t] = load(t)
        except Exception: cache[t] = None
    return cache[t]
def ret(px, i, n, bps):
    j = i+n-1
    if j >= len(px) or px.index[j] > CUT: return None, None
    return px.Close.iat[j]*(1-bps/1e4)/(px.Open.iat[i]*(1+bps/1e4))-1, px.index[j]
rows = []
for k, p in enumerate(cs):
    dflt, ov, ev, why, conf = LAB[k]
    tick = list(dict.fromkeys(re.findall(r'\$([A-Z]{1,5})(?![A-Za-z])', p['text'])))
    ent = next_open(p['created_at'])
    for t in tick:
        o = ov.get(t, dflt)
        st, q = (o if isinstance(o, tuple) else (o, None))
        if dflt == 'C' and t not in ov: st = 'W'
        if t in MAC: st = 'M'
        r = dict(idx=k, source_post_id=p['id'], url=p['url'], created_utc=p['created_at'], created_pt=pt(p['created_at']),
                 sample='timeline500' if p['id'] in tl else 'targeted_search_older', asset=t, manual_stance=st, quoted_price=q,
                 evidence_phrase=ev, rationale=why, confidence=conf, entry_session=str(ent.date()) if ent is not None else None)
        px = P(t) if st not in ('M', 'P', 'X', 'F6') else None
        prev = None
        if px is not None and ent is not None:
            h = px.loc[:ent]; h = h.iloc[:-1] if len(h) and h.index[-1] == ent else h
            prev = float(h.raw_Close.iloc[-1]) if len(h) else None
        r['prior_raw_close'] = prev
        status = {'L': 'HEADLINE_long', 'LQ': None, 'C': 'separate_conditional_level', 'W': 'not_tested_conditional_undefined',
                  'A': 'separate_avoid_not_short', 'R': 'excluded_retrospective', 'N': 'excluded_no_call', 'M': 'excluded_macro_index',
                  'P': 'excluded_promo', 'X': 'excluded_ambiguous_identity_or_truncated', 'F6': 'excluded_scored_in_F6'}[st]
        if st == 'LQ':
            if prev is None: status = 'HEADLINE_long'
            elif abs(q/prev-1) <= 0.10: status = 'HEADLINE_long'; r['quote_check'] = f'quote {q} within 10% of prior close {prev:.2f}'
            elif q < prev: status = 'separate_conditional_level'; r['quote_check'] = f'quote {q} >10% below prior close {prev:.2f}: treated as limit'
            else: status = 'excluded_quote_mismatch'; r['quote_check'] = f'quote {q} >10% above prior close {prev:.2f}'
        if status.startswith('HEADLINE') and r['sample'] != 'timeline500': status = 'subsample_targeted_search_long'
        if status in ('HEADLINE_long', 'subsample_targeted_search_long', 'separate_avoid_not_short') and px is None: status = 'excluded_missing_price_data'
        if status in ('HEADLINE_long', 'subsample_targeted_search_long') and ent is not None and ent not in px.index:
            status = 'excluded_not_trading_at_entry'
        r['status'] = status
        if px is not None and ent is not None and ent in px.index and status != 'excluded_missing_price_data':
            i = px.index.get_loc(ent); si = SPY.index.get_loc(ent)
            for n in (20, 60, 126):
                for bps in (10, 25):
                    a, d = ret(px, i, n, bps); b, _ = ret(SPY, si, n, bps)
                    r[f'r{n}_{bps}'] = a; r[f'spy{n}_{bps}'] = b
                    r[f'six{n}'] = flat6_ret(ent, d) if d is not None else None
                    r[f'exit{n}'] = str(d.date()) if d is not None else 'right_censored'
            r['r_to_cut_10'] = px.Close.iat[-1]*0.999/(px.Open.iat[i]*1.001)-1; r['spy_to_cut_10'] = SPY.Close.iat[-1]*0.999/(SPY.Open.iat[si]*1.001)-1
            r['sessions_to_cut'] = len(px)-i
        if status == 'separate_conditional_level' and px is not None and ent is not None:
            lvl = q; w = px.loc[ent:].iloc[:60]; f = w[w.raw_Low <= lvl]
            r['level'] = lvl
            if len(f):
                fd = f.index[0]; fi = px.index.get_loc(fd); fill_raw = min(px.raw_Open.iat[fi], lvl)
                fill = fill_raw*px.Close.iat[fi]/px.raw_Close.iat[fi]
                r['fill_date'] = str(fd.date()); r['fill_raw'] = fill_raw
                j = fi+19
                if j < len(px): 
                    r['fill_r20_10'] = px.Close.iat[j]*0.999/(fill*1.001)-1
                    sfi = SPY.index.get_loc(fd); r['fill_spy20_10'] = SPY.Close.iat[sfi+19]*0.999/(SPY.Open.iat[sfi]*1.001)-1
                r['fill_r_to_cut'] = px.Close.iat[-1]/fill-1
            else: r['fill_date'] = 'not_filled_in_60_sessions' if len(w) == 60 else 'not_filled_yet_censored'
        rows.append(r)
D = pd.DataFrame(rows); D.to_csv(OUT/'CALLBOOK_all_rows_manual.csv', index=False)
pp = pd.DataFrame([dict(idx=k, source_post_id=p['id'], url=p['url'], created_pt=pt(p['created_at']), sample='timeline500' if p['id'] in tl else 'targeted_search_older',
                        default_stance=LAB[k][0], evidence_phrase=LAB[k][2], rationale=LAB[k][3], confidence=LAB[k][4], text=p['text']) for k, p in enumerate(cs)])
pp.to_csv(OUT/'POSTS_177_manual_labels.csv', index=False)
def stats(d, n, bps):
    c = f'r{n}_{bps}'; d = d.dropna(subset=[c])
    if not len(d): return dict(n=0)
    ex = d[c]-d[f'spy{n}_{bps}']
    return dict(n=int(len(d)), pct_positive=round(float((d[c] > 0).mean()), 3), median=round(float(d[c].median()), 4), mean=round(float(d[c].mean()), 4),
                median_excess_vs_spy=round(float(ex.median()), 4), pct_beat_spy=round(float((ex > 0).mean()), 3), pct_beat_6pct=round(float((d[c] > d[f'six{n}']).mean()), 3))
def baskets(H):
    out = []
    for pid, g in H.groupby('source_post_id'):
        rec = dict(source_post_id=pid, url=g.url.iat[0], created_pt=g.created_pt.iat[0], entry=g.entry_session.iat[0], assets=','.join(g.asset), n_assets=len(g))
        for n in (20, 60, 126):
            for bps in (10, 25):
                c = f'r{n}_{bps}'
                if g[c].notna().all(): rec[c] = g[c].mean(); rec[f'spy{n}_{bps}'] = g[f'spy{n}_{bps}'].iat[0]; rec[f'six{n}'] = g[f'six{n}'].iat[0]
                else: rec[c] = np.nan; rec[f'spy{n}_{bps}'] = np.nan; rec[f'six{n}'] = np.nan
        rec['r_to_cut_10'] = g.r_to_cut_10.mean(); rec['spy_to_cut_10'] = g.spy_to_cut_10.iat[0]
        out.append(rec)
    return pd.DataFrame(out).sort_values('created_pt')
H = D[D.status == 'HEADLINE_long']; B = baskets(H); B.to_csv(OUT/'HEADLINE_post_baskets.csv', index=False)
S = {}
S['posts_total'] = 177; S['posts_timeline500'] = int((pp['sample'] == 'timeline500').sum()); S['posts_targeted_older'] = int((pp['sample'] != 'timeline500').sum())
S['posts_by_default_stance'] = pp.default_stance.value_counts().to_dict()
S['asset_rows'] = len(D); S['rows_by_status'] = D.status.value_counts().to_dict()
S['headline_posts'] = int(B.shape[0]); S['headline_asset_rows'] = int(len(H)); S['headline_unique_assets'] = int(H.asset.nunique())
S['headline_basket'] = {f'{n}s_{bps}bps': stats(B, n, bps) for n in (20, 60, 126) for bps in (10, 25)}
S['headline_asset_rows_stats'] = {f'{n}s_10bps': stats(H, n, 10) for n in (20, 60, 126)}
F = H.sort_values('created_utc').drop_duplicates('asset'); F.to_csv(OUT/'FIRST_call_per_asset.csv', index=False)
S['first_call_per_asset'] = {f'{n}s_10bps': stats(F, n, 10) for n in (20, 60, 126)}
S['right_censored_posts'] = {f'{n}s': int(B[f'r{n}_10'].isna().sum()) for n in (20, 60, 126)}
Bm = B.dropna(subset=['r20_10']).assign(ex=lambda x: x.r20_10-x.spy20_10)
S['best3_20s'] = Bm.nlargest(3, 'ex')[['url', 'created_pt', 'assets', 'r20_10', 'spy20_10']].round(4).to_dict('records')
S['worst3_20s'] = Bm.nsmallest(3, 'ex')[['url', 'created_pt', 'assets', 'r20_10', 'spy20_10']].round(4).to_dict('records')
Bm6 = B.dropna(subset=['r60_10']).assign(ex=lambda x: x.r60_10-x.spy60_10)
S['best3_60s'] = Bm6.nlargest(3, 'ex')[['url', 'created_pt', 'assets', 'r60_10', 'spy60_10']].round(4).to_dict('records')
S['worst3_60s'] = Bm6.nsmallest(3, 'ex')[['url', 'created_pt', 'assets', 'r60_10', 'spy60_10']].round(4).to_dict('records')
SS = D[D.status == 'subsample_targeted_search_long']; S['targeted_search_subsample'] = dict(posts=int(SS.source_post_id.nunique()), rows=len(SS), basket=({f'{n}s_10bps': stats(baskets(SS), n, 10) for n in (20, 60, 126)} if len(SS) else None))
A = D[D.status == 'separate_avoid_not_short']
S['avoid'] = A[['created_pt', 'url', 'asset', 'r20_10', 'spy20_10', 'r60_10', 'spy60_10', 'r_to_cut_10', 'spy_to_cut_10']].round(4).to_dict('records')
C = D[D.status == 'separate_conditional_level']
S['conditional_levels'] = dict(rows=len(C), filled=int(C.fill_date.astype(str).str.match(r'\d').sum()), not_filled_60=int((C.fill_date == 'not_filled_in_60_sessions').sum()),
                               censored=int((C.fill_date == 'not_filled_yet_censored').sum()))
S['not_tested_W_rows'] = int((D.status == 'not_tested_conditional_undefined').sum())
json.dump(S, open(OUT/'CALLBOOK_summary_manual.json', 'w'), indent=1, default=str)
print(json.dumps(S, indent=1, default=str))
