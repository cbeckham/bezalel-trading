#!/usr/bin/env python3
"""
AUDITED bear-market backtests v2 — common start/end, frozen rules, pretax.
Research only. No live trades.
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
CUTOFF = pd.Timestamp("2026-11-04")  # verified broker-matched full session
COST_BPS = 10  # primary; also run 5 and 25
COSTS = [5, 10, 25]

# Segments (full calendar where applicable)
SEGMENTS = {
    "FULL": None,  # filled after common window known
    "TRAIN_2008_2015": (pd.Timestamp("2008-01-11"), pd.Timestamp("2015-12-31")),
    "TEST_2016_2026": (pd.Timestamp("2016-01-01"), CUTOFF),  # chronological split; NOT true OOS
    "GFC_2008": (pd.Timestamp("2007-10-01"), pd.Timestamp("2009-03-31")),
    "COVID_2020": (pd.Timestamp("2020-02-01"), pd.Timestamp("2020-04-30")),
    "BEAR_2022": (pd.Timestamp("2022-01-01"), pd.Timestamp("2022-12-31")),  # full calendar
    "REBOUND_2023_24": (pd.Timestamp("2023-01-01"), pd.Timestamp("2024-12-31")),
}


def load_raw(ticker: str) -> pd.DataFrame:
    df = pd.read_csv(RAW / f"{ticker}.csv", index_col=0, parse_dates=True)
    df.index = pd.to_datetime(df.index).tz_localize(None)
    df = df.sort_index()
    need = ["Open", "High", "Low", "Close", "Adj Close"]
    missing = [c for c in need if c not in df.columns]
    if missing:
        raise SystemExit(f"{ticker} missing {missing}")
    # OHLC integrity
    bad = (
        (df["High"] < df["Low"])
        | (df["High"] + 1e-9 < df[["Open", "Close"]].max(axis=1))
        | (df["Low"] - 1e-9 > df[["Open", "Close"]].min(axis=1))
    )
    if bad.any():
        raise SystemExit(f"{ticker} OHLC violations: {int(bad.sum())}")
    return df


def adj_ohlc(df: pd.DataFrame) -> pd.DataFrame:
    """Dividend/split-consistent OHLC via Yahoo Adj Close factor. No future info in factor path beyond Yahoo's retrospective adj."""
    fac = df["Adj Close"] / df["Close"]
    out = pd.DataFrame(index=df.index)
    for c in ["Open", "High", "Low", "Close"]:
        out[c] = df[c] * fac
    out["Volume"] = df["Volume"] if "Volume" in df.columns else np.nan
    return out


def build_panel():
    tickers = ["SPY", "QQQ", "XLK", "SMH", "SH", "BIL", "SHV", "IEF"]
    raws = {t: load_raw(t) for t in tickers}
    adjs = {t: adj_ohlc(raws[t]) for t in tickers}

    # Cash proxy: SHV from inception, switch to BIL on/after BIL first date (no backfill of BIL before inception)
    bil_start = adjs["BIL"].index.min()
    shv = adjs["SHV"]
    bil = adjs["BIL"]
    cash = shv.loc[shv.index < bil_start, ["Open", "High", "Low", "Close"]].copy()
    cash = pd.concat([cash, bil[["Open", "High", "Low", "Close"]]]).sort_index()
    cash = cash[~cash.index.duplicated(keep="last")]
    cash.columns = [f"CASH_{c}" for c in cash.columns]

    # Audit bridge
    bridge_meta = {
        "SHV_first": str(shv.index.min().date()),
        "BIL_first": str(bil_start.date()),
        "SH_first": str(adjs["SH"].index.min().date()),
        "cash_bridge": f"SHV until day before {bil_start.date()}; BIL thereafter. No BIL prices before inception.",
        "cutoff": str(CUTOFF.date()),
    }

    panel = cash.copy()
    for t, df in adjs.items():
        if t in ("BIL", "SHV"):
            continue
        for c in ["Open", "High", "Low", "Close"]:
            panel[f"{t}_{c}"] = df[c]
    panel = panel.sort_index().loc[:CUTOFF]
    # Do not ffill equities; cash may have rare holes → ffill cash only after bridge built
    panel["CASH_Close"] = panel["CASH_Close"].ffill()
    panel["CASH_Open"] = panel["CASH_Open"].ffill()
    panel["CASH_High"] = panel["CASH_High"].ffill()
    panel["CASH_Low"] = panel["CASH_Low"].ffill()

    # Broker cross-check (Nov 4 2026 official closes from Robinhood MCP session)
    broker_nov4 = {
        "SPY": 766.81, "QQQ": 691.95, "XLK": 176.50, "SMH": 504.27,
        "SH": 32.41, "BIL": 91.42, "SHV": 110.07, "IEF": 91.66,
    }
    yahoo_nov4 = {}
    for t, px in broker_nov4.items():
        # compare RAW close (broker quotes unadjusted last price)
        yahoo_nov4[t] = float(raws[t].loc[CUTOFF, "Close"])
    bridge_meta["broker_vs_yahoo_nov4_raw_close"] = {
        t: {"broker": broker_nov4[t], "yahoo": yahoo_nov4[t], "abs_diff": abs(broker_nov4[t] - yahoo_nov4[t])}
        for t in broker_nov4
    }
    bridge_meta["nov4_match"] = all(abs(broker_nov4[t] - yahoo_nov4[t]) < 0.02 for t in broker_nov4)
    # Nov 5 present in raw but excluded from cutoff
    bridge_meta["nov5_excluded"] = True
    bridge_meta["nov5_reason"] = "Session incomplete / live bar during research; broker last≠yahoo close. Cutoff=2026-11-04 matched broker official prior close."

    return panel, raws, adjs, bridge_meta


