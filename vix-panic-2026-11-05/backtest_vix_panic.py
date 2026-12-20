#!/usr/bin/env python3
"""
VIX panic-buy hypothesis backtest — frozen rules, interpretation of
https://x.com/MrMikeInvesting/status/2118138990662688996
Chart: buy ~25-30 / 45+; sell ~14-15. Text truncated at 280; no note_tweet.
NOT the author's exact algorithm. Research only. No live trades.
"""
from __future__ import annotations
import json
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
RAW = ROOT / "raw"
RES = ROOT / "results"
RES.mkdir(exist_ok=True)

START_CAP = 930.66
CUTOFF = pd.Timestamp("2026-11-04")
COSTS = [10, 25]  # one-way bps
COOLDOWN = 63  # sessions between independent spike events

# Interpreted configs: (entry25or30, panic45, exit14or15, w_entry, w_panic, label)
# Fixed BEFORE results — not tuned.
CONFIGS = [
    # Primary from post text + chart sell band
    dict(entry=25, panic=45, exit=15, w_lo=0.50, w_hi=1.00, name="P_primary_25_45_15_50_100", mode="latched"),
    dict(entry=25, panic=45, exit=14, w_lo=0.50, w_hi=1.00, name="V_exit14_25_45_50_100", mode="latched"),
    dict(entry=30, panic=45, exit=15, w_lo=0.50, w_hi=1.00, name="V_entry30_45_15_50_100", mode="latched"),
    dict(entry=30, panic=45, exit=14, w_lo=0.50, w_hi=1.00, name="V_entry30_exit14_50_100", mode="latched"),
    # 100% at first panic band
    dict(entry=25, panic=45, exit=15, w_lo=1.00, w_hi=1.00, name="V_100pct_at25_exit15", mode="latched"),
    # Risk-scaled moderate
    dict(entry=25, panic=45, exit=15, w_lo=0.20, w_hi=0.40, name="V_risk_20_40_25_45_15", mode="latched"),
    # Cross-entry variant of primary
    dict(entry=25, panic=45, exit=15, w_lo=0.50, w_hi=1.00, name="V_cross_25_45_15_50_100", mode="cross"),
]

SEGMENTS = {
    "FULL": None,
    "DOTCOM_2000_02": (pd.Timestamp("2000-01-01"), pd.Timestamp("2002-12-31")),
    "GFC_2008": (pd.Timestamp("2007-10-01"), pd.Timestamp("2009-03-31")),
    "COVID_2020": (pd.Timestamp("2020-02-01"), pd.Timestamp("2020-04-30")),
    "BEAR_2022": (pd.Timestamp("2022-01-01"), pd.Timestamp("2022-12-31")),
    "REBOUND_2023_24": (pd.Timestamp("2023-01-01"), pd.Timestamp("2024-12-31")),
    "TRAIN_EARLY": (pd.Timestamp("1993-01-29"), pd.Timestamp("2009-12-31")),
    "TEST_LATE": (pd.Timestamp("2010-01-01"), CUTOFF),
}


def load(ticker_file: str) -> pd.DataFrame:
    df = pd.read_csv(RAW / ticker_file, index_col=0, parse_dates=True)
    df.index = pd.to_datetime(df.index).tz_localize(None)
    return df.sort_index()


def adj_ohlc(df: pd.DataFrame) -> pd.DataFrame:
    fac = df["Adj Close"] / df["Close"]
    out = pd.DataFrame(index=df.index)
    for c in ["Open", "High", "Low", "Close"]:
        out[c] = df[c] * fac
    return out


