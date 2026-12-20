#!/usr/bin/env python3
"""DaviddDotTech slide-8 7-indicator stack on BTC-USD. Spec: SPEC.md (frozen before results).
Run: python backtest.py
Reads data/*.csv produced by fetch.py; writes outputs/*.
"""
import json, math, os
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
OUT = os.path.join(HERE, "outputs")
os.makedirs(OUT, exist_ok=True)
END = pd.Timestamp("2026-12-19 23:59:59", tz="UTC")
COSTS = {"base_0.10pct": 0.0010, "stress_0.25pct": 0.0025, "stress_robinhood_0.95pct": 0.0095}

# ---------------- data ----------------
def load_daily():
    d = pd.read_csv(os.path.join(DATA, "coinbase_btc_usd_daily.csv"), parse_dates=["time"]).set_index("time")
    return d.loc[:END, ["open", "high", "low", "close", "volume"]].astype(float)

def load_4h():
    h = pd.read_csv(os.path.join(DATA, "coinbase_btc_usd_1h.csv"), parse_dates=["time"]).set_index("time")
    h = h.loc[:END]
    g = h.resample("4h", origin="epoch").agg({"open": "first", "high": "max", "low": "min", "close": "last", "volume": "sum"})
    cnt = h["close"].resample("4h", origin="epoch").count()
    g = g[cnt == 4]  # drop incomplete trailing bucket only
    return g.astype(float), cnt

# ---------------- indicators ----------------
def rma(x, n):
    """Wilder smoothing, seeded with SMA of first n valid values (TradingView ta.rma)."""
    x = np.asarray(x, float); out = np.full(len(x), np.nan)
    idx = np.where(~np.isnan(x))[0]
    if len(idx) < n: return out
    s = idx[0]
    out[s + n - 1] = np.mean(x[s:s + n])
    for i in range(s + n, len(x)):
        out[i] = (out[i - 1] * (n - 1) + x[i]) / n
    return out

def true_range(h, l, c):
    pc = np.r_[np.nan, c[:-1]]
    tr = np.nanmax(np.vstack([h - l, np.abs(h - pc), np.abs(l - pc)]), axis=0)
    tr[0] = h[0] - l[0]
    return tr

def atr(h, l, c, n): return rma(true_range(h, l, c), n)

def adx(h, l, c, n=14, m=14):
    up = np.r_[np.nan, h[1:] - h[:-1]]
    dn = np.r_[np.nan, l[:-1] - l[1:]]
    pdm = np.where((up > dn) & (up > 0), up, 0.0)
    mdm = np.where((dn > up) & (dn > 0), dn, 0.0)
    pdm[0] = np.nan; mdm[0] = np.nan
    trur = rma(true_range(h, l, c), n)
    pdi = 100 * rma(pdm, n) / trur
    mdi = 100 * rma(mdm, n) / trur
    s = pdi + mdi
    dx = np.abs(pdi - mdi) / np.where(s == 0, 1, s)
    return 100 * rma(dx, m)

def rsi(c, n=14):
    ch = np.r_[np.nan, np.diff(c)]
    up = rma(np.where(np.isnan(ch), np.nan, np.maximum(ch, 0)), n)
    dn = rma(np.where(np.isnan(ch), np.nan, np.maximum(-ch, 0)), n)
    out = np.where(dn == 0, 100.0, np.where(up == 0, 0.0, 100 - 100 / (1 + up / np.where(dn == 0, np.nan, dn))))
    out[np.isnan(up) | np.isnan(dn)] = np.nan
    return out

def mcginley(c, n=14):
    md = np.empty(len(c)); md[0] = c[0]
    for i in range(1, len(c)):
        md[i] = md[i - 1] + (c[i] - md[i - 1]) / (0.6 * n * (c[i] / md[i - 1]) ** 4)
    return md

