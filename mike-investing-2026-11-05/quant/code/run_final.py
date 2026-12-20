#!/usr/bin/env python3
"""FINAL corrected Mike Investing audit. Cutoff 2026-11-04 close. Pretax. $930.66.
Timing: signal on close -> trade next regular open. Cash = IRX->SHV->BIL daily returns.
Costs 10 bps per side (25 bps sensitivity)."""
import json, re, sys
from pathlib import Path
from zoneinfo import ZoneInfo
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).parent))
import run_mike_quant as old

BASE = Path('mike-investing-2026-11-05')
RAW = BASE/'quant/raw'; OUT = BASE/'quant/results_final'; OUT.mkdir(exist_ok=True)
START = 930.66; CUT = pd.Timestamp('2026-11-04')
ET = ZoneInfo('America/New_York'); PT = ZoneInfo('America/Los_Angeles')
R = {}
if __name__ != "__main__": pass

def load(t, raw=False):
    df = pd.read_csv(RAW/f'{t}.csv', index_col=0, parse_dates=True)
    df.index = pd.to_datetime(df.index).tz_localize(None)
    df = df.dropna(subset=['Open','Close']).sort_index().loc[:CUT]
    df = df[(df.Open > 0) & (df.Close > 0)]
    f = df['Adj Close']/df['Close']
    o = pd.DataFrame({c: df[c]*f for c in ['Open','High','Low','Close']})
    for c in ['Open','High','Low','Close']: o['raw_'+c] = df[c]
    return o

SPY = load('SPY'); CAL = SPY.index
CASH = old.load_cash_ret(CAL)
def flat6_ret(d0, d1): return 1.06**((d1-d0).days/365.25)-1
def maxdd(s): return float((s/s.cummax()-1).min())
def rsi14(c):
    d = c.diff(); up = d.clip(lower=0).ewm(alpha=1/14, adjust=False).mean()
    dn = (-d.clip(upper=0)).ewm(alpha=1/14, adjust=False).mean()
    return 100-100/(1+up/dn)
def next_open(ts_utc):
    t = pd.Timestamp(ts_utc).tz_convert(ET)
    d = pd.Timestamp(t.date())
    if d in CAL and (t.hour, t.minute) < (9, 30): return d
    later = CAL[CAL > d]
    return later[0] if len(later) else None
def pt(ts): return pd.Timestamp(ts).tz_convert(PT).strftime('%Y-%m-%d %H:%M %Z')

# ---------- generic weight-target engine on one asset (for F1/F2) ----------
def run_target(px, target, bps):
    """target: Series of desired weight decided at close; executed next open."""
    cash, sh, last, n = START, 0.0, 0.0, 0; eq = []
    tg = target.reindex(px.index).ffill().fillna(0)
    for i, d in enumerate(px.index):
        o, c = px.Open.iat[i], px.Close.iat[i]
        if i > 0:
            w = tg.iat[i-1]
            if w != last:
                tot = cash+sh*o; delta = w*tot - sh*o
                if delta > 0:
                    buy = min(delta, cash/(1+bps/1e4)); sh += buy/o; cash -= buy*(1+bps/1e4)
                else:
                    s = -delta/o; sh -= s; cash += s*o*(1-bps/1e4)
                last = w; n += 1
        cash *= 1+CASH.get(d, 0)
        eq.append(cash+sh*c)
    return pd.Series(eq, px.index), n

def bench(px):
    e = px.Close/px.Open.iloc[0]*START*(1-10/1e4)
    return e
def summ(eq, n=None):
    yrs = (eq.index[-1]-eq.index[0]).days/365.25
    return dict(start=str(eq.index[0].date()), end=str(eq.index[-1].date()), end_value=round(eq.iloc[-1],2),
                cagr=round((eq.iloc[-1]/START)**(1/yrs)-1, 4) if yrs >= 1 else None,
                total_return=round(eq.iloc[-1]/START-1, 4), max_dd=round(maxdd(eq), 4), trades=n)

