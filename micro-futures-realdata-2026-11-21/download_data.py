import os
"""Download cached Databento files. Re-quotes get_cost first. Never prints the API key."""
import os
from pathlib import Path
from datetime import datetime
import databento as db

ROOT = Path("micro-futures-realdata-2026-11-21")
# API key is read from the DATABENTO_KEY environment variable (never commit keys)
RAW = ROOT / "data" / "raw"
LOG = ROOT / "COST_LOG.md"
CAP = 40.0

JOBS = [
    {
        "id": "D1_MES_MNQ_ohlcv1m_full",
        "path": RAW / "mes_mnq_ohlcv-1m.dbn.zst",
        "kwargs": dict(
            dataset="GLBX.MDP3",
            symbols=["MES.v.0", "MNQ.v.0"],
            schema="ohlcv-1m",
            stype_in="continuous",
            start="2019-05-06T00:00",
            end="2026-11-21T00:00",
        ),
    },
    {
        "id": "D2_MES_MNQ_ohlcv1d_full",
        "path": RAW / "mes_mnq_ohlcv-1d.dbn.zst",
        "kwargs": dict(
            dataset="GLBX.MDP3",
            symbols=["MES.v.0", "MNQ.v.0"],
            schema="ohlcv-1d",
            stype_in="continuous",
            start="2019-05-06T00:00",
            end="2026-11-21T00:00",
        ),
    },
]


def client():
    key = os.environ.get("DATABENTO_KEY", "").strip()
    if not key:
        raise SystemExit("API key file is empty")
    return db.Historical(key)


def append_log(text: str) -> None:
    with LOG.open("a") as f:
        f.write(text)
        if not text.endswith("\n"):
            f.write("\n")


def main():
    RAW.mkdir(parents=True, exist_ok=True)
    c = client()
    spent = 0.0
    now = datetime.now().astimezone().isoformat()
    append_log(f"\n## Actual downloads\n\nStarted: {now}\n")

    for job in JOBS:
        dest = job["path"]
        if dest.exists() and dest.stat().st_size > 0:
            print(f"{job['id']}: SKIP already cached ({dest}, {dest.stat().st_size} bytes)", flush=True)
            append_log(f"- {job['id']}: SKIP already cached at {dest} ({dest.stat().st_size} bytes). No re-request.\n")
            continue

        cost = c.metadata.get_cost(**job["kwargs"])
        print(f"{job['id']}: get_cost=${cost:.6f} spent_so_far=${spent:.6f}", flush=True)
        if spent + cost > CAP:
            msg = f"- {job['id']}: SKIP quoted ${cost:.6f} would put cumulative ${spent + cost:.6f} over ${CAP:.2f} cap.\n"
            append_log(msg)
            print(msg, flush=True)
            continue

        print(f"{job['id']}: downloading to {dest} ...", flush=True)
        c.timeseries.get_range(**job["kwargs"], path=str(dest))
        size = dest.stat().st_size if dest.exists() else 0
        spent += cost
        append_log(
            f"- {job['id']}: DOWNLOADED {dest} ({size} bytes). "
            f"Quoted cost ${cost:.6f}. Running quoted spend ${spent:.6f}. "
            f"Finished {datetime.now().astimezone().isoformat()}. "
            f"Actual bill is based on bytes sent and may differ slightly from the quote.\n"
        )
        print(f"{job['id']}: done size={size} running_quoted_spend=${spent:.6f}", flush=True)

    append_log(f"\n### Cumulative quoted spend after downloads: ${spent:.6f}\n")
    print(f"ALL DONE cumulative_quoted_spend=${spent:.6f}", flush=True)


if __name__ == "__main__":
    main()