def supertrend(h, l, c, factor=3.0, n=10):
    """TradingView ta.supertrend(factor, atrPeriod). Returns (line, direction); direction -1 up, +1 down."""
    a = atr(h, l, c, n); hl2 = (h + l) / 2
    ub = hl2 + factor * a; lb = hl2 - factor * a
    N = len(c); fu = np.full(N, np.nan); fl = np.full(N, np.nan); st = np.full(N, np.nan); d = np.full(N, np.nan)
    for i in range(N):
        if np.isnan(a[i]): continue
        if i == 0 or np.isnan(a[i - 1]):
            fu[i] = ub[i]; fl[i] = lb[i]; d[i] = 1; st[i] = fu[i]; continue
        plb = fl[i - 1]; pub = fu[i - 1]
        fl[i] = lb[i] if (lb[i] > plb or c[i - 1] < plb) else plb
        fu[i] = ub[i] if (ub[i] < pub or c[i - 1] > pub) else pub
        if np.isnan(a[i - 1]):
            d[i] = 1
        elif st[i - 1] == pub:
            d[i] = -1 if c[i] > fu[i] else 1
        else:
            d[i] = 1 if c[i] < fl[i] else -1
        st[i] = fl[i] if d[i] == -1 else fu[i]
    return st, d

def indicators(df):
    o, h, l, c = (df[k].values for k in ["open", "high", "low", "close"])
    x = pd.DataFrame(index=df.index)
    x["open"], x["high"], x["low"], x["close"] = o, h, l, c
    x["md"] = mcginley(c, 14)
    x["md_prev"] = x["md"].shift(1)
    x["atr14"] = atr(h, l, c, 14)
    x["adx"] = adx(h, l, c, 14, 14)
    x["rsi"] = rsi(c, 14)
    st, d = supertrend(h, l, c, 3.0, 10)
    x["st"], x["stDir"] = st, d
    mid = pd.Series(c).rolling(20).mean(); sd = pd.Series(c).rolling(20).std(ddof=0)
    x["bbw"] = (((mid + 2 * sd) - (mid - 2 * sd)) / mid).values
    x["bbw_sma"] = x["bbw"].rolling(20).mean().values
    x["dc_low_prev"] = pd.Series(l).rolling(20).min().shift(1).values
    x["dc_high_prev"] = pd.Series(h).rolling(20).max().shift(1).values
    v = x[["md_prev", "adx", "rsi", "stDir", "bbw_sma", "dc_low_prev", "atr14"]].notna().all(axis=1)
    x["valid"] = v
    x["long_sig"] = v & (x.close > x.md) & (x.md > x.md_prev) & (x.adx > 25) & (x.stDir < 0) & (x.rsi > 50) & (x.bbw > x.bbw_sma)
    x["short_sig"] = v & (x.close < x.md) & (x.md < x.md_prev) & (x.adx > 25) & (x.stDir > 0) & (x.rsi < 50) & (x.bbw > x.bbw_sma)
    return x