def build_data():
    spy_raw = load("SPY.csv")
    vix_raw = load("VIX.csv")
    bil = load("BIL.csv")
    shv = load("SHV.csv")
    irx = load("IRX.csv")

    spy = adj_ohlc(spy_raw)
    # VIX is an index (no dividends); use Close as official settle proxy
    vix = vix_raw[["Open", "High", "Low", "Close"]].copy()
    vix.columns = [f"VIX_{c}" for c in vix.columns]

    # Cash daily return proxy:
    # Prefer BIL total-return day-over-day when available; else SHV; else IRX/100/252
    bil_a = adj_ohlc(bil)
    shv_a = adj_ohlc(shv)
    cash_ret = pd.Series(index=spy.index, dtype=float)
    # IRX path (percent annualized discount ≈ yield)
    irx_c = irx["Close"].reindex(spy.index).ffill()
    irx_daily = (irx_c / 100.0) / 252.0
    cash_ret[:] = irx_daily
    # Overlay SHV then BIL simple returns where available
    shv_r = shv_a["Close"].pct_change()
    bil_r = bil_a["Close"].pct_change()
    cash_ret = cash_ret.copy()
    cash_ret.update(shv_r.reindex(cash_ret.index))
    cash_ret.update(bil_r.reindex(cash_ret.index))
    cash_ret = cash_ret.fillna(0.0)

    panel = spy.copy()
    panel.columns = [f"SPY_{c}" for c in panel.columns]
    panel = panel.join(vix, how="inner")
    panel["cash_ret"] = cash_ret.reindex(panel.index).fillna(0.0)
    panel = panel.loc[:CUTOFF].dropna(subset=["SPY_Open", "SPY_Close", "VIX_Close"])
    # Drop Nov5 if present
    panel = panel.loc[panel.index <= CUTOFF]

    meta = {
        "cutoff": str(CUTOFF.date()),
        "spy_first": str(panel.index.min().date()),
        "spy_last": str(panel.index.max().date()),
        "n_sessions": int(len(panel)),
        "nov4_spy_raw_close": float(spy_raw.loc[CUTOFF, "Close"]),
        "nov4_vix_close": float(vix_raw.loc[CUTOFF, "Close"]),
        "vix_method_caveat": "CBOE VIX methodology revised over time (notable changes around 2003). Pre-2003 VIX is not identical to modern VIX; treat early history cautiously.",
        "vix_timing": "Official VIX settlement ~4:15 ET, after SPY cash close 4:00 ET. Using prior day VIX close for next regular session SPY open is realistic.",
        "post_id": "2118138990662688996",
        "post_url": "https://x.com/MrMikeInvesting/status/2118138990662688996",
        "post_created_utc": "2026-11-05T00:31:03.000Z",
        "post_created_pt": "2026-11-04 ~4:31 PM PT",
        "post_text_note": "API returned 280-char text; note_tweet absent — sell threshold taken from chart (~14-15).",
        "chart_file": str(ROOT / "post-chart.jpg"),
        "chart_read": {
            "buy_band_visual": "≈28-30 highlighted; post text says 25-30",
            "extreme_buy": "spike ~54 labeled Buy As Much As Possible (maps to post 45+)",
            "sell_band_visual": "≈14-15 labeled Sell Stocks",
        },
        "big_money_claim": "NOT tested — cannot infer institutional flow from VIX alone.",
        "interpretation": "Author algorithm unknown. Frozen interpreted rules below; not optimized.",
    }
    return panel, meta


def apply_cost(notional, bps):
    return abs(notional) * (bps / 10000.0)


def complete_month_rets(eq: pd.Series) -> pd.Series:
    me = eq.resample("ME").last().dropna()
    if len(me) and eq.index[-1] < me.index[-1]:
        me = me.iloc[:-1]
    if len(me) >= 2:
        first_m_start = me.index[0].replace(day=1)
        if (eq.index[0] - first_m_start).days > 10:
            me = me.iloc[1:]
    return me.pct_change().dropna()


def summarize(eq: pd.Series, trades: list, exposure: pd.Series, start_cap=START_CAP) -> dict:
    years = (eq.index[-1] - eq.index[0]).days / 365.25
    cagr = (eq.iloc[-1] / start_cap) ** (1 / years) - 1 if years >= 0.95 else None
    dd = eq / eq.cummax() - 1
    mret = complete_month_rets(eq)
    ntr = len(trades)
    return dict(
        start=str(eq.index[0].date()),
        end=str(eq.index[-1].date()),
        years=round(years, 3),
        end_equity=round(float(eq.iloc[-1]), 2),
        cagr=None if cagr is None else round(float(cagr), 4),
        max_drawdown_pct=round(float(dd.min()), 4),
        peak_dollar_dd=round(float((eq - eq.cummax()).min()), 2),
        worst_month=None if len(mret) == 0 else round(float(mret.min()), 4),
        pct_pos_months=None if len(mret) == 0 else round(float((mret > 0).mean()), 4),
        n_trades=ntr,
        trades_per_year=round(ntr / years, 2) if years > 0 else None,
        pct_days_invested=round(float((exposure > 0).mean()) * 100, 2),
        avg_exposure=round(float(exposure.mean()) * 100, 2),
    )