def main():
    global R
    # ================= F1 =================
    vix = old.load_vix()
    f1 = {}
    for lab, op, lvl in [('exit_lt14_text', 'lt', 14), ('exit_le15_chartapprox', 'le', 15), ('exit_le15.5_chartband', 'le', 15.5)]:
        for bps in (10, 25):
            eq, tr, ex = old.run_f1_severity(SPY, vix, CASH, op, lvl, bps=bps)
            f1[f'{lab}_{bps}bps'] = summ(eq, len(tr))
        if lab == 'exit_lt14_text': tr.to_csv(OUT/'F1_trades_lt14_25bps.csv')
    eq, tr, _ = old.run_f1_severity(SPY, vix, CASH, 'lt', 14, bps=10, entry=30)
    f1['entry30_exit_lt14_10bps (Oct16 variant)'] = summ(eq, len(tr))
    eq, tr, _ = old.run_f1_severity(SPY, vix, CASH, 'lt', 14, bps=10); tr.to_csv(OUT/'F1_trades_lt14_10bps.csv'); eq.to_csv(OUT/'F1_equity_lt14_10bps.csv')
    sp = SPY.loc[eq.index[0]:]
    f1['SPY_buyhold'] = summ(bench(sp), 1)
    f1['flat6_end'] = round(START*(1+flat6_ret(eq.index[0], eq.index[-1])), 2)
    f1['assumption'] = '50% SPY at VIX close>=25, 100% at >=45, exit 100% when VIX close <14 (text) ; next open'
    R['F1'] = f1

    # ================= F2 CNN Fear & Greed =================
    fg = json.load(open(RAW/'CNN_fear_greed_graphdata_20200901.json'))['fear_and_greed_historical']['data']
    fg = pd.DataFrame(fg); fg['date'] = pd.to_datetime(fg.x, unit='ms').dt.tz_localize('UTC').dt.tz_convert(ET).dt.tz_localize(None).dt.normalize()
    fg = fg.groupby('date').last()
    fg = fg.loc[:CUT]
    f2 = dict(data='CNN dataviz graphdata endpoint (public), fetched 2026-11-05; first point %s value %.1f; %d daily points' % (fg.index[0].date(), fg.y.iloc[0], len(fg)))
    first_real = fg.index[1]  # skip seeded first point (exactly 50.0 placeholder)
    for lab, buy, sell in [('cnn_rating_labels', lambda r: r.rating == 'extreme fear', lambda r: r.rating == 'extreme greed'),
                           ('numeric_le25_ge75', lambda r: r.y <= 25, lambda r: r.y >= 75)]:
        px = SPY.loc[first_real:]
        f = fg.reindex(px.index).ffill()
        w, cur = [], 0.0
        for d, r in f.iterrows():
            if pd.isna(r.y): w.append(cur); continue
            if cur == 0 and buy(r): cur = 1.0
            elif cur == 1 and sell(r): cur = 0.0
            w.append(cur)
        tgt = pd.Series(w, px.index)
        for bps in (10, 25):
            e, n = run_target(px, tgt, bps)
            f2[f'{lab}_{bps}bps'] = summ(e, n)
        f2[f'{lab}_pct_days_invested'] = round(float(tgt.mean()), 3)
        f2[f'{lab}_post_2026-10-18'] = {'invested_at_cutoff': bool(tgt.iloc[-1]), 'ret_from_2026-10-19_open': None}
    px = SPY.loc[first_real:]
    f2['SPY_buyhold'] = summ(bench(px), 1); f2['flat6_end'] = round(START*(1+flat6_ret(px.index[0], px.index[-1])), 2)
    f2['caveat'] = 'Short sample (~6y), one regime; thresholds are CNN band labels, author image marks zones not numbers; holdout after 2026-10-18 is 12 sessions'
    R['F2'] = f2

    # ================= F3 =================
    df3, s3 = old.run_f3(SPY, vix)
    df3.to_csv(OUT/'F3_events.csv', index=False); s3.to_csv(OUT/'F3_summary.csv', index=False)
    R['F3'] = dict(summary=s3.round(4).to_dict('records'),
                   indep_strict_events=df3[(df3.kind == 'independent_cd252') & (df3.label == 'strict_gt40')][['event', 'mature', 'ret', 'hit_30']].round(4).to_dict('records'))
    v26 = vix.loc['2026-01-01':CUT, 'Close']
    spyr = SPY.raw_Close
    R['F3_calendar'] = dict(
        april_relief_SPY_Mar31_to_Apr30=round(spyr.loc[:'2026-04-30'].iloc[-1]/spyr.loc[:'2026-03-31'].iloc[-1]-1, 4),
        vix_max_close_May1_Jun30=float(vix.loc['2026-05-01':'2026-06-30', 'Close'].max()),
        vix_max_close_2026_ytd=float(v26.max()), vix_max_close_date=str(v26.idxmax().date()))

    # ================= dated events F4 F7 F8 F9 =================
    posts = {p['id']: p for p in json.load(open(BASE/'inventory/posts_corpus.json'))}
    def fwd(px, ent, n, bps=10):
        i = px.index.get_loc(ent); j = i+n
        if j >= len(px): return None
        return px.Close.iat[j]*(1-bps/1e4)/(px.Open.iat[i]*(1+bps/1e4))-1, px.index[j]
    def event_row(pid, tkr, note):
        p = posts[pid]; px = SPY if tkr == 'SPY' else load(tkr); ent = next_open(p['created_at'])
        row = dict(post=p['url'], created_utc=p['created_at'], created_pt=pt(p['created_at']), ticker=tkr, entry_open=str(ent.date()), note=note)
        for n in (20, 60, 126):
            for bps in (10, 25):
                r = fwd(px, ent, n, bps); rs = fwd(SPY, ent, n, bps)
                key = f'{n}s_{bps}bps'
                if r is None: row[key] = 'unmatured'; continue
                row[key] = round(r[0], 4); row[key+'_SPY'] = round(rs[0], 4); row[key+'_6pct'] = round(flat6_ret(ent, r[1]), 4)
        w = px.loc[ent:]; row['to_cutoff'] = round(w.Close.iat[-1]/w.Open.iat[0]-1, 4)
        row['maxdd_from_entry_to_cutoff'] = round(float(min(0, (w.Low/w.Open.iat[0]-1).min())), 4)
        return row
    ev = [event_row('2032871478534844830', 'SPY', 'F4 McClellan/RSI most oversold; claim next 30 calendar days'),
          event_row('2036628990551539765', 'MSFT', 'F7 MSFT at 200SMA generational buy'),
          event_row('2094623792488157457', 'VST', 'F7 VST at 200EMA no brainer'),
          event_row('2034824079480389714', 'SPY', 'F8 Mar19 ET intern bottom ~645'),
          event_row('2035132736331985344', 'SPY', 'F8 Mar20 today bottom, rally to 696/702'),
          event_row('2094951501256872313', 'SPY', 'F8 Sep VIX 25-30 then rip EOM'),
          event_row('2114035967598235819', 'SPY', 'F8 bottom Oct 30'),
          event_row('2064903859919589575', 'SPY', 'F9 pullback done in 2-3wk then V to ATH')]
    pd.DataFrame(ev).to_csv(OUT/'EVENTS_F4_F7_F8_F9.csv', index=False)
    R['events'] = ev
    S = SPY
    def ath_close_dates(a, b):
        c = S.raw_Close; run = c.loc[:a].iloc[:-1].max() if len(c.loc[:a]) > 1 else 0
        out = []
        for d, v in c.loc[a:b].items():
            if v > run: out.append(str(d.date())); run = v
        return out
    sc = {}
    # F4: 30 calendar days from entry 2026-03-16 open
    e4 = next_open(posts['2032871478534844830']['created_at']); x4 = S.loc[:e4+pd.Timedelta(days=30)].index[-1]
    sc['F4_30cal'] = dict(entry=str(e4.date()), exit=str(x4.date()), spy_ret_net10=round(S.Close[x4]*(0.999)/(S.Open[e4]*1.001)-1, 4), flat6=round(flat6_ret(e4, x4), 4),
                          first_new_ATH_close_after=(ath_close_dates(e4, CUT) or [None])[0])
    # F4 related Nov 23 2025: 702+ "soon"
    e = next_open(posts['1992637343141114335']['created_at']); w = S.loc[e:]
    hit = w[w.raw_High >= 702]
    sc['F4_Nov23_2025_702'] = dict(entry=str(e.date()), entry_raw_open=round(S.raw_Open[e], 2), first_intraday_ge702=str(hit.index[0].date()) if len(hit) else None,
                                    first_close_ge702=str(w[w.raw_Close >= 702].index[0].date()) if (w.raw_Close >= 702).any() else None, deadline='"soon" unspecified')
    # F8 Mar posts
    m = S.loc['2026-03-01':'2026-06-30']
    lowd = S.loc['2026-03-16':'2026-03-31'].raw_Low.idxmin()
    sc['F8_Mar_bottom'] = dict(min_low_Mar16_31=round(S.raw_Low[lowd], 2), date=str(lowd.date()), mar20_low=round(S.raw_Low['2026-03-20'], 2),
                                lower_low_after_Mar20_before_cutoff=bool((S.loc['2026-03-23':CUT].raw_Low < S.raw_Low['2026-03-20']).any()),
                                first_lower_low_date=str(S.loc['2026-03-23':CUT][S.loc['2026-03-23':CUT].raw_Low < S.raw_Low['2026-03-20']].index[0].date()) if (S.loc['2026-03-23':CUT].raw_Low < S.raw_Low['2026-03-20']).any() else None,
                                first_high_ge696=str(S.loc['2026-03-23':][S.loc['2026-03-23':].raw_High >= 696].index[0].date()),
                                first_high_ge702=str(S.loc['2026-03-23':][S.loc['2026-03-23':].raw_High >= 702].index[0].date()))
    # 645 intern bottom: low within +-2% of 645 within 10 sessions after post?
    w = S.loc['2026-03-20':'2026-04-03']
    sc['F8_645'] = dict(min_low_Mar20_Apr3=round(w.raw_Low.min(), 2), date=str(w.raw_Low.idxmin().date()), within_2pct_of_645=bool(abs(w.raw_Low.min()/645-1) <= 0.02))
    # path: frozen rule: max high Mar23-Jun10 must occur Apr15-Apr30 AND be within +-2% of 690; low Jun1-Jun12 within +-2% of 615
    w = S.loc['2026-03-23':'2026-06-12']; tdte = w.raw_High.idxmax()
    jl = S.loc['2026-06-01':'2026-06-12'].raw_Low.min()
    sc['F8_path_690_615'] = dict(rule='frozen: top=max High Mar23-Jun12 must fall Apr15-30 and be 676.2-703.8; early-June (Jun1-12) low 602.7-627.3',
        actual_top=round(w.raw_High.max(), 2), top_date=str(tdte.date()), late_april_max_high=round(S.loc['2026-04-15':'2026-04-30'].raw_High.max(), 2),
        early_june_min_low=round(jl, 2), first_close_above_690=str(S.loc['2026-03-23':][S.loc['2026-03-23':].raw_Close > 690].index[0].date()),
        top_hit=bool(pd.Timestamp('2026-04-15') <= tdte <= pd.Timestamp('2026-04-30') and abs(w.raw_High.max()/690-1) <= .02), june_hit=bool(abs(jl/615-1) <= .02))
    # Sept: step1 VIX close 25-30 (>=25) during Sep 1-15; step2 SPY Sep30 close > Aug31 close and > Sep low
    vs = vix.loc['2026-09-01':'2026-09-30', 'Close']
    sc['F8_Sep'] = dict(vix_max_close_Sep1_15=float(vix.loc['2026-09-01':'2026-09-15', 'Close'].max()), vix_max_close_Sep=float(vs.max()), vix_max_date=str(vs.idxmax().date()),
        spy_Aug31_close=round(S.raw_Close.loc[:'2026-08-31'].iloc[-1], 2), spy_Sep_low_close=round(S.raw_Close.loc['2026-09-01':'2026-09-30'].min(), 2),
        spy_Sep_low_date=str(S.raw_Close.loc['2026-09-01':'2026-09-30'].idxmin().date()), spy_Sep30_close=round(S.raw_Close.loc[:'2026-09-30'].iloc[-1], 2),
        spy_Sep_total=round(S.raw_Close.loc[:'2026-09-30'].iloc[-1]/S.raw_Close.loc[:'2026-08-31'].iloc[-1]-1, 4))
    # Oct 30 bottom
    w = S.loc['2026-10-01':CUT]
    sc['F8_Oct30'] = dict(spy_closes={str(d.date()): round(v, 2) for d, v in w.raw_Close.items()}, low_close_Oct=str(w.raw_Close.idxmin().date()),
        oct30_close=round(S.raw_Close['2026-10-30'], 2), oct30_low=round(S.raw_Low['2026-10-30'], 2), min_low_Oct1_cut=round(w.raw_Low.min(), 2), min_low_date=str(w.raw_Low.idxmin().date()),
        lower_low_after_oct30_by_cutoff=bool((S.loc['2026-11-02':CUT].raw_Low < S.raw_Low['2026-10-30']).any()))
    # Oct 2 midterm record highs
    sc['F8_Oct2_midterm_ATH'] = dict(new_ATH_closes_Oct2_Nov3=ath_close_dates(pd.Timestamp('2026-10-02'), pd.Timestamp('2026-11-03')),
        prior_ATH_close=round(S.raw_Close.loc[:'2026-10-01'].max(), 2), max_close_Oct2_Nov3=round(S.raw_Close.loc['2026-10-02':'2026-11-03'].max(), 2))
    # F9
    w = S.loc['2026-06-11':'2026-07-02']
    sc['F9_Vshape'] = dict(prior_ATH_close_before_Jun11=round(S.raw_Close.loc[:'2026-06-10'].max(), 2), ath_date=str(S.raw_Close.loc[:'2026-06-10'].idxmax().date()),
        low_close_Jun11_Jul2=round(w.raw_Close.min(), 2), low_date=str(w.raw_Close.idxmin().date()),
        lower_close_after_Jul2_before_new_ATH=None, first_new_ATH_close_after_Jun11=(ath_close_dates(pd.Timestamp('2026-06-11'), CUT) or [None])[0])
    R['scored'] = sc

    # ================= F5 overnight =================
    on = (SPY.Open.shift(-1)/SPY.Close-1).dropna()
    f5 = dict(n=len(on), mean_gross_bps=round(on.mean()*1e4, 2), median_bps=round(on.median()*1e4, 2), pct_pos=round(float((on > 0).mean()), 4))
    for bps in (0, 10, 25):
        f5[f'end_${bps}bps_per_side'] = round(START*float(np.prod(1+on-2*bps/1e4*(1+on))), 2)
    f5['end_SPY_buyhold_same_dates'] = round(START*SPY.Close.iloc[-1]/SPY.Close.iloc[0], 2)
    f5['period'] = f'{SPY.index[0].date()}->{CUT.date()}'
    R['F5'] = f5

    # ================= F6 =================
    DESPAC = {'RKLB': '2021-08-25', 'ASTS': '2021-04-07', 'OUST': '2021-03-12', 'IREN': '2021-11-17', 'ONDS': '2020-12-04'}
    F6T = ['RKLB', 'ASTS', 'IREN', 'ONDS', 'OUST']
    def f6_sleeve(px, start, budget, sell_mode, seed_mode, rsi_filter=False, budget_mode='cycle', bps=10, hist_from=None, log=None, tkr=''):
        full = px if hist_from is None else px.loc[hist_from:]
        rs = rsi14(full.Close)  # warm-up on full history
        pre = full.loc[:start].iloc[:-1]
        ath = pre.Close.max() if len(pre) else -np.inf
        w = full.loc[start:]
        cash, sh = budget, 0.0; tiers = set(); cycle_cash = budget; fixed = budget
        pend = []; eq = []; n = 0
        for i, d in enumerate(w.index):
            o, c = w.Open.iat[i], w.Close.iat[i]
            if i == 0 and seed_mode == 'owned':
                sh = cash/(o*(1+bps/1e4)); cash = 0; n += 1
                if log is not None: log.append(dict(t=tkr, date=d, side='buy', tier='seed_owned', px=o, sh=sh))
            for a in pend:
                if a[0] == 'sell' and sh > 0:
                    s = sh if sell_mode == 'full' else sh/2
                    sh -= s; cash += s*o*(1-bps/1e4); n += 1
                    if log is not None: log.append(dict(t=tkr, date=d, side='sell', tier=sell_mode, px=o, sh=s))
                elif a[0] == 'buy':
                    amt = min((fixed if budget_mode == 'fixed' else cycle_cash)/3, cash/(1+bps/1e4))
                    if amt > 0.01:
                        sh += amt/o; cash -= amt*(1+bps/1e4); n += 1
                        if log is not None: log.append(dict(t=tkr, date=d, side='buy', tier=a[1], px=o, sh=amt/o))
            pend = []
            assert cash > -1e-6
            cash *= 1+CASH.get(d, 0)
            eq.append(cash+sh*c)
            if c > ath:
                if i > 0 or True:
                    if sh > 0: pend.append(('sell',))
                ath = c; tiers = set()
                cycle_cash = None  # refrozen after sell executes
                continue
            if cycle_cash is None: cycle_cash = cash  # (approx: frozen at first non-ATH close after reset; cash after sell executes next open)
            dd = c/ath-1
            for t in (40, 50, 60):
                if dd <= -t/100 and t not in tiers and (not rsi_filter or rs[d] < 30):
                    tiers.add(t); pend.append(('buy', t))
        return pd.Series(eq, w.index), n
    def f6_port(start, sell_mode, seed_mode, rsi=False, budget_mode='cycle', bps=10, hist='yahoo', logs=None):
        eqs, nt = [], 0
        for t in F6T:
            px = load(t)
            hf = DESPAC[t] if hist == 'operating' else None
            e, n = f6_sleeve(px, start, START/5, sell_mode, seed_mode, rsi, budget_mode, bps, hf, logs, t)
            eqs.append(e); nt += n
        return pd.concat(eqs, axis=1).ffill().sum(axis=1), nt
    def bh5(start):
        s = [load(t).loc[start:] for t in F6T]
        return pd.concat([x.Close/x.Open.iat[0]*START/5*(1-1e-3) for x in s], axis=1).ffill().sum(axis=1)
    f6 = {}
    WIN = {'historical_common_2021-11-18': pd.Timestamp('2021-11-18'), 'post_2026-07-27': pd.Timestamp('2026-07-27')}
    for wl, st in WIN.items():
        res = {}
        for sell in ('full', 'half'):
            for seed in ('cash', 'owned'):
                for rsi in (False, True):
                    for bps in (10, 25):
                        for hist in ('yahoo', 'operating'):
                            if hist == 'operating' and (bps == 25 or rsi): continue
                            logs = [] if (bps == 10 and not rsi and hist == 'yahoo') else None
                            e, n = f6_port(st, sell, seed, rsi, 'cycle', bps, hist, logs)
                            k = f'sell_{sell}|start_{seed}|rsi30_{rsi}|{bps}bps|ath_{hist}'
                            res[k] = summ(e, n)
                            if wl.startswith('post'): res[k]['cagr'] = None
                            if logs is not None:
                                pd.DataFrame(logs).to_csv(OUT/f'F6_trades_{wl}_{sell}_{seed}.csv', index=False)
                                e.to_csv(OUT/f'F6_equity_{wl}_{sell}_{seed}.csv')
                e, n = f6_port(st, sell, 'cash', False, 'fixed', 10)
                res[f'sell_{sell}|start_cash|FIXED_initial_budget_sens|10bps'] = summ(e, n)
        b = bh5(st); res['BH_same5_eqwt'] = summ(b, 5); res['SPY_BH'] = summ(bench(SPY.loc[st:]), 1)
        res['flat6_end'] = round(START*(1+flat6_ret(b.index[0], b.index[-1])), 2)
        res['tbill_end'] = round(START*float(np.prod(1+CASH.loc[st:].iloc[:]))/1, 2)
        if wl.startswith('post'):
            for k in res:
                if isinstance(res[k], dict): res[k]['cagr'] = None
        pre = {t: dict(ath_close_before=round(load(t).loc[:st].Close.iloc[:-1].max(), 2), date=str(load(t).loc[:st].Close.iloc[:-1].idxmax().date()), start_close_dd=round(load(t).loc[:st].Close.iloc[-2]/load(t).loc[:st].Close.iloc[:-1].max()-1, 3)) for t in F6T}
        res['preexisting_ATH_yahoo_adj'] = pre
        f6[wl] = res
    R['F6'] = f6
    json.dump(R, open(OUT/'RESULTS_partA.json', 'w'), indent=1, default=str)
    print(json.dumps({k: R[k] for k in ['F1', 'F2', 'F5']}, indent=1, default=str))
    print(json.dumps(R['F3'], default=str)); print(json.dumps(R['F3_calendar'])); print(json.dumps(sc, indent=1, default=str))


if __name__=='__main__':
    main()