# ---------------- strategy simulation ----------------
def run_stack(x, allow_short, cost, start_i):
    o, h, l, c = (x[k].values for k in ["open", "high", "low", "close"])
    atrv = x["atr14"].values; dcl = x["dc_low_prev"].values; dch = x["dc_high_prev"].values
    ls = x["long_sig"].values; ss = x["short_sig"].values
    N = len(x)
    cash = 1.0; pos = 0; qty = 0.0; stop = np.nan; pending_entry = 0; pending_exit = False
    entry = {}
    trades = []; eq = np.full(N, np.nan); expo = np.zeros(N); inmkt = np.zeros(N)
    turnover_notional = 0.0; eq_prev_close = 1.0
    pending_info = None

    def close_pos(i, px, reason, t_exec):
        nonlocal cash, pos, qty, turnover_notional
        if pos == 1:
            proceeds = qty * px; fee = proceeds * cost; cash += proceeds - fee
            gross = qty * (px - entry["entry_price"])
        else:
            costbuy = qty * px; fee = costbuy * cost; cash -= costbuy + fee
            gross = qty * (entry["entry_price"] - px)
        turnover_notional += qty * px
        net = gross - entry["entry_fee"] - fee
        trades.append({**entry, "exit_time": str(t_exec), "exit_bar": i, "exit_price": px, "exit_reason": reason,
                       "exit_fee": fee, "gross_pnl": gross, "net_pnl": net,
                       "ret_on_equity": net / entry["equity_before"]})
        pos = 0; qty = 0.0

    for i in range(start_i, N):
        # --- at open ---
        if pos != 0 and pending_exit:
            close_pos(i, o[i], "donchian", x.index[i]); pending_exit = False
        if pos == 0 and pending_entry != 0:
            side = pending_entry; px = o[i]
            eqb = cash
            dist = 1.5 * pending_info["atr"]
            q_unc = (eqb * 0.01) / dist
            q_cap = eqb / (px * (1 + cost))
            q = min(q_unc, q_cap)
            fee = q * px * cost
            if side == 1: cash -= q * px + fee
            else: cash += q * px - fee
            turnover_notional += q * px
            pos = side; qty = q
            stop = px - dist if side == 1 else px + dist
            entry = {"side": "long" if side == 1 else "short", "signal_bar": pending_info["sig"], "signal_time": str(x.index[pending_info["sig"]]),
                     "entry_bar": i, "entry_time": str(x.index[i]), "entry_price": px, "qty": q, "stop": stop,
                     "atr_signal": pending_info["atr"], "equity_before": eqb, "entry_fee": fee,
                     "capped": bool(q_unc > q_cap), "uncapped_leverage": q_unc * px / eqb}
            pending_entry = 0
        # --- intrabar stop ---
        if pos == 1 and l[i] <= stop:
            px = o[i] if o[i] <= stop else stop
            close_pos(i, px, "stop_gap" if o[i] <= stop else "stop", x.index[i])
        elif pos == -1 and h[i] >= stop:
            px = o[i] if o[i] >= stop else stop
            close_pos(i, px, "stop_gap" if o[i] >= stop else "stop", x.index[i])
        # --- close: mark and decide ---
        mtm = cash + (qty * c[i] if pos == 1 else (-qty * c[i] if pos == -1 else 0.0))
        eq[i] = mtm
        if pos != 0:
            inmkt[i] = 1; expo[i] = qty * c[i] / mtm
            if pos == 1 and c[i] < dcl[i]: pending_exit = True
            if pos == -1 and c[i] > dch[i]: pending_exit = True
        else:
            if ls[i]:
                pending_entry = 1; pending_info = {"sig": i, "atr": atrv[i]}
            elif allow_short and ss[i]:
                pending_entry = -1; pending_info = {"sig": i, "atr": atrv[i]}
    if pos != 0:
        close_pos(N - 1, c[N - 1], "end_of_data", x.index[N - 1])
        eq[N - 1] = cash
    return pd.Series(eq[start_i:], index=x.index[start_i:]), pd.DataFrame(trades), inmkt[start_i:], expo[start_i:], turnover_notional

# ---------------- benchmarks ----------------
def buy_hold(x, start_i, cost):
    o, c = x["open"].values, x["close"].values
    q = 1.0 / (o[start_i] * (1 + cost))
    eq = q * c[start_i:]
    eq = eq.copy(); eq[-1] = eq[-1] * (1 - cost)
    return pd.Series(eq, index=x.index[start_i:])

def sma_trend(x, start_i, cost, n_fast, n_slow):
    c = pd.Series(x["close"].values); o = x["open"].values
    f = c.rolling(n_fast).mean().values; s = c.rolling(n_slow).mean().values
    assert not np.isnan(s[start_i - 1]), "SMA benchmark not warmed up at start"
    cash = 1.0; q = 0.0; pend = None; eq = []; inm = []; trades = 0
    N = len(x)
    for i in range(start_i, N):
        if pend == "buy" and q == 0:
            q = cash / (o[i] * (1 + cost)); cash = 0.0; trades += 1
        elif pend == "sell" and q > 0:
            cash = q * o[i] * (1 - cost); q = 0.0
        pend = None
        eq.append(cash + q * c[i]); inm.append(1 if q > 0 else 0)
        want = f[i] > s[i]
        if want and q == 0: pend = "buy"
        if (not want) and q > 0: pend = "sell"
    eq = np.array(eq)
    if q > 0: eq[-1] = q * c[N - 1] * (1 - cost)
    return pd.Series(eq, index=x.index[start_i:]), np.array(inm), trades

