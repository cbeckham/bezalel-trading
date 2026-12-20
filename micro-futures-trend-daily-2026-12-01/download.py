import os
"""Download parent ohlcv-1d. Re-quotes; $30 cap. Never prints the API key."""
import os
from pathlib import Path
from datetime import datetime
import databento as db
ROOT=Path(__file__).parent; RAW=ROOT/"data/raw"; LOG=ROOT/"COST_LOG.md"; CAP=30.0
c=db.Historical(os.environ["DATABENTO_KEY"].strip())
spent=0.0
with LOG.open("a") as f: f.write(f"# COST LOG\n\nStarted {datetime.now().astimezone().isoformat()}. Prior credit est. $105.52. Cap this study $30.\n\n")
for p in ["ES","NQ","RTY","6E","GC","CL"]:
    dest=RAW/f"{p}_parent_ohlcv-1d.dbn.zst"
    k=dict(dataset="GLBX.MDP3",symbols=[f"{p}.FUT"],stype_in="parent",schema="ohlcv-1d",start="2010-06-06",end="2026-12-01")
    if dest.exists() and dest.stat().st_size>0: print(p,"cached"); continue
    cost=c.metadata.get_cost(**k)
    if spent+cost>CAP: print(p,"SKIP over cap"); continue
    c.timeseries.get_range(**k,path=str(dest)); spent+=cost
    line=f"- {p}.FUT ohlcv-1d 2010-06-06..2026-12-01: quoted ${cost:.4f}, {dest.stat().st_size} bytes, running ${spent:.4f}\n"
    print(line,end=""); LOG.open("a").write(line)
LOG.open("a").write(f"\nTotal quoted spend this study: ${spent:.4f}\n")
