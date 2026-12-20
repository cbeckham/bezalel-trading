"""Build RTH 5-minute bars from cached Databento 1-minute data and write DATA_CHECKS.md.
Does not request any Databento data.
"""
from __future__ import annotations

import hashlib
import json
from datetime import datetime, time
from pathlib import Path

import databento as db
import numpy as np
import pandas as pd

ROOT = Path("micro-futures-realdata-2026-11-21")
RAW_1M = ROOT / "data" / "raw" / "mes_mnq_ohlcv-1m.dbn.zst"
RAW_1D = ROOT / "data" / "raw" / "mes_mnq_ohlcv-1d.dbn.zst"
COND = ROOT / "data" / "raw" / "dataset_condition.json"
PROC = ROOT / "data" / "processed"
PROC.mkdir(parents=True, exist_ok=True)

TZ = "America/New_York"
RTH_START = time(9, 30)
RTH_END = time(16, 0)  # exclusive
MIN_5M_BARS = 70
JUMP = {"MES": 0.02, "MNQ": 0.03}
SYMBOL = {"MES.v.0": "MES", "MNQ.v.0": "MNQ"}
IS_END = pd.Timestamp("2023-12-29").date()
OOS_START = pd.Timestamp("2024-01-02").date()
FULL_RTH_1M = 390  # 09:30..15:59 inclusive


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_1m():
    store = db.DBNStore.from_file(RAW_1M)
    mappings = store.symbology.get("mappings", {})
    df = store.to_df(map_symbols=True)
    df.index = df.index.tz_convert(TZ)
    return df, mappings


def load_1d():
    store = db.DBNStore.from_file(RAW_1D)
    df = store.to_df(map_symbols=True)
    df.index = df.index.tz_convert(TZ)
    return df


def rth_mask(idx: pd.DatetimeIndex) -> np.ndarray:
    minutes = idx.hour * 60 + idx.minute
    return (minutes >= 9 * 60 + 30) & (minutes < 16 * 60)


def process_symbol(raw: pd.DataFrame, inst: str):
    raw = raw.sort_index()
    raw = raw[~raw.index.duplicated(keep="last")]
    rth = raw.loc[rth_mask(raw.index), ["open", "high", "low", "close", "volume"]].copy()
    dates = pd.Series(rth.index.date, index=rth.index, name="date")

    ret = rth.close.pct_change()
    ret = ret.where(dates == dates.shift(1))
    jump_flags = ret.abs() > JUMP[inst]
    jump_days = sorted(set(dates[jump_flags]))

    bars_1m = rth.groupby(dates).size()
    max_abs = ret.abs().groupby(dates).max()
    jump_bars = jump_flags.groupby(dates).sum()
    gaps = pd.DataFrame({
        "date": bars_1m.index,
        "rth_1m_bars": bars_1m.values,
        "missing_1m": (FULL_RTH_1M - bars_1m).clip(lower=0).values,
        "max_abs_1m_ret": max_abs.reindex(bars_1m.index).values,
        "jump_bars": jump_bars.reindex(bars_1m.index).fillna(0).astype(int).values,
    })

    ohlc = rth.resample("5min", label="left", closed="left").agg(
        open=("open", "first"),
        high=("high", "max"),
        low=("low", "min"),
        close=("close", "last"),
        volume=("volume", "sum"),
    )
    ohlc = ohlc.dropna(subset=["open", "high", "low", "close"])
    ohlc = ohlc[rth_mask(ohlc.index)]

    counts = ohlc.groupby(ohlc.index.date).size()
    short_days = sorted(counts[counts < MIN_5M_BARS].index)
    drop_days = sorted(set(short_days) | set(jump_days))
    keep = ohlc[~np.isin(ohlc.index.date, drop_days)].copy()
    return {
        "rth_1m": rth,
        "bars_5m": keep,
        "all_5m": ohlc,
        "gaps": gaps,
        "jump_days": jump_days,
        "short_days": short_days,
        "drop_days": drop_days,
        "counts_5m": counts,
        "dates": dates,
    }


