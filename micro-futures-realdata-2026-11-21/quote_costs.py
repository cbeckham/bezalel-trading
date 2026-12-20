import os
"""Quote Databento costs only. Never prints or writes the API key. Does not download."""
import os
from pathlib import Path
from datetime import datetime, timezone
import databento as db

ROOT = Path("micro-futures-realdata-2026-11-21")
# API key is read from the DATABENTO_KEY environment variable (never commit keys)
LOG = ROOT / "COST_LOG.md"

def client():
    key = os.environ.get("DATABENTO_KEY", "").strip()
    if not key:
        raise SystemExit("API key file is empty")
    return db.Historical(key)

def main():
    c = client()
    lines = []
    now = datetime.now().astimezone().isoformat()
    lines.append("# COST LOG — Databento historical requests")
    lines.append("")
    lines.append("Hard cap: $40.00 cumulative. Free credit at signup: $125. Monthly limit: $130.")
    lines.append("This file logs every `metadata.get_cost` quote and every actual download.")
    lines.append(f"Log started: {now}")
    lines.append("API key: never written here.")
    lines.append("")

    # Dataset availability (metadata, not a billable timeseries download)
    try:
        rng = c.metadata.get_dataset_range(dataset="GLBX.MDP3")
        lines.append("## Dataset range (GLBX.MDP3)")
        lines.append("")
        lines.append("```")
        lines.append(repr(rng))
        lines.append("```")
        lines.append("")
    except Exception as e:
        lines.append(f"## Dataset range error: {type(e).__name__}: {e}")
        lines.append("")

    quotes = [
        {
            "id": "Q1_MES_MNQ_ohlcv1m_full",
            "desc": "Full intended 1-minute range, both symbols",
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
            "id": "Q2_MES_MNQ_ohlcv1d_full",
            "desc": "Daily bars for validation, both symbols",
            "kwargs": dict(
                dataset="GLBX.MDP3",
                symbols=["MES.v.0", "MNQ.v.0"],
                schema="ohlcv-1d",
                stype_in="continuous",
                start="2019-05-06T00:00",
                end="2026-11-21T00:00",
            ),
        },
        {
            "id": "Q3_MES_ohlcv1m_full",
            "desc": "MES 1-minute only, full range (fallback split)",
            "kwargs": dict(
                dataset="GLBX.MDP3",
                symbols=["MES.v.0"],
                schema="ohlcv-1m",
                stype_in="continuous",
                start="2019-05-06T00:00",
                end="2026-11-21T00:00",
            ),
        },
        {
            "id": "Q4_MNQ_ohlcv1m_full",
            "desc": "MNQ 1-minute only, full range (fallback split)",
            "kwargs": dict(
                dataset="GLBX.MDP3",
                symbols=["MNQ.v.0"],
                schema="ohlcv-1m",
                stype_in="continuous",
                start="2019-05-06T00:00",
                end="2026-11-21T00:00",
            ),
        },
    ]

    lines.append("## Cost quotes (no download)")
    lines.append("")
    lines.append("| ID | Description | Schema | Symbols | Start | End | Cost USD | Status |")
    lines.append("|----|-------------|--------|---------|-------|-----|----------|--------|")

    results = []
    for q in quotes:
        kw = q["kwargs"]
        try:
            cost = c.metadata.get_cost(**kw)
            status = "quoted"
        except Exception as e:
            cost = None
            status = f"ERROR {type(e).__name__}: {e}"
        results.append((q, cost, status))
        syms = ",".join(kw["symbols"])
        cost_s = "n/a" if cost is None else f"{cost:.6f}"
        lines.append(
            f"| {q['id']} | {q['desc']} | {kw['schema']} | {syms} | {kw['start']} | {kw['end']} | {cost_s} | {status} |"
        )
        print(f"{q['id']}: cost={cost_s} status={status}", flush=True)

    lines.append("")
    lines.append("## Running total")
    lines.append("")
    lines.append("Quoted only so far. Cumulative actual spend: $0.00")
    lines.append("")

    LOG.write_text("\n".join(lines) + "\n")
    print("Wrote COST_LOG.md", flush=True)

if __name__ == "__main__":
    main()
