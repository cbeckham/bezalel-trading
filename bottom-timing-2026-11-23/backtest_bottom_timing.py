import json
import datetime
import math
import numpy as np
import pandas as pd

DATA_DIR = 'bottom-timing-2026-11-23/data'
OUT_DIR = 'bottom-timing-2026-11-23'


def load_yahoo_df(path):
    with open(path) as f:
        res = json.load(f)['chart']['result'][0]
    ts = res['timestamp']
    q = res['indicators']['quote'][0]
    adj = res['indicators'].get('adjclose', [{}])[0].get('adjclose', q['close'])
    dates = [datetime.datetime.fromtimestamp(t, datetime.timezone.utc).strftime('%Y-%m-%d') for t in ts]
    df = pd.DataFrame({
        'date': pd.to_datetime(dates),
        'open': q['open'],
        'high': q['high'],
        'low': q['low'],
        'close': q['close'],
        'adjclose': adj,
    })
    df = df.dropna(subset=['open', 'high', 'low', 'close']).drop_duplicates(subset=['date']).sort_values('date').reset_index(drop=True)
    return df


def compute_wilder_rsi(close_series, period=2):
    delta = close_series.diff()
    gain = delta.clip(lower=0.0)
    loss = (-delta).clip(lower=0.0)
    avg_gain = gain.ewm(alpha=1.0 / period, min_periods=period, adjust=False).mean()
    avg_loss = loss.ewm(alpha=1.0 / period, min_periods=period, adjust=False).mean()
    rs = avg_gain / avg_loss.replace(0.0, np.nan)
    rsi = 100.0 - (100.0 / (1.0 + rs))
    # When avg_loss == 0 and avg_gain > 0 -> 100; both 0 -> 50
    rsi = np.where((avg_loss == 0) & (avg_gain > 0), 100.0, rsi)
    rsi = np.where((avg_loss == 0) & (avg_gain == 0), 50.0, rsi)
    return pd.Series(rsi, index=close_series.index)


def prepare_data(cutoff_date='2026-11-20'):
    spy = load_yahoo_df(f'{DATA_DIR}/SPY_daily_1993_2026.json')
    vix = load_yahoo_df(f'{DATA_DIR}/VIX_daily_1990_2026.json')[['date', 'close', 'high']].rename(
        columns={'close': 'vix_close', 'high': 'vix_high'}
    )
    df = pd.merge(spy, vix, on='date', how='left')
    df['vix_close'] = df['vix_close'].ffill()
    df['vix_high'] = df['vix_high'].ffill()
    df = df[df['date'] <= pd.to_datetime(cutoff_date)].reset_index(drop=True)

    df['roll_252_high'] = df['close'].rolling(252, min_periods=1).max()
    df['dd'] = df['close'] / df['roll_252_high'] - 1.0
    df['sma10'] = df['close'].rolling(10).mean()
    df['sma20'] = df['close'].rolling(20).mean()
    df['rsi2'] = compute_wilder_rsi(df['close'], period=2)
    return df


def find_episodes(df, dd_thresh=-0.10, recovery_thresh=-0.03, start_idx=252):
    episodes = []
    in_cooldown = False
    for i in range(start_idx, len(df) - 1):  # need at least t0+1
        dd = df.loc[i, 'dd']
        if not in_cooldown:
            if dd <= dd_thresh:
                # Find recovery index
                rec_idx = None
                for j in range(i + 1, len(df)):
                    if df.loc[j, 'dd'] >= recovery_thresh:
                        rec_idx = j
                        break
                bot_end = rec_idx if rec_idx is not None else len(df) - 1
                win_126_end = min(len(df) - 1, i + 126)
                bot_rec_idx = df.loc[i:bot_end, 'close'].idxmin()
                bot_126_idx = df.loc[i:win_126_end, 'close'].idxmin()
                episodes.append({
                    't0_idx': i,
                    't0_date': df.loc[i, 'date'].strftime('%Y-%m-%d'),
                    't0_close': float(df.loc[i, 'close']),
                    't0_dd': float(dd),
                    't0_vix': float(df.loc[i, 'vix_close']),
                    'rec_idx': rec_idx,
                    'rec_date': df.loc[rec_idx, 'date'].strftime('%Y-%m-%d') if rec_idx is not None else 'ONGOING',
                    'bot_rec_idx': int(bot_rec_idx),
                    'bot_rec_date': df.loc[bot_rec_idx, 'date'].strftime('%Y-%m-%d'),
                    'bot_rec_close': float(df.loc[bot_rec_idx, 'close']),
                    'bot_126_close': float(df.loc[bot_126_idx, 'close']),
                    'bot_126_date': df.loc[bot_126_idx, 'date'].strftime('%Y-%m-%d'),
                })
                in_cooldown = True
        else:
            if dd >= recovery_thresh:
                in_cooldown = False
    return episodes


