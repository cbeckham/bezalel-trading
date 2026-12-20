"""Backtest engine + rule definitions exactly per PREREGISTRATION.md (v1)."""
import numpy as np, pandas as pd
TICK = 0.25
SPEC = {"MES": {"pv": 5.0, "stop": 10.0}, "MNQ": {"pv": 2.0, "stop": 40.0}}
COMM_RT = 1.40

def t(s): return pd.Timestamp(s).time()

def add_indicators(df):
    df = df.copy()
    df["date"] = df.index.date
    df["tm"] = df.index.time
    tp = (df.high + df.low + df.close) / 3
    v = df.volume.clip(lower=1e-12)
    g = df.groupby("date")
    cv = v.groupby(df.date).cumsum()
    df["vwap"] = (tp * v).groupby(df.date).cumsum() / cv
    ex2 = (tp * tp * v).groupby(df.date).cumsum() / cv
    df["vsig"] = np.sqrt((ex2 - df.vwap ** 2).clip(lower=0))
    df["ema20"] = g.close.transform(lambda s: s.ewm(span=20, adjust=False).mean())
    df["rv20"] = df.volume / df.volume.shift(1).rolling(20).mean()
    # time-of-day relative volume over prior 20 sessions
    df["tod_rv"] = df.volume / df.groupby("tm").volume.transform(lambda s: s.shift(1).rolling(20, min_periods=10).mean())
    df["vwap_6"] = g.vwap.shift(6)
    return df

def simulate(day, sigs, pv, stop_pts, maxper=2):
    """sigs: list of (i, dir, stop_pts, target_pts or None). Entry next bar open. Returns trade list (points, net of slippage)."""
    o, h, l, c = day.open.values, day.high.values, day.low.values, day.close.values
    n = len(day); trades = []; busy_until = -1
    for (i, d, sp, tg) in sigs:
        if len([x for x in trades]) >= maxper: break
        if i <= busy_until or i + 1 >= n: continue
        e = o[i + 1] + d * TICK
        stop = e - d * sp
        tgt = None if tg is None else e + d * tg
        exitp = None; j = i + 1
        while j < n:
            # stop first (conservative)
            if d == 1 and l[j] <= stop: exitp = min(o[j], stop) - TICK if j > i + 1 else stop - TICK; break
            if d == -1 and h[j] >= stop: exitp = max(o[j], stop) + TICK if j > i + 1 else stop + TICK; break
            if tgt is not None and ((d == 1 and h[j] >= tgt) or (d == -1 and l[j] <= tgt)): exitp = tgt; break
            if j == n - 1: exitp = c[j] - d * TICK; break
            j += 1
        trades.append({"entry_time": day.index[i + 1], "exit_time": day.index[j], "dir": d, "entry": e, "exit": exitp,
                       "pts": d * (exitp - e)})
        busy_until = j
    return trades

def rule_signals(rule, day, prev, sp):
    S = []
    tm = day.tm.values; c = day.close.values; o = day.open.values; h = day.high.values; l = day.low.values
    vw = day.vwap.values
    if rule == "R1":
        for i in range(len(day)):
            if not (t("10:30") <= tm[i] <= t("15:00")): continue
            r = day.rv20.values[i]; v6 = day.vwap_6.values[i]; em = day.ema20.values[i]
            if np.isnan(r) or np.isnan(v6) or r < 1.2: continue
            if c[i] > vw[i] and vw[i] > v6 and em > vw[i] and l[i] <= vw[i] + 0.1 * sp and c[i] > o[i]: S.append((i, 1, sp, 2 * sp))
            elif c[i] < vw[i] and vw[i] < v6 and em < vw[i] and h[i] >= vw[i] - 0.1 * sp and c[i] < o[i]: S.append((i, -1, sp, 2 * sp))
    elif rule == "R2":
        orh = day.high[day.tm < t("10:00")].max(); orl = day.low[day.tm < t("10:00")].min()
        for i in range(len(day)):
            if not (t("10:00") <= tm[i] <= t("12:00")): continue
            r = day.tod_rv.values[i]
            if np.isnan(r) or r < 1.5: continue
            if c[i] > orh: S.append((i, 1, sp, 2 * sp)); break
            if c[i] < orl: S.append((i, -1, sp, 2 * sp)); break
    elif rule == "R3":
        sg = day.vsig.values
        for i in range(len(day)):
            if not (t("10:00") <= tm[i] <= t("15:00")): continue
            up, dn = vw[i] + 2 * sg[i], vw[i] - 2 * sg[i]
            if h[i] > up and c[i] < up and (c[i] - vw[i]) >= 0.3 * sp: S.append((i, -1, sp, c[i] - vw[i]))
            elif l[i] < dn and c[i] > dn and (vw[i] - c[i]) >= 0.3 * sp: S.append((i, 1, sp, vw[i] - c[i]))
    elif rule == "R4":
        if prev is None: return S
        poc, vah, val = value_area(prev)
        op = o[0]
        for i in range(len(day)):
            if not (t("09:45") <= tm[i] <= t("14:00")): continue
            if h[i] > vah and c[i] < vah and op > val and (c[i] - poc) >= 0.5 * sp: S.append((i, -1, sp, c[i] - poc)); break
            if l[i] < val and c[i] > val and op < vah and (poc - c[i]) >= 0.5 * sp: S.append((i, 1, sp, poc - c[i])); break
    elif rule == "R5":
        S = pattern_signals(day, sp)
    return S

