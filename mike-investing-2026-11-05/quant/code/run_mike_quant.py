#!/usr/bin/env python3
"""
Mike Investing recommendation quant suite.
Reuses audited VIX severity engine concepts; F1 exit STRICT VIX < 14.
Cutoff 2026-11-04. Pretax. No live trades.
"""
from __future__ import annotations
import json, math
from pathlib import Path
from collections import defaultdict
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
INV = Path('mike-investing-2026-11-05/inventory')
VIXPANIC = Path('vix-panic-2026-11-05')
RAW = ROOT / 'raw'
RES = ROOT / 'results'
RES.mkdir(exist_ok=True)

START = 930.66
CUTOFF = pd.Timestamp('2026-11-04')
COSTS = [10, 25]


def load_ohlc(ticker: str) -> pd.DataFrame:
    p = RAW / f'{ticker}.csv'
    if not p.exists():
        raise FileNotFoundError(ticker)
    df = pd.read_csv(p, index_col=0, parse_dates=True)
    df.index = pd.to_datetime(df.index).tz_localize(None)
    need = ['Open', 'High', 'Low', 'Close', 'Adj Close']
    for c in need:
        if c not in df.columns:
            raise ValueError(f'{ticker} missing {c}')
    fac = df['Adj Close'] / df['Close']
    out = pd.DataFrame(index=df.index)
    for c in ['Open', 'High', 'Low', 'Close']:
        out[c] = df[c] * fac
    out['raw_Close'] = df['Close']
    return out.sort_index().loc[:CUTOFF].dropna(subset=['Open', 'Close'])


def load_vix():
    df = pd.read_csv(RAW / 'CBOE_VIX_official.csv', index_col=0, parse_dates=True)
    df.index = pd.to_datetime(df.index).tz_localize(None)
    df.columns = [c.title() for c in df.columns]
    return df.sort_index().loc[:CUTOFF]


def load_cash_ret(idx):
    bil = pd.read_csv(RAW / 'BIL.csv', index_col=0, parse_dates=True)
    shv = pd.read_csv(RAW / 'SHV.csv', index_col=0, parse_dates=True)
    irx = pd.read_csv(RAW / 'IRX.csv', index_col=0, parse_dates=True)
    for d in (bil, shv, irx):
        d.index = pd.to_datetime(d.index).tz_localize(None)
    cash = (irx['Close'].reindex(idx).ffill() / 100.0) / 252.0
    cash = cash.copy()
    cash.update(shv['Adj Close'].pct_change().reindex(cash.index))
    cash.update(bil['Adj Close'].pct_change().reindex(cash.index))
    return cash.fillna(0.0)


def cost(n, bps):
    return abs(n) * bps / 10000.0


def month_rets(eq):
    me = eq.resample('ME').last().dropna()
    if len(me) and eq.index[-1] < me.index[-1]:
        me = me.iloc[:-1]
    if len(me) >= 2 and (eq.index[0] - me.index[0].replace(day=1)).days > 10:
        me = me.iloc[1:]
    return me.pct_change().dropna()


def summarize(eq, ntr=0, exposure=None):
    years = (eq.index[-1] - eq.index[0]).days / 365.25
    cagr = (eq.iloc[-1] / START) ** (1 / years) - 1 if years >= 0.95 else None
    dd = eq / eq.cummax() - 1
    mr = month_rets(eq)
    out = dict(
        start=str(eq.index[0].date()), end=str(eq.index[-1].date()), years=round(years, 3),
        end_equity=round(float(eq.iloc[-1]), 2),
        cagr=None if cagr is None else round(float(cagr), 4),
        max_drawdown_pct=round(float(dd.min()), 4),
        peak_dollar_dd=round(float((eq - eq.cummax()).min()), 2),
        worst_month=None if len(mr) == 0 else round(float(mr.min()), 4),
        pct_pos_months=None if len(mr) == 0 else round(float((mr > 0).mean()), 4),
        n_trades=ntr,
        trades_per_year=round(ntr / years, 2) if years > 0 else None,
    )
    if exposure is not None:
        out['pct_days_invested'] = round(float((exposure > 1e-9).mean()) * 100, 2)
        out['avg_exposure'] = round(float(exposure.mean()) * 100, 2)
    return out


def flat6(idx):
    eq = START
    rows = [(idx[0], eq)]
    prev = idx[0]
    for d in idx[1:]:
        eq *= (1.06) ** ((d - prev).days / 365.25)
        rows.append((d, eq))
        prev = d
    return pd.Series(dict(rows))


def buyhold(px: pd.DataFrame, bps=10):
    cash = START
    sh = 0.0
    rows = []
    trades = 0
    for i, d in enumerate(px.index):
        o, c = float(px.loc[d, 'Open']), float(px.loc[d, 'Close'])
        if i == 0:
            spend = cash / (1 + bps / 10000.0)
            fee = cost(spend, bps)
            sh = spend / o
            cash -= spend + fee
            trades = 1
        rows.append((d, cash + sh * c))
    return pd.Series(dict(rows)), trades


# ===================== F1 severity with exit <14 vs <=15 =====================
def severity_step(state, vix, entry, panic, exit_op, exit_lvl, w_lo, w_hi):
    """exit_op: 'lt' for < exit_lvl, 'le' for <= exit_lvl"""
    def should_exit(v):
        return v < exit_lvl if exit_op == 'lt' else v <= exit_lvl

    if state == 'flat':
        if vix >= panic:
            return 'panic', w_hi
        if vix >= entry:
            return 'base', w_lo
        return 'flat', 0.0
    if state == 'base':
        if should_exit(vix):
            return 'flat', 0.0
        if vix >= panic:
            return 'panic', w_hi
        return 'base', w_lo
    if should_exit(vix):
        return 'flat', 0.0
    return 'panic', w_hi


