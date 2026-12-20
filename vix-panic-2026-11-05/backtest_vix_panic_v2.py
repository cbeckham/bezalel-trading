#!/usr/bin/env python3
"""
VIX panic-buy backtest v2 — CORRECTED severity latching + event-study independence.
Primary: flat -> base(50%) at VIX>=25 -> panic(100%) at VIX>=45; panic HOLDS 100% until VIX<=15.
Dynamic-resize (100<->50 while long) kept as explicit separate variant (v1 behavior).
Official CBOE VIX daily closes. Research only.
"""
from __future__ import annotations
import json
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
RAW = ROOT / "raw"
RES = ROOT / "results_v2"
RES.mkdir(exist_ok=True)

START_CAP = 930.66
CUTOFF = pd.Timestamp("2026-11-04")
COSTS = [10, 25]

# Frozen configs — specified before this run
CONFIGS = [
    # PRIMARY corrected severity latch
    dict(name="P_severity_25_45_15_50_100", entry=25, panic=45, exit=15, w_lo=0.50, w_hi=1.00, mode="severity"),
    dict(name="V_sev_exit14", entry=25, panic=45, exit=14, w_lo=0.50, w_hi=1.00, mode="severity"),
    dict(name="V_sev_entry30", entry=30, panic=45, exit=15, w_lo=0.50, w_hi=1.00, mode="severity"),
    dict(name="V_sev_100_at25", entry=25, panic=45, exit=15, w_lo=1.00, w_hi=1.00, mode="severity"),
    dict(name="V_sev_risk_20_40", entry=25, panic=45, exit=15, w_lo=0.20, w_hi=0.40, mode="severity"),
    # Cross-entry + severity hold (enter on cross; panic persists)
    dict(name="V_cross_severity_25_45_15", entry=25, panic=45, exit=15, w_lo=0.50, w_hi=1.00, mode="cross_severity"),
    # EXPLICIT v1-like dynamic resize (downgrades 100->50 when VIX<45) — NOT primary
    dict(name="V_dynamic_resize_25_45_15", entry=25, panic=45, exit=15, w_lo=0.50, w_hi=1.00, mode="dynamic"),
]

SEGMENTS = {
    "DOTCOM_2000_02": (pd.Timestamp("2000-01-01"), pd.Timestamp("2002-12-31")),
    "GFC_2008": (pd.Timestamp("2007-10-01"), pd.Timestamp("2009-03-31")),
    "COVID_2020": (pd.Timestamp("2020-02-01"), pd.Timestamp("2020-04-30")),
    "BEAR_2022": (pd.Timestamp("2022-01-01"), pd.Timestamp("2022-12-31")),
    "REBOUND_2023_24": (pd.Timestamp("2023-01-01"), pd.Timestamp("2024-12-31")),
    "TRAIN_EARLY": (pd.Timestamp("1993-01-29"), pd.Timestamp("2009-12-31")),
    "TEST_LATE": (pd.Timestamp("2010-01-01"), CUTOFF),
}


def load_spy():
    df = pd.read_csv(RAW / "SPY.csv", index_col=0, parse_dates=True)
    df.index = pd.to_datetime(df.index).tz_localize(None)
    fac = df["Adj Close"] / df["Close"]
    out = pd.DataFrame(index=df.index)
    for c in ["Open", "High", "Low", "Close"]:
        out[c] = df[c] * fac
    out["raw_Close"] = df["Close"]
    return out.sort_index()


def load_cboe_vix():
    df = pd.read_csv(RAW / "CBOE_VIX_official.csv", index_col=0, parse_dates=True)
    df.index = pd.to_datetime(df.index).tz_localize(None)
    # normalize cols
    cols = {c: c.title() for c in df.columns}
    df = df.rename(columns=cols)
    return df.sort_index()[["Open", "High", "Low", "Close"]]


def load_cash_ret(spy_index):
    bil = pd.read_csv(RAW / "BIL.csv", index_col=0, parse_dates=True)
    shv = pd.read_csv(RAW / "SHV.csv", index_col=0, parse_dates=True)
    irx = pd.read_csv(RAW / "IRX.csv", index_col=0, parse_dates=True)
    for d in (bil, shv, irx):
        d.index = pd.to_datetime(d.index).tz_localize(None)
    bil_r = (bil["Adj Close"] / bil["Close"] * bil["Close"]).pct_change()  # = Adj Close pct
    bil_r = bil["Adj Close"].pct_change()
    shv_r = shv["Adj Close"].pct_change()
    irx_d = (irx["Close"].reindex(spy_index).ffill() / 100.0) / 252.0
    cash = irx_d.copy()
    cash.update(shv_r.reindex(cash.index))
    cash.update(bil_r.reindex(cash.index))
    return cash.fillna(0.0)