def value_area(prev):
    pc = prev.close.values[-1]; bw = pc * 0.0005
    tp = ((prev.high + prev.low + prev.close) / 3).values; v = prev.volume.values
    b = np.floor(tp / bw).astype(int); bins = pd.Series(v).groupby(b).sum().sort_index()
    idx = list(bins.index); vals = bins.values; k = int(np.argmax(vals)); lo = hi = k; tot = vals[k]; T = vals.sum()
    while tot < 0.7 * T and (lo > 0 or hi < len(vals) - 1):
        a = vals[lo - 1] if lo > 0 else -1; bb = vals[hi + 1] if hi < len(vals) - 1 else -1
        if a >= bb: lo -= 1; tot += a
        else: hi += 1; tot += bb
    poc = (idx[k] + 0.5) * bw; val = idx[lo] * bw; vah = (idx[hi] + 1) * bw
    return poc, vah, val

def pattern_signals(day, sp, k=3):
    h = day.high.values; l = day.low.values; c = day.close.values; tm = day.tm.values; rv = day.rv20.values
    n = len(day); S = []
    ph, pl = [], []  # (pivot idx, price, confirmed at idx)
    armed = []  # (dir, neckline, height, expires_at)
    for i in range(n):
        j = i - k  # pivot candidate confirmed at i
        if j >= k:
            if h[j] == max(h[j - k:j + k + 1]) and h[j] > max(np.delete(h[j - k:j + k + 1], k)): 
                ph.append((j, h[j])); new_top = True
            else: new_top = False
            if l[j] == min(l[j - k:j + k + 1]) and l[j] < min(np.delete(l[j - k:j + k + 1], k)):
                pl.append((j, l[j])); new_bot = True
            else: new_bot = False
            if new_top: armed += detect_top(ph, pl, i)
            if new_bot: armed += detect_bot(ph, pl, i)
        if not (t("10:00") <= tm[i] <= t("15:30")): continue
        for a in list(armed):
            d, neck, ht, exp = a
            if i > exp: armed.remove(a); continue
            if np.isnan(rv[i]) or rv[i] < 1.2: continue
            if (d == -1 and c[i] < neck) or (d == 1 and c[i] > neck):
                tg = min(max(ht, sp), 3 * sp); S.append((i, d, sp, tg)); armed.remove(a)
    return S

def detect_top(ph, pl, i):
    out = []
    if len(ph) >= 2:
        (a, pa), (b, pb) = ph[-2], ph[-1]
        lows = [p for (x, p) in pl if a < x < b]
        if b - a >= 6 and abs(pa - pb) / pb <= 0.001 and lows:
            neck = min(lows)
            if neck <= min(pa, pb) * (1 - 0.002): out.append((-1, neck, max(pa, pb) - neck, i + 12))
    if len(ph) >= 3:
        (a, pa), (b, pb), (cc, pc) = ph[-3], ph[-2], ph[-1]
        t1 = [p for (x, p) in pl if a < x < b]; t2 = [p for (x, p) in pl if b < x < cc]
        if t1 and t2 and pb >= max(pa, pc) * 1.0005 and abs(pa - pc) / pc <= 0.0015:
            neck = min(min(t1), min(t2)); out.append((-1, neck, pb - neck, i + 12))
    return out