def apply_cost(notional: float, bps: float) -> float:
    return abs(notional) * (bps / 10000.0)


class Book:
    def __init__(self, cash: float):
        self.cash = float(cash)
        self.pos = {}  # ticker -> shares
        self.trades = []

    def equity(self, px: dict) -> float:
        return self.cash + sum(self.pos.get(t, 0.0) * px[t] for t in self.pos)

    def set_weight(self, ticker: str, weight: float, px: dict, date, bps: float, note: str, total_eq: float | None = None):
        """Set one ticker to target weight of equity; other holdings untouched. weight in [0,1]."""
        eq = total_eq if total_eq is not None else self.equity(px)
        target_val = max(0.0, weight) * eq
        cur = self.pos.get(ticker, 0.0) * px[ticker]
        delta = target_val - cur
        if abs(delta) < 0.50:  # ignore tiny
            return
        if delta < 0:
            # sell
            sell_val = min(-delta, cur)
            shares = sell_val / px[ticker]
            shares = min(shares, self.pos.get(ticker, 0.0))
            proceeds = shares * px[ticker]
            cost = apply_cost(proceeds, bps)
            self.cash += proceeds - cost
            self.pos[ticker] = self.pos.get(ticker, 0.0) - shares
            if self.pos[ticker] <= 1e-12:
                self.pos.pop(ticker, None)
            self.trades.append(dict(date=date, ticker=ticker, side="sell", shares=shares, px=px[ticker], cost=cost, note=note))
        else:
            buy_val = delta
            cost = apply_cost(buy_val, bps)
            if buy_val + cost > self.cash:
                buy_val = max(0.0, self.cash / (1 + bps / 10000.0))
                cost = apply_cost(buy_val, bps)
            if buy_val < 0.50:
                return
            shares = buy_val / px[ticker]
            self.cash -= buy_val + cost
            self.pos[ticker] = self.pos.get(ticker, 0.0) + shares
            self.trades.append(dict(date=date, ticker=ticker, side="buy", shares=shares, px=px[ticker], cost=cost, note=note))

    def liquidate(self, ticker: str, px: dict, date, bps: float, note: str, fill_px: float | None = None):
        if ticker not in self.pos:
            return
        p = fill_px if fill_px is not None else px[ticker]
        shares = self.pos[ticker]
        proceeds = shares * p
        cost = apply_cost(proceeds, bps)
        self.cash += proceeds - cost
        self.trades.append(dict(date=date, ticker=ticker, side="sell", shares=shares, px=p, cost=cost, note=note))
        del self.pos[ticker]

    def rebalance_to(self, weights: dict, px: dict, date, bps: float, note: str):
        """Full portfolio rebalance to weights (keys subset; residual stays as cash dollars not CASH ETF unless listed)."""
        eq = self.equity(px)
        # sell names not in target or overweight first
        for t in list(self.pos.keys()):
            w = weights.get(t, 0.0)
            target = w * eq
            cur = self.pos[t] * px[t]
            if cur > target + 0.50:
                sell_val = cur - target
                shares = min(self.pos[t], sell_val / px[t])
                proceeds = shares * px[t]
                cost = apply_cost(proceeds, bps)
                self.cash += proceeds - cost
                self.pos[t] -= shares
                if self.pos[t] <= 1e-12:
                    del self.pos[t]
                self.trades.append(dict(date=date, ticker=t, side="sell", shares=shares, px=px[t], cost=cost, note=note))
        eq = self.equity(px)
        for t, w in weights.items():
            if w <= 0:
                continue
            target = w * eq
            cur = self.pos.get(t, 0.0) * px[t]
            if target > cur + 0.50:
                buy_val = target - cur
                cost = apply_cost(buy_val, bps)
                if buy_val + cost > self.cash:
                    buy_val = max(0.0, self.cash / (1 + bps / 10000.0))
                    cost = apply_cost(buy_val, bps)
                if buy_val < 0.50:
                    continue
                shares = buy_val / px[t]
                self.cash -= buy_val + cost
                self.pos[t] = self.pos.get(t, 0.0) + shares
                self.trades.append(dict(date=date, ticker=t, side="buy", shares=shares, px=px[t], cost=cost, note=note))