def run_f1_severity(spy, vix, cash_ret, exit_op, exit_lvl, bps=10, entry=25, panic=45, w_lo=0.5, w_hi=1.0):
    panel = spy[['Open', 'Close']].copy()
    panel.columns = ['SPY_Open', 'SPY_Close']
    panel['VIX'] = vix['Close'].reindex(panel.index)
    panel['cash_ret'] = cash_ret.reindex(panel.index).fillna(0)
    panel = panel.dropna()
    # common with vix from first spy
    cash = START
    sh = 0.0
    state = 'flat'
    pending = 0.0
    last_w = None
    trades = []
    eq_rows, exp_rows = [], []
    prev_vix = None
    for i, d in enumerate(panel.index):
        o, c = float(panel.loc[d, 'SPY_Open']), float(panel.loc[d, 'SPY_Close'])
        vv = float(panel.loc[d, 'VIX'])
        cr = float(panel.loc[d, 'cash_ret'])
        if i > 0 and last_w != pending:
            eqo = cash + sh * o
            if pending == 0 and sh > 0:
                proceeds = sh * o
                fee = cost(proceeds, bps)
                cash += proceeds - fee
                trades.append(dict(date=d, side='sell', w=0, px=o, fee=fee, note='exit'))
                sh = 0.0
            else:
                tgt = pending * eqo
                cur = sh * o
                delta = tgt - cur
                if abs(delta) >= 0.5:
                    if delta < 0:
                        s = min(sh, -delta / o)
                        proceeds = s * o
                        fee = cost(proceeds, bps)
                        cash += proceeds - fee
                        sh -= s
                        trades.append(dict(date=d, side='sell', w=pending, px=o, fee=fee, note='regime'))
                    else:
                        buy = delta
                        fee = cost(buy, bps)
                        if buy + fee > cash:
                            buy = max(0, cash / (1 + bps / 10000))
                            fee = cost(buy, bps)
                        if buy >= 0.5:
                            s = buy / o
                            cash -= buy + fee
                            sh += s
                            trades.append(dict(date=d, side='buy', w=pending, px=o, fee=fee, note='regime'))
            last_w = pending
        cash *= 1 + cr
        eq = cash + sh * c
        eq_rows.append((d, eq))
        exp_rows.append((d, 0 if eq <= 0 else sh * c / eq))
        state, pending = severity_step(state, vv, entry, panic, exit_op, exit_lvl, w_lo, w_hi)
        prev_vix = vv
    return pd.Series(dict(eq_rows)), pd.DataFrame(trades), pd.Series(dict(exp_rows))


# ===================== F3 VIX>40 claim =====================
def run_f3(spy, vix):
    """First cross VIX>40 (strict >40 per claim 'above $40'), hold 252 sessions from next open."""
    common = spy.index.intersection(vix.index)
    spy = spy.loc[common]
    v = vix.loc[common, 'Close']
    # claim uses "above $40" -> strict >
    cross = (v.shift(1) <= 40) & (v > 40)
    # also >=40 sensitivity
    cross_ge = (v.shift(1) < 40) & (v >= 40)

    def study(cross_s, label, cooldown, kind):
        dates = list(v.index[cross_s])
        kept, last_i = [], None
        rows = []
        for d in dates:
            i = v.index.get_loc(d)
            if last_i is not None and (i - last_i) < cooldown:
                continue
            j = i + 252
            if i + 1 >= len(spy) or j >= len(spy):
                rows.append(dict(kind=kind, label=label, event=str(d.date()), mature=False, ret=None, hit_30=None))
                continue
            entry = float(spy.iloc[i + 1]['Open'])
            exit_px = float(spy.iloc[j]['Close'])
            ret = exit_px / entry - 1
            kept.append(d)
            last_i = i
            rows.append(dict(
                kind=kind, label=label, event=str(d.date()), mature=True,
                entry_open=entry, exit_close=exit_px, ret=ret, hit_30=ret >= 0.30,
                pre_author=(d < pd.Timestamp('2026-03-14')),
            ))
        return rows, kept

    all_rows = []
    for lab, cr in [('strict_gt40', cross), ('ge40', cross_ge)]:
        # independent
        r, _ = study(cr, lab, 252, 'independent_cd252')
        all_rows += r
        # overlapping descriptive cd63
        r2, _ = study(cr, lab, 63, 'overlapping_cd63')
        all_rows += r2
    df = pd.DataFrame(all_rows)
    # accuracy summaries
    summ = []
    for (kind, lab), g in df[df.mature == True].groupby(['kind', 'label']):
        hits = g['hit_30'].astype(bool)
        pre = g[g.pre_author == True]
        post = g[g.pre_author == False]
        summ.append(dict(
            kind=kind, label=lab, n=len(g), hit_rate=float(hits.mean()) if len(g) else None,
            median_ret=float(g['ret'].median()) if len(g) else None,
            worst=float(g['ret'].min()) if len(g) else None,
            n_pre_author=len(pre), hit_rate_pre=float(pre['hit_30'].mean()) if len(pre) else None,
            n_post_author=len(post), hit_rate_post=float(post['hit_30'].mean()) if len(post) else None,
            author_claim_95pct=0.95,
        ))
    return df, pd.DataFrame(summ)