def detect_bot(ph, pl, i):
    out = []
    if len(pl) >= 2:
        (a, pa), (b, pb) = pl[-2], pl[-1]
        highs = [p for (x, p) in ph if a < x < b]
        if b - a >= 6 and abs(pa - pb) / pb <= 0.001 and highs:
            neck = max(highs)
            if neck >= max(pa, pb) * (1 + 0.002): out.append((1, neck, neck - min(pa, pb), i + 12))
    if len(pl) >= 3:
        (a, pa), (b, pb), (cc, pc) = pl[-3], pl[-2], pl[-1]
        t1 = [p for (x, p) in ph if a < x < b]; t2 = [p for (x, p) in ph if b < x < cc]
        if t1 and t2 and pb <= min(pa, pc) * (1 - 0.0005) and abs(pa - pc) / pc <= 0.0015:
            neck = max(max(t1), max(t2)); out.append((1, neck, neck - pb, i + 12))
    return out

MAXPER = {"R1": 2, "R2": 1, "R3": 2, "R4": 1, "R5": 2}

def run_rule(df, rule, inst, stop_mult=1.0, slip_ticks=1):
    pv = SPEC[inst]["pv"]; sp = SPEC[inst]["stop"] * stop_mult
    global TICK
    TICK = 0.25 * slip_ticks
    days = list(df.groupby("date")); out = []; prev = None
    for dt, day in days:
        sigs = rule_signals(rule, day, prev, sp)
        for tr in simulate(day, sigs, pv, sp, MAXPER[rule]):
            tr["date"] = dt; out.append(tr)
        prev = day
    TICK = 0.25
    tr = pd.DataFrame(out)
    if len(tr): tr["usd_gross_slip"] = tr.pts * pv
    return tr

def run_spread(spx, ndx, zthr=2.0, slip_ticks=1):
    """R6. Returns trades with usd P&L after slippage (before commission) and contract count."""
    j = spx[["open", "close", "date", "tm"]].join(ndx[["open", "close"]], rsuffix="_n", how="inner")
    out = []; prevc = None
    for dt, d in j.groupby("date"):
        if prevc is None: prevc = (d.close.values[-1], d.close_n.values[-1]); continue
        k = int(round(2 * 2 * prevc[1] / (5 * prevc[0]))); k = max(k, 1)
        s = np.log(d.close_n.values) - np.log(d.close.values)
        mu = pd.Series(s).shift(1).rolling(24).mean().values; sd = pd.Series(s).shift(1).rolling(24).std().values
        z = (s - mu) / sd; tm = d.tm.values; n = len(d)
        so, no = d.open.values, d.open_n.values; sc, nc = d.close.values, d.close_n.values
        for i in range(n - 1):
            if not (t("11:30") <= tm[i] <= t("15:00")) or np.isnan(z[i]): continue
            if abs(z[i]) > zthr:
                dn = -1 if z[i] > 0 else 1  # direction of MNQ leg
                sl = 0.25 * slip_ticks
                en, es = no[i + 1] + dn * sl, so[i + 1] - dn * sl
                def pnl(pn, ps): return dn * (pn - en) * 2 * 2 + (-dn) * (ps - es) * 5 * k
                jj = i + 1; ex = None
                while jj < n:
                    if jj == n - 1: ex = (nc[jj] - dn * sl, sc[jj] + dn * sl); break
                    crossed = (z[jj] <= 0) if dn == -1 else (z[jj] >= 0)
                    if crossed or pnl(nc[jj], sc[jj]) <= -150:
                        ex = (no[jj + 1] - dn * sl, so[jj + 1] + dn * sl); jj += 1; break
                    jj += 1
                out.append({"date": dt, "entry_time": d.index[i + 1], "exit_time": d.index[min(jj, n - 1)], "dir": dn,
                            "k_mes": k, "usd_gross_slip": pnl(*ex), "contracts": 2 + k})
                break
        prevc = (d.close.values[-1], d.close_n.values[-1])
    return pd.DataFrame(out)

def benchmark(df, inst):
    pv = SPEC[inst]["pv"]; out = []
    for dt, d in df.groupby("date"):
        e = d.open.values[1] + 0.25; x = d.close.values[-1] - 0.25
        out.append({"date": dt, "usd_gross_slip": (x - e) * pv})
    return pd.DataFrame(out)