def target_weight_latched(vix: float, state_in: str, entry: float, panic: float, exit_lvl: float, w_lo: float, w_hi: float):
    """
    state_in: 'flat' or 'long'
    Returns (new_state, target_weight)
    Latched: once long after VIX>=entry, stay until VIX<=exit; size w_hi if VIX>=panic else w_lo while long.
    """
    if state_in == "flat":
        if vix >= panic:
            return "long", w_hi
        if vix >= entry:
            return "long", w_lo
        return "flat", 0.0
    else:  # long
        if vix <= exit_lvl:
            return "flat", 0.0
        if vix >= panic:
            return "long", w_hi
        return "long", w_lo


def run_strategy(panel: pd.DataFrame, cfg: dict, bps: float, common_idx: pd.DatetimeIndex):
    """
    Signal at VIX/SPY close day t → execute SPY weight at day t+1 Open.
    Idle cash earns historical cash_ret (IRX/SHV/BIL), NOT constant 6%.
    """
    df = panel.loc[common_idx].copy()
    mode = cfg["mode"]
    entry, panic, exit_lvl = cfg["entry"], cfg["panic"], cfg["exit"]
    w_lo, w_hi = cfg["w_lo"], cfg["w_hi"]

    cash = START_CAP
    spy_sh = 0.0
    state = "flat"
    pending_w = 0.0  # weight to set at next open
    last_exec_w = None  # only trade when target weight regime changes (no daily drift top-ups)
    prev_vix = None
    trades = []
    eq_rows = []
    exp_rows = []
    # For cross mode: track whether we've armed
    crossed_entry = False

    idx = df.index
    for i, date in enumerate(idx):
        row = df.iloc[i]
        o, c = row["SPY_Open"], row["SPY_Close"]
        vix_c = row["VIX_Close"]
        cash_r = float(row["cash_ret"])

        # --- OPEN: apply pending weight from prior close ONLY if regime weight changed ---
        eq_open = cash + spy_sh * o
        if i > 0 and last_exec_w != pending_w:
            target_val = pending_w * eq_open
            cur_val = spy_sh * o
            delta = target_val - cur_val
            if abs(delta) >= 0.50 or (pending_w == 0.0 and spy_sh > 0):
                if pending_w == 0.0 and spy_sh > 0:
                    # full exit
                    proceeds = spy_sh * o
                    cost = apply_cost(proceeds, bps)
                    cash += proceeds - cost
                    trades.append(dict(date=date, side="sell", shares=spy_sh, px=o, cost=cost, weight=0.0, vix_signal=None, note="exit_open"))
                    spy_sh = 0.0
                elif delta < 0:
                    sell_val = min(-delta, cur_val)
                    sh = sell_val / o
                    proceeds = sh * o
                    cost = apply_cost(proceeds, bps)
                    cash += proceeds - cost
                    spy_sh -= sh
                    trades.append(dict(date=date, side="sell", shares=sh, px=o, cost=cost, weight=pending_w, vix_signal=None, note="regime_open"))
                else:
                    buy_val = delta
                    cost = apply_cost(buy_val, bps)
                    if buy_val + cost > cash:
                        buy_val = max(0.0, cash / (1 + bps / 10000.0))
                        cost = apply_cost(buy_val, bps)
                    if buy_val >= 0.50:
                        sh = buy_val / o
                        cash -= buy_val + cost
                        spy_sh += sh
                        trades.append(dict(date=date, side="buy", shares=sh, px=o, cost=cost, weight=pending_w, vix_signal=None, note="regime_open"))
            last_exec_w = pending_w

        # Earn cash_ret on remaining cash today (proxy for idle T-bill)
        cash *= 1.0 + cash_r

        # --- CLOSE mark ---
        eq = cash + spy_sh * c
        w_now = 0.0 if eq <= 0 else (spy_sh * c) / eq
        eq_rows.append((date, eq))
        exp_rows.append((date, w_now))

        # --- SIGNAL at close for next open ---
        if mode == "latched":
            state, tw = target_weight_latched(vix_c, state, entry, panic, exit_lvl, w_lo, w_hi)
            pending_w = tw
        else:  # cross
            # Enter on cross above entry from below; upgrade on cross above panic; exit when <= exit
            if state == "flat":
                if prev_vix is not None and prev_vix < entry and vix_c >= entry:
                    state = "long"
                    pending_w = w_hi if vix_c >= panic else w_lo
                elif prev_vix is not None and prev_vix < panic and vix_c >= panic:
                    state = "long"
                    pending_w = w_hi
                else:
                    pending_w = 0.0
            else:
                if vix_c <= exit_lvl:
                    state = "flat"
                    pending_w = 0.0
                else:
                    # upgrade if cross/reach panic
                    if vix_c >= panic:
                        pending_w = w_hi
                    else:
                        pending_w = w_lo
            # initial day: if no prev, use latched-like seed without lookback
            if prev_vix is None:
                if vix_c >= panic:
                    state, pending_w = "long", w_hi
                elif vix_c >= entry:
                    state, pending_w = "long", w_lo
                else:
                    state, pending_w = "flat", 0.0
        prev_vix = vix_c

    eq = pd.Series({d: v for d, v in eq_rows})
    exp = pd.Series({d: v for d, v in exp_rows})
    return eq, pd.DataFrame(trades), exp


