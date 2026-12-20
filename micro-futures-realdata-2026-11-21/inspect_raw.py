"""Inspect cached DBN files only. No API calls."""
from pathlib import Path
import databento as db

RAW = Path("micro-futures-realdata-2026-11-21/data/raw")

for name in ["mes_mnq_ohlcv-1m.dbn.zst", "mes_mnq_ohlcv-1d.dbn.zst"]:
    p = RAW / name
    print("=" * 60)
    print(name, "bytes", p.stat().st_size)
    store = db.DBNStore.from_file(p)
    print("schema", store.schema, "dtype", getattr(store, "dtype", None))
    # symbology / metadata
    for attr in ["dataset", "start", "end", "symbols", "stype_in", "stype_out"]:
        if hasattr(store, attr):
            print(attr, getattr(store, attr))
    try:
        print("symbology", store.symbology)
    except Exception as e:
        print("symbology error", type(e).__name__, e)
    df = store.to_df(map_symbols=True)
    print("df shape", df.shape)
    print("columns", list(df.columns))
    print("index", df.index.name, df.index.dtype, "tz", getattr(df.index, "tz", None))
    print("dtypes\n", df.dtypes)
    if "symbol" in df.columns:
        print("symbols", df["symbol"].value_counts().to_string())
        print("unique symbols", df["symbol"].unique().tolist())
    print("head")
    print(df.head(3).to_string())
    print("tail")
    print(df.tail(3).to_string())
    print("index min/max", df.index.min(), df.index.max())