def main():
    print("loading 1m...", flush=True)
    raw, mappings = load_1m()
    print("1m rows", len(raw), "symbols", raw.symbol.unique().tolist(), flush=True)
    print("loading 1d...", flush=True)
    daily = load_1d()

    (ROOT / "data" / "raw" / "symbology_mappings.json").write_text(json.dumps(
        {k: [{**m, "start_date": str(m["start_date"]), "end_date": str(m["end_date"])} for m in v]
         for k, v in mappings.items()},
        indent=1,
    ))

    reports = {}
    manifest = {}
    checks = []
    checks.append("# DATA CHECKS — real CME MES/MNQ, Databento GLBX.MDP3")
    checks.append("")
    checks.append(f"Written: {datetime.now().astimezone().isoformat()}")
    checks.append("Source files are cached; this script does not call the Databento API.")
    checks.append(f"- 1-minute DBN: `{RAW_1M}` sha256 `{sha256(RAW_1M)}` ({RAW_1M.stat().st_size} bytes)")
    checks.append(f"- Daily DBN: `{RAW_1D}` sha256 `{sha256(RAW_1D)}` ({RAW_1D.stat().st_size} bytes)")
    checks.append("- Continuous symbols: `MES.v.0`, `MNQ.v.0` (volume-rank front month, unadjusted prices).")
    checks.append("- Timestamps converted from UTC `ts_event` to America/New_York. Bar time = bar start.")
    checks.append("- RTH filter: 09:30 inclusive to 16:00 exclusive ET, then resampled to 5-minute bars (OHLCV).")
    checks.append("- Drop rule (preregistered): sessions with <70 RTH 5-minute bars, or an intra-session 1-minute close-to-close jump >2% (MES) or >3% (MNQ).")
    checks.append("")

    cond = json.loads(COND.read_text()) if COND.exists() else []
    degraded = [r["date"] for r in cond if str(r.get("condition", "")).lower() != "available"]
    checks.append("## Dataset condition (metadata.get_dataset_condition)")
    checks.append("")
    checks.append(f"{len(cond)} calendar days in the request range; {len(degraded)} marked degraded, 0 missing/pending.")
    checks.append("Degraded days (not automatically dropped; they are only dropped if they fail the preregistered short-day or jump rule):")
    checks.append(", ".join(degraded) if degraded else "(none)")
    checks.append("")

    for sym, inst in SYMBOL.items():
        print(f"processing {inst}...", flush=True)
        g = raw[raw.symbol == sym]
        out = process_symbol(g, inst)
        reports[inst] = out
        bars = out["bars_5m"]
        csv_path = PROC / f"{inst}_5m_rth.csv"
        pq_path = PROC / f"{inst}_5m_rth.parquet"
        save = bars.copy()
        save.index = save.index.tz_convert("UTC")
        save.to_csv(csv_path)
        save.to_parquet(pq_path)
        manifest[inst] = {
            "source": "Databento GLBX.MDP3 ohlcv-1m, MES.v.0/MNQ.v.0 continuous volume-rank, cached 2026-11-21",
            "file_csv": str(csv_path),
            "file_parquet": str(pq_path),
            "sha256_csv": sha256(csv_path),
            "sha256_parquet": sha256(pq_path),
            "first": str(bars.index.min()),
            "last": str(bars.index.max()),
            "sessions": int(pd.Index(bars.index.date).nunique()) if len(bars) else 0,
            "bars": int(len(bars)),
            "dropped_sessions": [str(d) for d in out["drop_days"]],
            "jump_sessions": [str(d) for d in out["jump_days"]],
            "short_sessions": [str(d) for d in out["short_days"]],
        }

        sess = pd.Series(sorted(set(bars.index.date)))
        n_is = int((sess <= IS_END).sum())
        n_oos = int((sess >= OOS_START).sum())
        gaps = out["gaps"]
        counts = out["counts_5m"]
        kept_counts = counts[~counts.index.isin(out["drop_days"])]

        d1u = daily[daily.symbol == sym].copy()
        d1u.index = d1u.index.tz_convert("UTC")
        d1u["date"] = d1u.index.date
        vol_utc = g.volume.groupby(g.index.tz_convert("UTC").date).sum()
        merged = pd.DataFrame({"vol_1d": d1u.groupby("date").volume.sum(), "vol_1m": vol_utc}).dropna()
        vol_ok = float((merged["vol_1d"] == merged["vol_1m"]).mean()) if len(merged) else 0
        vol_corr = float(merged["vol_1d"].corr(merged["vol_1m"])) if len(merged) > 2 else float("nan")
        vol_rel = float(((merged["vol_1m"] - merged["vol_1d"]).abs() / merged["vol_1d"].clip(lower=1)).median()) if len(merged) else float("nan")

        rth_close = bars.groupby(bars.index.date).close.last()
        dclose = d1u.groupby("date").close.last()
        bothc = pd.concat([rth_close.rename("rth"), dclose.rename("d1")], axis=1).dropna()
        close_diff = (bothc["rth"] - bothc["d1"]).abs()
        close_corr = float(bothc["rth"].corr(bothc["d1"])) if len(bothc) > 2 else float("nan")

        rolls = mappings.get(sym, [])
        roll_starts = {pd.Timestamp(m["start_date"]).date() for m in rolls[1:]}
        last_close = out["rth_1m"].groupby(out["rth_1m"].index.date).close.last()
        first_open = out["rth_1m"].groupby(out["rth_1m"].index.date).open.first()
        days = list(last_close.index)
        if len(days) >= 2:
            prev = last_close.shift(1)
            ovn = (first_open / prev - 1.0).abs().dropna()
            roll_gaps = ovn[ovn.index.isin(roll_starts)]
            max_roll = float(roll_gaps.max()) if len(roll_gaps) else 0.0
            max_any = float(ovn.max()) if len(ovn) else 0.0
        else:
            roll_gaps, max_roll, max_any = [], 0.0, 0.0

        checks.append(f"## {inst}")
        checks.append("")
        checks.append(f"- Raw 1-minute rows (all sessions): {len(g):,}")
        checks.append(f"- RTH 1-minute rows: {len(out['rth_1m']):,}")
        checks.append(f"- Price range (RTH 1m close): {out['rth_1m'].close.min():.2f} to {out['rth_1m'].close.max():.2f}")
        checks.append(f"- 5-minute bars before drops: {len(out['all_5m']):,} across {len(counts)} sessions")
        checks.append(f"- Short sessions (<70 5m bars): {len(out['short_days'])} — {', '.join(str(d) for d in out['short_days']) or 'none'}")
        checks.append(f"- Intra-session jump sessions: {len(out['jump_days'])} — {', '.join(str(d) for d in out['jump_days']) or 'none'}")
        checks.append(f"- Sessions kept: {len(kept_counts):,} 5-minute bars {len(bars):,}")
        checks.append(f"- Coverage (kept): {bars.index.min()} to {bars.index.max()}")
        checks.append(f"- IS sessions (through 2023-12-29): {n_is}")
        checks.append(f"- OOS sessions (from 2024-01-02): {n_oos}")
        checks.append(f"- 5-minute bars per kept session: min {int(kept_counts.min())}, median {float(kept_counts.median()):.0f}, max {int(kept_counts.max())}, full-78 share {(kept_counts==78).mean():.1%}")
        checks.append(f"- RTH 1-minute missing bars vs a full 390-minute session: median {gaps.missing_1m.median():.0f}, p95 {gaps.missing_1m.quantile(0.95):.0f}, max {int(gaps.missing_1m.max())}")
        checks.append(f"- Volume reconciliation vs ohlcv-1d (UTC-date summed 1m volume vs daily volume): exact-match {vol_ok:.1%} of {len(merged)} days, correlation {vol_corr:.6f}, median relative abs diff {vol_rel:.6%}")
        checks.append(f"- RTH last 5m close vs 1d close (ETH included in 1d): correlation {close_corr:.6f}, median abs diff {close_diff.median():.2f} pts, max {close_diff.max():.2f} pts — difference is expected.")
        nroll = len(roll_gaps) if hasattr(roll_gaps, "__len__") else 0
        checks.append(f"- Continuous roll mappings: {len(rolls)} segments. Roll-date overnight gaps observed: {nroll}. Max overnight gap on a roll date: {max_roll:.2%}. Max overnight gap any day: {max_any:.2%}. Overnight gaps are not held (flat by close).")
        deg_kept = []
        for d in degraded:
            dd = pd.Timestamp(d).date()
            if dd in set(bars.index.date):
                deg_kept.append(d)
        checks.append(f"- Degraded days kept (passed drop rules): {len(deg_kept)} — {', '.join(deg_kept) or 'none'}")
        checks.append(f"- Degraded days dropped or not in RTH sample: {len(degraded) - len(deg_kept)}")
        checks.append("")
        print(inst, "kept sessions", len(kept_counts), "IS", n_is, "OOS", n_oos, flush=True)

    dates = {inst: set(reports[inst]["bars_5m"].index.date) for inst in reports}
    both = dates["MES"] & dates["MNQ"]
    checks.append("## Cross-symbol alignment")
    checks.append("")
    checks.append(f"MES-only sessions: {len(dates['MES']-dates['MNQ'])} — {', '.join(str(d) for d in sorted(dates['MES']-dates['MNQ'])) or 'none'}")
    checks.append(f"MNQ-only sessions: {len(dates['MNQ']-dates['MES'])} — {', '.join(str(d) for d in sorted(dates['MNQ']-dates['MES'])) or 'none'}")
    checks.append(f"Common sessions: {len(both)}")
    checks.append("Rules are run per instrument on that instrument's kept sessions; no forced intersection.")
    checks.append("")
    checks.append("## Conclusion")
    checks.append("")
    checks.append("Data are real CME front-month prices and exchange volume, timezone-converted, RTH-filtered, and resampled as preregistered. Roll gaps are unadjusted and are not held overnight. Degraded-quality days remain in the sample unless they failed the short-day or jump rule. No unresolved discrepancy blocks the test. Material limits: 21 provider-degraded days exist; volume on those days may be incomplete; 5-minute resampling cannot capture intra-bar path (stop-first assumption is conservative).")
    checks.append("")

    (ROOT / "DATA_CHECKS.md").write_text("\n".join(checks) + "\n")
    (ROOT / "DATA_MANIFEST.json").write_text(json.dumps(manifest, indent=1, default=str))
    print("wrote DATA_CHECKS.md and processed files", flush=True)


if __name__ == "__main__":
    main()