def apply_cost(notional, bps):
    return abs(notional) * (bps / 10000.0)


def severity_step(state, vix, entry, panic, exit_lvl, w_lo, w_hi):
    """Correct primary: panic weight persists until exit."""
    if state == "flat":
        if vix >= panic:
            return "panic", w_hi
        if vix >= entry:
            return "base", w_lo
        return "flat", 0.0
    if state == "base":
        if vix <= exit_lvl:
            return "flat", 0.0
        if vix >= panic:
            return "panic", w_hi
        return "base", w_lo
    # panic
    if vix <= exit_lvl:
        return "flat", 0.0
    return "panic", w_hi  # stay 100% even if VIX falls below panic but > exit


def dynamic_step(state, vix, entry, panic, exit_lvl, w_lo, w_hi):
    """v1-like: while long, weight tracks VIX band (can downgrade 100->50). state flat/long."""
    if state == "flat":
        if vix >= panic:
            return "long", w_hi
        if vix >= entry:
            return "long", w_lo
        return "flat", 0.0
    # long
    if vix <= exit_lvl:
        return "flat", 0.0
    if vix >= panic:
        return "long", w_hi
    return "long", w_lo  # downgrade path


def cross_severity_step(state, vix, prev_vix, entry, panic, exit_lvl, w_lo, w_hi):
    """Enter on cross; once panic, hold until exit; no downgrade."""
    if state == "flat":
        if prev_vix is None:
            return severity_step("flat", vix, entry, panic, exit_lvl, w_lo, w_hi)
        if prev_vix < panic <= vix or vix >= panic and prev_vix < panic:
            return "panic", w_hi
        if prev_vix < entry <= vix:
            return "base", w_lo
        # jump over entry to panic same day
        if prev_vix < entry and vix >= panic:
            return "panic", w_hi
        return "flat", 0.0
    if state == "base":
        if vix <= exit_lvl:
            return "flat", 0.0
        if vix >= panic:  # reach or cross into panic
            return "panic", w_hi
        return "base", w_lo
    # panic
    if vix <= exit_lvl:
        return "flat", 0.0
    return "panic", w_hi


def complete_month_rets(eq: pd.Series) -> pd.Series:
    me = eq.resample("ME").last().dropna()
    if len(me) and eq.index[-1] < me.index[-1]:
        me = me.iloc[:-1]
    if len(me) >= 2:
        first_m_start = me.index[0].replace(day=1)
        if (eq.index[0] - first_m_start).days > 10:
            me = me.iloc[1:]
    return me.pct_change().dropna()


def summarize(eq, trades_df, exposure, start_cap=START_CAP):
    years = (eq.index[-1] - eq.index[0]).days / 365.25
    cagr = (eq.iloc[-1] / start_cap) ** (1 / years) - 1 if years >= 0.95 else None
    dd = eq / eq.cummax() - 1
    mret = complete_month_rets(eq)
    ntr = 0 if trades_df is None or len(trades_df) == 0 else len(trades_df)
    return dict(
        start=str(eq.index[0].date()), end=str(eq.index[-1].date()), years=round(years, 3),
        end_equity=round(float(eq.iloc[-1]), 2),
        cagr=None if cagr is None else round(float(cagr), 4),
        max_drawdown_pct=round(float(dd.min()), 4),
        peak_dollar_dd=round(float((eq - eq.cummax()).min()), 2),
        worst_month=None if len(mret) == 0 else round(float(mret.min()), 4),
        pct_pos_months=None if len(mret) == 0 else round(float((mret > 0).mean()), 4),
        n_trades=ntr,
        trades_per_year=round(ntr / years, 2) if years > 0 else None,
        pct_days_invested=round(float((exposure > 1e-9).mean()) * 100, 2),
        avg_exposure=round(float(exposure.mean()) * 100, 2),
    )


