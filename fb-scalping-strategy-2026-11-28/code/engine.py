"""Backtest engine for the FB 'Dumbest Scalping Strategy' exactly per PREREGISTRATION.md."""
import numpy as np, pandas as pd

def emas(df, n=20):
    return [df[c].ewm(span=n, adjust=False).mean().to_numpy() for c in ('high', 'close', 'low')]

def backtest(df, exit_mode='touch', rth=False):
    o, h, l, c = (df[x].to_numpy() for x in ('open', 'high', 'low', 'close'))
    U, C, L = emas(df)
    n = len(df)
    sess = df['session'].to_numpy() if rth else np.zeros(n, dtype=int)
    last_of_sess = np.zeros(n, bool)
    if rth:
        last_of_sess[:-1] = sess[1:] != sess[:-1]; last_of_sess[-1] = True
    red = c < o; green = c > o
    trades = []
    pos = 0; entry = stop = 0.0; ei = -1; pend = None
    def close_trade(t, px, why):
        nonlocal pos
        trades.append((ei, t, pos, entry, stop, px, why, pend_info[0]))
        pos = 0
    pend_info = [None]
    for t in range(1, n):
        # 1) pending stop order valid only on this bar
        if pend is not None:
            side, lvl, stp, k, pat = pend; pend = None
            if sess[t] == sess[k]:
                filled = (h[t] > lvl) if side == 1 else (l[t] < lvl)
                if filled:
                    fill = max(o[t], lvl) if side == 1 else min(o[t], lvl)
                    pos, entry, stop, ei = side, fill, stp, t; pend_info[0] = pat
                    tgt = C[t-1]
                    if side * (tgt - fill) <= 0:
                        close_trade(t, fill, 'scratch_target_behind')
                    elif (side == 1 and l[t] <= stop) or (side == -1 and h[t] >= stop):
                        close_trade(t, stop, 'stop')
                    elif exit_mode == 'touch' and ((side == 1 and h[t] >= tgt) or (side == -1 and l[t] <= tgt)):
                        close_trade(t, tgt, 'target')
                    elif exit_mode == 'close' and side * (c[t] - C[t]) >= 0:
                        close_trade(t, c[t], 'close_through')
                    elif rth and last_of_sess[t]:
                        close_trade(t, c[t], 'session_end')
                    continue_signal = pos == 0
                    if not continue_signal: continue
        # 2) manage open position (opened on an earlier bar)
        elif pos != 0:
            tgt = C[t-1]; s = pos
            if s * (o[t] - stop) <= 0: close_trade(t, o[t], 'stop_gap')
            elif exit_mode == 'touch' and s * (o[t] - tgt) >= 0: close_trade(t, o[t], 'target_gap')
            elif (s == 1 and l[t] <= stop) or (s == -1 and h[t] >= stop): close_trade(t, stop, 'stop')
            elif exit_mode == 'touch' and ((s == 1 and h[t] >= tgt) or (s == -1 and l[t] <= tgt)): close_trade(t, tgt, 'target')
            elif exit_mode == 'close' and s * (c[t] - C[t]) >= 0: close_trade(t, c[t], 'close_through')
            elif rth and last_of_sess[t]: close_trade(t, c[t], 'session_end')
            if pos != 0: continue
        # 3) signal at close of bar t (flat, no pending)
        m = t - 1
        if rth and (sess[m] != sess[t] or last_of_sess[t]): continue
        if h[m] < L[m] and h[t] < L[t] and red[m] and green[t]:
            if h[t] < h[m] and l[t] > l[m]: pend = (1, h[t], l[t], t, 'inside')
            elif h[t] > h[m] and l[t] < l[m]: pend = (1, h[t], l[t], t, 'engulf')
        elif l[m] > U[m] and l[t] > U[t] and green[m] and red[t]:
            if h[t] < h[m] and l[t] > l[m]: pend = (-1, l[t], h[t], t, 'inside')
            elif h[t] > h[m] and l[t] < l[m]: pend = (-1, l[t], h[t], t, 'engulf')
    tr = pd.DataFrame(trades, columns=['ei', 'xi', 'side', 'entry', 'stop', 'exit', 'why', 'pattern'])
    tr['entry_time'] = df.index[tr.ei]; tr['exit_time'] = df.index[tr.xi]
    tr['R'] = (tr.entry - tr.stop).abs()
    tr['gross'] = tr.side * (tr.exit - tr.entry)
    tr['bars_held'] = tr.xi - tr.ei + 1
    return tr