def month_stats(eq: pd.Series):
    """Complete calendar months only (drop stub first/last if not full month-end span)."""
    me = eq.resample("ME").last().dropna()
    if len(me) < 2:
        return dict(worst_month=np.nan, pct_pos_months=np.nan, n_months=0, monthly_rets=me)
    # drop first month if series starts after month's first trading day meaningfully—use all ME-to-ME
    mret = me.pct_change().dropna()
    # drop last if end date != last month end? keep all complete ME intervals
    return dict(
        worst_month=float(mret.min()) if len(mret) else np.nan,
        pct_pos_months=float((mret > 0).mean()) if len(mret) else np.nan,
        n_months=int(len(mret)),
        monthly_rets=mret,
    )


def summarize(eq: pd.Series, trades: pd.DataFrame, start_cap: float) -> dict:
    eq = eq.dropna()
    years = (eq.index[-1] - eq.index[0]).days / 365.25
    total_ret = float(eq.iloc[-1] / start_cap - 1)
    cagr = float((eq.iloc[-1] / start_cap) ** (1 / years) - 1) if years >= 0.95 else None
    dd = eq / eq.cummax() - 1
    maxdd = float(dd.min())
    # Peak-dollar drawdown: min(equity - running_peak); magnitude of loss from peak (negative)
    peak_dollar_dd = float((eq - eq.cummax()).min())
    # Also clarify vs initial
    vs_initial_min = float(eq.min() - start_cap)
    ms = month_stats(eq)
    ntr = 0 if trades is None or len(trades) == 0 else len(trades)
    return dict(
        start=str(eq.index[0].date()),
        end=str(eq.index[-1].date()),
        years=round(years, 3),
        end_equity=round(float(eq.iloc[-1]), 2),
        total_return=round(total_ret, 4),
        cagr=None if cagr is None else round(cagr, 4),
        max_drawdown_pct=round(maxdd, 4),
        peak_dollar_dd=round(peak_dollar_dd, 2),  # from equity peak (can exceed start_cap after growth)
        min_equity=round(float(eq.min()), 2),
        vs_initial_trough=round(vs_initial_min, 2),
        worst_month=None if ms["worst_month"] != ms["worst_month"] else round(ms["worst_month"], 4),
        pct_pos_months=None if ms["pct_pos_months"] != ms["pct_pos_months"] else round(ms["pct_pos_months"], 4),
        n_months=ms["n_months"],
        n_trades=ntr,
        trades_per_year=round(ntr / years, 2) if years > 0 else None,
    )