def matched_exposure(bh_eq_nocost, w):
    r = bh_eq_nocost.pct_change().fillna(0.0)
    # first bar: from start open to first close
    return (1 + w * r).cumprod()

# ---------------- metrics ----------------
def metrics(eq, bpy, trades=None, inmkt=None, expo=None, turnover=None):
    eq = eq.astype(float)
    yrs = (len(eq)) / bpy
    total = eq.iloc[-1] / 1.0 - 1  # start equity is 1.0 at the open of the first bar (costs already applied)
    cagr = (eq.iloc[-1]) ** (1 / yrs) - 1
    peak = np.maximum.accumulate(np.r_[1.0, eq.values])[1:]
    mdd = float((eq.values / peak - 1).min())
    r = pd.Series(np.r_[eq.iloc[0] / 1.0 - 1, eq.pct_change().iloc[1:].values])
    sharpe = float(r.mean() / r.std(ddof=1) * math.sqrt(bpy)) if r.std(ddof=1) > 0 else float("nan")
    m = {"start": str(eq.index[0]), "end": str(eq.index[-1]), "years": round(yrs, 3),
         "total_return": total, "cagr": cagr, "max_drawdown": mdd, "sharpe": sharpe}
    if trades is not None:
        t = trades
        wins = t[t.net_pnl > 0]; losses = t[t.net_pnl <= 0]
        m.update({"trades": int(len(t)), "win_rate": float(len(wins) / len(t)) if len(t) else float("nan"),
                  "profit_factor": float(wins.net_pnl.sum() / -losses.net_pnl.sum()) if len(losses) and losses.net_pnl.sum() < 0 else float("inf"),
                  "time_in_market": float(np.mean(inmkt)), "avg_exposure": float(np.mean(expo)),
                  "turnover_per_year": float(turnover / np.mean(eq.values) / yrs),
                  "cap_bind_share": float(t.capped.mean()) if len(t) else float("nan"),
                  "max_uncapped_leverage": float(t.uncapped_leverage.max()) if len(t) else float("nan"),
                  "median_uncapped_leverage": float(t.uncapped_leverage.median()) if len(t) else float("nan"),
                  "exit_reasons": t.exit_reason.value_counts().to_dict() if len(t) else {},
                  "long_trades": int((t.side == "long").sum()) if len(t) else 0,
                  "short_trades": int((t.side == "short").sum()) if len(t) else 0})
        if len(t) >= 3:
            top3 = t.net_pnl.nlargest(3).sum()
            m["top3_net_pnl_share_of_final"] = float(top3)
            m["total_return_ex_top3"] = float(eq.iloc[-1] - top3 - 1)
            m["top3_share_of_gross_profit"] = float(top3 / wins.net_pnl.sum()) if wins.net_pnl.sum() > 0 else float("nan")
    return m

def slice_eq(eq, a, b):
    s = eq.loc[a:b]
    prev = eq.loc[:s.index[0]].iloc[-2] if eq.index.get_loc(s.index[0]) > 0 else 1.0
    return s / prev  # normalise to 1 at the close before the window

def sub_metrics(eq, a, b, bpy, trades=None):
    s = slice_eq(eq, a, b)
    m = metrics(s, bpy)
    if trades is not None:
        t = trades[(pd.to_datetime(trades.exit_time, utc=True) >= pd.Timestamp(a, tz="UTC")) & (pd.to_datetime(trades.exit_time, utc=True) <= pd.Timestamp(b, tz="UTC") + pd.Timedelta(days=1))]
        wins = t[t.net_pnl > 0]; losses = t[t.net_pnl <= 0]
        m.update({"trades_exited_in_window": int(len(t)), "win_rate": float(len(wins) / len(t)) if len(t) else float("nan"),
                  "profit_factor": float(wins.net_pnl.sum() / -losses.net_pnl.sum()) if len(losses) and losses.net_pnl.sum() < 0 else float("inf")})
    return m

