#!/usr/bin/env python3
"""Connors RSI(2) SPY tax-advantaged IRA backtest — 2026-11-24.

Preregistration is frozen in PREREGISTRATION.md
(sha256 19774b89c638527cd7c45321461825f3f162c3fbf128541b5740e89310e28a81).
Research only. No trades, no rule changes.
"""

from __future__ import annotations

import hashlib
import json
import math
from dataclasses import dataclass, asdict
from datetime import date, datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path("rsi2-ira-2026-11-24")
DATA = ROOT / "data"
CHARTS = ROOT / "charts"
PREREG_SHA256 = "19774b89c638527cd7c45321461825f3f162c3fbf128541b5740e89310e28a81"
LAST_BAR_CLOSE = 718.78  # Yahoo meta.regularMarketPrice; chart bar close was null
START_CAPITAL = 8100.0
COST_BPS_PRIMARY = 2.0


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()


def yahoo_chart_to_df(path: Path, close_patch: dict | None = None) -> pd.DataFrame:
    raw = json.loads(path.read_text())
    res = raw["chart"]["result"][0]
    ts = res["timestamp"]
    q = res["indicators"]["quote"][0]
    adj = res["indicators"].get("adjclose", [{}])[0].get("adjclose", q["close"])
    rows = []
    for i, t in enumerate(ts):
        d = datetime.fromtimestamp(t, timezone.utc).date()
        rows.append(
            {
                "date": d,
                "open": q["open"][i],
                "high": q["high"][i],
                "low": q["low"][i],
                "close": q["close"][i],
                "adjclose": adj[i],
                "volume": q["volume"][i],
            }
        )
    df = pd.DataFrame(rows).drop_duplicates("date").sort_values("date").reset_index(drop=True)
    if close_patch:
        for d, px in close_patch.items():
            mask = df["date"] == d
            if mask.any():
                df.loc[mask, "close"] = px
                df.loc[mask, "adjclose"] = px
    return df


def compute_wilder_rsi(close: pd.Series, period: int = 2) -> pd.Series:
    delta = close.diff()
    gain = delta.clip(lower=0.0)
    loss = (-delta).clip(lower=0.0)
    avg_gain = gain.ewm(alpha=1.0 / period, min_periods=period, adjust=False).mean()
    avg_loss = loss.ewm(alpha=1.0 / period, min_periods=period, adjust=False).mean()
    rsi = 100.0 - (100.0 / (1.0 + avg_gain / avg_loss.replace(0.0, np.nan)))
    rsi = np.where((avg_loss == 0) & (avg_gain > 0), 100.0, rsi)
    rsi = np.where((avg_loss == 0) & (avg_gain == 0), 50.0, rsi)
    return pd.Series(rsi, index=close.index, name=f"rsi{period}")


def prepare_panels() -> tuple[pd.DataFrame, dict]:
    spy_raw = yahoo_chart_to_df(
        DATA / "yahoo_SPY_chart.json",
        close_patch={date(2026, 11, 24): LAST_BAR_CLOSE},
    )
    irx = yahoo_chart_to_df(DATA / "yahoo_IRX_chart.json")
    sgov = yahoo_chart_to_df(DATA / "yahoo_SGOV_chart.json")

    spy = spy_raw.copy()
    spy["adj_factor"] = np.where(spy["close"].notna() & (spy["close"] != 0), spy["adjclose"] / spy["close"], np.nan)
    spy["adj_open"] = spy["open"] * spy["adj_factor"]

    irx_s = irx.set_index("date")["close"].rename("irx_pct")
    spy = spy.merge(irx_s, left_on="date", right_index=True, how="left")
    # Forward-fill T-bill rate only (preregistration). Do not fill SPY.
    spy["irx_pct"] = spy["irx_pct"].ffill()
    spy["cash_ret"] = (spy["irx_pct"] / 100.0) / 252.0

    sgov_s = sgov.set_index("date")["adjclose"].rename("sgov_adj")
    spy = spy.merge(sgov_s, left_on="date", right_index=True, how="left")
    spy["sgov_ret"] = spy["sgov_adj"].pct_change()

    notes = {
        "spy_rows_raw": int(len(spy_raw)),
        "spy_first": str(spy["date"].iloc[0]),
        "spy_last": str(spy["date"].iloc[-1]),
        "irx_rows": int(len(irx)),
        "n_spy_missing_close_after_patch": int(spy["adjclose"].isna().sum()),
        "last_bar_patch": {
            "date": "2026-11-24",
            "close_used": LAST_BAR_CLOSE,
            "source": "Yahoo chart meta.regularMarketPrice; chart timeseries close was null. Corroborated by a contemporaneous market brief (SPY 718.78 vs Mon 722.29).",
        },
        "splits": "none in Yahoo events",
        "n_dividends": 136,
        "last_dividend": "2026-09-18 amount 1.889",
    }
    return spy, notes


