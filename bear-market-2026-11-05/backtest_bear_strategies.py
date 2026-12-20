#!/usr/bin/env python3
"""
Bear-market strategy backtests — frozen rules, next-open execution.
Output: bear-market-2026-11-05/
NO trades / NO live strategy changes. Research only.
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
# Primary verified cutoff: last COMPLETE prior session (Nov 5 2026 may be partial/intraday)
CUTOFF = pd.Timestamp("2026-11-04")
# Common sample start: BIL inception (cash proxy). Warmup uses earlier SPY/SH history.
SAMPLE_START = pd.Timestamp("2007-06-01")
COSTS_BPS = [5, 10, 25]  # one-way; apply on each buy/sell notional

SEGMENTS = {
    "FULL": (SAMPLE_START, CUTOFF),
    "GFC_2008": (pd.Timestamp("2007-10-01"), pd.Timestamp("2009-03-31")),
    "COVID_2020": (pd.Timestamp("2020-02-01"), pd.Timestamp("2020-04-30")),
    "BEAR_2022": (pd.Timestamp("2022-01-01"), pd.Timestamp("2022-12-31")),
    "REBOUND_2023_24": (pd.Timestamp("2023-01-01"), pd.Timestamp("2024-12-31")),
}


def load_ohlc(ticker: str) -> pd.DataFrame:
    df = pd.read_csv(RAW / f"{ticker}.csv", index_col=0, parse_dates=True)
    df.index = pd.to_datetime(df.index).tz_localize(None)
    need = ["Open", "High", "Low", "Close", "Adj Close"]
    for c in need:
        if c not in df.columns:
            raise SystemExit(f"{ticker} missing {c}")
    df = df[need].dropna(how="any").sort_index()
    # Dividend/split-consistent adjusted OHLC from Yahoo Adj Close
    factor = df["Adj Close"] / df["Close"]
    out = pd.DataFrame(index=df.index)
    for c in ["Open", "High", "Low", "Close"]:
        out[c] = df[c] * factor
    out["AdjClose"] = df["Adj Close"]
    out["raw_Close"] = df["Close"]
    out["factor"] = factor
    return out


def build_panel() -> pd.DataFrame:
    tickers = ["SPY", "QQQ", "XLK", "SMH", "SH", "BIL", "SHV", "IEF"]
    frames = {t: load_ohlc(t) for t in tickers}
    # Cash proxy: BIL when available; bridge with SHV before BIL first date
    bil = frames["BIL"]
    shv = frames["SHV"]
    cash = bil[["Open", "High", "Low", "Close"]].copy()
    cash.columns = [f"CASH_{c}" for c in cash.columns]
    # Prepend SHV days before BIL
    pre = shv.loc[shv.index < bil.index.min(), ["Open", "High", "Low", "Close"]].copy()
    pre.columns = [f"CASH_{c}" for c in pre.columns]
    cash = pd.concat([pre, cash]).sort_index()
    cash = cash[~cash.index.duplicated(keep="last")]

    panel = cash.copy()
    for t, df in frames.items():
        if t in ("BIL", "SHV"):
            continue
        for c in ["Open", "High", "Low", "Close"]:
            panel[f"{t}_{c}"] = df[c]
    panel = panel.sort_index()
    panel = panel.loc[:CUTOFF].copy()
    # Require SPY present for signals; forward-fill cash only for rare missing (no equity ffill)
    panel["CASH_Close"] = panel["CASH_Close"].ffill()
    panel["CASH_Open"] = panel["CASH_Open"].ffill()
    return panel, frames


def sma(s: pd.Series, n: int) -> pd.Series:
    return s.rolling(n, min_periods=n).mean()


def ann_stats(eq: pd.Series, start_cap: float) -> dict:
    eq = eq.dropna()
    if len(eq) < 2:
        return {}
    rets = eq.pct_change().dropna()
    days = (eq.index[-1] - eq.index[0]).days
    years = days / 365.25
    # Do NOT annualize windows shorter than ~1 year
    if years >= 0.95:
        cagr = (eq.iloc[-1] / start_cap) ** (1 / years) - 1
    else:
        cagr = np.nan
    total_ret = eq.iloc[-1] / start_cap - 1
    dd = eq / eq.cummax() - 1
    maxdd = float(dd.min())
    # monthly
    me = eq.resample("ME").last()
    mret = me.pct_change().dropna()
    worst_m = float(mret.min()) if len(mret) else np.nan
    pos_m = float((mret > 0).mean()) if len(mret) else np.nan
    # max dollar drawdown from peak
    peak = eq.cummax()
    max_dollar_dd = float((eq - peak).min())
    return dict(
        end_equity=float(eq.iloc[-1]),
        total_return=float(total_ret),
        cagr=float(cagr) if cagr == cagr else None,
        years=float(years),
        max_drawdown=maxdd,
        max_dollar_drawdown=max_dollar_dd,
        worst_month=worst_m,
        pct_positive_months=pos_m,
        n_days=int(len(eq)),
        n_months=int(len(mret)),
        start=str(eq.index[0].date()),
        end=str(eq.index[-1].date()),
    )


def apply_cost(notional: float, bps: float) -> float:
    return abs(notional) * (bps / 10000.0)


class Portfolio:
    """Simple multi-asset portfolio with next-open fills and gap-aware stops on SH."""

    def __init__(self, cash: float):
        self.cash = float(cash)
        self.pos = {}  # ticker -> shares
        self.entry_px = {}
        self.entry_date = {}
        self.hold_days = {}
        self.trades = []
        self.equity_curve = []

    def value(self, row, tickers_px: dict) -> float:
        v = self.cash
        for t, sh in self.pos.items():
            v += sh * tickers_px[t]
        return v

    def target_weights_to_orders(self, targets: dict, prices: dict, date, bps: float, note: str):
        """Rebalance toward target weights of current equity using given prices (usually Open)."""
        # Current equity at fill prices
        eq = self.cash + sum(self.pos.get(t, 0.0) * prices.get(t, 0.0) for t in set(self.pos) | set(targets))
        # Desired dollars
        desired = {t: targets.get(t, 0.0) * eq for t in set(targets) | set(self.pos)}
        # Sell first
        for t in list(self.pos.keys()):
            px = prices.get(t)
            if px is None or px <= 0:
                continue
            cur_val = self.pos[t] * px
            want = desired.get(t, 0.0)
            if want < cur_val - 1e-6:
                sell_val = cur_val - want
                shares = sell_val / px
                shares = min(shares, self.pos[t])
                proceeds = shares * px
                cost = apply_cost(proceeds, bps)
                self.cash += proceeds - cost
                self.pos[t] -= shares
                self.trades.append(dict(date=date, ticker=t, side="sell", shares=shares, px=px, cost=cost, note=note))
                if self.pos[t] <= 1e-10:
                    del self.pos[t]
                    self.entry_px.pop(t, None)
                    self.entry_date.pop(t, None)
                    self.hold_days.pop(t, None)
        # Buy
        eq = self.cash + sum(self.pos.get(t, 0.0) * prices.get(t, 0.0) for t in set(self.pos) | set(targets))
        for t, w in targets.items():
            if w <= 0:
                continue
            px = prices.get(t)
            if px is None or px <= 0:
                continue
            want = w * eq
            cur_val = self.pos.get(t, 0.0) * px
            if want > cur_val + 1e-6:
                buy_val = min(want - cur_val, self.cash * 0.999)  # leave crumbs
                if buy_val < 1.0:
                    continue
                cost = apply_cost(buy_val, bps)
                spend = buy_val
                if spend + cost > self.cash:
                    spend = max(0.0, self.cash / (1 + bps / 10000.0))
                    cost = apply_cost(spend, bps)
                shares = spend / px
                self.cash -= spend + cost
                self.pos[t] = self.pos.get(t, 0.0) + shares
                if t not in self.entry_px:
                    self.entry_px[t] = px
                    self.entry_date[t] = date
                    self.hold_days[t] = 0
                self.trades.append(dict(date=date, ticker=t, side="buy", shares=shares, px=px, cost=cost, note=note))


def run_strategy(name: str, panel: pd.DataFrame, bps: float, mode: str) -> tuple[pd.Series, pd.DataFrame, dict]:
    """
    mode in:
      flat6, bil_cash,
      trend_core_approx,
      spy_200d_cash,
      spy_200d_sh10,
      strict_sh_gate,
      monthly_rotation
    """
    df = panel.copy()
    # Indicators on CLOSE (no lookahead into future)
    df["SPY_sma200"] = sma(df["SPY_Close"], 200)
    df["SPY_sma200_lag20"] = df["SPY_sma200"].shift(20)
    for t in ["QQQ", "XLK", "SMH"]:
        df[f"{t}_sma200"] = sma(df[t + "_Close"], 200)

    # below-200 streak
    below = (df["SPY_Close"] < df["SPY_sma200"]).astype(int)
    # consecutive count ending today
    streak = below.copy()
    # compute consecutive True count
    grp = (~below.astype(bool)).cumsum()
    streak = below.groupby(grp).cumsum() * below

    # Monthly rotation signals: at month-end close, choose among SPY/IEF/CASH by 12m total return
    # Signal on last trading day of month; execute next session open.
    m_last = df.resample("ME").last()
    # Use business month-end labels aligned to calendar month end index of df
    month_end_flags = df.index.to_series().groupby([df.index.year, df.index.month]).transform("max")
    is_month_end = df.index == month_end_flags

    # 12-month returns at each day (approx 252 trading days)
    spy_12 = df["SPY_Close"] / df["SPY_Close"].shift(252) - 1
    ief_12 = df["IEF_Close"] / df["IEF_Close"].shift(252) - 1
    cash_12 = df["CASH_Close"] / df["CASH_Close"].shift(252) - 1

    # Start after SAMPLE_START and after indicators ready
    first_idx = df.index.searchsorted(SAMPLE_START)
    # Need 200d SMA + 20d lag for strict gate; monthly needs 252d; cash baselines need none
    if mode in ("flat6", "bil_cash"):
        warmup_needed = 0
    elif mode == "monthly_rotation":
        warmup_needed = 252
    else:
        warmup_needed = 220
    start_i = max(first_idx, warmup_needed)
    if start_i >= len(df) - 2:
        raise SystemExit(f"Not enough data for {mode}")

    port = Portfolio(START_CAP)
    # Pending target from prior close signal
    pending_target = {"CASH": 1.0}  # weights among CASH + assets; CASH is residual conceptually
    last_exec_target = None  # only rebalance when target weights change
    # For strict gate we track SH sleeve specially
    sh_active = False
    sh_entry = None
    sh_entry_date = None
    sh_hold = 0
    sh_stop = None
    sh_tp = None
    monthly_choice = "CASH"

    eq_rows = []

    # Precompute list of index
    idx = df.index

    for i in range(start_i, len(df)):
        date = idx[i]
        row = df.iloc[i]
        # Prices for mark (Close) and fill (Open)
        opens = {
            "SPY": row["SPY_Open"],
            "QQQ": row["QQQ_Open"],
            "XLK": row["XLK_Open"],
            "SMH": row["SMH_Open"],
            "SH": row["SH_Open"],
            "IEF": row["IEF_Open"],
            "CASH": row["CASH_Open"],
        }
        closes = {
            "SPY": row["SPY_Close"],
            "QQQ": row["QQQ_Close"],
            "XLK": row["XLK_Close"],
            "SMH": row["SMH_Close"],
            "SH": row["SH_Close"],
            "IEF": row["IEF_Close"],
            "CASH": row["CASH_Close"],
        }

        # ---- Execute pending from yesterday's close signal at TODAY open ----
        if mode == "flat6":
            # No securities; equity compounds at 6% APY using actual calendar days since prior
            if eq_rows:
                prev_date = eq_rows[-1][0]
                dt = (date - prev_date).days
                # compound daily using 365.25
                port.cash *= (1 + 0.06) ** (dt / 365.25)
            # no trades
        elif mode == "bil_cash":
            # Always 100% cash proxy ETF (BIL/SHV bridge), rebalance only if drifted? Hold buy-and-hold from start
            if i == start_i:
                port.target_weights_to_orders({"CASH": 1.0}, opens, date, bps, "init_cash")
            # else hold; cash ETF marked via position. Represent CASH as ticker holding.
        else:
            # Gap-aware SH stop check BEFORE other rebalance for strict_sh_gate
            if mode == "strict_sh_gate" and sh_active and "SH" in port.pos:
                # stop/tp levels from entry
                # If open gaps through stop -> fill at open; elif low <= stop -> stop; elif high >= tp -> tp at tp
                o, h, l, c = row["SH_Open"], row["SH_High"], row["SH_Low"], row["SH_Close"]
                exit_px = None
                reason = None
                if o <= sh_stop:
                    exit_px, reason = o, "stop_gap_open"
                elif l <= sh_stop:
                    exit_px, reason = sh_stop, "stop"
                elif o >= sh_tp:
                    exit_px, reason = o, "tp_gap_open"
                elif h >= sh_tp:
                    exit_px, reason = sh_tp, "tp"
                # time stop / regime exit checked at prior close -> pending; also check hold days here after increment
                if exit_px is not None:
                    shares = port.pos["SH"]
                    proceeds = shares * exit_px
                    cost = apply_cost(proceeds, bps)
                    port.cash += proceeds - cost
                    port.trades.append(dict(date=date, ticker="SH", side="sell", shares=shares, px=exit_px, cost=cost, note=reason))
                    del port.pos["SH"]
                    sh_active = False
                    sh_entry = None
                    sh_hold = 0

            # Apply pending target weights (from prior close) at open — skip if strict already flat or handled
            if mode in ("trend_core_approx", "spy_200d_cash", "spy_200d_sh10", "monthly_rotation"):
                # Convert target dict of asset weights (rest cash held as CASH ticker)
                tw = {k: v for k, v in pending_target.items() if k != "CASH" and v > 0}
                cash_w = max(0.0, 1.0 - sum(tw.values()))
                if cash_w > 0:
                    tw["CASH"] = cash_w
                # Normalize key order for comparison; trade only on regime/membership change
                tw_key = tuple(sorted((k, round(v, 6)) for k, v in tw.items()))
                if tw_key != last_exec_target:
                    port.target_weights_to_orders(tw, opens, date, bps, "signal_rebalance")
                    last_exec_target = tw_key

            if mode == "strict_sh_gate":
                # pending may request enter or exit SH sleeve at 10%
                action = pending_target.get("_action")
                if action == "enter" and not sh_active:
                    # size 10% of equity into SH; rest stay in CASH holding
                    # ensure cash holding exists
                    eq = port.cash + sum(port.pos.get(t, 0) * opens.get(t, 0) for t in port.pos)
                    # liquidate non-cash into cash first
                    port.target_weights_to_orders({"CASH": 0.90, "SH": 0.10}, opens, date, bps, "sh_enter")
                    if "SH" in port.pos:
                        sh_active = True
                        sh_entry = opens["SH"]
                        sh_entry_date = date
                        sh_hold = 0
                        sh_stop = sh_entry * 0.95
                        sh_tp = sh_entry * 1.08
                elif action == "exit" and sh_active and "SH" in port.pos:
                    port.target_weights_to_orders({"CASH": 1.0}, opens, date, bps, "sh_exit_signal")
                    sh_active = False
                    sh_entry = None
                    sh_hold = 0
                elif not sh_active:
                    # stay in cash ETF
                    if "CASH" not in port.pos and i == start_i:
                        port.target_weights_to_orders({"CASH": 1.0}, opens, date, bps, "init_cash")
                else:
                    # while in SH, increment hold day count at open after entry day
                    if sh_entry_date is not None and date > sh_entry_date:
                        sh_hold += 1

        # ---- Mark to market at CLOSE ----
        if mode == "flat6":
            eq = port.cash
        else:
            # Ensure bil_cash / others hold CASH as position
            if mode == "bil_cash" and "CASH" not in port.pos and i == start_i:
                # already bought at open
                pass
            mtm_prices = closes
            eq = port.cash + sum(port.pos.get(t, 0.0) * mtm_prices.get(t, 0.0) for t in port.pos)
        eq_rows.append((date, eq))

        # ---- Generate signals at CLOSE for next open (no lookahead) ----
        pending_target = {"CASH": 1.0}

        if mode == "flat6":
            pass
        elif mode == "bil_cash":
            pending_target = {"CASH": 1.0}
        elif mode == "trend_core_approx":
            # Equal-weight among QQQ/XLK/SMH that close above own 200d; else cash.
            # APPROXIMATION of live ~equal sleeve builds — NOT exact $150 fractional / 1-sh XLK rules.
            longs = []
            for t in ["QQQ", "XLK", "SMH"]:
                if pd.notna(row[f"{t}_sma200"]) and row[f"{t}_Close"] > row[f"{t}_sma200"]:
                    longs.append(t)
            if longs:
                w = 1.0 / len(longs)
                pending_target = {t: w for t in longs}
            else:
                pending_target = {"CASH": 1.0}
        elif mode == "spy_200d_cash":
            if pd.notna(row["SPY_sma200"]) and row["SPY_Close"] > row["SPY_sma200"]:
                pending_target = {"SPY": 1.0}
            else:
                pending_target = {"CASH": 1.0}
        elif mode == "spy_200d_sh10":
            if pd.notna(row["SPY_sma200"]) and row["SPY_Close"] > row["SPY_sma200"]:
                pending_target = {"SPY": 1.0}
            else:
                # 10% SH, 90% cash when below 200d
                if pd.notna(row["SH_Close"]):
                    pending_target = {"SH": 0.10, "CASH": 0.90}
                else:
                    pending_target = {"CASH": 1.0}
        elif mode == "strict_sh_gate":
            # Entry: 5 consecutive closes below 200d AND 200d declining vs 20d ago
            can_enter = (
                pd.notna(row["SPY_sma200"])
                and pd.notna(row["SPY_sma200_lag20"])
                and streak.iloc[i] >= 5
                and row["SPY_sma200"] < row["SPY_sma200_lag20"]
                and pd.notna(row["SH_Close"])
            )
            spy_back = pd.notna(row["SPY_sma200"]) and row["SPY_Close"] > row["SPY_sma200"]
            # Exit signals at close -> next open (stops handled intraday above)
            if sh_active:
                # time stop
                if sh_hold >= 10:
                    pending_target = {"_action": "exit"}
                elif spy_back:
                    pending_target = {"_action": "exit"}
                else:
                    pending_target = {"_action": "hold"}
            else:
                if can_enter:
                    pending_target = {"_action": "enter"}
                else:
                    pending_target = {"_action": "none"}
        elif mode == "monthly_rotation":
            # Update choice on month-end close; hold until next month-end signal
            if bool(is_month_end.iloc[i]) and pd.notna(spy_12.iloc[i]) and pd.notna(ief_12.iloc[i]):
                scores = {"SPY": spy_12.iloc[i], "IEF": ief_12.iloc[i], "CASH": cash_12.iloc[i] if pd.notna(cash_12.iloc[i]) else 0.0}
                # Absolute momentum: pick best if >0 else CASH
                best = max(scores, key=scores.get)
                if scores[best] > 0:
                    monthly_choice = best
                else:
                    monthly_choice = "CASH"
            if monthly_choice == "CASH":
                pending_target = {"CASH": 1.0}
            else:
                pending_target = {monthly_choice: 1.0}

    eq = pd.Series({d: v for d, v in eq_rows}).sort_index()
    trades = pd.DataFrame(port.trades)
    meta = ann_stats(eq, START_CAP)
    meta["strategy"] = name
    meta["mode"] = mode
    meta["cost_bps_one_way"] = bps
    meta["n_trades"] = int(len(trades))
    if len(eq) > 1 and meta.get("years"):
        yrs = meta["years"] or ((eq.index[-1] - eq.index[0]).days / 365.25)
        meta["trades_per_year"] = float(len(trades) / yrs) if yrs > 0 else None
    else:
        meta["trades_per_year"] = None
    return eq, trades, meta


def slice_eq(eq: pd.Series, start, end, start_cap_rescale=True) -> pd.Series:
    s = eq.loc[(eq.index >= start) & (eq.index <= end)]
    if len(s) == 0:
        return s
    if start_cap_rescale:
        # Rescale so segment starts at START_CAP for comparable $ drawdown
        s = s / s.iloc[0] * START_CAP
    return s


def beats_flat6(strat_end, flat6_end, strat_total_ret, flat6_total_ret, tax_haircut_on_gains=0.40):
    """
    Simple comparison: ending wealth vs flat6.
    tax_sensitivity: apply 40% haircut ONLY to positive cumulative gain vs start (NOT a real tax lot model;
    distinguishes from the live 40% realized-gains reserve rule).
    """
    raw_beats = strat_end > flat6_end
    gain = max(0.0, strat_end - START_CAP)
    after_tax_proxy = START_CAP + gain * (1 - tax_haircut_on_gains)
    # For flat6, interest is ordinary income — apply same haircut to gains for rough apples-to-apples sensitivity
    flat_gain = max(0.0, flat6_end - START_CAP)
    flat_after = START_CAP + flat_gain * (1 - tax_haircut_on_gains)
    return dict(
        beats_flat6_pretax=bool(raw_beats),
        strat_end_after_40pct_gain_haircut=after_tax_proxy,
        flat6_end_after_40pct_gain_haircut=flat_after,
        beats_flat6_after_40pct_gain_haircut=bool(after_tax_proxy > flat_after),
        note="40% haircut is a sensitivity proxy on cumulative gain vs start, NOT actual tax and NOT the live reserve rule",
    )


def main():
    panel, frames = build_panel()
    # Persist panel sample
    panel.to_csv(RES / "panel_adjusted_ohlc.csv")

    # Data quality summary
    quality = {
        "cutoff": str(CUTOFF.date()),
        "sample_start": str(SAMPLE_START.date()),
        "start_capital": START_CAP,
        "source": "Yahoo Finance via yfinance auto_adjust=False; OHLC scaled by AdjClose/Close for dividend/split consistency",
        "cash_proxy": "BIL from 2007-05-30; SHV bridge 2007-01-11 to BIL start; flat6 is HYPOTHETICAL constant 6% APY (not a tradable instrument, no overnight savings-transfer friction modeled)",
        "execution": "Signals at close; fills next session Open; SH stops gap-aware (fill at Open if gap through)",
        "SH_inception": str(frames["SH"].index.min().date()),
        "excluded_incomplete": "Primary results cutoff 2026-11-04; raw download may contain 2026-11-05 partial/intraday bar — excluded",
        "trend_core_note": "APPROXIMATION: equal-weight QQQ/XLK/SMH when each > own 200d. NOT exact live $150 fractional / 1-share XLK / dip RSI overlay.",
        "dip_overlay": "NOT replicated — Connors RSI(2) dip overlay omitted rather than claimed exact",
        "fractionals": "Model assumes fractional ETF shares (Robinhood generally allows). Whole-share SH constraints NOT enforced — disclose as affordability caveat for tiny sleeves.",
        "settlement": "Cash settlement / Good Faith Violation / unsettled-cash opportunity cost NOT modeled",
    }
    with open(RES / "methodology.json", "w") as f:
        json.dump(quality, f, indent=2)

    modes = [
        ("A_flat6_hypothetical", "flat6"),
        ("B_bil_cash_proxy", "bil_cash"),
        ("C_trend_core_approx", "trend_core_approx"),
        ("D_spy_200d_cash", "spy_200d_cash"),
        ("E_spy_200d_sh10", "spy_200d_sh10"),
        ("F_strict_sh_gate_10pct", "strict_sh_gate"),
        ("G_monthly_spy_ief_cash", "monthly_rotation"),
    ]

    all_metas = []
    equity_store = {}
    trade_store = {}

    for bps in COSTS_BPS:
        for name, mode in modes:
            eq, trades, meta = run_strategy(name, panel, bps, mode)
            key = f"{name}__{bps}bps"
            equity_store[key] = eq
            trade_store[key] = trades
            # Full sample meta
            flat_key = f"A_flat6_hypothetical__{bps}bps"
            # flat6 independent of bps but keep parallel keys
            meta_full = dict(meta)
            meta_full["segment"] = "FULL"
            all_metas.append(meta_full)
            # Segment stats (rescale each segment to START_CAP at segment start)
            for seg_name, (seg_s, seg_e) in SEGMENTS.items():
                if seg_name == "FULL":
                    continue
                seg = slice_eq(eq, seg_s, seg_e, start_cap_rescale=True)
                if len(seg) < 5:
                    continue
                sm = ann_stats(seg, START_CAP)
                sm.update(strategy=name, mode=mode, cost_bps_one_way=bps, segment=seg_name, n_trades=None, trades_per_year=None)
                # count trades in segment
                if len(trades):
                    td = pd.to_datetime(trades["date"])
                    sm["n_trades"] = int(((td >= seg_s) & (td <= seg_e)).sum())
                all_metas.append(sm)

            # Save equity / trades for primary 10bps
            if bps == 10:
                eq.to_csv(RES / f"equity_{name}.csv", header=["equity"])
                if len(trades):
                    trades.to_csv(RES / f"trades_{name}.csv", index=False)
                else:
                    pd.DataFrame(columns=["date", "ticker", "side", "shares", "px", "cost", "note"]).to_csv(
                        RES / f"trades_{name}.csv", index=False
                    )

    # Compare vs flat6 at 10 bps (flat6 ignores costs)
    flat_eq = equity_store["A_flat6_hypothetical__10bps"]
    comparisons = []
    for name, mode in modes:
        key = f"{name}__10bps"
        eq = equity_store[key]
        meta = ann_stats(eq, START_CAP)
        flat_meta = ann_stats(flat_eq.loc[eq.index[0] : eq.index[-1]], START_CAP)
        # align flat to same dates
        flat_aligned = flat_eq.reindex(eq.index).dropna()
        # rebuild flat from same start date for fair end wealth
        # Use flat series already compounded from global start; compare overlapping end
        common = eq.index.intersection(flat_eq.index)
        if len(common) == 0:
            continue
        s_end = float(eq.loc[common[-1]])
        f_end = float(flat_eq.loc[common[-1]])
        cmp_ = beats_flat6(s_end, f_end, s_end / START_CAP - 1, f_end / START_CAP - 1)
        comparisons.append(
            dict(
                strategy=name,
                mode=mode,
                cost_bps=10,
                end_equity=s_end,
                flat6_end_equity=f_end,
                total_return=s_end / START_CAP - 1,
                flat6_total_return=f_end / START_CAP - 1,
                cagr=meta.get("cagr"),
                flat6_cagr=flat_meta.get("cagr"),
                max_drawdown=meta.get("max_drawdown"),
                max_dollar_drawdown=meta.get("max_dollar_drawdown"),
                worst_month=meta.get("worst_month"),
                pct_positive_months=meta.get("pct_positive_months"),
                trades_per_year=equity_store and None,
                **cmp_,
            )
        )

    # attach trades/year from metas
    meta_df = pd.DataFrame(all_metas)
    meta_df.to_csv(RES / "stats_by_segment_all_costs.csv", index=False)

    # Primary summary table at 10 bps FULL
    primary = meta_df[(meta_df.segment == "FULL") & (meta_df.cost_bps_one_way == 10)].copy()
    # merge comparisons
    comp_df = pd.DataFrame(comparisons)
    primary = primary.merge(comp_df[["strategy", "beats_flat6_pretax", "beats_flat6_after_40pct_gain_haircut", "flat6_end_equity", "strat_end_after_40pct_gain_haircut"]], on="strategy", how="left")
    primary.to_csv(RES / "summary_FULL_10bps.csv", index=False)

    # Segment table at 10 bps
    seg = meta_df[meta_df.cost_bps_one_way == 10].copy()
    seg.to_csv(RES / "summary_segments_10bps.csv", index=False)

    # Cost sensitivity FULL
    sens = meta_df[meta_df.segment == "FULL"][["strategy", "cost_bps_one_way", "end_equity", "cagr", "max_drawdown", "n_trades", "trades_per_year"]].copy()
    sens.to_csv(RES / "cost_sensitivity_FULL.csv", index=False)

    # Write human methodology markdown
    md = f"""# Bear-market backtests — 2026-11-05

