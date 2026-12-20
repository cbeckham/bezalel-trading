"""IS-only frequency calibration for the loose-zone + Fib addendum.

Counts setups and same-session first touches. Does not compute P&L, win rate,
or any performance metric. Does not import or call Databento. IS sessions only.
"""
from __future__ import annotations

import hashlib
import json
import sys
from datetime import time as dtime
from pathlib import Path

import numpy as np
import pandas as pd

import fib_engine as F

assert "databento" not in sys.modules, "Databento must not be imported"

ROOT = Path("micro-futures-realdata-2026-11-21")
PROC = ROOT / "data" / "processed"
TZ = "America/New_York"
IS_END = pd.Timestamp("2023-12-29").date()
PREREG = ROOT / "PREREG_ADDENDUM_ZONES_FIB.md"
PREREG_SHA = "ccb4c16112ad8004d00f19a8b61ab5c8b941e751c610fdde7f1f1839fbbde54b"
ENTRY_CUTOFF = dtime(15, 55)

CANDIDATES = [
    {"id": 1, "k": 2, "M": 1.5},
    {"id": 2, "k": 3, "M": 1.5},
    {"id": 3, "k": 2, "M": 2.0},
    {"id": 4, "k": 2, "M": 1.25},
    {"id": 5, "k": 3, "M": 2.0},
]


def verify_prereg():
    if not PREREG.exists():
        raise SystemExit("missing PREREG_ADDENDUM_ZONES_FIB.md")
    h = hashlib.sha256(PREREG.read_bytes()).hexdigest()
    if h != PREREG_SHA:
        raise SystemExit(f"prereg hash changed: {h}")
    stored = (ROOT / "PREREG_ADDENDUM_ZONES_FIB.sha256").read_text().split()[0]
    if stored != PREREG_SHA:
        raise SystemExit("sha256 file mismatch")
    return h


def load_bars(inst: str, tf: str) -> pd.DataFrame:
    p = PROC / f"{inst}_{tf}_rth.parquet"
    if not p.exists():
        raise SystemExit(f"MISSING cached file {p}; stopping. No download attempted. $0 spend.")
    d = pd.read_parquet(p)
    d.index = pd.DatetimeIndex(pd.to_datetime(d.index, utc=True)).tz_convert(TZ)
    d = d.sort_index()
    d["date"] = d.index.date
    return d


def count_touches(day_1m: pd.DataFrame, setups: list[dict]) -> int:
    n = 0
    if day_1m is None or not len(day_1m) or not setups:
        return 0
    clocks = day_1m.index.time
    for z in setups:
        i = F.first_touch_bar(day_1m, z)
        if i is None:
            continue
        if clocks[i] >= ENTRY_CUTOFF:
            continue
        n += 1
    return n


def weekly_rate(touches: int, n_sessions: int) -> float:
    if n_sessions <= 0:
        return 0.0
    return touches / (n_sessions / 5.0)