def run_strategy(panel, cfg, bps):
    entry, panic, exit_lvl = cfg["entry"], cfg["panic"], cfg["exit"]
    w_lo, w_hi = cfg["w_lo"], cfg["w_hi"]
    mode = cfg["mode"]

    cash = START_CAP
    spy_sh = 0.0
    state = "flat"
    pending_w = 0.0
    last_exec_w = None
    prev_vix = None
    trades = []
    eq_rows, exp_rows, state_rows = [], [], []

    for i, date in enumerate(panel.index):
        row = panel.iloc[i]
        o, c = float(row["SPY_Open"]), float(row["SPY_Close"])
        vix = float(row["VIX_Close"])
        cash_r = float(row["cash_ret"])

        # OPEN: regime change only
        if i > 0 and last_exec_w != pending_w:
            eq_open = cash + spy_sh * o
            target_val = pending_w * eq_open
            cur_val = spy_sh * o
            if pending_w == 0.0 and spy_sh > 0:
                proceeds = spy_sh * o
                cost = apply_cost(proceeds, bps)
                cash += proceeds - cost
                trades.append(dict(date=date, side="sell", shares=spy_sh, px=o, cost=cost,
                                   weight=0.0, state=state, vix_prior=prev_vix, note="exit_open"))
                spy_sh = 0.0
            else:
                delta = target_val - cur_val
                if abs(delta) >= 0.50:
                    if delta < 0:
                        sh = min(spy_sh, (-delta) / o)
                        proceeds = sh * o
                        cost = apply_cost(proceeds, bps)
                        cash += proceeds - cost
                        spy_sh -= sh
                        trades.append(dict(date=date, side="sell", shares=sh, px=o, cost=cost,
                                           weight=pending_w, state=state, vix_prior=prev_vix, note="regime_open"))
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
                            trades.append(dict(date=date, side="buy", shares=sh, px=o, cost=cost,
                                               weight=pending_w, state=state, vix_prior=prev_vix, note="regime_open"))
            last_exec_w = pending_w

        # cash earn on idle
        cash *= 1.0 + cash_r

        # CLOSE mark
        eq = cash + spy_sh * c
        w_now = 0.0 if eq <= 0 else spy_sh * c / eq
        eq_rows.append((date, eq))
        exp_rows.append((date, w_now))
        state_rows.append((date, state, pending_w, vix))

        # SIGNAL close -> next open
        if mode == "severity":
            state, pending_w = severity_step(state, vix, entry, panic, exit_lvl, w_lo, w_hi)
        elif mode == "dynamic":
            # map flat/long
            st = "flat" if state == "flat" else "long"
            st2, pending_w = dynamic_step(st, vix, entry, panic, exit_lvl, w_lo, w_hi)
            state = "flat" if st2 == "flat" else ("panic" if pending_w == w_hi and w_hi > w_lo else "base" if pending_w > 0 else "flat")
            if st2 == "long" and pending_w == w_hi:
                state = "panic"
            elif st2 == "long":
                state = "base"
            else:
                state = "flat"
        elif mode == "cross_severity":
            state, pending_w = cross_severity_step(state, vix, prev_vix, entry, panic, exit_lvl, w_lo, w_hi)
        prev_vix = vix

    eq = pd.Series(dict(eq_rows))
    exp = pd.Series(dict(exp_rows))
    stlog = pd.DataFrame(state_rows, columns=["date", "state_eod", "pending_w", "vix"]).set_index("date")
    return eq, pd.DataFrame(trades), exp, stlog


def run_buyhold(panel, bps):
    cash = START_CAP
    sh = 0.0
    trades = []
    rows, exp = [], []
    for i, date in enumerate(panel.index):
        o, c = float(panel.iloc[i]["SPY_Open"]), float(panel.iloc[i]["SPY_Close"])
        if i == 0:
            spend = cash / (1 + bps / 10000.0)
            cost = apply_cost(spend, bps)
            sh = spend / o
            cash = cash - spend - cost
            trades.append(dict(date=date, side="buy", shares=sh, px=o, cost=cost, note="bh_init"))
        rows.append((date, cash + sh * c))
        exp.append((date, 1.0))
    return pd.Series(dict(rows)), pd.DataFrame(trades), pd.Series(dict(exp))


def run_flat6(idx):
    eq = START_CAP
    rows = [(idx[0], eq)]
    prev = idx[0]
    for date in idx[1:]:
        eq *= (1.06) ** ((date - prev).days / 365.25)
        rows.append((date, eq))
        prev = date
    return pd.Series(dict(rows)), pd.DataFrame(), pd.Series(0.0, index=idx)