## Scope
Research-only. No live trades, no strategy/routine activation.

## Capital & cutoff
- Start capital: ${START_CAP}
- History cutoff (verified full session): **{CUTOFF.date()}**
- Common sample start: **{SAMPLE_START.date()}** (BIL cash-proxy era)
- SH actual prices from inception **{frames['SH'].index.min().date()}** (no synthetic inverse)

## Data
- Source: Yahoo Finance daily via `yfinance`, `auto_adjust=False`
- Adjusted OHLC = raw OHLC × (Adj Close / Close) for dividend/split consistency
- Cash proxy: **BIL**; **SHV** bridge before BIL inception
- Flat **6% APY**: HYPOTHETICAL constant compounding (calendar-day). **Not** historical guaranteed savings; **not** a seamless overnight brokerage↔savings transfer model

## Execution (frozen, no tuning)
- Signal at close → fill **next session Open**
- SH stops: if Open gaps through stop, fill at Open; else if Low ≤ stop, fill at stop
- One-way costs: 5 / 10 / 25 bps (primary **10 bps**)
- Fractionals assumed; whole-share SH / tiny-sleeve affordability **not** enforced
- Settlement / GFV / unsettled cash **not** modeled

## Strategies
| ID | Rule |
|----|------|
| A_flat6_hypothetical | Constant 6% APY on cash |
| B_bil_cash_proxy | 100% BIL/SHV buy-and-hold |
| C_trend_core_approx | Equal-weight QQQ/XLK/SMH when each > own 200d else cash (**approx**, no RSI dip overlay) |
| D_spy_200d_cash | 100% SPY if close>200d else cash |
| E_spy_200d_sh10 | SPY if >200d; else 10% SH + 90% cash |
| F_strict_sh_gate_10pct | Cash default; 10% SH after 5 closes <200d AND 200d declining over 20d; exits +8%/−5%/10 days/SPY>200d |
| G_monthly_spy_ief_cash | Month-end: hold best of SPY/IEF/CASH by 12m return if >0 else cash |