def add_indicators(df: pd.DataFrame, price_col: str) -> pd.DataFrame:
    out = df.copy()
    px = out[price_col]
    out["rsi2"] = compute_wilder_rsi(px, 2)
    out["sma5"] = px.rolling(5, min_periods=5).mean()
    out["sma200"] = px.rolling(200, min_periods=200).mean()
    out["spy_ret"] = out["adjclose"].pct_change()
    return out


@dataclass
class Trade:
    entry_date: str
    exit_date: str
    entry_px: float
    exit_px: float
    entry_eff: float
    exit_eff: float
    net_return: float
    reason_entry: str
    reason_exit: str


@dataclass
class Metrics:
    label: str
    window: str
    start: str
    end: str
    n_days: int
    years: float
    cagr: float | None
    max_dd: float | None
    sharpe: float | None
    pct_time_invested: float | None
    trades: int
    trades_per_year: float | None
    win_rate: float | None
    avg_win: float | None
    avg_loss: float | None
    worst_trade: float | None
    terminal_wealth_8100: float | None
    start_equity: float
    end_equity: float


def _sharpe(excess: pd.Series) -> float | None:
    if len(excess) < 2:
        return None
    sd = float(excess.std(ddof=1))
    if sd == 0 or not math.isfinite(sd):
        return None
    return float(excess.mean() / sd * math.sqrt(252.0))


def _cagr(start: float, end: float, n_days: int) -> float | None:
    if start <= 0 or end <= 0 or n_days <= 0:
        return None
    return float((end / start) ** (252.0 / n_days) - 1.0)


def _max_dd(equity: pd.Series) -> float | None:
    if equity.empty:
        return None
    peak = equity.cummax()
    dd = equity / peak - 1.0
    return float(dd.min())


def metrics_from_returns(
    label: str,
    window: str,
    dates: pd.Series,
    ret: pd.Series,
    cash_ret: pd.Series,
    invested: pd.Series,
    trades: list[Trade],
    start_capital: float = START_CAPITAL,
) -> Metrics:
    ret = ret.astype(float).fillna(0.0)
    equity = (1.0 + ret).cumprod() * start_capital
    n = int(len(ret))
    years = n / 252.0
    end_eq = float(equity.iloc[-1]) if n else start_capital
    excess = ret - cash_ret.astype(float).fillna(0.0)
    wins = [t.net_return for t in trades if t.net_return > 0]
    losses = [t.net_return for t in trades if t.net_return <= 0]
    return Metrics(
        label=label,
        window=window,
        start=str(dates.iloc[0]) if n else "",
        end=str(dates.iloc[-1]) if n else "",
        n_days=n,
        years=years,
        cagr=_cagr(start_capital, end_eq, n),
        max_dd=_max_dd(equity),
        sharpe=_sharpe(excess),
        pct_time_invested=float(invested.mean()) if n else None,
        trades=len(trades),
        trades_per_year=(len(trades) / years) if years > 0 else None,
        win_rate=(len(wins) / len(trades)) if trades else None,
        avg_win=(float(np.mean(wins)) if wins else None),
        avg_loss=(float(np.mean(losses)) if losses else None),
        worst_trade=(float(min(t.net_return for t in trades)) if trades else None),
        terminal_wealth_8100=end_eq,
        start_equity=start_capital,
        end_equity=end_eq,
    )