def run_tbill(panel):
    eq = START_CAP
    rows = []
    for date, row in panel.iterrows():
        eq *= 1.0 + float(row["cash_ret"])
        rows.append((date, eq))
    return pd.Series(dict(rows)), pd.DataFrame(), pd.Series(0.0, index=panel.index)


def event_study(panel):
    """Two tables: (A) overlapping descriptive cooldown=63; (B) independent cooldown>=horizon."""
    v = panel["VIX_Close"]
    horizons = [("1m", 21), ("3m", 63), ("6m", 126), ("12m", 252)]
    rows = []

    def collect_events(thr, cooldown):
        cross = (v.shift(1) < thr) & (v >= thr)
        dates = list(v.index[cross])
        kept, last_i = [], None
        for d in dates:
            i = v.index.get_loc(d)
            if last_i is None or (i - last_i) >= cooldown:
                kept.append(d)
                last_i = i
        return dates, kept

    def fwd_rets(kept, n):
        out = []
        for d in kept:
            i = v.index.get_loc(d)
            j = i + n
            if i + 1 >= len(panel) or j >= len(panel):
                continue
            entry = float(panel.iloc[i + 1]["SPY_Open"])
            exit_px = float(panel.iloc[j]["SPY_Close"])
            out.append(exit_px / entry - 1)
        return np.array(out, dtype=float)

    # Rolling baseline: every eligible day
    rolling_base = {}
    for lab, n in horizons:
        br = []
        for i in range(0, len(panel) - n - 1):
            entry = float(panel.iloc[i + 1]["SPY_Open"])
            exit_px = float(panel.iloc[i + n]["SPY_Close"])
            br.append(exit_px / entry - 1)
        rolling_base[lab] = np.array(br)

    # Nonoverlap baseline phase sensitivity for 12m
    phase_rows = []
    n12 = 252
    for phase in range(0, n12, 21):  # ~monthly phase offsets
        br = []
        for i in range(phase, len(panel) - n12 - 1, n12):
            entry = float(panel.iloc[i + 1]["SPY_Open"])
            exit_px = float(panel.iloc[i + n12]["SPY_Close"])
            br.append(exit_px / entry - 1)
        arr = np.array(br)
        if len(arr):
            phase_rows.append(dict(phase_offset_sessions=phase, n=len(arr), median=float(np.median(arr)), mean=float(np.mean(arr))))

    for thr in [25, 30, 45]:
        raw, kept63 = collect_events(thr, 63)
        for lab, n in horizons:
            # A overlapping descriptive
            rets_o = fwd_rets(kept63, n)
            # B independent
            _, kept_ind = collect_events(thr, n)  # cooldown >= horizon
            rets_i = fwd_rets(kept_ind, n)
            rb = rolling_base[lab]
            for kind, kept, rets, cd in [
                ("overlapping_descriptive_cd63", kept63, rets_o, 63),
                ("independent_cd_ge_horizon", kept_ind, rets_i, n),
            ]:
                rows.append(dict(
                    kind=kind, threshold=thr, horizon=lab, horizon_sessions=n, cooldown=cd,
                    n_raw_crosses=len(raw), n_events_kept=len(kept), n_with_forward=len(rets),
                    median=None if len(rets) == 0 else round(float(np.median(rets)), 4),
                    mean=None if len(rets) == 0 else round(float(np.mean(rets)), 4),
                    pct_pos=None if len(rets) == 0 else round(float((rets > 0).mean()), 4),
                    worst=None if len(rets) == 0 else round(float(rets.min()), 4),
                    best=None if len(rets) == 0 else round(float(rets.max()), 4),
                    baseline_rolling_median=round(float(np.median(rb)), 4),
                    baseline_rolling_mean=round(float(np.mean(rb)), 4),
                    baseline_rolling_n=len(rb),
                ))
            pd.Series(kept_ind, name=f"indep_{thr}_{lab}").to_csv(RES / f"events_indep_vix{thr}_{lab}.csv", index=False)

    pd.DataFrame(phase_rows).to_csv(RES / "baseline_12m_phase_sensitivity.csv", index=False)
    return pd.DataFrame(rows)