# ===================== F6 ATH sell / DD reload =====================
def run_f6_ticker(px: pd.DataFrame, bps=10, init='cash', rsi_filter=False):
    """
    init='cash': stay flat until first -40% from running past ATH, then buy 1/3 budget.
    init='seed': buy 1 share-budget (full 1.0 of sleeve) at first open, then apply rules.
    ATH = new all-time high of adjusted close (global max), not high-since-entry.
    Tiers latch: each of 40/50/60 can fire once per cycle; no daily repeat.
    Sell 100% next open after close makes NEW ATH (close > prior ATH).
    Sleeve budget = START (caller may pass capital); here use full START for single-ticker runs.
    """
    df = px.copy()
    # RSI14 optional
    delta = df['Close'].diff()
    up = delta.clip(lower=0).ewm(alpha=1 / 14, adjust=False).mean()
    down = (-delta.clip(upper=0)).ewm(alpha=1 / 14, adjust=False).mean()
    rs = up / down.replace(0, np.nan)
    df['rsi'] = 100 - (100 / (1 + rs))

    cash = START
    sh = 0.0
    ath = -np.inf  # running past ATH
    tiers_hit = set()  # {'40','50','60'}
    pending_action = None  # ('buy', frac) or ('sell',)
    trades = []
    eq_rows = []
    cycle = 0

    for i, d in enumerate(df.index):
        o, c = float(df.loc[d, 'Open']), float(df.loc[d, 'Close'])
        # OPEN execute
        if pending_action is not None and i > 0:
            act = pending_action
            pending_action = None
            if act[0] == 'sell' and sh > 0:
                proceeds = sh * o
                fee = cost(proceeds, bps)
                cash += proceeds - fee
                trades.append(dict(date=d, side='sell', shares=sh, px=o, fee=fee, note='ath_exit', cycle=cycle))
                sh = 0.0
                tiers_hit = set()
                cycle += 1
            elif act[0] == 'buy':
                frac = act[1]  # 1/3 of START notional target add
                # buy using up to frac*START of cash, but also allow using cash on hand
                target_add = frac * START
                buy = min(target_add, cash / (1 + bps / 10000.0))
                if buy >= 0.5:
                    fee = cost(buy, bps)
                    s = buy / o
                    cash -= buy + fee
                    sh += s
                    trades.append(dict(date=d, side='buy', shares=s, px=o, fee=fee, note=f'tier_{act[2]}', cycle=cycle))

        # mark
        eq = cash + sh * c
        eq_rows.append((d, eq))

        # CLOSE signals
        # update ATH using prior ATH; new ATH if close > ath
        if i == 0:
            ath = c
            if init == 'seed':
                pending_action = ('buy', 1.0, 'seed')
            continue

        new_ath = c > ath + 1e-12
        if new_ath:
            # if we hold, sell next open
            if sh > 0:
                pending_action = ('sell',)
            ath = c
            # after ATH, tiers reset happens on sell fill; if flat, just update ath
            if sh == 0:
                tiers_hit = set()
        else:
            # drawdown from running ATH
            if ath > 0:
                dd = c / ath - 1.0
                # scale-in tiers
                for thr, key in [(-0.40, '40'), (-0.50, '50'), (-0.60, '60')]:
                    if dd <= thr and key not in tiers_hit:
                        if rsi_filter and not (df.loc[d, 'rsi'] < 30):
                            continue
                        # only one pending buy; if multiple thresholds cross same day, take deepest new tier only once each — latch each
                        tiers_hit.add(key)
                        # if already have pending buy same day, still allow sequential? we only set one pending; fire deepest newly crossed
                        pending_action = ('buy', 1.0 / 3.0, key)
                        # don't break — allow multiple tiers same day to latch but only one order; 
                        # FIX: if multiple cross same day, should buy 1/3 per newly crossed tier
                        # handle by accumulating
                # accumulate multi-tier same day
                # recompute: all newly eligible already added to tiers_hit above in loop — problem: we add then set pending once
        # Better multi-tier same-day handling:
        # (rebuild close logic cleaner below — patch via second pass structure)

    return pd.Series(dict(eq_rows)), pd.DataFrame(trades)


def run_f6_ticker_v2(px: pd.DataFrame, bps=10, init='cash', rsi_filter=False, capital=START):
    """Correct multi-tier same-day: each newly crossed tier adds one 1/3 buy latched."""
    df = px.copy()
    delta = df['Close'].diff()
    up = delta.clip(lower=0).ewm(alpha=1 / 14, adjust=False).mean()
    down = (-delta.clip(upper=0)).ewm(alpha=1 / 14, adjust=False).mean()
    rs = up / down.replace(0, np.nan)
    df['rsi'] = 100 - (100 / (1 + rs))

    cash = capital
    sh = 0.0
    ath = -np.inf
    tiers_hit = set()
    pending_buys = []  # list of tier keys to buy 1/3 each next open
    pending_sell = False
    trades = []
    eq_rows = []
    cycle = 0

    for i, d in enumerate(df.index):
        o, c = float(df.loc[d, 'Open']), float(df.loc[d, 'Close'])

        if i > 0:
            if pending_sell and sh > 0:
                proceeds = sh * o
                fee = cost(proceeds, bps)
                cash += proceeds - fee
                trades.append(dict(date=str(d.date()), side='sell', shares=sh, px=o, fee=fee, note='ath_exit', cycle=cycle))
                sh = 0.0
                tiers_hit = set()
                cycle += 1
                pending_sell = False
            if pending_buys:
                for key in pending_buys:
                    buy = min(capital / 3.0, cash / (1 + bps / 10000.0))
                    if buy < 0.5:
                        continue
                    fee = cost(buy, bps)
                    s = buy / o
                    cash -= buy + fee
                    sh += s
                    trades.append(dict(date=str(d.date()), side='buy', shares=s, px=o, fee=fee, note=f'tier_{key}', cycle=cycle))
                pending_buys = []

        eq_rows.append((d, cash + sh * c))

        # signals at close
        if i == 0:
            ath = c
            if init == 'seed':
                # seed full capital into position next open via fake tier
                pending_buys = ['seed']
                # seed uses full capital not 1/3 — special-case below
            continue

        if c > ath + 1e-12:
            if sh > 0 or (init == 'seed' and i == 1 and sh == 0 and pending_buys):
                # if we will buy seed tomorrow and ATH updates, ignore
                pass
            if sh > 0:
                pending_sell = True
            ath = max(ath, c)
            if sh == 0 and not pending_sell:
                tiers_hit = set()
        else:
            if ath <= 0:
                continue
            dd = c / ath - 1.0
            new_tiers = []
            for thr, key in [(-0.40, '40'), (-0.50, '50'), (-0.60, '60')]:
                if dd <= thr + 1e-15 and key not in tiers_hit:
                    if rsi_filter and not (float(df.loc[d, 'rsi']) < 30 if pd.notna(df.loc[d, 'rsi']) else False):
                        continue
                    tiers_hit.add(key)
                    new_tiers.append(key)
            if new_tiers:
                pending_buys.extend(new_tiers)

    # fix seed buy size: rewrite seed trades to use full capital
    tdf = pd.DataFrame(trades)
    if init == 'seed' and len(tdf):
        # simpler approach: re-run seed as initial buy of all cash at day1 open without tier logic
        pass
    return pd.Series(dict(eq_rows)), tdf