def run_buyhold(panel, common_idx, bps):
    df = panel.loc[common_idx]
    cash = START_CAP
    sh = 0.0
    trades = []
    rows = []
    exp = []
    for i, date in enumerate(df.index):
        o, c = df.iloc[i]["SPY_Open"], df.iloc[i]["SPY_Close"]
        if i == 0:
            # buy at first open
            cost = apply_cost(cash, bps)
            spend = cash - cost
            # actually cost on notional spend
            spend = cash / (1 + bps / 10000.0)
            cost = apply_cost(spend, bps)
            sh = spend / o
            cash = cash - spend - cost
            trades.append(dict(date=date, side="buy", shares=sh, px=o, cost=cost, note="bh_init"))
        eq = cash + sh * c
        rows.append((date, eq))
        exp.append((date, 1.0 if sh > 0 else 0.0))
    return pd.Series(dict(rows)), pd.DataFrame(trades), pd.Series(dict(exp))


def run_flat6(common_idx):
    idx = common_idx
    rows = []
    eq = START_CAP
    prev = idx[0]
    rows.append((prev, eq))
    for date in idx[1:]:
        dt = (date - prev).days
        eq *= (1.06) ** (dt / 365.25)
        rows.append((date, eq))
        prev = date
    return pd.Series(dict(rows)), pd.DataFrame(), pd.Series(0.0, index=idx)


def run_tbill_only(panel, common_idx):
    df = panel.loc[common_idx]
    eq = START_CAP
    rows = []
    for date, row in df.iterrows():
        eq *= 1.0 + float(row["cash_ret"])
        rows.append((date, eq))
    return pd.Series(dict(rows)), pd.DataFrame(), pd.Series(0.0, index=df.index)


def event_study(panel: pd.DataFrame, common_idx: pd.DatetimeIndex):
    """Non-overlapping first crosses of VIX thresholds with cooldown."""
    df = panel.loc[common_idx]
    v = df["VIX_Close"]
    spy = df["SPY_Close"]
    horizons = {1: 21, 3: 63, 6: 126, 12: 252}  # trading months approx
    out_rows = []
    for thr in [25, 30, 45]:
        # cross events: prev < thr <= today
        cross = (v.shift(1) < thr) & (v >= thr)
        event_dates = list(v.index[cross])
        # cooldown filter
        kept = []
        last = None
        for d in event_dates:
            if last is None or (v.index.get_loc(d) - v.index.get_loc(last)) >= COOLDOWN:
                kept.append(d)
                last = d
        # forward returns
        for label, n in horizons.items():
            rets = []
            for d in kept:
                i = v.index.get_loc(d)
                j = i + n
                if j >= len(v.index):
                    continue
                # Signal close d → invest next open; approximate TR with close[d] to close[d+n]
                # Better: use open[d+1] to close[d+n]
                if i + 1 >= len(df):
                    continue
                entry = df.iloc[i + 1]["SPY_Open"]
                exit_px = df.iloc[j]["SPY_Close"]
                rets.append(exit_px / entry - 1)
            arr = np.array(rets, dtype=float)
            # baseline: same horizons from random? use all non-overlapping calendar starts — simple: every day forward ret distribution sample size match is heavy; use unconditional mean of same horizon from all days with cooldown spacing
            base = []
            step = n  # non-overlap
            for i in range(0, len(df) - n - 1, step):
                entry = df.iloc[i + 1]["SPY_Open"]
                exit_px = df.iloc[i + 1 + n - 1]["SPY_Close"] if i + n < len(df) else None
                # align: from open after day i to close n sessions later
                j = i + n
                if j >= len(df):
                    break
                entry = df.iloc[i + 1]["SPY_Open"] if i + 1 < len(df) else None
                if entry is None:
                    break
                exit_px = df.iloc[j]["SPY_Close"]
                base.append(exit_px / entry - 1)
            base = np.array(base, dtype=float)
            out_rows.append(dict(
                threshold=thr,
                horizon_months=label,
                horizon_sessions=n,
                n_events=len(arr),
                n_events_raw_crosses=len(event_dates),
                median_ret=None if len(arr) == 0 else round(float(np.median(arr)), 4),
                mean_ret=None if len(arr) == 0 else round(float(np.mean(arr)), 4),
                pct_positive=None if len(arr) == 0 else round(float((arr > 0).mean()), 4),
                worst_ret=None if len(arr) == 0 else round(float(arr.min()), 4),
                best_ret=None if len(arr) == 0 else round(float(arr.max()), 4),
                baseline_median=None if len(base) == 0 else round(float(np.median(base)), 4),
                baseline_mean=None if len(base) == 0 else round(float(np.mean(base)), 4),
                baseline_n=len(base),
                cooldown=COOLDOWN,
            ))
        # save event dates
        pd.Series(kept, name=f"vix_cross_{thr}").to_csv(RES / f"events_vix_ge_{thr}_cooldown{COOLDOWN}.csv", index=False)
    return pd.DataFrame(out_rows)


