"""Build overnight ranges and 2-minute RTH bars from the cached 1-minute DBN.

Reads only local files. Does not instantiate a Databento historical client,
call metadata.get_cost, touch the network, or read the API key file.
Writes only *_ONH files and DATA_CHECKS_ONH.md.
"""
from __future__ import annotations

import hashlib
import json
from datetime import datetime, time, timedelta
from pathlib import Path

import databento as db
import numpy as np
import pandas as pd

ROOT = Path("micro-futures-realdata-2026-11-21")
RAW_1M = ROOT / "data" / "raw" / "mes_mnq_ohlcv-1m.dbn.zst"
PROC = ROOT / "data" / "processed"
TZ = "America/New_York"
SYMBOL = {"MES.v.0": "MES", "MNQ.v.0": "MNQ"}
JUMP = {"MES": 0.02, "MNQ": 0.03}
MIN_OVN_BARS = 60
IS_END = pd.Timestamp("2023-12-29").date()
OOS_START = pd.Timestamp("2024-01-02").date()


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def at_et(d, hour, minute) -> pd.Timestamp:
    return pd.Timestamp(year=d.year, month=d.month, day=d.day, hour=hour, minute=minute, tz=TZ)


def rth_mask(idx: pd.DatetimeIndex) -> np.ndarray:
    minutes = idx.hour * 60 + idx.minute
    return (minutes >= 9 * 60 + 30) & (minutes < 16 * 60)


def load_existing_rth(inst: str):
    p1 = PROC / f"{inst}_1m_rth.parquet"
    p5 = PROC / f"{inst}_5m_rth.parquet"
    d1 = pd.read_parquet(p1)
    d1.index = pd.DatetimeIndex(pd.to_datetime(d1.index, utc=True)).tz_convert(TZ)
    d5 = pd.read_parquet(p5)
    d5.index = pd.DatetimeIndex(pd.to_datetime(d5.index, utc=True)).tz_convert(TZ)
    return d1, d5


def overnight_for_session(all_1m: pd.DataFrame, d, inst: str):
    rth_open = at_et(d, 9, 30)
    window = None
    start = None
    for back in range(1, 6):
        prev = d - timedelta(days=back)
        cand = at_et(prev, 18, 0)
        sl = all_1m.loc[(all_1m.index >= cand) & (all_1m.index < rth_open), ["open", "high", "low", "close", "volume"]]
        if len(sl) >= MIN_OVN_BARS:
            start = cand
            window = sl
            break
    if window is None or start is None:
        return {
            "date": d,
            "ovn_start": pd.NaT,
            "n_ovn_bars": 0,
            "onh": np.nan,
            "onl": np.nan,
            "on_range": np.nan,
            "ovn_jump": False,
            "valid_ovn": False,
        }
    ret = window.close.pct_change()
    jumped = bool((ret.abs() > JUMP[inst]).any())
    onh = float(window.high.max())
    onl = float(window.low.min())
    return {
        "date": d,
        "ovn_start": start,
        "n_ovn_bars": int(len(window)),
        "onh": onh,
        "onl": onl,
        "on_range": onh - onl,
        "ovn_jump": jumped,
        "valid_ovn": (not jumped) and (onh > onl),
    }


def trailing_size(ranges: pd.Series, n=20):
    """Return median_20, tercile (0/1/2 or -1 if cold start), size_pro, size_brandon."""
    med = np.full(len(ranges), np.nan)
    terc = np.full(len(ranges), -1, dtype=int)
    pro = np.ones(len(ranges), dtype=int)
    br = np.ones(len(ranges), dtype=int)
    vals = ranges.to_numpy(dtype=float)
    for i in range(len(vals)):
        if i < n:
            continue
        prev = vals[i - n:i]
        if np.any(~np.isfinite(prev)):
            # use finite prior values; require n finite
            continue
        med[i] = float(np.median(prev))
        q33, q67 = np.quantile(prev, [1.0 / 3.0, 2.0 / 3.0])
        x = vals[i]
        if not np.isfinite(x):
            continue
        if x <= q33:
            t = 0
        elif x <= q67:
            t = 1
        else:
            t = 2
        terc[i] = t
        pro[i] = [1, 2, 3][t]
        br[i] = [3, 2, 1][t]
    return med, terc, pro, br


