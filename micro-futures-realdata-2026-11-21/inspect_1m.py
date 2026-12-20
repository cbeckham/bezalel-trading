from pathlib import Path
import databento as db
import pandas as pd

p = Path("micro-futures-realdata-2026-11-21/data/raw/mes_mnq_ohlcv-1m.dbn.zst")
store = db.DBNStore.from_file(p)
df = store.to_df(map_symbols=True)
print("shape", df.shape)
print("columns", list(df.columns))
print("index tz", df.index.tz, "min", df.index.min(), "max", df.index.max())
print("symbols\n", df["symbol"].value_counts().to_string())
print("head")
print(df.head(4).to_string())
print("tail")
print(df.tail(4).to_string())
# price ranges
for sym, g in df.groupby("symbol"):
    print(f"\n{sym} rows={len(g)} close min={g.close.min()} max={g.close.max()} vol min={g.volume.min()} max={g.volume.max()}")
    print("first ts", g.index.min(), "last", g.index.max())
    # sample a RTH-ish window in NY
    ny = g.index.tz_convert("America/New_York")
    print("NY min", ny.min(), "NY max", ny.max())
    hours = pd.Series(ny.hour).value_counts().sort_index()
    print("bars by NY hour:\n", hours.to_string())