def run_buy_and_hold(df: pd.DataFrame, cost_bps: float = COST_BPS_PRIMARY) -> tuple[pd.DataFrame, list[Trade]]:
    """Always in SPY. 2 bp entry cost on the first common-window day."""
    out = df.copy().reset_index(drop=True)
    cost = cost_bps / 10000.0
    ret = out["spy_ret"].astype(float).copy()
    # First day: no prior close-to-close; apply entry cost only.
    ret.iloc[0] = -cost
    if len(ret) > 1:
        # remaining days: adj close-to-close. Entry cost already taken on day 0.
        pass
    out["ret"] = ret
    out["invested"] = 1.0
    out.loc[out.index[0], "invested"] = 0.0  # first day is the entry at close; overnight starts after
    # Prereg: "one 2 bp entry cost on the first day". Time invested: after that entry, all subsequent days.
    # Day 0 return is just the cost (we treat deployment at first close), so invested flag 0 on day 0 is consistent
    # with RSI entry-day accounting. For a long-horizon B&H this is one day in ~8,000.
    out["equity"] = (1.0 + out["ret"]).cumprod() * START_CAPITAL
    out["position"] = 1
    out.loc[out.index[0], "position"] = 0
    trades: list[Trade] = []
    return out, trades


def _month_end_flags(dates: pd.Series) -> pd.Series:
    s = pd.to_datetime(dates)
    next_d = s.shift(-1)
    return (next_d.dt.to_period("M") != s.dt.to_period("M")) | next_d.isna()


def run_monthly_200(df: pd.DataFrame, cost_bps: float = COST_BPS_PRIMARY) -> tuple[pd.DataFrame, list[Trade]]:
    """Month-end Close > SMA200, applied from the next day (desk-standard shift)."""
    out = df.copy().reset_index(drop=True)
    cost = cost_bps / 10000.0
    is_me = _month_end_flags(out["date"])
    signal = pd.Series(np.nan, index=out.index)
    above = (out["close_sig"] > out["sma200"]).astype(float)
    signal.loc[is_me] = above.loc[is_me]
    # Startup: first day Close > SMA200 until the first month-end signal has taken effect.
    first_pos = 1.0 if bool(out.loc[0, "close_sig"] > out.loc[0, "sma200"]) else 0.0
    pos = signal.ffill().shift(1)
    pos.iloc[0] = first_pos
    pos = pos.fillna(first_pos)
    out["position"] = pos.astype(int)
    spy_ret = out["spy_ret"].astype(float).fillna(0.0)
    cash = out["cash_ret"].astype(float).fillna(0.0)
    # Day 0: no close-to-close; if starting invested, charge entry cost at first close (flat day-0 return = -cost).
    # If starting in cash, day-0 return = 0 (or cash, but no prior day). Use 0.
    ret = pd.Series(0.0, index=out.index)
    for i in range(len(out)):
        if i == 0:
            if out.loc[0, "position"] == 1:
                ret.iloc[i] = -cost  # deploy at first close
            else:
                ret.iloc[i] = 0.0
            continue
        invested_today = out.loc[i - 1, "position"] == 1  # earned SPY from prior close to this close
        # After desk-standard shift, position[i] is the position held from close i-1? Wait.
        # pos = signal.ffill().shift(1): position on day i is the last month-end signal known by day i-1,
        # so it applies to the return from close i-1 to close i. So invested_today = position[i], not [i-1].
        invested_today = out.loc[i, "position"] == 1
        r = spy_ret.iloc[i] if invested_today else cash.iloc[i]
        if out.loc[i, "position"] != out.loc[i - 1, "position"]:
            r = r - cost
        ret.iloc[i] = r
    out["ret"] = ret
    # Time invested: days whose credited return is the SPY return (position that day, after the first).
    inv = (out["position"] == 1).astype(float)
    inv.iloc[0] = 0.0 if True else inv.iloc[0]  # day 0 is deployment at close
    if out.loc[0, "position"] == 1:
        inv.iloc[0] = 0.0
    out["invested"] = inv
    out["equity"] = (1.0 + out["ret"]).cumprod() * START_CAPITAL

    # Round-trips: switches from 1 to 0 (and a final open trade is not counted).
    trades: list[Trade] = []
    entry_i = 0 if out.loc[0, "position"] == 1 else None
    for i in range(1, len(out)):
        if out.loc[i - 1, "position"] == 0 and out.loc[i, "position"] == 1:
            entry_i = i  # entered at close i-1, first return on day i; fill at close i-1
        if out.loc[i - 1, "position"] == 1 and out.loc[i, "position"] == 0:
            # exited: last SPY return was day i? position[i]==0 means day i return is cash,
            # so exit fill was at close i-1.
            if entry_i is not None:
                e_i = max(entry_i - 1, 0)
                x_i = i - 1
                entry_px = float(out.loc[e_i, "adjclose"])
                exit_px = float(out.loc[x_i, "adjclose"])
                entry_eff = entry_px * (1 + cost)
                exit_eff = exit_px * (1 - cost)
                trades.append(
                    Trade(
                        entry_date=str(out.loc[e_i, "date"]),
                        exit_date=str(out.loc[x_i, "date"]),
                        entry_px=entry_px,
                        exit_px=exit_px,
                        entry_eff=entry_eff,
                        exit_eff=exit_eff,
                        net_return=exit_eff / entry_eff - 1.0,
                        reason_entry="month_end_above_sma200",
                        reason_exit="month_end_below_sma200",
                    )
                )
            entry_i = None
    return out, trades


