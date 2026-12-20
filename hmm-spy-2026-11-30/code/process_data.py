#!/usr/bin/env python3
"""Parse dated raw snapshots into a clean daily panel. No strategy logic."""
from __future__ import annotations

import hashlib
import json
from datetime import date, datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd

ROOT = Path("hmm-spy-2026-11-30")
RAW = ROOT / "data" / "raw"
PROC = ROOT / "data" / "processed"
NY = ZoneInfo("America/New_York")


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _ny_date(ts: int) -> date:
    return datetime.fromtimestamp(int(ts), tz=timezone.utc).astimezone(NY).date()


def parse_yahoo_chart(path: Path, fill_last_from_meta: bool = False) -> tuple[pd.DataFrame, dict]:
    raw = json.loads(path.read_text())
    res = raw["chart"]["result"][0]
    meta = res["meta"]
    ts = res["timestamp"]
    quote = res["indicators"]["quote"][0]
    adj = None
    if "adjclose" in res["indicators"]:
        adj = res["indicators"]["adjclose"][0]["adjclose"]
    rows = []
    for i, t in enumerate(ts):
        rows.append(
            {
                "date": _ny_date(t),
                "open": quote["open"][i],
                "high": quote["high"][i],
                "low": quote["low"][i],
                "close": quote["close"][i],
                "adj_close": (adj[i] if adj is not None else quote["close"][i]),
                "volume": quote["volume"][i],
            }
        )
    df = pd.DataFrame(rows).set_index("date").sort_index()
    note = None
    if fill_last_from_meta and (pd.isna(df.iloc[-1]["close"]) or pd.isna(df.iloc[-1]["adj_close"])):
        last_date = df.index[-1]
        px = float(meta["regularMarketPrice"])
        df.loc[last_date, "close"] = px
        df.loc[last_date, "adj_close"] = px
        if pd.isna(df.loc[last_date, "high"]):
            df.loc[last_date, "high"] = float(meta.get("regularMarketDayHigh", px))
        if pd.isna(df.loc[last_date, "low"]):
            df.loc[last_date, "low"] = float(meta.get("regularMarketDayLow", px))
        if pd.isna(df.loc[last_date, "volume"]):
            df.loc[last_date, "volume"] = float(meta.get("regularMarketVolume", np.nan))
        note = (
            f"Filled {last_date} close/adj_close from meta.regularMarketPrice={px} "
            f"because the chart bar was incomplete (open/high/low/volume already present)."
        )
    events = res.get("events") or {}
    divs = events.get("dividends") or {}
    splits = events.get("splits") or {}
    info = {
        "symbol": meta.get("symbol"),
        "regularMarketPrice": meta.get("regularMarketPrice"),
        "n_raw": len(ts),
        "n_dividends": len(divs),
        "n_splits": len(splits),
        "split_events": splits,
        "fill_note": note,
        "regularMarketTime": meta.get("regularMarketTime"),
    }
    return df, info


