"""Build RTH 1-minute and 15-minute bars from the already-cached 1-minute DBN.
Local file read only. Does not instantiate a Databento client or make any API call.
"""
from __future__ import annotations

import hashlib
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path("micro-futures-realdata-2026-11-21")
RAW_1M = ROOT / "data" / "raw" / "mes_mnq_ohlcv-1m.dbn.zst"
PROC = ROOT / "data" / "processed"
TZ = "America/New_York"
SYMBOL = {"MES.v.0": "MES", "MNQ.v.0": "MNQ"}
EXPECTED_1M_SHA = "0187ba8115b439992688592698f6d332023259543a7a1ea878c9d9d089f0b56e"


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def rth_mask(idx: pd.DatetimeIndex) -> np.ndarray:
    minutes = idx.hour * 60 + idx.minute
    return (minutes >= 9 * 60 + 30) & (minutes < 16 * 60)


def load_existing_keep_dates(inst: str) -> set:
    d = pd.read_parquet(PROC / f"{inst}_5m_rth.parquet")
    idx = pd.DatetimeIndex(pd.to_datetime(d.index, utc=True)).tz_convert(TZ)
    return set(idx.date)


def resample_ohlcv(rth: pd.DataFrame, rule: str) -> pd.DataFrame:
    ohlc = rth.resample(rule, label="left", closed="left").agg(
        open=("open", "first"),
        high=("high", "max"),
        low=("low", "min"),
        close=("close", "last"),
        volume=("volume", "sum"),
    )
    ohlc = ohlc.dropna(subset=["open", "high", "low", "close"])
    return ohlc[rth_mask(ohlc.index)].copy()


def main():
    # Refuse to run if a Databento historical client is constructed later in this process.
    import databento as db

    assert not hasattr(db, "_zones_client_guard")
    orig_hist = getattr(db, "Historical", None)
    if orig_hist is not None:
        class _Blocked:
            def __init__(self, *a, **k):
                raise RuntimeError("Databento Historical client is forbidden in this script ($0 spend).")
        db.Historical = _Blocked

    digest = sha256(RAW_1M)
    if digest != EXPECTED_1M_SHA:
        raise SystemExit(f"cached 1m DBN sha256 mismatch: {digest}")
    print("cached 1m DBN sha256 ok", flush=True)

    store = db.DBNStore.from_file(RAW_1M)
    raw = store.to_df(map_symbols=True)
    raw.index = raw.index.tz_convert(TZ)
    print("loaded local DBN", len(raw), "rows", flush=True)

    mismatches = []
    for sym, inst in SYMBOL.items():
        part = raw.loc[raw["symbol"] == sym, ["open", "high", "low", "close", "volume"]].sort_index()
        part = part[~part.index.duplicated(keep="last")]
        rth = part.loc[rth_mask(part.index)].copy()
        keep = load_existing_keep_dates(inst)
        rth = rth[np.isin(rth.index.date, list(keep))].copy()
        bars5 = resample_ohlcv(rth, "5min")
        exist = pd.read_parquet(PROC / f"{inst}_5m_rth.parquet")
        exist.index = pd.DatetimeIndex(pd.to_datetime(exist.index, utc=True)).tz_convert(TZ)
        exist = exist.sort_index()
        bars5 = bars5.sort_index()
        common = bars5.index.intersection(exist.index)
        if len(common) != len(exist.index) or len(common) != len(bars5.index):
            mismatches.append(
                f"{inst} 5m index mismatch rebuilt={len(bars5)} exist={len(exist)} common={len(common)}"
            )
        else:
            for col in ("open", "high", "low", "close"):
                a = bars5.loc[common, col].astype(float)
                b = exist.loc[common, col].astype(float)
                if not np.allclose(a.values, b.values, rtol=0, atol=1e-8):
                    n = int((a.values != b.values).sum())
                    mismatches.append(f"{inst} 5m {col} mismatches={n}")
        bars15 = resample_ohlcv(rth, "15min")
        rth.to_parquet(PROC / f"{inst}_1m_rth.parquet")
        bars15.to_parquet(PROC / f"{inst}_15m_rth.parquet")
        print(
            inst,
            "1m", len(rth), "sessions", pd.Series(rth.index.date).nunique(),
            "5m", len(bars5), "15m", len(bars15),
            "range", rth.index.min(), rth.index.max(),
            flush=True,
        )

    if mismatches:
        raise SystemExit("OHLC mismatch vs existing 5m processed files:\n" + "\n".join(mismatches))
    assert "Historical" in dir(db)
    print("5m OHLC matches existing processed files. Wrote 1m and 15m parquet. $0 API spend.", flush=True)


if __name__ == "__main__":
    main()