def simulate_rule_on_episode(df, t0, rule_name, tmax=30, cost_bps=2.0, cash_yield_ann=0.0):
    n = len(df)
    c = cost_bps / 10000.0
    backstop_exec = min(n - 1, t0 + tmax)
    now_exec = min(n - 1, t0 + 1)

    trades = []  # list of (exec_idx, weight, reason)

    if rule_name == 'BL_NOW':
        trades.append((now_exec, 1.0, 't0+1'))

    elif rule_name == 'BL_DCA3':
        d1 = min(n - 1, t0 + 1)
        d2 = min(n - 1, t0 + 11)
        d3 = min(n - 1, t0 + 21)
        trades.append((d1, 1/3, 'dca1'))
        trades.append((d2, 1/3, 'dca2'))
        trades.append((d3, 1/3, 'dca3'))

    elif rule_name == 'R1_VIX_LT25':
        vix_30_seen = bool((df.loc[max(0, t0 - 5):t0, 'vix_close'] >= 30.0).any())
        exec_idx = None
        reason = 'backstop'
        for t in range(t0, min(n - 1, t0 + tmax)):
            if df.loc[t, 'vix_close'] >= 30.0:
                vix_30_seen = True
            if vix_30_seen and df.loc[t, 'vix_close'] < 25.0:
                exec_idx = t + 1
                reason = 'vix<25'
                break
        if exec_idx is None:
            exec_idx = backstop_exec
        trades.append((exec_idx, 1.0, reason))

    elif rule_name == 'R2_VIX_DROP20':
        v_peak = float(df.loc[max(0, t0 - 5):t0, 'vix_close'].max())
        exec_idx = None
        reason = 'backstop'
        for t in range(t0, min(n - 1, t0 + tmax)):
            vc = float(df.loc[t, 'vix_close'])
            if vc > v_peak:
                v_peak = vc
            if v_peak >= 30.0 and vc <= 0.80 * v_peak:
                exec_idx = t + 1
                reason = 'vix_drop20'
                break
        if exec_idx is None:
            exec_idx = backstop_exec
        trades.append((exec_idx, 1.0, reason))

    elif rule_name == 'R3_SMA20_RECLAIM':
        exec_idx = None
        reason = 'backstop'
        for t in range(t0 + 1, min(n - 1, t0 + tmax)):
            if df.loc[t, 'close'] > df.loc[t, 'sma20']:
                exec_idx = t + 1
                reason = 'above_sma20'
                break
        if exec_idx is None:
            exec_idx = backstop_exec
        trades.append((exec_idx, 1.0, reason))

    elif rule_name == 'R3B_SMA10_RECLAIM':
        exec_idx = None
        reason = 'backstop'
        for t in range(t0 + 1, min(n - 1, t0 + tmax)):
            if df.loc[t, 'close'] > df.loc[t, 'sma10']:
                exec_idx = t + 1
                reason = 'above_sma10'
                break
        if exec_idx is None:
            exec_idx = backstop_exec
        trades.append((exec_idx, 1.0, reason))

    elif rule_name == 'R4_DD_LADDER':
        trades.append((now_exec, 1/3, 'dd10'))
        dd15_done = False
        dd20_done = False
        for t in range(t0 + 1, min(n - 1, t0 + tmax)):
            dd = df.loc[t, 'dd']
            if (not dd15_done) and dd <= -0.15:
                trades.append((t + 1, 1/3, 'dd15'))
                dd15_done = True
            if (not dd20_done) and dd <= -0.20:
                trades.append((t + 1, 1/3, 'dd20'))
                dd20_done = True
            if dd15_done and dd20_done:
                break
        rem = 1.0 - sum(w for _, w, _ in trades)
        if rem > 1e-9:
            trades.append((backstop_exec, rem, 'backstop'))

    elif rule_name == 'R5_RSI2_HL':
        ta = None
        exec_idx = None
        reason = 'backstop'
        l_min = float(df.loc[t0, 'low'])
        if df.loc[t0, 'rsi2'] <= 15.0:
            ta = t0
        for t in range(t0 + 1, min(n - 1, t0 + tmax)):
            low_t = float(df.loc[t, 'low'])
            if low_t < l_min:
                l_min = low_t
            if ta is None:
                if df.loc[t, 'rsi2'] <= 15.0:
                    ta = t
            else:
                if (low_t > l_min) and (low_t > float(df.loc[t - 1, 'low'])) and (df.loc[t, 'close'] > df.loc[t - 1, 'close']):
                    exec_idx = t + 1
                    reason = 'rsi2_hl'
                    break
        if exec_idx is None:
            exec_idx = backstop_exec
        trades.append((exec_idx, 1.0, reason))

    else:
        raise ValueError(f'Unknown rule {rule_name}')

    # Compute weighted entry price (harmonic mean of cost-adjusted fills) and cash-yielded portfolio value
    total_shares_per_dollar = 0.0
    days_in_cash = 0.0
    used_backstop = any(r == 'backstop' for _, _, r in trades)
    daily_cash_rate = (1.0 + cash_yield_ann) ** (1.0 / 252.0) - 1.0

    for idx, w, _ in trades:
        wait_days = max(0, idx - now_exec)
        cash_mult = (1.0 + daily_cash_rate) ** wait_days
        fill_px = float(df.loc[idx, 'open']) * (1.0 + c)
        total_shares_per_dollar += (w * cash_mult) / fill_px
        days_in_cash += w * wait_days

    avg_entry_px = 1.0 / total_shares_per_dollar

    # Common-window forward total returns measured from t0+1 open to t0+1+H close
    fwd = {}
    for label, H in [('3m', 63), ('6m', 126), ('12m', 252)]:
        end_idx = now_exec + H
        if end_idx >= n:
            fwd[label] = np.nan
        else:
            val = 0.0
            for idx, w, _ in trades:
                wait_days = max(0, idx - now_exec)
                cash_mult = (1.0 + daily_cash_rate) ** wait_days
                tr = (df.loc[idx, 'close'] / (df.loc[idx, 'open'] * (1.0 + c))) * (df.loc[end_idx, 'adjclose'] / df.loc[idx, 'adjclose'])
                val += w * cash_mult * tr
            fwd[label] = val - 1.0

    return {
        'avg_entry_px': avg_entry_px,
        'days_in_cash': days_in_cash,
        'used_backstop': used_backstop,
        'trades': trades,
        'fwd_3m': fwd['3m'],
        'fwd_6m': fwd['6m'],
        'fwd_12m': fwd['12m'],
    }