def process() -> pd.DataFrame:
    PROC.mkdir(parents=True, exist_ok=True)
    spy, spy_info = parse_yahoo_chart(RAW / "spy_yahoo_chart.json", fill_last_from_meta=True)
    irx, irx_info = parse_yahoo_chart(RAW / "irx_yahoo_chart.json", fill_last_from_meta=False)

    # Keep SPY rows with a usable adjusted close. Do not forward-fill prices.
    spy = spy.dropna(subset=["adj_close", "close"]).copy()
    # Adjusted open: Yahoo has no separate adj open; scale unadjusted open.
    ratio = spy["adj_close"] / spy["close"]
    spy["adj_open"] = spy["open"] * ratio

    # IRX close is a percent yield. Forward-fill only the rate, never backward.
    irx_rate = irx["close"].rename("irx_raw")
    # Drop IRX rows that are entirely empty; keep zeros/negatives.
    panel = spy.join(irx_rate, how="left")
    panel["irx_raw"] = panel["irx_raw"].astype(float)
    n_irx_missing_before = int(panel["irx_raw"].isna().sum())
    # If the first SPY days have no prior IRX, leave them NA (no future fill).
    # reindex IRX onto a calendar, ffill, then map to SPY dates:
    irx_all = irx["close"].astype(float).copy()
    irx_all = irx_all.sort_index()
    # Build a combined date index from min(irx, spy) to max(spy) and ffill.
    full_idx = pd.Index(sorted(set(irx_all.index) | set(panel.index)))
    irx_ff = irx_all.reindex(full_idx).ffill()
    panel["tbill_pct"] = irx_ff.reindex(panel.index)
    n_irx_missing_after = int(panel["tbill_pct"].isna().sum())
    panel["cash_ret"] = (panel["tbill_pct"] / 100.0) / 252.0
    panel["log_ret"] = np.log(panel["adj_close"] / panel["adj_close"].shift(1))
    panel["simple_ret"] = panel["adj_close"] / panel["adj_close"].shift(1) - 1.0
    # 20-day realized vol (annualized sample std of last 20 log returns)
    panel["rv20"] = panel["log_ret"].rolling(20, min_periods=20).std(ddof=1) * np.sqrt(252.0)

    out_path = PROC / "spy_panel.csv"
    panel.to_csv(out_path, index_label="date", float_format="%.10g")
    panel.to_pickle(PROC / "spy_panel.pkl")

    # Dividend table from raw events for the audit
    raw = json.loads((RAW / "spy_yahoo_chart.json").read_text())
    divs = (raw["chart"]["result"][0].get("events") or {}).get("dividends") or {}
    div_rows = []
    for k, v in divs.items():
        div_rows.append({"date": _ny_date(int(v.get("date", k))), "amount": v["amount"]})
    div_df = pd.DataFrame(div_rows).sort_values("date") if div_rows else pd.DataFrame(columns=["date", "amount"])
    div_df.to_csv(PROC / "spy_dividends.csv", index=False)

    manifest = {
        "processed_at_local": datetime.now().astimezone().strftime("%Y-%m-%d %H:%M:%S %Z"),
        "spy_source": "Yahoo Finance chart API v8, curl User-Agent Mozilla/5.0",
        "spy_file": str(RAW / "spy_yahoo_chart.json"),
        "spy_sha256": sha256_file(RAW / "spy_yahoo_chart.json"),
        "spy_rows_raw": spy_info["n_raw"],
        "spy_rows_clean": int(len(panel)),
        "spy_first": str(panel.index[0]),
        "spy_last": str(panel.index[-1]),
        "spy_splits": spy_info["n_splits"],
        "spy_split_events": spy_info["split_events"],
        "spy_dividends": spy_info["n_dividends"],
        "spy_last_close_unadj": float(panel["close"].iloc[-1]),
        "spy_last_adj": float(panel["adj_close"].iloc[-1]),
        "spy_fill_note": spy_info["fill_note"],
        "cash_source_primary_attempted": "FRED DTB3 (fredgraph.csv) — download failed (timeout / no bytes)",
        "cash_source_used": "Yahoo Finance ^IRX (13-week T-bill), labeled fallback per preregistration",
        "irx_file": str(RAW / "irx_yahoo_chart.json"),
        "irx_sha256": sha256_file(RAW / "irx_yahoo_chart.json"),
        "irx_last_date": str(irx.index[-1]),
        "irx_last_close": float(irx["close"].iloc[-1]) if pd.notna(irx["close"].iloc[-1]) else None,
        "irx_missing_on_spy_dates_before_ffill": n_irx_missing_before,
        "irx_missing_on_spy_dates_after_ffill": n_irx_missing_after,
        "stooq": "Unavailable: stooq.com/stooq.pl returned a JS bot-check page (796 bytes). Not used.",
        "panel_sha256": None,
    }
    manifest["panel_sha256"] = sha256_file(out_path)
    (PROC / "process_meta.json").write_text(json.dumps(manifest, indent=2, default=str))
    return panel


if __name__ == "__main__":
    df = process()
    print(df.tail(3))
    print("rows", len(df), "first", df.index[0], "last", df.index[-1])
    print("last close", df["close"].iloc[-1], "tbill", df["tbill_pct"].iloc[-1])