## Explicitly NOT claimed exact
- Live Robinhood $150 fractional / 1-share XLK sizing
- RSI(2) dip overlay
- Options (paused)
"""
    (RES / "METHODOLOGY.md").write_text(md)

    # Print concise chat table
    print("=== FULL SAMPLE @ 10bps one-way ===")
    cols = ["strategy", "start", "end", "years", "end_equity", "cagr", "max_drawdown", "max_dollar_drawdown", "worst_month", "pct_positive_months", "n_trades", "trades_per_year", "beats_flat6_pretax", "beats_flat6_after_40pct_gain_haircut"]
    show = primary[cols].copy()
    for c in ["cagr", "max_drawdown", "worst_month", "pct_positive_months"]:
        if c in show:
            show[c] = show[c].apply(lambda x: None if x is None or (isinstance(x, float) and np.isnan(x)) else round(float(x), 4))
    show["end_equity"] = show["end_equity"].round(2)
    show["max_dollar_drawdown"] = show["max_dollar_drawdown"].round(2)
    show["trades_per_year"] = show["trades_per_year"].apply(lambda x: None if x is None or (isinstance(x, float) and np.isnan(x)) else round(float(x), 2))
    print(show.to_string(index=False))
    print("\nFlat6 end @10bps key:", float(flat_eq.iloc[-1]))
    print("Saved results to", RES)


if __name__ == "__main__":
    main()
