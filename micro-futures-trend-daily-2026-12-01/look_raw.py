import databento as db, pandas as pd
for p in ["ES","NQ","RTY","6E","GC","CL"]:
    df=db.DBNStore.from_file(f"data/raw/{p}_parent_ohlcv-1d.dbn.zst").to_df()
    out=df[~df.symbol.str.contains("-")]
    print(p,len(df),len(out),out.index.min(),out.index.max(), out.symbol.nunique(), sorted(out.symbol.unique())[:5])
print(out.tail(8))