def run_f6_seed(px, bps=10, capital=START, rsi_filter=False):
    """Start invested 100% at first open; then ATH/DD cycle."""
    df = px.copy()
    delta = df['Close'].diff()
    up = delta.clip(lower=0).ewm(alpha=1 / 14, adjust=False).mean()
    down = (-delta.clip(upper=0)).ewm(alpha=1 / 14, adjust=False).mean()
    rs = up / down.replace(0, np.nan)
    df['rsi'] = 100 - (100 / (1 + rs))

    cash = capital
    sh = 0.0
    ath = -np.inf
    tiers_hit = set()
    pending_buys, pending_sell = [], False
    trades = []
    eq_rows = []
    cycle = 0
    seeded = False

    for i, d in enumerate(df.index):
        o, c = float(df.loc[d, 'Open']), float(df.loc[d, 'Close'])
        if i == 0:
            # seed at open
            buy = cash / (1 + bps / 10000.0)
            fee = cost(buy, bps)
            sh = buy / o
            cash -= buy + fee
            trades.append(dict(date=str(d.date()), side='buy', shares=sh, px=o, fee=fee, note='seed', cycle=0))
            seeded = True
            ath = c
            eq_rows.append((d, cash + sh * c))
            continue

        if pending_sell and sh > 0:
            proceeds = sh * o
            fee = cost(proceeds, bps)
            cash += proceeds - fee
            trades.append(dict(date=str(d.date()), side='sell', shares=sh, px=o, fee=fee, note='ath_exit', cycle=cycle))
            sh = 0.0
            tiers_hit = set()
            cycle += 1
            pending_sell = False
        if pending_buys:
            for key in pending_buys:
                buy = min(capital / 3.0, cash / (1 + bps / 10000.0))
                if buy < 0.5:
                    continue
                fee = cost(buy, bps)
                s = buy / o
                cash -= buy + fee
                sh += s
                trades.append(dict(date=str(d.date()), side='buy', shares=s, px=o, fee=fee, note=f'tier_{key}', cycle=cycle))
            pending_buys = []

        eq_rows.append((d, cash + sh * c))

        if c > ath + 1e-12:
            if sh > 0:
                pending_sell = True
            ath = c
            if sh == 0 and not pending_sell:
                tiers_hit = set()
        else:
            dd = c / ath - 1.0 if ath > 0 else 0
            for thr, key in [(-0.40, '40'), (-0.50, '50'), (-0.60, '60')]:
                if dd <= thr and key not in tiers_hit:
                    if rsi_filter and not (pd.notna(df.loc[d, 'rsi']) and df.loc[d, 'rsi'] < 30):
                        continue
                    tiers_hit.add(key)
                    pending_buys.append(key)

    return pd.Series(dict(eq_rows)), pd.DataFrame(trades)


def run_f6_cash_start(px, bps=10, capital=START, rsi_filter=False):
    """All cash until first -40% from running past ATH."""
    df = px.copy()
    delta = df['Close'].diff()
    up = delta.clip(lower=0).ewm(alpha=1 / 14, adjust=False).mean()
    down = (-delta.clip(upper=0)).ewm(alpha=1 / 14, adjust=False).mean()
    rs = up / down.replace(0, np.nan)
    df['rsi'] = 100 - (100 / (1 + rs))

    cash = capital
    sh = 0.0
    ath = -np.inf
    tiers_hit = set()
    pending_buys, pending_sell = [], False
    trades = []
    eq_rows = []
    cycle = 0

    for i, d in enumerate(df.index):
        o, c = float(df.loc[d, 'Open']), float(df.loc[d, 'Close'])
        if i > 0:
            if pending_sell and sh > 0:
                proceeds = sh * o
                fee = cost(proceeds, bps)
                cash += proceeds - fee
                trades.append(dict(date=str(d.date()), side='sell', shares=sh, px=o, fee=fee, note='ath_exit', cycle=cycle))
                sh = 0.0
                tiers_hit = set()
                cycle += 1
                pending_sell = False
            if pending_buys:
                for key in pending_buys:
                    buy = min(capital / 3.0, cash / (1 + bps / 10000.0))
                    if buy < 0.5:
                        continue
                    fee = cost(buy, bps)
                    s = buy / o
                    cash -= buy + fee
                    sh += s
                    trades.append(dict(date=str(d.date()), side='buy', shares=s, px=o, fee=fee, note=f'tier_{key}', cycle=cycle))
                pending_buys = []

        eq_rows.append((d, cash + sh * c))

        if i == 0:
            ath = c
            continue
        if c > ath + 1e-12:
            if sh > 0:
                pending_sell = True
            ath = c
            if sh == 0 and not pending_sell:
                tiers_hit = set()
        else:
            dd = c / ath - 1.0 if ath > 0 else 0
            for thr, key in [(-0.40, '40'), (-0.50, '50'), (-0.60, '60')]:
                if dd <= thr and key not in tiers_hit:
                    if rsi_filter and not (pd.notna(df.loc[d, 'rsi']) and df.loc[d, 'rsi'] < 30):
                        continue
                    tiers_hit.add(key)
                    pending_buys.append(key)
    return pd.Series(dict(eq_rows)), pd.DataFrame(trades)