def main():
    verify_prereg()
    print("prereg hash ok; IS-only frequency calibration (no P&L, no Databento)", flush=True)
    uni = {}
    for inst in ("MES", "MNQ"):
        d1 = load_bars(inst, "1m")
        days_1m = {dt: g.drop(columns=["date"]) for dt, g in d1.groupby("date", sort=True)}
        uni[inst] = {"days_1m": days_1m, "tf": {}}
        for tf in ("5m", "15m"):
            sig = load_bars(inst, tf)
            sig["atr"] = F.wilder_atr(sig.high.values, sig.low.values, sig.close.values, 14)
            days_sig = {dt: g.drop(columns=["date"]) for dt, g in sig.groupby("date", sort=True)}
            is_dates = [dt for dt in sorted(days_1m) if dt <= IS_END]
            uni[inst]["tf"][tf] = {"days_sig": days_sig, "is_dates": is_dates}
            print(inst, tf, "IS sessions", len(is_dates), flush=True)

    rows = []
    for cand in CANDIDATES:
        k, M = cand["k"], cand["M"]
        # default adjacency 0.25 for the candidate grid
        adj = 0.25
        rec = {"id": cand["id"], "k": k, "M": M, "adj": adj, "cells": {}}
        print(f"candidate {cand['id']}: k={k} M={M}", flush=True)
        for inst in ("MES", "MNQ"):
            for tf in ("5m", "15m"):
                pack = uni[inst]["tf"][tf]
                n_imp = n_f50 = n_f618 = n_gp = 0
                n_sess = 0
                for dt in pack["is_dates"]:
                    day = pack["days_sig"].get(dt)
                    day1 = uni[inst]["days_1m"].get(dt)
                    if day is None or day1 is None or not len(day) or not len(day1):
                        continue
                    n_sess += 1
                    imps = F.find_impulses_day(day, tf, k, M, adj)
                    n_imp += len(imps)
                    n_f50 += count_touches(day1, F.arm_setups(imps, "F50"))
                    n_f618 += count_touches(day1, F.arm_setups(imps, "F618"))
                    n_gp += count_touches(day1, F.arm_setups(imps, "GP"))
                rec["cells"][f"{inst}_{tf}"] = {
                    "sessions": n_sess,
                    "impulses": n_imp,
                    "touch_F50": n_f50,
                    "touch_F618": n_f618,
                    "touch_GP": n_gp,
                    "wk_F50": round(weekly_rate(n_f50, n_sess), 3),
                    "wk_F618": round(weekly_rate(n_f618, n_sess), 3),
                    "wk_GP": round(weekly_rate(n_gp, n_sess), 3),
                }
                print(" ", inst, tf, rec["cells"][f"{inst}_{tf}"], flush=True)
        a = rec["cells"]["MES_5m"]["wk_F618"]
        b = rec["cells"]["MNQ_5m"]["wk_F618"]
        rec["r"] = round((a + b) / 2.0, 3)
        rec["r_gp"] = round(
            (rec["cells"]["MES_5m"]["wk_GP"] + rec["cells"]["MNQ_5m"]["wk_GP"]) / 2.0, 3
        )
        rec["r_15m"] = round(
            (rec["cells"]["MES_15m"]["wk_F618"] + rec["cells"]["MNQ_15m"]["wk_F618"]) / 2.0, 3
        )
        print(f"  r(5m F618 mean)={rec['r']}  r_gp={rec['r_gp']}  r_15m={rec['r_15m']}", flush=True)
        rows.append(rec)

    chosen, reason = decide(rows)
    # adjacency one-step rule
    adj = 0.25
    adj_reason = "default adjacency 0.25 × ATR"
    f618 = chosen["r"]
    gp = chosen["r_gp"]
    if f618 > 0 and gp < 0.10 * f618:
        adj = 0.50
        adj_reason = (
            f"5m mean GP weekly rate {gp} is < 10% of F618 rate {f618}; "
            "widen adjacency once to 0.50 × ATR"
        )
        # recount GP only for the chosen (k,M) at adj=0.50, IS 5m+15m, no P&L
        chosen = recount_gp(uni, chosen, adj)
    elif f618 > 0 and gp > 0.90 * f618:
        adj_reason = (
            f"5m mean GP weekly rate {gp} is > 90% of F618 rate {f618}; "
            "keep 0.25 × ATR and disclose that confluence is a weak filter"
        )

    out = {
        "prereg_sha256": PREREG_SHA,
        "period": "IS only (2019-05-06 through 2023-12-29)",
        "candidates": rows,
        "chosen_k": chosen["k"],
        "chosen_M": chosen["M"],
        "chosen_adj": adj,
        "chosen_r_5m_F618": chosen["r"],
        "decision_reason": reason,
        "adjacency_reason": adj_reason,
        "chosen_detail": chosen,
    }
    (ROOT / "CALIBRATION_ZONES_FIB.json").write_text(json.dumps(out, indent=1, default=str))
    write_md(out)
    print("CHOSEN", {"k": chosen["k"], "M": chosen["M"], "adj": adj, "r": chosen["r"], "reason": reason, "adj_reason": adj_reason}, flush=True)
    assert "databento" not in sys.modules
    print("CONFIRMED: databento was never imported. $0 new spend.", flush=True)


def decide(rows):
    by_id = {r["id"]: r for r in rows}
    c1 = by_id[1]
    r = c1["r"]
    if 2.0 <= r <= 8.0:
        return c1, f"candidate 1 (k=2, M=1.5) is inside the 2–8 band (r={r})"
    if r < 2.0:
        pool = [x for x in rows if x["r"] >= 1.0]
        if pool:
            chosen = min(pool, key=lambda x: (abs(x["r"] - 3.0), x["id"]))
            return chosen, (
                f"candidate 1 r={r} < 2; chose candidate {chosen['id']} "
                f"(k={chosen['k']}, M={chosen['M']}) with r={chosen['r']} closest to 3.0 among r>=1"
            )
        chosen = max(rows, key=lambda x: (x["r"], -x["id"]))
        return chosen, (
            f"candidate 1 r={r} < 2 and every candidate has r<1; "
            f"chose candidate {chosen['id']} with largest r={chosen['r']}"
        )
    # r > 8
    pool = [x for x in rows if x["r"] >= 2.0]
    # "tighter" is already represented by the candidate list; pick r closest to 5 among r>=2
    if pool:
        # prefer tighter (higher k or M) among those with r>=2 closest to 5
        chosen = min(pool, key=lambda x: (abs(x["r"] - 5.0), -x["k"], -x["M"], x["id"]))
        return chosen, (
            f"candidate 1 r={r} > 8; chose candidate {chosen['id']} "
            f"(k={chosen['k']}, M={chosen['M']}) with r={chosen['r']} closest to 5.0 among r>=2"
        )
    chosen = min(rows, key=lambda x: (x["r"], x["id"]))
    return chosen, (
        f"candidate 1 r={r} > 8 and every candidate has r>8; "
        f"chose candidate {chosen['id']} with smallest r={chosen['r']}"
    )