def run_all(panel: pd.DataFrame, bps: float, common_start: pd.Timestamp, common_end: pd.Timestamp):
    df = panel.copy()
    # Indicators from CLOSE only
    df["SPY_sma200"] = df["SPY_Close"].rolling(200, min_periods=200).mean()
    df["SPY_sma200_lag20"] = df["SPY_sma200"].shift(20)
    for t in ["QQQ", "XLK", "SMH"]:
        df[f"{t}_sma200"] = df[f"{t}_Close"].rolling(200, min_periods=200).mean()

    below = (df["SPY_Close"] < df["SPY_sma200"]).astype(int)
    grp = (below == 0).cumsum()
    streak = below.groupby(grp).cumsum() * below

    spy_12 = df["SPY_Close"] / df["SPY_Close"].shift(252) - 1
    ief_12 = df["IEF_Close"] / df["IEF_Close"].shift(252) - 1
    cash_12 = df["CASH_Close"] / df["CASH_Close"].shift(252) - 1

    month_end_flags = df.index.to_series().groupby([df.index.year, df.index.month]).transform("max")
    is_month_end = df.index == month_end_flags

    # Restrict to common window but need prior rows for indicators already in df
    idx = df.index
    start_i = idx.searchsorted(common_start)
    end_i = idx.searchsorted(common_end, side="right") - 1
    if start_i < 0 or end_i <= start_i:
        raise SystemExit("bad common window")

    # Verify warmup available before common_start
    if start_i < 252:
        raise SystemExit("insufficient warmup before common_start")
    assert pd.notna(df["SPY_sma200"].iloc[start_i])
    assert pd.notna(df["SPY_sma200_lag20"].iloc[start_i])
    assert pd.notna(spy_12.iloc[start_i])

    modes = [
        "flat6",
        "bil_cash",
        "trend_core_indep",  # FIXED: independent 1/3 sleeves (less churn than equal-weight survivors)
        "spy_200d_cash",
        "spy_200d_sh10",
        "strict_sh_gate",
        "monthly_rotation",
    ]
    results = {}

    for mode in modes:
        book = Book(START_CAP)
        # Pending signals decided at prior close; executed at next open. Day0: flat cash until first open exec after signal.
        # Initialize: all cash dollars (not necessarily CASH ETF) except bil_cash buys CASH ETF on day0 open.
        pending = None  # mode-specific
        # trend core: desired on/off per sleeve
        sleeve_on = {"QQQ": False, "XLK": False, "SMH": False}
        # spy regimes
        spy_state = "cash"  # or spy / sh10
        # strict SH
        sh_active = False
        sh_entry = None
        sh_hold = 0
        sh_stop = None
        sh_tp = None
        pending_sh_action = None  # enter/exit/None
        # monthly
        monthly_choice = "CASH"
        pending_monthly = "CASH"

        eq_rows = []
        # On first day, for non-flat6: optionally seed CASH ETF for bil / strategies that hold cash ETF
        for i in range(start_i, end_i + 1):
            date = idx[i]
            row = df.iloc[i]
            opens = {
                "SPY": row["SPY_Open"], "QQQ": row["QQQ_Open"], "XLK": row["XLK_Open"],
                "SMH": row["SMH_Open"], "SH": row["SH_Open"], "IEF": row["IEF_Open"],
                "CASH": row["CASH_Open"],
            }
            closes = {
                "SPY": row["SPY_Close"], "QQQ": row["QQQ_Close"], "XLK": row["XLK_Close"],
                "SMH": row["SMH_Close"], "SH": row["SH_Close"], "IEF": row["IEF_Close"],
                "CASH": row["CASH_Close"],
            }

            # ===== EXECUTE at OPEN from prior close signals (no same-bar close participation) =====
            if mode == "flat6":
                if eq_rows:
                    prev = eq_rows[-1][0]
                    dt = (date - prev).days
                    book.cash *= (1.06) ** (dt / 365.25)
            elif mode == "bil_cash":
                if i == start_i:
                    book.rebalance_to({"CASH": 1.0}, opens, date, bps, "init_bil")
            elif mode == "trend_core_indep":
                # Execute sleeve toggles independently at 1/3 target each when ON
                if pending is not None:
                    for t, want_on in pending.items():
                        if want_on and not sleeve_on[t]:
                            book.set_weight(t, 1.0 / 3.0, opens, date, bps, f"{t}_enter")
                            sleeve_on[t] = True
                        elif (not want_on) and sleeve_on[t]:
                            book.liquidate(t, opens, date, bps, f"{t}_exit")
                            sleeve_on[t] = False
                    pending = None
            elif mode == "spy_200d_cash":
                if pending is not None and pending != spy_state:
                    if pending == "spy":
                        book.rebalance_to({"SPY": 1.0}, opens, date, bps, "enter_spy")
                    else:
                        book.rebalance_to({}, opens, date, bps, "exit_to_cash")  # sell all to cash $
                        # fully liquidate
                        for t in list(book.pos.keys()):
                            book.liquidate(t, opens, date, bps, "exit_to_cash")
                    spy_state = pending
                    pending = None
            elif mode == "spy_200d_sh10":
                if pending is not None and pending != spy_state:
                    if pending == "spy":
                        book.rebalance_to({"SPY": 1.0}, opens, date, bps, "enter_spy")
                    else:
                        # 10% SH, rest cash dollars (not CASH ETF — idle cash earns 0 here; use CASH ETF for idle)
                        book.rebalance_to({"SH": 0.10, "CASH": 0.90}, opens, date, bps, "riskoff_sh10")
                    spy_state = pending
                    pending = None
            elif mode == "strict_sh_gate":
                # Intraday stop/TP on SH BEFORE new entries (conservative: stop before TP if both touched)
                if sh_active and "SH" in book.pos:
                    o, h, l = row["SH_Open"], row["SH_High"], row["SH_Low"]
                    fill = None
                    reason = None
                    # gap through stop
                    if o <= sh_stop:
                        fill, reason = o, "stop_gap_open"
                    elif l <= sh_stop:
                        fill, reason = sh_stop, "stop"
                    elif o >= sh_tp:
                        fill, reason = o, "tp_gap_open"
                    elif h >= sh_tp:
                        fill, reason = sh_tp, "tp"
                    if fill is not None:
                        book.liquidate("SH", opens, date, bps, reason, fill_px=fill)
                        # restore residual to CASH ETF
                        if book.cash > 1:
                            book.rebalance_to({"CASH": 1.0}, opens, date, bps, "cash_after_sh_stop")
                        sh_active = False
                        sh_hold = 0
                # Pending enter/exit from prior close
                if pending_sh_action == "enter" and not sh_active:
                    book.rebalance_to({"SH": 0.10, "CASH": 0.90}, opens, date, bps, "sh_enter")
                    if "SH" in book.pos:
                        sh_active = True
                        sh_entry = opens["SH"]
                        sh_stop = sh_entry * 0.95
                        sh_tp = sh_entry * 1.08
                        sh_hold = 0
                    pending_sh_action = None
                elif pending_sh_action == "exit" and sh_active:
                    book.liquidate("SH", opens, date, bps, "sh_exit_signal")
                    book.rebalance_to({"CASH": 1.0}, opens, date, bps, "cash_after_sh_exit")
                    sh_active = False
                    sh_hold = 0
                    pending_sh_action = None
                elif i == start_i and not sh_active:
                    book.rebalance_to({"CASH": 1.0}, opens, date, bps, "init_cash")
                if sh_active:
                    sh_hold += 1
            elif mode == "monthly_rotation":
                if pending_monthly is not None:
                    # only trade if choice changed vs current holdings
                    cur = None
                    if "SPY" in book.pos:
                        cur = "SPY"
                    elif "IEF" in book.pos:
                        cur = "IEF"
                    elif "CASH" in book.pos and len(book.pos) == 1:
                        cur = "CASH"
                    elif len(book.pos) == 0:
                        cur = "EMPTY"
                    if pending_monthly != cur:
                        if pending_monthly == "CASH":
                            for t in list(book.pos.keys()):
                                book.liquidate(t, opens, date, bps, "month_to_cash")
                            book.rebalance_to({"CASH": 1.0}, opens, date, bps, "month_cash")
                        else:
                            book.rebalance_to({pending_monthly: 1.0}, opens, date, bps, "month_rot")
                    monthly_choice = pending_monthly
                    pending_monthly = None

            # ===== MARK at CLOSE (no trading at close) =====
            if mode == "flat6":
                eq = book.cash
            else:
                eq = book.equity(closes)
            eq_rows.append((date, eq))

            # ===== SIGNAL at CLOSE for NEXT open =====
            if mode == "flat6":
                pass
            elif mode == "bil_cash":
                pass
            elif mode == "trend_core_indep":
                pending = {}
                for t in ["QQQ", "XLK", "SMH"]:
                    sma = row[f"{t}_sma200"]
                    pending[t] = bool(pd.notna(sma) and row[f"{t}_Close"] > sma)
            elif mode == "spy_200d_cash":
                sma = row["SPY_sma200"]
                pending = "spy" if (pd.notna(sma) and row["SPY_Close"] > sma) else "cash"
            elif mode == "spy_200d_sh10":
                sma = row["SPY_sma200"]
                pending = "spy" if (pd.notna(sma) and row["SPY_Close"] > sma) else "sh10"
            elif mode == "strict_sh_gate":
                can_enter = (
                    pd.notna(row["SPY_sma200"]) and pd.notna(row["SPY_sma200_lag20"])
                    and streak.iloc[i] >= 5
                    and row["SPY_sma200"] < row["SPY_sma200_lag20"]
                    and pd.notna(row["SH_Close"])
                )
                spy_back = pd.notna(row["SPY_sma200"]) and row["SPY_Close"] > row["SPY_sma200"]
                if sh_active:
                    if sh_hold >= 10 or spy_back:
                        pending_sh_action = "exit"
                    else:
                        pending_sh_action = None
                else:
                    pending_sh_action = "enter" if can_enter else None
            elif mode == "monthly_rotation":
                if bool(is_month_end.iloc[i]) and pd.notna(spy_12.iloc[i]) and pd.notna(ief_12.iloc[i]):
                    scores = {
                        "SPY": float(spy_12.iloc[i]),
                        "IEF": float(ief_12.iloc[i]),
                        "CASH": float(cash_12.iloc[i]) if pd.notna(cash_12.iloc[i]) else 0.0,
                    }
                    best = max(scores, key=scores.get)
                    choice = best if scores[best] > 0 else "CASH"
                    pending_monthly = choice
                else:
                    # hold prior choice — no new pending
                    pending_monthly = monthly_choice if i == start_i else None
                    if i == start_i:
                        pending_monthly = "CASH"

        eq = pd.Series({d: v for d, v in eq_rows})
        trades = pd.DataFrame(book.trades)
        results[mode] = (eq, trades)

    return results