# ===================== Event helpers =====================
def next_open_after(ts_utc, calendar: pd.DatetimeIndex):
    """First regular session OPEN strictly after post timestamp (America/New_York session date)."""
    # posts are UTC; US equity open ~13:30 UTC (EST) / 14:30 (EDT). Use date in America/New_York.
    ts = pd.Timestamp(ts_utc)
    if ts.tzinfo is None:
        ts = ts.tz_localize('UTC')
    local = ts.tz_convert('America/New_York')
    # If posted before 9:30 ET on a trading day, still use NEXT session after post — "no earlier same-day open"
    # So always first calendar day in index with date > local.date() OR (date==local.date() and local time >= 9:30)? 
    # Spec: next regular open AFTER post timestamp — if posted at 10am ET, miss that open, take next day.
    # if posted at 8am ET before open, the 9:30 open that day is AFTER the post → allowed.
    day = local.normalize()
    open_today = day + pd.Timedelta(hours=9, minutes=30)
    if local < open_today:
        # today's open is still ahead
        candidate = day.tz_localize(None) if day.tzinfo else day
        # trading calendar is naive dates
        d0 = pd.Timestamp(local.date())
        # find d0 in calendar or next
        pos = calendar.searchsorted(d0)
        if pos < len(calendar) and calendar[pos] == d0:
            return calendar[pos]
        if pos < len(calendar):
            return calendar[pos]
        return None
    else:
        # next session after today
        d0 = pd.Timestamp(local.date())
        pos = calendar.searchsorted(d0, side='right')
        if pos < len(calendar):
            return calendar[pos]
        return None


def forward_ret(px, entry_date, n_sessions):
    if entry_date is None or entry_date not in px.index:
        return None
    i = px.index.get_loc(entry_date)
    j = i + n_sessions - 1  # hold n sessions from entry open to close of entry+(n-1)
    # define: buy entry open, mark at close of day index i+(n-1) if n>=1; for n sessions forward use i+n close vs entry open? 
    # Use: entry at open on entry_date; exit at close of session entry_date + (n_sessions) trading days ahead index i+n
    j = i + n_sessions
    if j >= len(px):
        return dict(mature=False, ret=None, min_dd=None)
    entry = float(px.iloc[i]['Open'])
    # path closes from i to j
    path = px.iloc[i:j + 1]['Close'] / entry - 1
    exit_px = float(px.iloc[j]['Close'])
    ret = exit_px / entry - 1
    # downside from entry using closes
    min_dd = float((px.iloc[i:j + 1]['Low'] / entry - 1).min())
    return dict(mature=True, ret=ret, min_dd=min_dd, entry=entry, exit=exit_px, exit_date=str(px.index[j].date()))