def recount_gp(uni, chosen, adj):
    """Recount GP (and leave F618 counts as already measured; they do not depend on adj)."""
    k, M = chosen["k"], chosen["M"]
    print(f"recounting GP at adj={adj} for chosen k={k} M={M}", flush=True)
    new_cells = {k_: dict(v) for k_, v in chosen["cells"].items()}
    for inst in ("MES", "MNQ"):
        for tf in ("5m", "15m"):
            pack = uni[inst]["tf"][tf]
            n_gp = n_sess = 0
            for dt in pack["is_dates"]:
                day = pack["days_sig"].get(dt)
                day1 = uni[inst]["days_1m"].get(dt)
                if day is None or day1 is None or not len(day) or not len(day1):
                    continue
                n_sess += 1
                imps = F.find_impulses_day(day, tf, k, M, adj)
                n_gp += count_touches(day1, F.arm_setups(imps, "GP"))
            new_cells[f"{inst}_{tf}"]["touch_GP"] = n_gp
            new_cells[f"{inst}_{tf}"]["wk_GP"] = round(weekly_rate(n_gp, n_sess), 3)
            new_cells[f"{inst}_{tf}"]["adj_used_for_gp"] = adj
            print("  GP", inst, tf, new_cells[f"{inst}_{tf}"]["wk_GP"], "touches", n_gp, flush=True)
    chosen = dict(chosen)
    chosen["cells"] = new_cells
    chosen["adj"] = adj
    chosen["r_gp"] = round((new_cells["MES_5m"]["wk_GP"] + new_cells["MNQ_5m"]["wk_GP"]) / 2.0, 3)
    return chosen


def write_md(out):
    lines = [
        "# IS-only frequency calibration — loose zones + Fibonacci",
        "",
        "Written after `PREREG_ADDENDUM_ZONES_FIB.md` was hashed and before any official or exploratory trial P&L was computed.",
        f"Prereg sha256: `{out['prereg_sha256']}` (verified unchanged).",
        f"Period: {out['period']}. OOS data were not used, even for counts.",
        "This note reports setup and first-touch counts only. No win rate, average win or loss, net P&L, or profit factor was computed during calibration.",
        "Cached processed bars only. Databento was not imported. New spend: $0.",
        "",
        "## Candidates (adjacency 0.25 × ATR unless noted)",
        "",
        "Weekly rates are first touches / (IS sessions / 5). `r` is the mean of MES 5-minute and MNQ 5-minute F618 weekly first-touch rates.",
        "",
        "| ID | k | M | r (5m F618) | r GP (5m) | r F618 (15m) | MES 5m F618 wk / n | MNQ 5m F618 wk / n | MES 15m F618 wk / n | MNQ 15m F618 wk / n |",
        "|---|---|---|---|---|---|---|---|---|---|",
    ]
    for r in out["candidates"]:
        c = r["cells"]
        lines.append(
            f"| {r['id']} | {r['k']} | {r['M']} | {r['r']} | {r['r_gp']} | {r['r_15m']} | "
            f"{c['MES_5m']['wk_F618']} / {c['MES_5m']['touch_F618']} | "
            f"{c['MNQ_5m']['wk_F618']} / {c['MNQ_5m']['touch_F618']} | "
            f"{c['MES_15m']['wk_F618']} / {c['MES_15m']['touch_F618']} | "
            f"{c['MNQ_15m']['wk_F618']} / {c['MNQ_15m']['touch_F618']} |"
        )
    lines += [
        "",
        "## Choice",
        "",
        f"- Chosen fractal half-width `k` = **{out['chosen_k']}**",
        f"- Chosen impulse multiple `M` = **{out['chosen_M']}**",
        f"- Chosen adjacency = **{out['chosen_adj']} × ATR**",
        f"- 5-minute mean F618 weekly first-touch rate `r` = {out['chosen_r_5m_F618']}",
        f"- Decision rule: {out['decision_reason']}",
        f"- Adjacency rule: {out['adjacency_reason']}",
        "",
        "The same `(k, M, adjacency)` is used for both symbols and both timeframes, as preregistered.",
        "Official trials may now be computed with these frozen structural values. They may not be changed after official IS P&L is viewed.",
        "",
        "## Full cell counts for the chosen candidate",
        "",
    ]
    ch = out["chosen_detail"]["cells"]
    lines.append("| Cell | Sessions | Impulses | F50 touches (wk) | F618 touches (wk) | GP touches (wk) |")
    lines.append("|---|---|---|---|---|---|")
    for key in ("MES_5m", "MNQ_5m", "MES_15m", "MNQ_15m"):
        c = ch[key]
        lines.append(
            f"| {key} | {c['sessions']} | {c['impulses']} | "
            f"{c['touch_F50']} ({c['wk_F50']}) | {c['touch_F618']} ({c['wk_F618']}) | "
            f"{c['touch_GP']} ({c['wk_GP']}) |"
        )
    lines.append("")
    (ROOT / "CALIBRATION_ZONES_FIB.md").write_text("\n".join(lines))
    print("wrote CALIBRATION_ZONES_FIB.md", flush=True)


if __name__ == "__main__":
    main()