def main():
    panel, meta = build_data()
    # Common window: first date with SPY+VIX; start equity from second session so first signal has next open
    common = panel.index
    # Ensure IRX/cash present
    meta["common_start"] = str(common.min().date())
    meta["common_end"] = str(common.max().date())
    meta["configs_frozen"] = CONFIGS
    with open(RES / "meta.json", "w") as f:
        json.dump(meta, f, indent=2, default=str)
    panel.to_csv(RES / "panel.csv")

    # Baselines @10bps
    results = {}
    eq_bh, tr_bh, exp_bh = run_buyhold(panel, common, 10)
    eq_f6, _, exp_f6 = run_flat6(common)
    eq_tb, _, exp_tb = run_tbill_only(panel, common)
    results["BH_SPY"] = (eq_bh, tr_bh, exp_bh)
    results["FLAT6"] = (eq_f6, pd.DataFrame(), exp_f6)
    results["TBILL_IDLE"] = (eq_tb, pd.DataFrame(), exp_tb)

    # Assert calendars
    for cfg in CONFIGS:
        eq, tr, exp = run_strategy(panel, cfg, 10, common)
        assert eq.index.equals(eq_bh.index), cfg["name"]
        results[cfg["name"]] = (eq, tr, exp)

    # Summaries
    rows = []
    for name, (eq, tr, exp) in results.items():
        s = summarize(eq, tr.to_dict("records") if len(tr) else [], exp)
        s["strategy"] = name
        s["beats_flat6"] = bool(eq.iloc[-1] > eq_f6.iloc[-1])
        s["beats_buyhold"] = bool(eq.iloc[-1] > eq_bh.iloc[-1])
        s["flat6_end"] = round(float(eq_f6.iloc[-1]), 2)
        s["bh_end"] = round(float(eq_bh.iloc[-1]), 2)
        rows.append(s)
        eq.to_csv(RES / f"equity_{name}.csv", header=["equity"])
        (tr if len(tr) else pd.DataFrame()).to_csv(RES / f"trades_{name}.csv", index=False)

    full = pd.DataFrame(rows)
    full.to_csv(RES / "summary_FULL_10bps.csv", index=False)

    # Cost sensitivity 25bps for primary + BH
    sens = []
    for cfg in CONFIGS[:1]:
        for bps in COSTS:
            eq, tr, exp = run_strategy(panel, cfg, bps, common)
            s = summarize(eq, tr.to_dict("records"), exp)
            s.update(strategy=cfg["name"], cost_bps=bps)
            sens.append(s)
    for bps in COSTS:
        eq, tr, exp = run_buyhold(panel, common, bps)
        s = summarize(eq, tr.to_dict("records"), exp)
        s.update(strategy="BH_SPY", cost_bps=bps)
        sens.append(s)
    pd.DataFrame(sens).to_csv(RES / "cost_sensitivity.csv", index=False)

    # Segments
    seg_rows = []
    for name, (eq, tr, exp) in results.items():
        for seg, bounds in SEGMENTS.items():
            if seg == "FULL":
                continue
            a, b = bounds
            a2, b2 = max(a, eq.index[0]), min(b, eq.index[-1])
            se = eq.loc[a2:b2]
            if len(se) < 5:
                continue
            se = se / se.iloc[0] * START_CAP
            sx = exp.loc[se.index]
            # rescale exposure series ok
            ntr = 0
            if len(tr):
                td = pd.to_datetime(tr["date"])
                ntr = int(((td >= se.index[0]) & (td <= se.index[-1])).sum())
            sm = summarize(se, [{}] * ntr, sx)
            if sm["years"] is not None and sm["years"] < 0.95:
                sm["cagr"] = None
            fseg = eq_f6.loc[se.index]
            fseg = fseg / fseg.iloc[0] * START_CAP
            bseg = eq_bh.loc[se.index]
            bseg = bseg / bseg.iloc[0] * START_CAP
            sm.update(strategy=name, segment=seg, beats_flat6=bool(se.iloc[-1] > fseg.iloc[-1]),
                      beats_buyhold=bool(se.iloc[-1] > bseg.iloc[-1]), flat6_end=round(float(fseg.iloc[-1]), 2),
                      bh_end=round(float(bseg.iloc[-1]), 2), n_trades=ntr)
            seg_rows.append(sm)
    seg = pd.DataFrame(seg_rows)
    seg.to_csv(RES / "summary_SEGMENTS_10bps.csv", index=False)

    # Event study
    ev = event_study(panel, common)
    ev.to_csv(RES / "event_study_vix_crosses.csv", index=False)

    # Crash path: max DD while primary is invested during GFC/COVID/2022
    primary = results["P_primary_25_45_15_50_100"][0]
    for label, a, b in [("GFC", "2007-10-01", "2009-03-31"), ("COVID", "2020-02-01", "2020-04-30"), ("Y2022", "2022-01-01", "2022-12-31")]:
        s = primary.loc[a:b]
        if len(s) < 2:
            continue
        dd = s / s.cummax() - 1
        print(f"Primary path DD in {label}: {dd.min():.2%} end_ret {s.iloc[-1]/s.iloc[0]-1:.2%}")

    print("\n=== FULL @10bps ===")
    cols = ["strategy", "years", "end_equity", "cagr", "max_drawdown_pct", "worst_month", "pct_pos_months",
            "n_trades", "pct_days_invested", "avg_exposure", "beats_flat6", "beats_buyhold"]
    print(full[cols].to_string(index=False))
    print("\n=== Event study ===")
    print(ev.to_string(index=False))
    print("\n=== Segments end equity (primary vs BH vs flat6) ===")
    for strat in ["P_primary_25_45_15_50_100", "BH_SPY", "FLAT6", "V_risk_20_40_25_45_15", "V_100pct_at25_exit15"]:
        sub = seg[seg.strategy == strat][["segment", "end_equity", "max_drawdown_pct", "cagr", "beats_flat6"]]
        print("\n", strat)
        print(sub.to_string(index=False))

    # Methodology
    (RES / "METHODOLOGY.md").write_text(f"""# VIX panic-buy backtest

Post: {meta['post_url']} ({meta['post_created_pt']})
Text truncated at 280 chars; chart sell zone ~14-15.
**Interpretation, not author's exact algorithm. Big-money flow claim NOT tested.**

## Common window
{meta['common_start']} → {meta['common_end']} (cutoff excludes incomplete Nov 5; VIX Nov5≈28.18 known but unused)

## Execution
VIX close signal (after SPY cash close) → next regular SPY open.
Costs 10 bps one-way (25 bps sensitivity). Pretax. Idle cash = IRX/SHV/BIL proxy, not 6%.
Flat 6% is hypothetical constant APY counterfactual only.

## Primary rule (latched)
- Flat → VIX close ≥25: target 50% SPY; ≥45: 100% SPY
- Long until VIX close ≤15 → flat
- Jump from <25 to >45 same day → 100% (no upper cap on entry)

## Caveats
- VIX methodology changes (esp. ~2003)
- VIX not tradable here (no VIXY/UVXY)
- Fractionals assumed; settlement not modeled
- Chronological early/late split = retrospective sanity, not true OOS
""")
    print("\nSaved", RES)


if __name__ == "__main__":
    main()
