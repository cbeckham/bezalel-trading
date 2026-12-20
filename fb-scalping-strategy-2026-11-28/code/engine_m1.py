"""S3 (post-hoc diagnostic, NOT preregistered): same rules as engine.backtest, but whenever a 5m bar is ambiguous
(the fill bar, or any bar where both stop and target are touched) the intrabar path is replayed on 1-minute bars.
Ties inside a single 1-minute bar remain stop-first. Target level stays the prior 5m bar's C (no lookahead)."""
import numpy as np, pandas as pd
from engine import emas

def replay(m1o, m1h, m1l, m1c, a, b, side, lvl, stop, tgt):
    """Walk M1 bars a..b-1. If lvl is not None, first wait for the fill. Returns (filled, fill_px, exit_px or None, why)."""
    filled = lvl is None; fill = None
    for j in range(a, b):
        o, h, l = m1o[j], m1h[j], m1l[j]
        if not filled:
            if (side == 1 and h > lvl) or (side == -1 and l < lvl):
                filled = True; fill = max(o, lvl) if side == 1 else min(o, lvl)
                if side * (tgt - fill) <= 0: return True, fill, fill, 'scratch_target_behind'
                # rest of this minute: stop-first
                if (side == 1 and l <= stop) or (side == -1 and h >= stop): return True, fill, stop, 'stop'
                if (side == 1 and h >= tgt) or (side == -1 and l <= tgt): return True, fill, tgt, 'target'
            continue
        if side * (o - stop) <= 0: return True, fill, o, 'stop_gap'
        if side * (o - tgt) >= 0: return True, fill, o, 'target_gap'
        if (side == 1 and l <= stop) or (side == -1 and h >= stop): return True, fill, stop, 'stop'
        if (side == 1 and h >= tgt) or (side == -1 and l <= tgt): return True, fill, tgt, 'target'
    return filled, fill, None, None

def backtest_m1(df, m1, tf_min=5, rth=False):
    o, h, l, c = (df[x].to_numpy() for x in ('open', 'high', 'low', 'close'))
    U, C, L = emas(df); n = len(df)
    m1o, m1h, m1l, m1c = (m1[x].to_numpy() for x in ('open', 'high', 'low', 'close'))
    t1 = m1.index.as_unit('ns').asi8; t5 = df.index.as_unit('ns').asi8
    A = np.searchsorted(t1, t5); B = np.searchsorted(t1, t5 + tf_min * 60 * 10**9)
    sess = df['session'].to_numpy() if rth else np.zeros(n, dtype=int)
    last = np.zeros(n, bool)
    if rth: last[:-1] = sess[1:] != sess[:-1]; last[-1] = True
    red = c < o; green = c > o
    trades = []; pos = 0; entry = stop = 0.0; ei = -1; pend = None; pat = None; nores = 0
    def close(t, px, why):
        nonlocal pos; trades.append((ei, t, pos, entry, stop, px, why, pat)); pos = 0
    for t in range(1, n):
        if pend is not None:
            side, lvl, stp, k, pt = pend; pend = None
            if sess[t] == sess[k] and ((side == 1 and h[t] > lvl) or (side == -1 and l[t] < lvl)):
                tgt = C[t-1]
                if B[t] > A[t]:
                    f, fill, ex, why = replay(m1o, m1h, m1l, m1c, A[t], B[t], side, lvl, stp, tgt)
                    if not f: fill = max(o[t], lvl) if side == 1 else min(o[t], lvl); nores += 1  # M1 disagrees on fill; fall back to 5m fill
                else:
                    fill = max(o[t], lvl) if side == 1 else min(o[t], lvl); ex = None; nores += 1
                    if side * (tgt - fill) <= 0: ex, why = fill, 'scratch_target_behind'
                    elif (side == 1 and l[t] <= stp) or (side == -1 and h[t] >= stp): ex, why = stp, 'stop'
                    elif (side == 1 and h[t] >= tgt) or (side == -1 and l[t] <= tgt): ex, why = tgt, 'target'
                pos, entry, stop, ei, pat = side, fill, stp, t, pt
                if ex is not None: close(t, ex, why)
                elif rth and last[t]: close(t, c[t], 'session_end')
                if pos != 0: continue
        elif pos != 0:
            tgt = C[t-1]; s = pos
            if s * (o[t] - stop) <= 0: close(t, o[t], 'stop_gap')
            elif s * (o[t] - tgt) >= 0: close(t, o[t], 'target_gap')
            else:
                sh = (s == 1 and l[t] <= stop) or (s == -1 and h[t] >= stop)
                th = (s == 1 and h[t] >= tgt) or (s == -1 and l[t] <= tgt)
                if sh and th:
                    ex = None
                    if B[t] > A[t]: _, _, ex, why = replay(m1o, m1h, m1l, m1c, A[t], B[t], s, None, stop, tgt)
                    if ex is None: ex, why = stop, 'stop'; nores += 1
                    close(t, ex, why + '_m1')
                elif sh: close(t, stop, 'stop')
                elif th: close(t, tgt, 'target')
                elif rth and last[t]: close(t, c[t], 'session_end')
            if pos != 0: continue
        m = t - 1
        if rth and (sess[m] != sess[t] or last[t]): continue
        if h[m] < L[m] and h[t] < L[t] and red[m] and green[t]:
            if h[t] < h[m] and l[t] > l[m]: pend = (1, h[t], l[t], t, 'inside')
            elif h[t] > h[m] and l[t] < l[m]: pend = (1, h[t], l[t], t, 'engulf')
        elif l[m] > U[m] and l[t] > U[t] and green[m] and red[t]:
            if h[t] < h[m] and l[t] > l[m]: pend = (-1, l[t], h[t], t, 'inside')
            elif h[t] > h[m] and l[t] < l[m]: pend = (-1, l[t], h[t], t, 'engulf')
    tr = pd.DataFrame(trades, columns=['ei', 'xi', 'side', 'entry', 'stop', 'exit', 'why', 'pattern'])
    tr['entry_time'] = df.index[tr.ei]; tr['exit_time'] = df.index[tr.xi]
    tr['R'] = (tr.entry - tr.stop).abs(); tr['gross'] = tr.side * (tr.exit - tr.entry); tr['bars_held'] = tr.xi - tr.ei + 1
    tr.attrs['unresolved'] = nores
    assert (B >= A).all()
    return tr
