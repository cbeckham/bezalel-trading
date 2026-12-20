import os
"""Fetch dataset condition metadata for degraded days. Metadata only, not a data download."""
import os
from pathlib import Path
from datetime import datetime
import databento as db

# API key is read from the DATABENTO_KEY environment variable (never commit keys)
LOG = Path("micro-futures-realdata-2026-11-21/COST_LOG.md")
OUT = Path("micro-futures-realdata-2026-11-21/data/raw/dataset_condition.json")

def main():
    key = os.environ.get("DATABENTO_KEY", "").strip()
    c = db.Historical(key)
    # condition is metadata; confirm it is not billed by not using get_cost for it
    cond = c.metadata.get_dataset_condition(
        dataset="GLBX.MDP3",
        start_date="2019-05-06",
        end_date="2026-11-21",
    )
    import json
    # cond may be list of dicts
    OUT.write_text(json.dumps(cond, default=str, indent=1))
    # summarize non-available / degraded
    bad = []
    for row in cond if isinstance(cond, list) else [cond]:
        # typical keys: date, condition, last_modified_date
        state = str(row.get("condition") or row.get("Condition") or row)
        if "available" not in state.lower() or "degraded" in state.lower() or "pending" in state.lower() or "missing" in state.lower():
            bad.append(row)
    print("condition rows", len(cond) if isinstance(cond, list) else 1)
    print("non-fully-available rows", len(bad))
    for r in bad:
        print(r)
    with LOG.open("a") as f:
        f.write(f"\n- META get_dataset_condition GLBX.MDP3 2019-05-06..2026-11-21 at {datetime.now().astimezone().isoformat()}: metadata only, not a billed timeseries request. Saved {OUT}. Non-fully-available days: {len(bad)}.\n")

if __name__ == "__main__":
    main()