def stats(tr, cost, mult=1.0):
    if len(tr) == 0: return dict(trades=0)
    pnl = tr.gross - cost; r = pnl / tr.R
    w = pnl > 0
    eq = pnl.cumsum(); dd = (eq.cummax().clip(lower=0) - eq).max()
    gw, gl = pnl[w].sum(), -pnl[~w].sum()
    months = max((tr.exit_time.iloc[-1] - tr.entry_time.iloc[0]).days / 30.44, 1)
    return dict(trades=len(tr), longs=int((tr.side == 1).sum()), shorts=int((tr.side == -1).sum()),
                win_rate=w.mean(), avg_win_R=r[w].mean() if w.any() else np.nan, avg_loss_R=r[~w].mean() if (~w).any() else np.nan,
                profit_factor=gw / gl if gl > 0 else np.inf, exp_R=r.mean(), median_R_dist=tr.R.median(),
                exp_px=pnl.mean(), total_px=pnl.sum(), max_dd_px=dd,
                exp_usd=pnl.mean() * mult, total_usd=pnl.sum() * mult, max_dd_usd=dd * mult, usd_per_month=pnl.sum() * mult / months)

def bootstrap_ci(pnl, reps=10000, seed=1):
    rng = np.random.default_rng(seed); x = np.asarray(pnl)
    if len(x) < 2: return (np.nan, np.nan)
    m = x[rng.integers(0, len(x), (reps, len(x)))].mean(1)
    return tuple(np.percentile(m, [2.5, 97.5]))

def random_control(df, tr, cost, reps=1000, seed=7, rth=False):
    """Random entries: same trades per year, random bar open, side/R/holding drawn from real trades. Stop-first, exit at close after same bars held."""
    rng = np.random.default_rng(seed)
    o, h, l, c = (df[x].to_numpy() for x in ('open', 'high', 'low', 'close'))
    n = len(df); yrs = df.index.year.to_numpy()
    sess = df['session'].to_numpy() if rth else None
    if rth:
        codes = pd.factorize(sess)[0]; send = np.r_[np.flatnonzero(np.diff(codes)), n - 1][codes]  # last index of own session
    else: send = np.full(n, n - 1)
    ty = tr.entry_time.dt.year.to_numpy(); counts = pd.Series(ty).value_counts()
    year_idx = {y: np.flatnonzero(yrs == y) for y in counts.index}
    S, R, NB = tr.side.to_numpy(), tr.R.to_numpy(), tr.bars_held.to_numpy()
    maxnb = int(NB.max()); off = np.arange(maxnb)
    out = np.empty(reps)
    for k in range(reps):
        idx = np.concatenate([rng.choice(year_idx[y], cnt) for y, cnt in counts.items()])
        j = rng.integers(0, len(tr), len(idx)); s, rr, nb = S[j], R[j], NB[j]
        endi = np.minimum(idx + nb - 1, send[idx]); endi = np.minimum(endi, n - 1)
        W = idx[:, None] + off[None, :]; valid = W <= endi[:, None]; W = np.minimum(W, n - 1)
        e = o[idx]; st = e - s * rr
        hit = np.where(s[:, None] == 1, l[W] <= st[:, None], h[W] >= st[:, None]) & valid
        anyhit = hit.any(1)
        firsthit = hit.argmax(1)
        ohit = o[idx[:, None] + 0]  # entry open itself cannot gap past stop
        px = np.where(anyhit, st, c[endi])
        pnl = s * (px - e) - cost
        out[k] = pnl.mean()
    return out