def paired_bootstrap_p(diffs, n_boot=10000, seed=42):
    diffs = np.asarray(diffs, dtype=float)
    diffs = diffs[~np.isnan(diffs)]
    if len(diffs) < 2:
        return np.nan
    rng = np.random.default_rng(seed)
    obs_mean = np.mean(diffs)
    centered = diffs - obs_mean
    boot_means = rng.choice(centered, size=(n_boot, len(diffs)), replace=True).mean(axis=1)
    # Two-sided p-value
    p = np.mean(np.abs(boot_means) >= abs(obs_mean))
    return float(p)


def run_all(tmax=30, cost_bps=2.0, cash_yield_ann=0.0):
    df = prepare_data()
    episodes = find_episodes(df)
    rules = [
        'BL_NOW',
        'BL_DCA3',
        'R1_VIX_LT25',
        'R2_VIX_DROP20',
        'R3_SMA20_RECLAIM',
        'R4_DD_LADDER',
        'R5_RSI2_HL',
        'R3B_SMA10_RECLAIM',
    ]

    rows = []
    for ep_id, ep in enumerate(episodes, 1):
        t0 = ep['t0_idx']
        now_res = simulate_rule_on_episode(df, t0, 'BL_NOW', tmax=tmax, cost_bps=cost_bps, cash_yield_ann=cash_yield_ann)
        p_now = now_res['avg_entry_px']
        p_bot_rec = ep['bot_rec_close']
        p_bot_126 = ep['bot_126_close']

        for r in rules:
            res = simulate_rule_on_episode(df, t0, r, tmax=tmax, cost_bps=cost_bps, cash_yield_ann=cash_yield_ann)
            p_ent = res['avg_entry_px']
            rows.append({
                'ep_id': ep_id,
                't0_date': ep['t0_date'],
                't0_dd': ep['t0_dd'],
                't0_vix': ep['t0_vix'],
                'bot_rec_date': ep['bot_rec_date'],
                'bot_rec_close': p_bot_rec,
                'bot_126_close': p_bot_126,
                'rec_date': ep['rec_date'],
                'rule': r,
                'avg_entry_px': p_ent,
                'vs_bot_rec_pct': (p_ent / p_bot_rec - 1.0) * 100.0,
                'vs_bot_126_pct': (p_ent / p_bot_126 - 1.0) * 100.0,
                'edge_vs_now_pct': (1.0 - p_ent / p_now) * 100.0,
                'paid_more_than_now': p_ent > p_now + 1e-9,
                'days_in_cash': res['days_in_cash'],
                'used_backstop': res['used_backstop'],
                'fwd_3m': res['fwd_3m'],
                'fwd_6m': res['fwd_6m'],
                'fwd_12m': res['fwd_12m'],
                'trades_str': '; '.join(f"{df.loc[idx,'date'].strftime('%Y-%m-%d')}({w:.2f}:{rsn})" for idx, w, rsn in res['trades'])
            })

    res_df = pd.DataFrame(rows)
    return df, episodes, res_df


