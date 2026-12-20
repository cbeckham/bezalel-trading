import os
"""Quote Databento costs only. Never prints the API key."""
import os
from pathlib import Path
import databento as db, json
c = db.Historical(os.environ["DATABENTO_KEY"].strip())
rng = c.metadata.get_dataset_range(dataset="GLBX.MDP3")
print("ohlcv-1d range", rng["schema"]["ohlcv-1d"])
tot=0
for p in ["ES","NQ","RTY","GC","CL","6E"]:
    k=dict(dataset="GLBX.MDP3",symbols=[f"{p}.FUT"],stype_in="parent",schema="ohlcv-1d",start="2010-06-06",end="2026-12-01")
    cost=c.metadata.get_cost(**k); tot+=cost
    k2=dict(k,schema="definition")
    try: dc=c.metadata.get_cost(**k2)
    except Exception as e: dc=str(e)[:80]
    print(p, "ohlcv-1d $%.4f"%cost, "definition", dc)
print("total ohlcv", tot)