def run_rsi2(
    df: pd.DataFrame,
    rsi_thresh: float = 10.0,
    exit_mode: str = "sma5",
    fill: str = "close",
    cost_bps: float = COST_BPS_PRIMARY,
    monthly_gate: bool = False,
) -> tuple[pd.DataFrame, list[Trade]]:
    """Primary and sensitivity engine.

    fill='close': enter/exit at signal-day adjusted close (main run).
    fill='next_open': signal at close t, fill at adjusted open t+1.
    exit_mode='sma5' or 'rsi70'.
    monthly_gate: require the monthly 200-day filter to be in the invested regime
    (last completed month-end Close > SMA200), instead of the daily Close > SMA200 test.
    """
    out = df.copy().reset_index(drop=True)
    cost = cost_bps / 10000.0
    n = len(out)
    spy_ret = out["spy_ret"].astype(float).fillna(0.0)
    cash = out["cash_ret"].astype(float).fillna(0.0)

    # Monthly regime as of the last *completed* month-end (known from the prior month-end close).
    is_me = _month_end_flags(out["date"])
    me_sig = pd.Series(np.nan, index=out.index)
    me_sig.loc[is_me] = (out.loc[is_me, "close_sig"] > out.loc[is_me, "sma200"]).astype(float)
    monthly_regime = me_sig.ffill().shift(1)  # last completed month-end, in force today
    first_pos = 1.0 if bool(out.loc[0, "close_sig"] > out.loc[0, "sma200"]) else 0.0
    monthly_regime.iloc[0] = first_pos
    monthly_regime = monthly_regime.fillna(first_pos)
    out["monthly_regime"] = monthly_regime

    position_eod = np.zeros(n, dtype=int)  # position after the close action
    ret = np.zeros(n, dtype=float)
    invested = np.zeros(n, dtype=float)  # 1 if this day's credited return is SPY
    trades: list[Trade] = []

    pos = 0
    pending_entry = False  # next-open only
    pending_exit = False
    entry_idx = None
    entry_eff = None
    entry_px = None
    reason_entry = ""

    def trend_ok(i: int) -> bool:
        if monthly_gate:
            return bool(out.loc[i, "monthly_regime"] == 1)
        return bool(out.loc[i, "close_sig"] > out.loc[i, "sma200"])

    def entry_signal(i: int) -> bool:
        rsi = out.loc[i, "rsi2"]
        sma5 = out.loc[i, "sma5"]
        if pd.isna(rsi) or pd.isna(sma5) or pd.isna(out.loc[i, "sma200"]):
            return False
        if not (rsi < rsi_thresh and trend_ok(i)):
            return False
        # If flat and exit condition also true, do not enter (bounce already in place).
        if exit_condition(i):
            return False
        return True

    def exit_condition(i: int) -> bool:
        if exit_mode == "sma5":
            return bool(out.loc[i, "close_sig"] > out.loc[i, "sma5"])
        if exit_mode == "rsi70":
            return bool(out.loc[i, "rsi2"] > 70.0)
        raise ValueError(exit_mode)

    def next_valid_open(start: int) -> int | None:
        for j in range(start, n):
            if pd.notna(out.loc[j, "adj_open"]):
                return j
        return None

    for i in range(n):
        # --- returns for the session, based on position at prior close ---
        if i == 0:
            # No close-to-close. If we enter at this close, return is just the entry cost
            # after a flat/cash day. If next-open, we cannot fill today.
            ret[i] = 0.0
            invested[i] = 0.0
        else:
            if pos == 1:
                ret[i] = spy_ret.iloc[i]
                invested[i] = 1.0
            else:
                ret[i] = cash.iloc[i]
                invested[i] = 0.0

        # --- next-open pending fills at today's open (before today's close signal) ---
        if fill == "next_open" and i > 0:
            if pending_exit and pos == 1:
                j = i  # today should be a valid open; if not, keep pending
                if pd.notna(out.loc[j, "adj_open"]):
                    # Replace the already-credited close-to-close SPY return with
                    # close[i-1] -> open[i] minus exit cost, then go to cash for the rest of the day.
                    # We credited spy_ret[i] = adjclose[i]/adjclose[i-1]-1. Undo and use open fill.
                    open_eff = float(out.loc[j, "adj_open"]) * (1.0 - cost)
                    prev_close = float(out.loc[i - 1, "adjclose"])
                    ret[i] = open_eff / prev_close - 1.0
                    invested[i] = 1.0  # held overnight into the open
                    if entry_idx is not None:
                        trades.append(
                            Trade(
                                entry_date=str(out.loc[entry_idx, "date"]),
                                exit_date=str(out.loc[j, "date"]),
                                entry_px=float(entry_px),
                                exit_px=float(out.loc[j, "adj_open"]),
                                entry_eff=float(entry_eff),
                                exit_eff=open_eff,
                                net_return=open_eff / float(entry_eff) - 1.0,
                                reason_entry=reason_entry,
                                reason_exit=f"next_open_after_{exit_mode}",
                            )
                        )
                    pos = 0
                    pending_exit = False
                    entry_idx = None
                    entry_eff = None
                    # After exit, no same-day re-entry (preregistration).
                    pending_entry = False
            elif pending_entry and pos == 0:
                if pd.notna(out.loc[i, "adj_open"]):
                    # Were in cash overnight; buy at today's open. Day's return = open_eff -> close.
                    open_eff = float(out.loc[i, "adj_open"]) * (1.0 + cost)
                    close_px = float(out.loc[i, "adjclose"])
                    ret[i] = close_px / open_eff - 1.0
                    invested[i] = 1.0  # invested from the open
                    pos = 1
                    entry_idx = i
                    entry_px = float(out.loc[i, "adj_open"])
                    entry_eff = open_eff
                    reason_entry = f"rsi2<{rsi_thresh}_next_open"
                    pending_entry = False

        # --- close-of-day signals ---
        if fill == "close":
            if pos == 1 and exit_condition(i):
                # Exit at today's close. We already earned today's SPY close-to-close. Apply exit cost.
                ret[i] = ret[i] - cost
                exit_px = float(out.loc[i, "adjclose"])
                exit_eff = exit_px * (1.0 - cost)
                if entry_idx is not None:
                    trades.append(
                        Trade(
                            entry_date=str(out.loc[entry_idx, "date"]),
                            exit_date=str(out.loc[i, "date"]),
                            entry_px=float(entry_px),
                            exit_px=exit_px,
                            entry_eff=float(entry_eff),
                            exit_eff=exit_eff,
                            net_return=exit_eff / float(entry_eff) - 1.0,
                            reason_entry=reason_entry,
                            reason_exit=exit_mode,
                        )
                    )
                pos = 0
                entry_idx = None
                entry_eff = None
                # no same-day re-entry
            elif pos == 0 and entry_signal(i):
                # Enter at today's close. Today's return stays the cash return; apply entry cost at the close.
                ret[i] = ret[i] - cost
                pos = 1
                entry_idx = i
                entry_px = float(out.loc[i, "adjclose"])
                entry_eff = entry_px * (1.0 + cost)
                reason_entry = f"rsi2<{rsi_thresh}_close"
        else:  # next_open: queue for tomorrow, no same-day fill
            if pos == 1 and not pending_exit and exit_condition(i):
                pending_exit = True
            elif pos == 0 and not pending_entry and not pending_exit and entry_signal(i):
                pending_entry = True

        position_eod[i] = pos

    out["ret"] = ret
    out["invested"] = invested
    out["position"] = position_eod
    out["equity"] = (1.0 + out["ret"]).cumprod() * START_CAPITAL
    return out, trades