def resample_ohlcv(rth_1m: pd.DataFrame, rule: str) -> pd.DataFrame:
    ohlc = rth_1m.resample(rule, label="left", closed="left").agg(
        open=("open", "first"),
        high=("high", "max"),
        low=("low", "min"),
        close=("close", "last"),
        volume=("volume", "sum"),
    )
    ohlc = ohlc.dropna(subset=["open", "high", "low", "close"])
    return ohlc[rth_mask(ohlc.index)].copy()


def main():
    print("loading cached 1m DBN (local file only)...", flush=True)
    if not RAW_1M.exists():
        raise SystemExit(f"cached 1m DBN missing: {RAW_1M}; not downloading")
    store = db.DBNStore.from_file(RAW_1M)
    raw = store.to_df(map_symbols=True)
    raw.index = raw.index.tz_convert(TZ)
    print("raw rows", len(raw), "symbols", raw.symbol.unique().tolist(), flush=True)

    checks = [
        "# DATA CHECKS — overnight ranges for ONH/ONL study",
        "",
        f"Written: {datetime.now().astimezone().isoformat()}",
        "Source files are cached; this script does not call the Databento API and does not read the API key.",
        f"- 1-minute DBN: `{RAW_1M}` sha256 `{sha256(RAW_1M)}` ({RAW_1M.stat().st_size} bytes)",
        "- Overnight window: latest 18:00 ET before 09:30 ET on session date D, requiring at least 60 one-minute bars; walk back up to 5 calendar days for weekends/holidays.",
        "- Session universe inherited from parent kept RTH sessions. Overnight jump drop uses the parent 2%/3% close-to-close threshold, applied inside the overnight window only (roll gaps).",
        "- No trade P&L is computed here.",
        "",
    ]

    for sym, inst in SYMBOL.items():
        print(f"processing {inst}...", flush=True)
        g = raw[raw.symbol == sym][["open", "high", "low", "close", "volume"]].sort_index()
        g = g[~g.index.duplicated(keep="last")]
        rth_1m, rth_5m_existing = load_existing_rth(inst)
        kept = sorted(set(rth_5m_existing.index.date))

        rebuilt_5m = resample_ohlcv(rth_1m, "5min")
        # compare on the intersection of timestamps
        common = rebuilt_5m.index.intersection(rth_5m_existing.index)
        if len(common) == 0:
            raise SystemExit(f"{inst}: no common 5-minute bars to verify")
        a = rebuilt_5m.loc[common, ["open", "high", "low", "close"]]
        b = rth_5m_existing.loc[common, ["open", "high", "low", "close"]]
        max_abs = (a - b).abs().max()
        mismatch = {c: float(max_abs[c]) for c in max_abs.index if max_abs[c] > 1e-9}
        if mismatch:
            raise SystemExit(f"{inst}: 5-minute OHLC mismatch vs existing processed file: {mismatch}")

        rebuilt_2m = resample_ohlcv(rth_1m, "2min")

        rows = [overnight_for_session(g, d, inst) for d in kept]
        sess = pd.DataFrame(rows)
        # prior RTH close and gap from existing RTH 1m
        first_open = rth_1m.groupby(rth_1m.index.date).open.first()
        last_close = rth_1m.groupby(rth_1m.index.date).close.last()
        sess = sess.set_index("date")
        sess["prior_rth_close"] = last_close.shift(1).reindex(sess.index)
        sess["rth_open"] = first_open.reindex(sess.index)
        sess["gap"] = sess["rth_open"] - sess["prior_rth_close"]
        # trailing stats only on valid overnight ranges; cold-start sessions stay size=1
        rng = sess["on_range"].where(sess["valid_ovn"])
        # For trailing, we need a series in session order; invalid days should not enter the 20-window as numbers.
        # Build a valid-only trailing window at each session using prior valid ranges.
        med = []
        terc = []
        pro = []
        br = []
        valid_hist = []
        for d, row in sess.iterrows():
            if len(valid_hist) >= 20 and row["valid_ovn"] and np.isfinite(row["on_range"]):
                prev = np.array(valid_hist[-20:], dtype=float)
                med.append(float(np.median(prev)))
                q33, q67 = np.quantile(prev, [1.0 / 3.0, 2.0 / 3.0])
                x = float(row["on_range"])
                if x <= q33:
                    t = 0
                elif x <= q67:
                    t = 1
                else:
                    t = 2
                terc.append(t)
                pro.append([1, 2, 3][t])
                br.append([3, 2, 1][t])
            else:
                med.append(np.nan)
                terc.append(-1)
                pro.append(1)
                br.append(1)
            if row["valid_ovn"] and np.isfinite(row["on_range"]):
                valid_hist.append(float(row["on_range"]))
        sess["on_range_med20"] = med
        sess["vol_tercile"] = terc
        sess["size_pro"] = pro
        sess["size_brandon"] = br
        sess = sess.reset_index()

        # save (index UTC for parquet consistency with parent)
        def save_bars(df, path):
            out = df.copy()
            out.index = out.index.tz_convert("UTC")
            out.to_parquet(path)

        save_bars(rebuilt_2m, PROC / f"{inst}_2m_rth_ONH.parquet")
        # do not overwrite existing 1m/5m; write copies with _ONH only if useful for a single manifest
        sess_path = PROC / f"{inst}_sessions_ONH.parquet"
        sess.to_parquet(sess_path, index=False)

        n_kept = len(kept)
        n_valid = int(sess["valid_ovn"].sum())
        n_jump = int(sess["ovn_jump"].sum())
        n_short = int((sess["n_ovn_bars"] < MIN_OVN_BARS).sum())
        n_is = int(sum(d <= IS_END for d in kept))
        n_oos = int(sum(d >= OOS_START for d in kept))
        checks.append(f"## {inst}")
        checks.append("")
        checks.append(f"- Inherited kept RTH sessions: {n_kept} (IS {n_is}, OOS {n_oos})")
        checks.append(f"- Rebuilt 5-minute bars matched existing processed OHLC on {len(common):,} common stamps (max abs diff 0 on OHLC).")
        checks.append(f"- 2-minute RTH bars written: {len(rebuilt_2m):,} to `{PROC / f'{inst}_2m_rth_ONH.parquet'}`")
        checks.append(f"- Valid overnight ranges ( >= {MIN_OVN_BARS} bars, no roll/jump): {n_valid}")
        checks.append(f"- Sessions with overnight jump > {JUMP[inst]:.0%}: {n_jump}")
        checks.append(f"- Sessions with fewer than {MIN_OVN_BARS} overnight 1-minute bars: {n_short}")
        if n_valid:
            checks.append(
                f"- Overnight range (valid): min {sess.loc[sess.valid_ovn, 'on_range'].min():.2f}, "
                f"median {sess.loc[sess.valid_ovn, 'on_range'].median():.2f}, "
                f"max {sess.loc[sess.valid_ovn, 'on_range'].max():.2f} points"
            )
            checks.append(f"- Median overnight 1-minute bars (all kept sessions): {sess.n_ovn_bars.median():.0f}")
        checks.append(f"- Session table: `{sess_path}`")
        checks.append("")
        print(inst, "kept", n_kept, "valid ovn", n_valid, "jumps", n_jump, "short ovn", n_short, flush=True)

    checks.append("## Conclusion")
    checks.append("")
    checks.append(
        "Overnight highs/lows were built from the cached all-session 1-minute file. "
        "RTH session membership is inherited. Rebuilt 5-minute OHLC matched the parent processed file. "
        "No Databento request was made. No trade P&L was computed."
    )
    checks.append("")
    (ROOT / "DATA_CHECKS_ONH.md").write_text("\n".join(checks) + "\n")
    print("wrote DATA_CHECKS_ONH.md", flush=True)


if __name__ == "__main__":
    main()