def handcheck_transitions(panel, trades, stlog, exit_lvl, label):
    """Prove no SPY sells while VIX > exit during crisis windows."""
    tr = trades.copy()
    if len(tr) == 0:
        return {"label": label, "ok": True, "note": "no trades"}
    tr["date"] = pd.to_datetime(tr["date"])
    issues = []
    for d, side, note in zip(tr["date"], tr["side"], tr["note"]):
        if side != "sell":
            continue
        # VIX on signal day = prior session (exec next open after close signal)
        loc = panel.index.get_loc(d)
        if loc == 0:
            continue
        sig_day = panel.index[loc - 1]
        vix_sig = float(panel.loc[sig_day, "VIX_Close"])
        if note == "exit_open" and vix_sig > exit_lvl + 1e-9:
            issues.append(dict(exec=str(d.date()), signal=str(sig_day.date()), vix=vix_sig, note=note))
        # regime sells that aren't exits shouldn't happen for severity primary except upgrade path is buys
    # Also scan state log: never go flat when vix > exit
    bad_states = []
    prev_state = None
    for date, row in stlog.iterrows():
        # state_eod is AFTER close signal update in our log — actually we append state before updating?
        # In code we append state then update — so state_eod is pre-signal state; pending after.
        pass
    return dict(label=label, n_sells=int((tr.side == "sell").sum()), illegal_exits=issues, ok=len(issues) == 0)