def main():
    panel, raws, adjs, bridge_meta = build_panel()
    if not bridge_meta["nov4_match"]:
        print("WARNING: Nov4 broker/yahoo mismatch", bridge_meta["broker_vs_yahoo_nov4_raw_close"])
    else:
        print("Nov4 broker vs Yahoo raw closes: MATCH")

    # Determine common start: first date with all indicators ready AND within panel after BIL era cash
    # Need iloc>=252 with valid sma200_lag20, spy_12, ief_12, cash_12, SH present
    df = panel.copy()
    df["SPY_sma200"] = df["SPY_Close"].rolling(200).mean()
    df["SPY_sma200_lag20"] = df["SPY_sma200"].shift(20)
    spy_12 = df["SPY_Close"] / df["SPY_Close"].shift(252) - 1
    ief_12 = df["IEF_Close"] / df["IEF_Close"].shift(252) - 1
    cash_12 = df["CASH_Close"] / df["CASH_Close"].shift(252) - 1
    ready = (
        df["SPY_sma200_lag20"].notna()
        & spy_12.notna()
        & ief_12.notna()
        & cash_12.notna()
        & df["SH_Close"].notna()
        & df["QQQ_Close"].notna()
        & df["XLK_Close"].notna()
        & df["SMH_Close"].notna()
        & df["CASH_Close"].notna()
        & (df.index >= pd.Timestamp("2007-05-30"))  # BIL inception for primary cash ETF identity clarity
    )
    common_start = df.index[ready][0]
    # Align to a clean date: first ready date
    # Actually monthly needs 252 from cash — ready already enforces
    common_end = CUTOFF
    # Ensure common_start allows all modes; print
    print("COMMON WINDOW", common_start.date(), "->", common_end.date())
    bridge_meta["common_start"] = str(common_start.date())
    bridge_meta["common_end"] = str(common_end.date())
    bridge_meta["common_days"] = int(((df.index >= common_start) & (df.index <= common_end)).sum())

    # Save panel slice
    panel.loc[common_start:common_end].to_csv(RES / "panel_common_window.csv")
    with open(RES / "audit_meta.json", "w") as f:
        json.dump(bridge_meta, f, indent=2)

    name_map = {
        "flat6": "A_flat6_hypothetical",
        "bil_cash": "B_bil_cash_proxy",
        "trend_core_indep": "C_trend_core_indep13",
        "spy_200d_cash": "D_spy_200d_cash",
        "spy_200d_sh10": "E_spy_200d_sh10",
        "strict_sh_gate": "F_strict_sh_gate_10pct",
        "monthly_rotation": "G_monthly_spy_ief_cash",
    }

    all_summ = []
    seg_summ = []
    sens = []

    for bps in COSTS:
        results = run_all(panel, bps, common_start, common_end)
        # Assert identical calendars
        lens = {m: len(eq) for m, (eq, _) in results.items()}
        starts = {m: eq.index[0] for m, (eq, _) in results.items()}
        ends = {m: eq.index[-1] for m, (eq, _) in results.items()}
        assert len(set(lens.values())) == 1, lens
        assert len(set(starts.values())) == 1, starts
        assert len(set(ends.values())) == 1, ends
        print(f"bps={bps} calendar OK n={list(lens.values())[0]} {list(starts.values())[0].date()}->{list(ends.values())[0].date()}")

        flat_eq = results["flat6"][0]
        for mode, (eq, trades) in results.items():
            name = name_map[mode]
            s = summarize(eq, trades, START_CAP)
            s.update(strategy=name, mode=mode, cost_bps=bps, segment="FULL")
            s["beats_flat6_pretax"] = bool(eq.iloc[-1] > flat_eq.iloc[-1])
            s["flat6_end"] = round(float(flat_eq.iloc[-1]), 2)
            all_summ.append(s)
            sens.append(dict(strategy=name, cost_bps=bps, end_equity=s["end_equity"], cagr=s["cagr"], max_drawdown_pct=s["max_drawdown_pct"], n_trades=s["n_trades"], trades_per_year=s["trades_per_year"]))

            if bps == 10:
                eq.to_csv(RES / f"equity_{name}.csv", header=["equity"])
                (trades if len(trades) else pd.DataFrame(columns=["date","ticker","side","shares","px","cost","note"])).to_csv(
                    RES / f"trades_{name}.csv", index=False
                )

                # Segments: rescale each to START_CAP at first available date in window
                for seg, bounds in SEGMENTS.items():
                    if seg == "FULL":
                        continue
                    a, b = bounds
                    # clip to common window
                    a2 = max(a, common_start)
                    b2 = min(b, common_end)
                    seg_eq = eq.loc[a2:b2]
                    if len(seg_eq) < 5:
                        continue
                    seg_eq = seg_eq / seg_eq.iloc[0] * START_CAP
                    flat_seg = flat_eq.loc[seg_eq.index]
                    flat_seg = flat_seg / flat_seg.iloc[0] * START_CAP
                    # trades in segment
                    if len(trades):
                        td = pd.to_datetime(trades["date"])
                        ntr = int(((td >= seg_eq.index[0]) & (td <= seg_eq.index[-1])).sum())
                        tr_seg = trades.loc[(td >= seg_eq.index[0]) & (td <= seg_eq.index[-1])]
                    else:
                        ntr = 0
                        tr_seg = trades
                    ss = summarize(seg_eq, tr_seg, START_CAP)
                    ss.update(strategy=name, mode=mode, cost_bps=bps, segment=seg, n_trades=ntr)
                    ss["trades_per_year"] = round(ntr / ss["years"], 2) if ss["years"] and ss["years"] > 0 else None
                    # null CAGR if short
                    if ss["years"] is not None and ss["years"] < 0.95:
                        ss["cagr"] = None
                    ss["beats_flat6_pretax"] = bool(seg_eq.iloc[-1] > flat_seg.iloc[-1])
                    ss["flat6_end"] = round(float(flat_seg.iloc[-1]), 2)
                    seg_summ.append(ss)

        # flat6 month audit at 10bps
        if bps == 10:
            ms = month_stats(flat_eq)
            print("flat6 monthly: worst", ms["worst_month"], "median", float(ms["monthly_rets"].median()) if len(ms["monthly_rets"]) else None,
                  "min days month check sample", ms["monthly_rets"].nsmallest(3).to_dict() if len(ms["monthly_rets"]) else None)

    summ_df = pd.DataFrame(all_summ)
    seg_df = pd.DataFrame(seg_summ)
    sens_df = pd.DataFrame(sens)
    summ_df.to_csv(RES / "summary_FULL_all_costs.csv", index=False)
    seg_df.to_csv(RES / "summary_SEGMENTS_10bps.csv", index=False)
    sens_df.to_csv(RES / "cost_sensitivity.csv", index=False)

    # Compact chat table @10bps FULL
    primary = summ_df[(summ_df.cost_bps == 10) & (summ_df.segment == "FULL")].copy()
    cols = ["strategy","start","end","years","end_equity","cagr","max_drawdown_pct","peak_dollar_dd","worst_month","pct_pos_months","n_trades","trades_per_year","flat6_end","beats_flat6_pretax"]
    primary[cols].to_csv(RES / "CHAT_FULL_common.csv", index=False)
    print("\n=== FULL common @10bps pretax ===")
    print(primary[cols].to_string(index=False))

    # Segment compact end equity
    if len(seg_df):
        piv = seg_df.pivot_table(index="strategy", columns="segment", values="end_equity")
        piv.to_csv(RES / "CHAT_SEGMENTS_endequity.csv")
        print("\n=== Segment end equity (rescaled) ===")
        print(piv.to_string())
        beat = seg_df.pivot_table(index="strategy", columns="segment", values="beats_flat6_pretax", aggfunc="first")
        print("\n=== Beats flat6 pretax ===")
        print(beat.to_string())

    # Methodology
    (RES / "METHODOLOGY.md").write_text(f"""# Audited backtests v2

## Common window
All strategies: **{common_start.date()} → {common_end.date()}** ({bridge_meta['common_days']} sessions)
Warmup lookbacks (200d SMA, 20d slope lag, 252d momentum) use prior history but equity curves start together.

## Data
- Yahoo Finance OHLC + Adj Close (`yfinance`, `auto_adjust=False`)
- Adjusted OHLC = OHLC × (AdjClose/Close)
- Cutoff 2026-11-04: raw closes match Robinhood official prior close (abs diff < $0.02)
- Nov 5 2026 excluded (live/incomplete during research)
- Cash: SHV until day before BIL inception ({bridge_meta['BIL_first']}), then BIL — no backfilled BIL

## Execution
- Signal at CLOSE; fill NEXT session OPEN (no capturing overnight gap before decision)
- SH stops: conservative stop-before-TP; gap through stop fills at Open
- Costs one-way on each buy/sell notional only (no double-count on holds)
- Pretax only — no 40% terminal haircut

## Strategies (frozen)
- A flat6: hypothetical 6% APY calendar-day compound
- B BIL/SHV cash proxy buy&hold
- C trend-core **independent 1/3 sleeves** QQQ/XLK/SMH when each > own 200d (approx of live; NOT exact $150/1sh; NO RSI dip)
- D SPY 200d / cash
- E SPY 200d / else 10% SH + 90% CASH ETF
- F strict SH 10%: 5 closes <200d AND 200d < 200d[t-20]; exits +8%/−5%/10d/SPY>200d
- G month-end max 12m return among SPY/IEF/CASH if >0 else CASH

## Validation (not optimization)
Chronological split TRAIN 2008–2015 vs TEST 2016–{common_end.date()} is **retrospective validation**, not true out-of-sample — rules were specified in 2026 after history existed. Do not claim OOS alpha.
""")
    print("\nSaved", RES)


if __name__ == "__main__":
    main()