WINDOWS_SPEC = {
    "full": None,  # filled after we know last date
    "is": ("start", date(2012, 12, 31)),
    "oos": (date(2013, 1, 1), "end"),
    "last5": None,
}


def window_bounds(dates: pd.Series) -> dict[str, tuple[date, date]]:
    start = dates.iloc[0] if isinstance(dates.iloc[0], date) else pd.to_datetime(dates.iloc[0]).date()
    end = dates.iloc[-1] if isinstance(dates.iloc[-1], date) else pd.to_datetime(dates.iloc[-1]).date()
    # last 5 calendar years from last complete close
    y, m, d = end.year - 5, end.month, end.day
    try:
        last5_start = date(y, m, d)
    except ValueError:
        last5_start = date(y, m, 28)  # Feb 29 safety
    return {
        "full": (start, end),
        "is": (start, date(2012, 12, 31)),
        "oos": (date(2013, 1, 1), end),
        "last5": (last5_start, end),
    }


def slice_run(path: pd.DataFrame, trades: list[Trade], window: str, start: date, end: date, label: str) -> Metrics:
    d = pd.to_datetime(path["date"]).dt.date
    mask = (d >= start) & (d <= end)
    sub = path.loc[mask].reset_index(drop=True)
    wtrades = [
        t
        for t in trades
        if date.fromisoformat(t.exit_date) >= start and date.fromisoformat(t.exit_date) <= end
    ]
    return metrics_from_returns(
        label=label,
        window=window,
        dates=sub["date"],
        ret=sub["ret"],
        cash_ret=sub["cash_ret"],
        invested=sub["invested"],
        trades=wtrades,
    )