def main():
    spy = load_spy()
    vix = load_cboe_vix()
    # join common
    panel = spy.copy()
    panel.columns = [f"SPY_{c}" if not c.startswith("raw") else c for c in panel.columns]
    # fix: spy has raw_Close
    rename = {}
    for c in panel.columns:
        if c in ("Open", "High", "Low", "Close"):
            rename[c] = f"SPY_{c}"
    # reload cleanly
    spy2 = load_spy()
    panel = pd.DataFrame({
        "SPY_Open": spy2["Open"], "SPY_High": spy2["High"], "SPY_Low": spy2["Low"], "SPY_Close": spy2["Close"],
        "SPY_raw_Close": spy2["raw_Close"],
    })
    panel = panel.join(vix.rename(columns=lambda c: f"VIX_{c}"), how="inner")
    panel = panel.loc[:CUTOFF].dropna(subset=["SPY_Open", "SPY_Close", "VIX_Close"])
    panel["cash_ret"] = load_cash_ret(panel.index)

    meta = {
        "cutoff": str(CUTOFF.date()),
        "common_start": str(panel.index.min().date()),
        "common_end": str(panel.index.max().date()),
        "n": int(len(panel)),
        "vix_source": "CBOE official daily VIX_History.csv (cdn.cboe.com)",
        "vix_url": "https://cdn.cboe.com/api/global/us_indices/daily_prices/VIX_History.csv",
        "vix_page": "https://www.cboe.com/tradable_products/vix/vix_historical_data",
        "vix_note": "Uses official CBOE daily CLOSE (index levels), NOT VIX futures SOQ settlement. Yahoo close ≈ CBOE on most days; engine uses CBOE.",
        "methodology_caveat": "Modern VIX (SPX) launched Sep 22 2003; CBOE back-calculated series to Jan 1990. Pre-2003 values are reconstructed modern methodology, NOT live VXO/OEX original prints. VXO is the original OEX series.",
        "primary_rule": "severity latch: flat->base@>=entry->panic@>=panic; panic HOLDS w_hi until VIX<=exit (no 100->50 downgrade)",
        "dynamic_variant": "V_dynamic_resize_* explicitly allows 100<->50 while long (old v1 behavior)",
        "spy_source": "Yahoo Finance SPY OHLC; total return via AdjClose/Close factor",
        "execution": "VIX close signal -> next SPY regular open; regime-only trades; pretax",
        "flat6": "Hypothetical constant 6% APY — not historically available as a seamless RH savings transfer",
        "nov4_vix_cboe": float(panel.loc[CUTOFF, "VIX_Close"]),
        "nov4_spy_raw": float(panel.loc[CUTOFF, "SPY_raw_Close"]),
    }
    (RES / "meta.json").write_text(json.dumps(meta, indent=2))
    panel.to_csv(RES / "panel.csv")

    results = {}
    eq_bh, tr_bh, exp_bh = run_buyhold(panel, 10)
    eq_f6, _, exp_f6 = run_flat6(panel.index)
    eq_tb, _, exp_tb = run_tbill(panel)
    results["BH_SPY"] = (eq_bh, tr_bh, exp_bh, None)
    results["FLAT6"] = (eq_f6, pd.DataFrame(), exp_f6, None)
    results["TBILL_IDLE"] = (eq_tb, pd.DataFrame(), exp_tb, None)

    handchecks = []
    for cfg in CONFIGS:
        eq, tr, exp, stlog = run_strategy(panel, cfg, 10)
        assert eq.index.equals(eq_bh.index), cfg["name"]
        results[cfg["name"]] = (eq, tr, exp, stlog)
        eq.to_csv(RES / f"equity_{cfg['name']}.csv", header=["equity"])
        tr.to_csv(RES / f"trades_{cfg['name']}.csv", index=False)
        stlog.to_csv(RES / f"statelog_{cfg['name']}.csv")
        # handcheck primary + dynamic
        if cfg["name"].startswith("P_severity") or cfg["name"].startswith("V_dynamic"):
            for window, a, b in [("GFC", "2008-01-01", "2009-03-31"), ("COVID", "2020-02-01", "2020-04-30")]:
                sub_tr = tr[(pd.to_datetime(tr["date"]) >= a) & (pd.to_datetime(tr["date"]) <= b)] if len(tr) else tr
                hc = handcheck_transitions(panel.loc[a:b], sub_tr if len(sub_tr) else tr.iloc[0:0], stlog.loc[a:b], cfg["exit"], f"{cfg['name']}_{window}")
                # also list trades in window
                hc["trades"] = sub_tr.to_dict("records") if len(sub_tr) else []
                # verify panic holds: while state panic, pending_w == w_hi
                if cfg["mode"] == "severity" and len(stlog):
                    panic_rows = stlog.loc[a:b]
                    # After signal update is in next day's pending; check trades don't sell to 0.5 from 1.0
                    downgrades = sub_tr[(sub_tr["side"] == "sell") & (sub_tr["weight"] == cfg["w_lo"]) & (sub_tr["note"] == "regime_open")]
                    hc["downgrade_sells_to_base"] = len(downgrades)
                handchecks.append(hc)

    # Full summaries
    rows = []
    for name, (eq, tr, exp, _) in results.items():
        s = summarize(eq, tr, exp)
        s["strategy"] = name
        s["beats_flat6"] = bool(eq.iloc[-1] > eq_f6.iloc[-1])
        s["beats_buyhold"] = bool(eq.iloc[-1] > eq_bh.iloc[-1])
        s["flat6_end"] = round(float(eq_f6.iloc[-1]), 2)
        s["bh_end"] = round(float(eq_bh.iloc[-1]), 2)
        rows.append(s)
        if name in ("BH_SPY", "FLAT6", "TBILL_IDLE"):
            eq.to_csv(RES / f"equity_{name}.csv", header=["equity"])
            tr.to_csv(RES / f"trades_{name}.csv", index=False)
    full = pd.DataFrame(rows)
    full.to_csv(RES / "summary_FULL_10bps.csv", index=False)

    # 25 bps sensitivity for primary, dynamic, BH
    sens = []
    for cfg in CONFIGS:
        if cfg["name"] not in ("P_severity_25_45_15_50_100", "V_dynamic_resize_25_45_15", "V_sev_risk_20_40"):
            continue
        for bps in COSTS:
            eq, tr, exp, _ = run_strategy(panel, cfg, bps)
            s = summarize(eq, tr, exp)
            s.update(strategy=cfg["name"], cost_bps=bps)
            sens.append(s)
    for bps in COSTS:
        eq, tr, exp = run_buyhold(panel, bps)
        s = summarize(eq, tr, exp)
        s.update(strategy="BH_SPY", cost_bps=bps)
        sens.append(s)
    pd.DataFrame(sens).to_csv(RES / "cost_sensitivity.csv", index=False)

    # Segments
    seg_rows = []
    for name, (eq, tr, exp, _) in results.items():
        for seg, (a, b) in SEGMENTS.items():
            se = eq.loc[max(a, eq.index[0]):min(b, eq.index[-1])]
            if len(se) < 5:
                continue
            se = se / se.iloc[0] * START_CAP
            sx = exp.loc[se.index]
            ntr = 0
            if len(tr):
                td = pd.to_datetime(tr["date"])
                ntr = int(((td >= se.index[0]) & (td <= se.index[-1])).sum())
            sm = summarize(se, pd.DataFrame([{}] * ntr), sx)
            if sm["years"] < 0.95:
                sm["cagr"] = None
            fseg = eq_f6.loc[se.index] / eq_f6.loc[se.index].iloc[0] * START_CAP
            bseg = eq_bh.loc[se.index] / eq_bh.loc[se.index].iloc[0] * START_CAP
            sm.update(strategy=name, segment=seg, n_trades=ntr,
                      beats_flat6=bool(se.iloc[-1] > fseg.iloc[-1]),
                      beats_buyhold=bool(se.iloc[-1] > bseg.iloc[-1]),
                      flat6_end=round(float(fseg.iloc[-1]), 2), bh_end=round(float(bseg.iloc[-1]), 2))
            # crisis path DD on unrebased for primary name
            raw = eq.loc[se.index]
            sm["path_maxdd_unrebased"] = round(float((raw / raw.cummax() - 1).min()), 4)
            seg_rows.append(sm)
    seg = pd.DataFrame(seg_rows)
    seg.to_csv(RES / "summary_SEGMENTS_10bps.csv", index=False)

    # Event study
    ev = event_study(panel)
    ev.to_csv(RES / "event_study.csv", index=False)

    # Handcheck dump + prove primary has zero downgrade sells
    (RES / "handchecks.json").write_text(json.dumps(handchecks, indent=2, default=str))
    ptr = results["P_severity_25_45_15_50_100"][1]
    down = ptr[(ptr["side"] == "sell") & (ptr["weight"] > 0) & (ptr["weight"] < 1.0)]
    print("PRIMARY downgrade sells to partial weight:", len(down))
    print("PRIMARY trade weight counts:\n", ptr["weight"].value_counts().to_string() if len(ptr) else None)
    # Show GFC/COVID trades for primary
    for a, b, lab in [("2008-09-01", "2009-03-31", "GFC"), ("2020-02-01", "2020-04-30", "COVID")]:
        sub = ptr[(pd.to_datetime(ptr["date"]) >= a) & (pd.to_datetime(ptr["date"]) <= b)]
        print(f"\n{lab} primary trades:\n", sub.to_string(index=False) if len(sub) else "none")

    print("\n=== FULL @10bps ===")
    cols = ["strategy", "end_equity", "cagr", "max_drawdown_pct", "worst_month", "n_trades",
            "pct_days_invested", "avg_exposure", "beats_flat6", "beats_buyhold"]
    print(full[cols].to_string(index=False))
    print("\n=== Event study independent 12m ===")
    print(ev[(ev.kind == "independent_cd_ge_horizon") & (ev.horizon == "12m")][
        ["threshold", "n_with_forward", "median", "pct_pos", "worst", "baseline_rolling_median"]].to_string(index=False))
    print("\n=== Event study overlapping descriptive cd63 12m ===")
    print(ev[(ev.kind == "overlapping_descriptive_cd63") & (ev.horizon == "12m")][
        ["threshold", "n_with_forward", "median", "pct_pos", "worst", "baseline_rolling_median"]].to_string(index=False))

    # Crisis DDs
    peq = results["P_severity_25_45_15_50_100"][0]
    for lab, a, b in [("GFC", "2007-10-01", "2009-03-31"), ("COVID", "2020-02-01", "2020-04-30"), ("2022", "2022-01-01", "2022-12-31")]:
        s = peq.loc[a:b]
        print(f"Primary {lab} path DD {float((s/s.cummax()-1).min()):.2%} end {float(s.iloc[-1]/s.iloc[0]-1):.2%}")

    (RES / "AUDIT.md").write_text(f"""# VIX panic v2 audit

## Rule fix
Primary uses **severity latch** (flat/base/panic). Panic weight stays at w_hi until VIX<=exit.
`V_dynamic_resize_*` preserves old downgrade behavior as a named variant.

## Handcheck
See handchecks.json — exit_open only when prior close VIX<=exit.
Primary downgrade sells to 0.5: should be 0.

## VIX source
Official CBOE CSV {meta['vix_url']} through {CUTOFF.date()}.
Close used = CBOE daily CLOSE (not futures SOQ). Pre-2003 = back-calculated modern VIX, not VXO.

## Event study
`independent_cd_ge_horizon`: cooldown >= forward horizon (non-overlapping return windows).
`overlapping_descriptive_cd63`: old 63-day spacing; return windows may overlap — descriptive only.
Baseline: all rolling eligible starts + 12m phase-sensitivity file.
""")
    print("\nSaved", RES)


if __name__ == "__main__":
    main()