def main():
    spy = load_ohlc('SPY')
    vix = load_vix()
    cash_ret = load_cash_ret(spy.index)
    f6 = flat6(spy.index)
    bh, bh_tr = buyhold(spy, 10)
    meta = {
        'cutoff': str(CUTOFF.date()),
        'spy_start': str(spy.index.min().date()),
        'vix_source': 'CBOE official',
        'seed_sell_rule': 'note_tweet: sell when VIX back under $14 → strict <14',
    }

    # ----- F1 -----
    eq14, tr14, ex14 = run_f1_severity(spy, vix, cash_ret, 'lt', 14.0, 10)
    eq15, tr15, ex15 = run_f1_severity(spy, vix, cash_ret, 'le', 15.0, 10)
    # handcheck exits for <14
    bad = []
    for _, r in tr14[tr14.note == 'exit'].iterrows():
        d = r['date']
        loc = spy.index.get_loc(d)
        sig = spy.index[loc - 1]
        vv = float(vix.loc[sig, 'Close']) if sig in vix.index else np.nan
        if not (vv < 14):
            bad.append((str(d.date()), str(sig.date()), vv))
    f1 = {
        'strict_lt14': {**summarize(eq14, len(tr14), ex14), 'beats_flat6': bool(eq14.iloc[-1] > f6.loc[eq14.index].iloc[-1]), 'beats_bh': bool(eq14.iloc[-1] > bh.loc[eq14.index].iloc[-1]), 'illegal_exits': bad},
        'le15_compare': {**summarize(eq15, len(tr15), ex15), 'beats_flat6': bool(eq15.iloc[-1] > f6.loc[eq15.index].iloc[-1])},
        'delta_end_lt14_minus_le15': float(eq14.iloc[-1] - eq15.iloc[-1]),
    }
    eq14.to_csv(RES / 'F1_equity_lt14.csv')
    eq15.to_csv(RES / 'F1_equity_le15.csv')
    tr14.to_csv(RES / 'F1_trades_lt14.csv', index=False)
    print('F1 lt14 end', f1['strict_lt14']['end_equity'], 'le15', f1['le15_compare']['end_equity'], 'illegal', bad)

    # ----- F3 -----
    f3_events, f3_sum = run_f3(spy, vix)
    f3_events.to_csv(RES / 'F3_events.csv', index=False)
    f3_sum.to_csv(RES / 'F3_summary.csv', index=False)
    print('F3 summary:\n', f3_sum.to_string(index=False))

    # ----- F6 -----
    tickers = ['RKLB', 'ASTS', 'IREN', 'ONDS', 'OUST']
    # inception / common window
    px = {t: load_ohlc(t) for t in tickers}
    for t, p in px.items():
        print('F6', t, p.index.min().date(), '->', p.index.max().date(), 'n', len(p))
    common_start = max(p.index.min() for p in px.values())
    common_end = min(p.index.max() for p in px.values())
    print('F6 common', common_start.date(), common_end.date())
    post_start = pd.Timestamp('2026-07-25')

    f6_rows = []
    sleeve_cap = START / 5.0
    # Per ticker cash-start and seed on full history and post window
    port_eq_cash = None
    port_eq_seed = None
    for t in tickers:
        p = px[t]
        for init_name, runner in [('cash', run_f6_cash_start), ('seed', run_f6_seed)]:
            for window, a, b in [('full_expost', p.index.min(), CUTOFF), ('post_jul25', max(post_start, p.index.min()), CUTOFF)]:
                sub = p.loc[a:b]
                if len(sub) < 10:
                    continue
                # scale capital: for portfolio later use sleeve; for single use START
                eq, tr = runner(sub, bps=10, capital=START)
                # rebase eq already starts at START
                bh_t, _ = buyhold(sub, 10)
                # align flat6
                f6w = flat6(sub.index)
                # spy bh on same dates
                spy_w = spy.loc[sub.index]
                bh_s, _ = buyhold(spy_w, 10)
                s = summarize(eq, len(tr))
                s.update(ticker=t, init=init_name, window=window, n_trades=len(tr),
                         bh_ticker_end=round(float(bh_t.iloc[-1]), 2),
                         bh_spy_end=round(float(bh_s.iloc[-1]), 2),
                         flat6_end=round(float(f6w.iloc[-1]), 2),
                         beats_bh_ticker=bool(eq.iloc[-1] > bh_t.iloc[-1]),
                         beats_flat6=bool(eq.iloc[-1] > f6w.iloc[-1]),
                         beats_spy=bool(eq.iloc[-1] > bh_s.iloc[-1]))
                f6_rows.append(s)
                tr.to_csv(RES / f'F6_trades_{t}_{init_name}_{window}.csv', index=False)
                eq.to_csv(RES / f'F6_equity_{t}_{init_name}_{window}.csv')
                # handcheck: no tier buy twice without reset
                if len(tr):
                    # within cycle, tier keys unique
                    for cyc, g in tr.groupby('cycle'):
                        notes = [n for n in g['note'] if str(n).startswith('tier_')]
                        if len(notes) != len(set(notes)):
                            print('WARNING duplicate tier in cycle', t, cyc, notes)

    # Equal-weight portfolio of 5 sleeves on common window, cash-start, capital START/5 each — approximate by averaging returns of sleeve equities rebuilt with sleeve_cap
    # Rebuild portfolio: each sleeve capital START/5
    common_idx = None
    sleeve_eqs = []
    for t in tickers:
        p = px[t].loc[common_start:CUTOFF]
        eq, tr = run_f6_cash_start(p, bps=10, capital=sleeve_cap)
        sleeve_eqs.append(eq.rename(t))
        tr.to_csv(RES / f'F6_port_trades_{t}.csv', index=False)
    port = pd.concat(sleeve_eqs, axis=1).dropna(how='any')
    # each sleeve marked separately; portfolio = sum (already absolute $)
    port_sum = port.sum(axis=1)
    # But each started at sleeve_cap so sum starts at START
    f6_port_summ = summarize(port_sum, sum(len(pd.read_csv(RES / f'F6_port_trades_{t}.csv')) for t in tickers))
    spy_c = spy.loc[port_sum.index]
    bh_sp, _ = buyhold(spy_c, 10)
    f6w = flat6(port_sum.index)
    f6_port_summ.update(beats_flat6=bool(port_sum.iloc[-1] > f6w.iloc[-1]), beats_spy=bool(port_sum.iloc[-1] > bh_sp.iloc[-1]),
                        flat6_end=round(float(f6w.iloc[-1]), 2), spy_bh_end=round(float(bh_sp.iloc[-1]), 2),
                        window='common_5ticker_cash', init='cash_sleeve')
    port_sum.to_csv(RES / 'F6_portfolio_cash_common.csv')
    pd.DataFrame(f6_rows).to_csv(RES / 'F6_per_ticker_summary.csv', index=False)
    pd.DataFrame([f6_port_summ]).to_csv(RES / 'F6_portfolio_summary.csv', index=False)
    print('F6 portfolio', f6_port_summ)

    # 25bps sensitivity primary F6 port
    sleeve_eqs25 = []
    for t in tickers:
        p = px[t].loc[common_start:CUTOFF]
        eq, tr = run_f6_cash_start(p, bps=25, capital=sleeve_cap)
        sleeve_eqs25.append(eq)
    port25 = pd.concat(sleeve_eqs25, axis=1).dropna(how='any').sum(axis=1)
    print('F6 port 25bps end', float(port25.iloc[-1]))

    # ----- F5 overnight -----
    # SPY close[t] -> open[t+1]
    overnight = spy['Open'].shift(-1) / spy['Close'] - 1
    overnight = overnight.dropna().loc[:CUTOFF]
    # compound overnight-only strategy: each day earn overnight move on 100% (unrealistic friction) descriptive
    # Better metrics: mean, median, hit rate, ann without claiming tradable without costs carefully
    f5 = dict(
        n=int(len(overnight)),
        mean=float(overnight.mean()),
        median=float(overnight.median()),
        pct_pos=float((overnight > 0).mean()),
        worst=float(overnight.min()),
        best=float(overnight.max()),
        # naive compound of overnight returns starting START (ignore costs) — labeled optimistic
        naive_end=float((START * (1 + overnight).cumprod().iloc[-1])),
        note='Overnight close->next open on daily data. Intraday 9:30-10 and 14:00-15:00 ET NOT tested — no public minute data in this environment; do not fabricate.',
    )
    overnight.to_csv(RES / 'F5_overnight_returns.csv', header=['ret'])
    print('F5', f5)

    # ----- F4 / F7 / F8 event studies -----
    events = []
    # F4
    events.append(dict(family='F4', id='2032871478534844830', created='2026-03-14T17:28:24.000Z',
                       asset='SPY', claim='most oversold -> wealth next 30d', author_horizon_sessions=21,
                       targets=None))
    # F7
    events.append(dict(family='F7', id='2036628990551539765', created='2026-03-25T02:19:24.000Z',
                       asset='MSFT', claim='200SMA generational buy', author_horizon_sessions=None, targets=None))
    events.append(dict(family='F7', id='2094623792488157457', created='2026-09-01T03:10:03.000Z',
                       asset='VST', claim='200EMA no brainer', author_horizon_sessions=None, targets=None))
    # F8
    events.append(dict(family='F8', id='2114035967598235819', created='2026-10-24T16:47:06.000Z',
                       asset='SPY', claim='bottom Oct 30 2026', author_horizon_sessions=None,
                       named_date='2026-10-30', targets=None))
    events.append(dict(family='F8', id='2035132736331985344', created='2026-03-20T23:13:49.000Z',
                       asset='SPY', claim='bottom then 696/702', author_horizon_sessions=None,
                       targets=[696, 702]))
    events.append(dict(family='F8', id='2035424288409317869', created='2026-03-21T18:32:21.000Z',
                       asset='SPY', claim='late Apr top ~690 then early Jun ~615', author_horizon_sessions=None,
                       path_claims=[('2026-04-30', 690, 'top_near'), ('2026-06-10', 615, 'selloff_near')]))
    events.append(dict(family='F8', id='2094951501256872313', created='2026-09-02T00:52:14.000Z',
                       asset='SPY', claim='Sep VIX 25-30 then rip EOM', author_horizon_sessions=None,
                       named_date='2026-09-30'))

    event_rows = []
    for ev in events:
        asset = ev['asset']
        px = spy if asset == 'SPY' else load_ohlc(asset)
        entry = next_open_after(ev['created'], px.index)
        row = dict(family=ev['family'], post_id=ev['id'], asset=asset, created=ev['created'],
                   entry_date=None if entry is None else str(entry.date()), claim=ev['claim'])
        if entry is None:
            row.update(status='no_entry')
            event_rows.append(row)
            continue
        for n, lab in [(20, '20d'), (60, '60d'), (126, '126d')]:
            fr = forward_ret(px, entry, n)
            if fr is None or not fr['mature']:
                row[f'{lab}_ret'] = None
                row[f'{lab}_min_dd'] = None
                row[f'{lab}_mature'] = False
            else:
                row[f'{lab}_ret'] = fr['ret']
                row[f'{lab}_min_dd'] = fr['min_dd']
                row[f'{lab}_mature'] = True
                # benchmarks
                spy_fr = forward_ret(spy, next_open_after(ev['created'], spy.index), n)
                row[f'{lab}_spy_ret'] = None if not spy_fr or not spy_fr['mature'] else spy_fr['ret']
                # 6% matched calendar
                if fr['mature']:
                    days = (pd.Timestamp(fr['exit_date']) - entry).days
                    row[f'{lab}_flat6_ret'] = (1.06) ** (days / 365.25) - 1
        if ev.get('author_horizon_sessions'):
            fr = forward_ret(px, entry, ev['author_horizon_sessions'])
            row['author_horizon_ret'] = None if not fr or not fr['mature'] else fr['ret']
            row['author_horizon_mature'] = bool(fr and fr['mature'])
        # target hit logic (raw close path after entry)
        if ev.get('targets'):
            i = px.index.get_loc(entry)
            path = px.iloc[i:]['raw_Close'] if 'raw_Close' in px.columns else px.iloc[i:]['Close'] / (px.iloc[i:]['Close'] / px.iloc[i:]['Close'])
            # use raw close for price targets stated in dollars
            raw = load_ohlc(asset) if asset != 'SPY' else spy
            # need raw unadjusted for dollar targets — reload
            rawdf = pd.read_csv(RAW / ('SPY.csv' if asset == 'SPY' else f'{asset}.csv'), index_col=0, parse_dates=True)
            rawdf.index = pd.to_datetime(rawdf.index).tz_localize(None)
            rawdf = rawdf.loc[entry:CUTOFF]
            for tgt in ev['targets']:
                hit = bool((rawdf['Close'] >= tgt).any())
                row[f'hit_target_{tgt}'] = hit
                if hit:
                    row[f'first_hit_{tgt}'] = str(rawdf.index[rawdf['Close'] >= tgt][0].date())
        if ev.get('path_claims'):
            rawdf = pd.read_csv(RAW / 'SPY.csv', index_col=0, parse_dates=True)
            rawdf.index = pd.to_datetime(rawdf.index).tz_localize(None)
            for dt, lvl, kind in ev['path_claims']:
                d = pd.Timestamp(dt)
                # window +/- 10 trading days around named date
                w = rawdf.loc[d - pd.Timedelta(days=20):d + pd.Timedelta(days=20), 'Close']
                if len(w) == 0:
                    row[f'path_{dt}'] = 'no_data'
                else:
                    if kind == 'top_near':
                        row[f'path_{dt}_max'] = float(w.max())
                        row[f'path_{dt}_ok'] = bool(w.max() >= lvl * 0.97)  # within 3% of 690
                    else:
                        row[f'path_{dt}_min'] = float(w.min())
                        row[f'path_{dt}_ok'] = bool(w.min() <= lvl * 1.03)
        if ev.get('named_date'):
            nd = pd.Timestamp(ev['named_date'])
            # return from entry to named date close
            if nd in px.index and entry in px.index:
                row['named_date_ret'] = float(px.loc[nd, 'Close'] / px.loc[entry, 'Open'] - 1)
            elif nd > CUTOFF:
                row['named_date_ret'] = None
                row['named_pending'] = True
            else:
                # nearest prior session
                pos = px.index.searchsorted(nd, side='right') - 1
                if pos >= 0 and entry in px.index:
                    row['named_date_ret'] = float(px.iloc[pos]['Close'] / px.loc[entry, 'Open'] - 1)
                    row['named_date_used'] = str(px.index[pos].date())
        event_rows.append(row)
    evdf = pd.DataFrame(event_rows)
    evdf.to_csv(RES / 'F4_F7_F8_events.csv', index=False)
    print('Events:\n', evdf.to_string(index=False))

    # ----- CALLS book -----
    calls = json.loads((INV / 'stock_call_candidates.json').read_text())
    call_rows = []
    for c in calls:
        created = c['date']
        # classify
        excerpt = (c.get('excerpt') or '').lower()
        stance = 'buy_bias'
        if any(x in excerpt for x in ["don't chase", 'dont chase', 'do not chase', 'avoid', "don't buy", 'dont buy']):
            stance = 'dont_chase_or_avoid'
        elif any(x in excerpt for x in ['if ', 'when ', 'on a pullback', 'on pullback', 'substantial pullback']):
            stance = 'conditional'
        elif c.get('priced_pairs'):
            stance = 'priced_targets'
        # retrospective narrative?
        if any(x in excerpt for x in ['called it', 'told you', 'as i predicted', 'mark my words']):
            narrative = True
        else:
            narrative = False
        tickers = list(c.get('listed_tickers') or [])
        # equal weight basket among tickers with data
        entry_spy = next_open_after(created, spy.index)
        row = dict(post_id=c['id'], created=created, url=c['url'], stance=stance, narrative_flag=narrative,
                   n_tickers=len(tickers), tickers=','.join(tickers),
                   entry_spy=None if entry_spy is None else str(entry_spy.date()),
                   post_after_cutoff=pd.Timestamp(created).tz_convert('UTC') if False else pd.Timestamp(created.replace('Z', '+00:00')) > pd.Timestamp('2026-11-04 21:00:00+00:00'))
        # For Nov5 posts after cutoff: unmatured
        created_ts = pd.Timestamp(c['date'])
        if created_ts.tzinfo is None:
            created_ts = created_ts.tz_localize('UTC')
        # last tradable signal day cutoff: entry must be <= CUTOFF? Entry open on/before cutoff for maturity start; if entry > cutoff unmatured
        rets = {h: [] for h in [20, 60, 126]}
        valid_t = []
        for t in tickers:
            try:
                px = load_ohlc(t)
            except Exception:
                continue
            ent = next_open_after(created, px.index)
            if ent is None or ent > CUTOFF:
                continue
            valid_t.append(t)
            for n in [20, 60, 126]:
                fr = forward_ret(px, ent, n)
                if fr and fr['mature']:
                    rets[n].append(fr['ret'])
        row['tickers_scored'] = ','.join(valid_t)
        row['n_scored'] = len(valid_t)
        for n in [20, 60, 126]:
            if rets[n]:
                row[f'eq_wt_{n}d_ret'] = float(np.mean(rets[n]))
                row[f'{n}d_mature'] = True
                # spy matched
                if entry_spy is not None and entry_spy <= CUTOFF:
                    sfr = forward_ret(spy, entry_spy, n)
                    row[f'spy_{n}d'] = None if not sfr or not sfr['mature'] else sfr['ret']
                    row[f'excess_{n}d'] = None if row[f'spy_{n}d'] is None else row[f'eq_wt_{n}d_ret'] - row[f'spy_{n}d']
            else:
                row[f'eq_wt_{n}d_ret'] = None
                row[f'{n}d_mature'] = False
        # to cutoff
        to_cut = []
        for t in valid_t:
            px = load_ohlc(t)
            ent = next_open_after(created, px.index)
            if ent is None or ent > CUTOFF:
                continue
            i = px.index.get_loc(ent)
            # last close on/before cutoff
            j = px.index.get_loc(CUTOFF) if CUTOFF in px.index else len(px) - 1
            if j <= i:
                continue
            to_cut.append(float(px.iloc[j]['Close'] / px.iloc[i]['Open'] - 1))
        row['eq_wt_to_cutoff'] = float(np.mean(to_cut)) if to_cut else None
        call_rows.append(row)

    cdf = pd.DataFrame(call_rows)
    cdf.to_csv(RES / 'CALLS_results.csv', index=False)
    # compact summary
    mature = cdf[cdf['20d_mature'] == True]
    summary_calls = dict(
        n_posts=len(cdf),
        n_with_20d=int(mature.shape[0]),
        mean_20d=float(mature['eq_wt_20d_ret'].mean()) if len(mature) else None,
        median_20d=float(mature['eq_wt_20d_ret'].median()) if len(mature) else None,
        mean_excess_20d=float(mature['excess_20d'].mean()) if len(mature) and mature['excess_20d'].notna().any() else None,
        stance_counts=cdf['stance'].value_counts().to_dict(),
        spcx_posts=int(cdf['tickers'].fillna('').str.contains('SPCX').sum()),
        spcx_note='Yahoo lists SPCX as Space Exploration Technologies Corp. equity NMS — verify issuer identity before any action; a standing exclusion may still apply',
    )
    # top/bottom by 20d
    if len(mature):
        top = mature.nlargest(5, 'eq_wt_20d_ret')[['post_id', 'created', 'stance', 'tickers_scored', 'eq_wt_20d_ret', 'excess_20d']]
        bot = mature.nsmallest(5, 'eq_wt_20d_ret')[['post_id', 'created', 'stance', 'tickers_scored', 'eq_wt_20d_ret', 'excess_20d']]
        top.to_csv(RES / 'CALLS_top5_20d.csv', index=False)
        bot.to_csv(RES / 'CALLS_bottom5_20d.csv', index=False)
        print('TOP5\n', top.to_string(index=False))
        print('BOTTOM5\n', bot.to_string(index=False))

    # Save master summary
    out = dict(meta=meta, F1=f1, F2='SKIP_untestable_no_metric', F3=f3_sum.to_dict(orient='records'),
               F5=f5, F6_portfolio=f6_port_summ, F6_port_25bps_end=float(port25.iloc[-1]),
               CALLS_summary=summary_calls)
    (RES / 'SUMMARY.json').write_text(json.dumps(out, indent=2, default=str))
    print('\nDONE')


if __name__ == '__main__':
    main()