def independent_bh_cagr(df: pd.DataFrame, cost_bps: float = COST_BPS_PRIMARY) -> dict:
    """Separately coded buy-and-hold check (preregistration §9)."""
    adj = df["adjclose"].astype(float)
    n = len(adj)
    cost = cost_bps / 10000.0
    # Deploy at first close, then hold to last close. Terminal = start * (1-cost) * last/first
    start = START_CAPITAL
    end = start * (1.0 - cost) * (float(adj.iloc[-1]) / float(adj.iloc[0]))
    cagr = (end / start) ** (252.0 / n) - 1.0
    # Day-0 return = -cost, subsequent returns = pct_change. Same as run_buy_and_hold.
    return {
        "n": n,
        "first_adj": float(adj.iloc[0]),
        "last_adj": float(adj.iloc[-1]),
        "terminal_wealth_8100": end,
        "cagr": cagr,
    }


def corroborate(spy: pd.DataFrame) -> dict:
    desk = pd.read_csv(DATA / "desk_SPY_through_2026-11-05.csv", parse_dates=["Date"])
    desk["date"] = pd.to_datetime(desk["Date"]).dt.date
    merged = spy.merge(
        desk.rename(columns={"Close": "desk_close", "Adj Close": "desk_adj"})[
            ["date", "desk_close", "desk_adj"]
        ],
        on="date",
        how="inner",
    )
    close_diff = (merged["close"] - merged["desk_close"]).abs()
    adj_diff = (merged["adjclose"] - merged["desk_adj"]).abs()
    # Relative adj difference: backward adjustment can drift slightly vs an older snapshot
    rel_adj = (merged["adjclose"] / merged["desk_adj"] - 1.0).abs()

    fred = pd.read_csv(DATA / "fred_DTB3_snapshot_2026-10-16.csv", parse_dates=["observation_date"])
    fred["date"] = pd.to_datetime(fred["observation_date"]).dt.date
    fred = fred.rename(columns={"DTB3": "dtb3"})
    fred["dtb3"] = pd.to_numeric(fred["dtb3"], errors="coerce")
    irx_m = spy[["date", "irx_pct"]].merge(fred[["date", "dtb3"]], on="date", how="inner").dropna()
    irx_diff = (irx_m["irx_pct"] - irx_m["dtb3"]).abs()

    stress = {}
    for d in (date(2008, 10, 15), date(2020, 3, 23), date(2022, 10, 12), date(2026, 11, 5)):
        row = spy.loc[spy["date"] == d]
        drow = desk.loc[desk["date"] == d] if (desk["date"] == d).any() else None
        stress[str(d)] = {
            "yahoo_close": float(row["close"].iloc[0]) if len(row) else None,
            "yahoo_adj": float(row["adjclose"].iloc[0]) if len(row) else None,
            "desk_close": float(drow["Close"].iloc[0]) if drow is not None and len(drow) else None,
        }

    # Ex-div check: last dividend 2026-09-18 amount 1.889
    ex = date(2026, 9, 18)
    i = spy.index[spy["date"] == ex]
    div_check = {}
    if len(i):
        i = int(i[0])
        raw_chg = float(spy.loc[i, "close"] / spy.loc[i - 1, "close"] - 1.0)
        adj_chg = float(spy.loc[i, "adjclose"] / spy.loc[i - 1, "adjclose"] - 1.0)
        implied = float((spy.loc[i, "close"] + 1.889) / spy.loc[i - 1, "close"] - 1.0)
        div_check = {
            "ex_date": str(ex),
            "div": 1.889,
            "raw_close_chg": raw_chg,
            "adj_close_chg": adj_chg,
            "implied_tr_from_div": implied,
            "adj_minus_implied_bp": (adj_chg - implied) * 10000.0,
        }

    # SGOV vs IRX accrual, overlap
    sgov = spy.dropna(subset=["sgov_ret"]).copy()
    sgov_check = {}
    if len(sgov) > 20:
        # Compare cumulative cash: IRX daily accrual vs SGOV total return, common days
        irx_cum = (1.0 + sgov["cash_ret"]).prod() - 1.0
        sgov_cum = (1.0 + sgov["sgov_ret"]).prod() - 1.0
        yrs = len(sgov) / 252.0
        sgov_check = {
            "start": str(sgov["date"].iloc[0]),
            "end": str(sgov["date"].iloc[-1]),
            "days": int(len(sgov)),
            "irx_accrual_total": float(irx_cum),
            "sgov_tr_total": float(sgov_cum),
            "irx_ann": float((1 + irx_cum) ** (1 / yrs) - 1) if yrs > 0 else None,
            "sgov_ann": float((1 + sgov_cum) ** (1 / yrs) - 1) if yrs > 0 else None,
        }

    return {
        "stooq": "blocked (JS challenge); not used",
        "fred_live": "timed out / HTTP errors; used Oct 16, 2026 desk snapshot instead",
        "desk_spy_overlap_days": int(len(merged)),
        "desk_spy_overlap_start": str(merged["date"].iloc[0]) if len(merged) else None,
        "desk_spy_overlap_end": str(merged["date"].iloc[-1]) if len(merged) else None,
        "max_abs_close_diff": float(close_diff.max()) if len(merged) else None,
        "n_close_diff_gt_0_01": int((close_diff > 0.01).sum()) if len(merged) else None,
        "max_abs_rel_adj_diff": float(rel_adj.max()) if len(merged) else None,
        "irx_vs_fred_overlap_days": int(len(irx_m)),
        "irx_vs_fred_median_abs_diff_pp": float(irx_diff.median()) if len(irx_m) else None,
        "irx_vs_fred_max_abs_diff_pp": float(irx_diff.max()) if len(irx_m) else None,
        "stress_days": stress,
        "ex_div_check": div_check,
        "sgov_vs_irx": sgov_check,
        "vendor_limitation": "Full-history adjusted SPY is from Yahoo only. Overlap vs an earlier Yahoo desk snapshot (through 2026-11-05) is the same-vendor consistency check. Live Stooq download was blocked.",
    }


def fmt_pct(x, digits=2):
    if x is None or (isinstance(x, float) and not math.isfinite(x)):
        return "—"
    return f"{x * 100:.{digits}f}%"


def metrics_to_row(m: Metrics) -> dict:
    d = asdict(m)
    return d


def build_clean_frames():
    spy, notes = prepare_panels()
    # Drop leftover missing adj close if any
    spy = spy.dropna(subset=["adjclose", "close"]).reset_index(drop=True)
    spy_sig_adj = add_indicators(spy, "adjclose")
    spy_sig_adj["close_sig"] = spy_sig_adj["adjclose"]
    spy_sig_raw = add_indicators(spy, "close")
    spy_sig_raw["close_sig"] = spy_sig_raw["close"]
    # Common window: first SMA200 on the primary (adjusted) series
    valid = spy_sig_adj.dropna(subset=["sma200", "sma5", "rsi2"]).reset_index(drop=True)
    raw_valid = spy_sig_raw.loc[spy_sig_raw["date"].isin(valid["date"])].reset_index(drop=True)
    return spy, notes, valid, raw_valid


if __name__ == "__main__":
    print("This module is imported by run_study.py")