def summarize(res_df):
    now_df = res_df[res_df['rule'] == 'BL_NOW'].set_index('ep_id')
    summary = []
    for r, g in res_df.groupby('rule', sort=False):
        g_idx = g.set_index('ep_id')
        edge = g['edge_vs_now_pct']
        p_edge = paired_bootstrap_p(edge.values)
        f3_diff = (g_idx['fwd_3m'] - now_df['fwd_3m']) * 100.0
        f6_diff = (g_idx['fwd_6m'] - now_df['fwd_6m']) * 100.0
        f12_diff = (g_idx['fwd_12m'] - now_df['fwd_12m']) * 100.0
        summary.append({
            'rule': r,
            'n_ep': len(g),
            'mean_vs_bot_rec_%': g['vs_bot_rec_pct'].mean(),
            'med_vs_bot_rec_%': g['vs_bot_rec_pct'].median(),
            'mean_vs_bot_126_%': g['vs_bot_126_pct'].mean(),
            'mean_edge_vs_now_%': edge.mean(),
            'med_edge_vs_now_%': edge.median(),
            'boot_p_edge': p_edge,
            'miss_rate_%': g['paid_more_than_now'].mean() * 100.0,
            'avg_days_cash': g['days_in_cash'].mean(),
            'backstop_%': g['used_backstop'].mean() * 100.0,
            'fwd_3m_%': g['fwd_3m'].mean() * 100.0,
            'fwd_6m_%': g['fwd_6m'].mean() * 100.0,
            'fwd_12m_%': g['fwd_12m'].mean() * 100.0,
            'ex_12m_vs_now_%': f12_diff.mean(),
            'boot_p_ex12m': paired_bootstrap_p(f12_diff.values),
            'n_12m': int(g['fwd_12m'].notna().sum()),
        })
    return pd.DataFrame(summary)


if __name__ == '__main__':
    df, episodes, res_df = run_all(tmax=30, cost_bps=2.0, cash_yield_ann=0.0)
    print(f"Total SPY bars (thru 2026-11-20): {len(df)}, Date range: {df['date'].min().strftime('%Y-%m-%d')} to {df['date'].max().strftime('%Y-%m-%d')}")
    print(f"Independent 10%+ correction episodes found: {len(episodes)}\n")
    ep_table = pd.DataFrame(episodes)[['t0_date', 't0_close', 't0_dd', 't0_vix', 'bot_rec_date', 'bot_rec_close', 'bot_126_close', 'rec_date']]
    print("=== EPISODES ===")
    print(ep_table.to_string(index=True))

    sum_df = summarize(res_df)
    print("\n=== SUMMARY (Tmax=30, Cost=2bps, Cash=0%) ===")
    pd.set_option('display.max_columns', 25)
    pd.set_option('display.width', 220)
    print(sum_df.round(2).to_string(index=False))

    res_df.to_csv(f'{OUT_DIR}/episode_results_tmax30_2bps.csv', index=False)
    sum_df.to_csv(f'{OUT_DIR}/summary_tmax30_2bps.csv', index=False)

    # Sensitivity checks: Tmax=20, Tmax=40, Cost=10bps, Hypothetical Cash=4%
    for label, tm, cb, cy in [
        ('tmax20_2bps', 20, 2.0, 0.0),
        ('tmax40_2bps', 40, 2.0, 0.0),
        ('tmax30_10bps', 30, 10.0, 0.0),
        ('tmax30_2bps_cash4pct', 30, 2.0, 0.04),
    ]:
        _, _, rdf = run_all(tmax=tm, cost_bps=cb, cash_yield_ann=cy)
        sdf = summarize(rdf)
        sdf.to_csv(f'{OUT_DIR}/summary_{label}.csv', index=False)
        print(f"\n=== SENSITIVITY: {label} ===")
        print(sdf[['rule', 'mean_edge_vs_now_%', 'med_edge_vs_now_%', 'miss_rate_%', 'avg_days_cash', 'backstop_%', 'fwd_12m_%', 'ex_12m_vs_now_%']].round(2).to_string(index=False))
