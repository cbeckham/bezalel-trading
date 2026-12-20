"""Build held-contract daily series + back-adjusted continuous per market (PREREG §3, C3)."""
import re, json, numpy as np, pandas as pd, databento as db
MONTHS = "FGHJKMNQUVXZ"
ELIG = {"ES":"HMUZ","NQ":"HMUZ","RTY":"HMUZ","6E":"HMUZ","GC":"GJMQVZ","CL":MONTHS}
DATA_END = pd.Timestamp("2026-11-30")
meta = {}
def load(p):
    df = db.DBNStore.from_file(f"data/raw/{p}_parent_ohlcv-1d.dbn.zst").to_df().reset_index()
    pat = re.compile(rf"^{re.escape(p)}([FGHJKMNQUVXZ])(\d{{1,2}})$")
    m = df.symbol.str.extract(pat)
    df = df[m[0].notna()].copy(); df["mcode"] = m[0]; df["ydig"] = m[1]
    df["date"] = df.ts_event.dt.tz_localize(None).dt.normalize()
    # C6: Sunday-evening UTC bars belong to Monday's CME session -> merge into next day
    df.loc[df.date.dt.dayofweek == 6, "date"] += pd.Timedelta(days=1)
    df.loc[df.date.dt.dayofweek == 5, "date"] += pd.Timedelta(days=2)
    df = df.sort_values("ts_event")
    df = df[df.mcode.isin(list(ELIG[p]))]
    con = {}
    for iid, g in df.groupby("instrument_id"):
        yd = g.ydig.iloc[0]; mo = MONTHS.index(g.mcode.iloc[0]) + 1
        g = g.groupby("date").agg(open=("open","first"), high=("high","max"), low=("low","min"),
                                  close=("close","last"), volume=("volume","sum"), symbol=("symbol","last")).sort_index()
        last = g.index.max()
        ltd = last if last < DATA_END - pd.Timedelta(days=7) else None
        if len(yd) == 2: Y = 2000 + int(yd)
        elif ltd is not None:  # expired: expiry month nearest its last bar
            Y = min((y for y in range(2005, 2040) if y % 10 == int(yd)),
                    key=lambda y: abs((pd.Timestamp(y, mo, 15) - last).days))
        else:  # live: first matching year whose contract month is not before ~now
            Y = next(y for y in range(2020, 2040) if y % 10 == int(yd) and pd.Timestamp(y, mo, 28) >= DATA_END)
        con[iid] = dict(sym=g.symbol.iloc[0], Y=Y, mo=mo, bars=g[["open","high","low","close","volume"]], ltd=ltd)
    return con

def build(p):
    con = load(p)
    order = sorted(con, key=lambda i: (con[i]["Y"], con[i]["mo"]))
    dates = sorted(set().union(*[set(con[i]["bars"].index) for i in order]))
    dates = pd.DatetimeIndex(dates)
    pos = {d: k for k, d in enumerate(dates)}
    # first held: nearest contract (by expiry) that has a bar on day0 and is not within roll window
    k = 0
    while k < len(order) and con[order[k]]["bars"].index.max() < dates[0] + pd.Timedelta(days=10): k += 1
    rows = []; rolls = []; fwdfill = 0
    def bar(i, d):
        b = con[i]["bars"]; return b.loc[d] if d in b.index else None
    for t, d in enumerate(dates):
        rolled = False; old = None
        if t > 0 and k + 1 < len(order):
            cur, nxt = order[k], order[k+1]
            dprev = dates[t-1]
            bc, bn = bar(cur, dprev), bar(nxt, dprev)
            vc = bc.volume if bc is not None else 0; vn = bn.volume if bn is not None else 0
            cond_a = vn > vc
            ltd = con[cur]["ltd"]; cond_b = False
            if ltd is not None and ltd in pos: cond_b = pos[ltd] - t < 5
            elif ltd is not None and ltd < d: cond_b = True
            cond_c = False
            if p == "GC":
                fdm = pd.Timestamp(con[cur]["Y"], con[cur]["mo"], 1)
                nfuture = np.busday_count(d.date(), fdm.date())
                cond_c = nfuture <= 5
            if (cond_a or cond_b or cond_c) and bar(nxt, d) is not None and bn is not None:
                old = cur; k += 1; rolled = True
                rolls.append(dict(date=str(d.date()), old=con[cur]["sym"], new=con[nxt]["sym"],
                                  why="vol" if cond_a else ("ltd" if cond_b else "gc_fnd"),
                                  gap=float(bn.close - bc.close) if bc is not None else 0.0))
        cur = order[k]; b = bar(cur, d)
        if b is None:
            fwdfill += 1; c = rows[-1]["c"]; o = h = l = c; v = 0
        else: o, h, l, c, v = b.open, b.high, b.low, b.close, b.volume
        old_open = np.nan; old_prev_close = np.nan
        if rolled:
            bo = bar(old, d); old_open = bo.open if bo is not None else rows[-1]["c"]
        rows.append(dict(date=d, cid=int(cur), sym=con[cur]["sym"], o=o, h=h, l=l, c=c, v=v, roll=rolled, old_open=old_open))
    df = pd.DataFrame(rows).set_index("date")
    # additive back-adjustment
    off = np.zeros(len(df)); gaps = {pd.Timestamp(r["date"]): r["gap"] for r in rolls}
    cum = 0.0
    for t in range(len(df) - 1, -1, -1):
        off[t] = cum
        if df.index[t] in gaps: cum += gaps[df.index[t]]
    for a in "ohlc": df["a" + a] = df[a] + off
    # prev close of NEW contract on roll day (needed for gap check) is kept in rolls log
    meta[p] = dict(n_days=len(df), first=str(df.index[0].date()), last=str(df.index[-1].date()),
                   n_rolls=len(rolls), fwdfill_days=fwdfill, rolls=rolls)
    df.to_parquet(f"data/processed/{p}_held.parquet")
for p in ELIG:
    build(p); r = meta[p]["rolls"]
    print(p, {k: v for k, v in meta[p].items() if k != "rolls"}, pd.Series([x["why"] for x in r]).value_counts().to_dict(), r[-2:])
json.dump(meta, open("data/processed/roll_log.json", "w"), indent=1)