# ---------------- main ----------------
def main():
    results = {"variants": {}}
    daily = load_daily(); h4, cnt = load_4h()
    sets = {
        "daily": (daily, 365.0, 20, 100, [("2018-2022", "2018-01-01", "2022-12-31 23:59"), ("2023-2026", "2023-01-01", "2026-12-31"), ("2025-2026", "2025-01-01", "2026-12-31")]),
        "4h": (h4, 2190.0, 120, 600, [("2021-2022", "2021-01-01", "2022-12-31 23:59"), ("2023-2024", "2023-01-01", "2024-12-31 23:59"), ("2025-2026", "2025-01-01", "2026-12-31")]),
    }
    for tf, (df, bpy, nf, ns, subs) in sets.items():
        x = indicators(df)
        eval_start = pd.Timestamp("2018-01-01" if tf == "daily" else "2021-01-01", tz="UTC")
        start_i = int(x.index.get_loc(eval_start))  # first evaluation bar; entries may fill at its open
        first_valid = int(np.argmax(x["valid"].values))
        # indicators and the SMA benchmark must be warmed up before the first evaluation bar
        assert x["valid"].iloc[start_i - 1], "indicators not warmed"
        assert start_i - 1 >= ns
        x.to_csv(os.path.join(OUT, f"indicators_{tf}.csv"))
        bh = {cn: buy_hold(x, start_i, cv) for cn, cv in COSTS.items()}
        bh_nc = buy_hold(x, start_i, 0.0)
        sma = {cn: sma_trend(x, start_i, cv, nf, ns) for cn, cv in COSTS.items()}
        bench = {"buy_hold": {cn: metrics(bh[cn], bpy) for cn in COSTS},
                 "sma_trend": {cn: {**metrics(sma[cn][0], bpy), "time_in_market": float(sma[cn][1].mean()), "entries": sma[cn][2]} for cn in COSTS}}
        bench_sub = {}
        for name, a, b in subs:
            bench_sub[name] = {"buy_hold": sub_metrics(bh["base_0.10pct"], a, b, bpy),
                               "sma_trend": sub_metrics(sma["base_0.10pct"][0], a, b, bpy)}
        for lo in [True, False]:
            vname = f"{tf}_{'long_only' if lo else 'long_short'}"
            vr = {"costs": {}}
            for cn, cv in COSTS.items():
                eq, tr, inm, expo, tov = run_stack(x, not lo, cv, start_i)
                m = metrics(eq, bpy, tr, inm, expo, tov)
                me = matched_exposure(bh_nc, m["avg_exposure"])
                m["matched_exposure_w"] = m["avg_exposure"]
                vr["costs"][cn] = {"strategy": m, "matched_exposure": metrics(me, bpy)}
                if cn == "base_0.10pct":
                    tr.to_csv(os.path.join(OUT, f"trades_{vname}.csv"), index=False)
                    pd.DataFrame({"strategy": eq, "buy_hold": bh[cn], "sma_trend": sma[cn][0], "matched_exposure": me}).to_csv(os.path.join(OUT, f"equity_{vname}.csv"))
                    subs_out = {}
                    for name, a, b in subs:
                        sm = sub_metrics(eq, a, b, bpy, tr)
                        sme = sub_metrics(me, a, b, bpy)
                        subs_out[name] = {"strategy": sm, "matched_exposure": sme, **bench_sub[name]}
                    vr["subwindows_base_cost"] = subs_out
                    vr["start_bar_index"] = start_i; vr["first_valid_bar"] = str(x.index[first_valid])
            vr["benchmarks"] = bench
            results["variants"][vname] = vr
    with open(os.path.join(OUT, "results.json"), "w") as f:
        json.dump(results, f, indent=1, default=str)
    print("done")

if __name__ == "__main__":
    main()
