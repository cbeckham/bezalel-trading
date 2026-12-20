#!/usr/bin/env python3
"""Driver: run the frozen grid, write results, charts, ledger, and REPORT.md."""
from __future__ import annotations

import json
import sys
import time
import hashlib
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path("hmm-spy-2026-11-30")
sys.path.insert(0, str(ROOT / "code"))

from backtest import (
    BASE_SEED,
    HMMConfig,
    PRIMARY_SLIP,
    STRESS_SLIP,
    metrics,
    month_end_mask,
    percentile_of,
    random_baseline,
    simulate_buy_hold,
    simulate_next_close,
    simulate_next_open,
    simulate_sma200_monthly,
    walk_forward_hmm,
)

PROC = ROOT / "data" / "processed"
RESULTS = ROOT / "results"
CHARTS = ROOT / "charts"
RESULTS.mkdir(exist_ok=True)
CHARTS.mkdir(exist_ok=True)

START_CASH = 8100.0
OOS_START = pd.Timestamp("2017-01-01")
IS_END = pd.Timestamp("2016-12-31")

# Unique walk-forward jobs (shared by cost/fill variants)
WF_JOBS = {
    "P": HMMConfig("P", 2, False, "expanding", "monthly", "next_close", PRIMARY_SLIP),
    "C": HMMConfig("C", 3, False, "expanding", "monthly", "next_close", PRIMARY_SLIP),
    "S1": HMMConfig("S1", 2, True, "expanding", "monthly", "next_close", PRIMARY_SLIP),
    "S2": HMMConfig("S2", 3, True, "expanding", "monthly", "next_close", PRIMARY_SLIP),
    "S3": HMMConfig("S3", 2, False, "expanding", "quarterly", "next_close", PRIMARY_SLIP),
    "S4": HMMConfig("S4", 3, False, "expanding", "quarterly", "next_close", PRIMARY_SLIP),
    "S5": HMMConfig("S5", 2, False, "expanding", "weekly", "next_close", PRIMARY_SLIP),
    "S6": HMMConfig("S6", 2, False, "rolling10y", "monthly", "next_close", PRIMARY_SLIP),
    "S7": HMMConfig("S7", 3, False, "rolling10y", "monthly", "next_close", PRIMARY_SLIP),
}

# How each reported cell is simulated
CELLS = [
    ("P", "P", "next_close", PRIMARY_SLIP),
    ("C", "C", "next_close", PRIMARY_SLIP),
    ("S1", "S1", "next_close", PRIMARY_SLIP),
    ("S2", "S2", "next_close", PRIMARY_SLIP),
    ("S3", "S3", "next_close", PRIMARY_SLIP),
    ("S4", "S4", "next_close", PRIMARY_SLIP),
    ("S5", "S5", "next_close", PRIMARY_SLIP),
    ("S6", "S6", "next_close", PRIMARY_SLIP),
    ("S7", "S7", "next_close", PRIMARY_SLIP),
    ("S8", "P", "next_close", STRESS_SLIP),
    ("S9", "C", "next_close", STRESS_SLIP),
    ("S10", "P", "next_open", PRIMARY_SLIP),
]

PERIOD_BOUNDS = {
    "2000-02": ("2000-01-01", "2002-12-31"),
    "2008-09": ("2008-01-01", "2009-12-31"),
    "2020": ("2020-01-01", "2020-12-31"),
    "2022": ("2022-01-01", "2022-12-31"),
}


def jdefault(o):
    if isinstance(o, (np.floating,)):
        return float(o) if np.isfinite(o) else None
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, np.ndarray):
        return o.tolist()
    if isinstance(o, pd.Timestamp):
        return str(o.date())
    return str(o)


def window_metrics(dates, strat_ret, cash_ret, pos, switched, start, end):
    di = pd.DatetimeIndex(pd.to_datetime(dates))
    m = (di >= pd.Timestamp(start)) & (di <= pd.Timestamp(end))
    # only days with a defined strategy return
    return metrics(strat_ret[m], cash_ret[m], pos[m] if pos is not None else None, switched[m] if switched is not None else None)


def all_windows(dates, strat_ret, cash_ret, pos, switched, common_start, common_end):
    out = {
        "full": window_metrics(dates, strat_ret, cash_ret, pos, switched, common_start, common_end),
        "IS": window_metrics(dates, strat_ret, cash_ret, pos, switched, common_start, IS_END),
        "OOS": window_metrics(dates, strat_ret, cash_ret, pos, switched, OOS_START, common_end),
    }
    for name, (a, b) in PERIOD_BOUNDS.items():
        out[name] = window_metrics(dates, strat_ret, cash_ret, pos, switched, a, b)
    return out


def fmt_pct(x, d=2):
    if x is None or not np.isfinite(x):
        return "NA"
    return f"{100.0 * x:.{d}f}%"


def fmt_num(x, d=2):
    if x is None or not np.isfinite(x):
        return "NA"
    return f"{x:.{d}f}"


def main():
    t_all = time.time()
    panel = pd.read_pickle(PROC / "spy_panel.pkl")
    # ensure DatetimeIndex
    panel.index = pd.to_datetime(panel.index)
    dates = panel.index
    simple = panel["simple_ret"].to_numpy(dtype=float)
    cash = panel["cash_ret"].to_numpy(dtype=float)
    adj = panel["adj_close"].to_numpy(dtype=float)
    adj_open = panel["adj_open"].to_numpy(dtype=float)
    close = panel["close"].to_numpy(dtype=float)

    wf_cache_dir = RESULTS / "walkforward"
    wf_cache_dir.mkdir(exist_ok=True)

    walk = {}
    for name, cfg in WF_JOBS.items():
        cache = wf_cache_dir / f"{name}.npz"
        log_path = wf_cache_dir / f"{name}_refits.json"
        if cache.exists() and log_path.exists():
            z = np.load(cache, allow_pickle=False)
            rec = {
                "signal": z["signal"],
                "state": z["state"],
                "investable_id": z["investable_id"],
                "p_inv": z["p_inv"],
                "first_refit_idx": int(z["first_refit_idx"]) if z["first_refit_idx"].shape == () and int(z["first_refit_idx"]) >= 0 else None,
                "n_refits": int(z["n_refits"]),
                "refit_log": json.loads(log_path.read_text()),
            }
            print(f"[cache] {name} first_refit={rec['first_refit_idx']} n_refits={rec['n_refits']}")
            walk[name] = rec
            continue
        print(f"[run] walk-forward {name}: {cfg}", flush=True)
        t0 = time.time()
        rec = walk_forward_hmm(panel, cfg, n_jobs=8)
        elapsed = time.time() - t0
        rec["elapsed_sec"] = elapsed
        print(
            f"  done in {elapsed:.1f}s  first_refit_idx={rec['first_refit_idx']} "
            f"n_refits={rec['n_refits']}",
            flush=True,
        )
        np.savez(
            cache,
            signal=rec["signal"],
            state=rec["state"],
            investable_id=rec["investable_id"],
            p_inv=rec["p_inv"],
            first_refit_idx=-1 if rec["first_refit_idx"] is None else rec["first_refit_idx"],
            n_refits=rec["n_refits"],
        )
        log_path.write_text(json.dumps(rec["refit_log"], indent=1, default=jdefault))
        walk[name] = rec

    # Primary common window: first fill of P through last date
    p_first_refit = walk["P"]["first_refit_idx"]
    if p_first_refit is None:
        raise SystemExit("Primary HMM never produced a valid refit")
    p_first_fill = p_first_refit + 1
    common_start = dates[p_first_fill]
    common_end = dates[-1]
    print(f"Common window: {common_start.date()} -> {common_end.date()} (first fill of P)")
    if common_start > pd.Timestamp("1999-12-31"):
        print("WARNING: common start after 1999-12-31; split rule contingency may apply")
        # Frozen rule: still use 2016-12-31 / 2017-01-01 if >= 8y remain in OOS
        oos_years = (common_end - OOS_START).days / 365.25
        if oos_years < 8:
            raise SystemExit("Need to apply split contingency before metrics — inspect and record first")

    # Simulate all cells
    sims = {}
    for cell, wf_name, fill, slip in CELLS:
        rec = walk[wf_name]
        if fill == "next_close":
            sim = simulate_next_close(rec["signal"], rec["first_refit_idx"], simple, cash, slip)
        else:
            sim = simulate_next_open(
                rec["signal"], rec["first_refit_idx"], adj, adj_open, cash, slip
            )
        sims[cell] = sim
        print(
            f"[sim] {cell} first_fill={sim['first_fill_idx']} "
            f"switches={int(sim['switched'][p_first_fill:].sum())}"
        )

    # Benchmarks on the primary common window (computed over full history, sliced later)
    bh_rets_full = np.full(len(dates), np.nan)
    # B&H only defined in common window for official metrics; still build a full series
    bh = simulate_buy_hold(simple, p_first_fill, len(dates) - 1, PRIMARY_SLIP)
    bh_rets_full[p_first_fill:] = bh["strat_ret"]
    bh_pos = np.zeros(len(dates), dtype=np.int8)
    bh_pos[p_first_fill:] = 1
    bh_sw = np.zeros(len(dates), dtype=np.int8)
    bh_sw[p_first_fill] = 1
    bh_eq = np.ones(len(dates))
    bh_eq[p_first_fill:] = bh["equity"]
    if p_first_fill > 0:
        # leave pre-window at 1 (not used)
        pass
    sims["BH"] = {"pos": bh_pos, "strat_ret": bh_rets_full, "switched": bh_sw, "equity": bh_eq, "first_fill_idx": p_first_fill}

    sma = simulate_sma200_monthly(adj, dates, simple, cash, PRIMARY_SLIP)
    sims["SMA200"] = sma
    sma6 = simulate_sma200_monthly(adj, dates, simple, cash, STRESS_SLIP)
    sims["SMA200_6bp"] = sma6

    # Metrics
    report_names = ["P", "C", "S1", "S2", "S3", "S4", "S5", "S6", "S7", "S8", "S9", "S10", "BH", "SMA200", "SMA200_6bp"]
    all_metrics = {}
    for name in report_names:
        sim = sims[name]
        all_metrics[name] = all_windows(
            dates, sim["strat_ret"], cash, sim["pos"], sim["switched"], common_start, common_end
        )
        # also a same-window first-fill if later than primary (sensitivities)
        if name in WF_JOBS or name in ("S8", "S9", "S10"):
            ff = sim["first_fill_idx"]
            if ff is not None and ff != p_first_fill:
                all_metrics[name]["native_full"] = window_metrics(
                    dates, sim["strat_ret"], cash, sim["pos"], sim["switched"], dates[ff], common_end
                )

    (RESULTS / "metrics.json").write_text(json.dumps(all_metrics, indent=2, default=jdefault))

    # Yearly table for official four
    years = sorted(set(dates[p_first_fill:].year))
    yearly = {}
    for name in ("P", "C", "SMA200", "BH"):
        yearly[name] = {}
        sim = sims[name]
        for y in years:
            a, b = f"{y}-01-01", f"{y}-12-31"
            yearly[name][str(y)] = window_metrics(
                dates, sim["strat_ret"], cash, sim["pos"], sim["switched"], a, b
            )
    (RESULTS / "yearly.json").write_text(json.dumps(yearly, indent=2, default=jdefault))

    # Random baselines
    def window_slice(start, end):
        m = (dates >= pd.Timestamp(start)) & (dates <= pd.Timestamp(end))
        # drop days without strat ret
        m = m & np.isfinite(sims["P"]["strat_ret"])
        return m

    baselines = {}
    for label, start, end, stream, src in [
        ("P_full", common_start, common_end, 0, "P"),
        ("P_IS", common_start, IS_END, 1, "P"),
        ("P_OOS", OOS_START, common_end, 2, "P"),
        ("C_OOS", OOS_START, common_end, 3, "C"),
    ]:
        m = (dates >= pd.Timestamp(start)) & (dates <= pd.Timestamp(end)) & np.isfinite(sims[src]["strat_ret"])
        t0 = time.time()
        dist = random_baseline(
            sims[src]["pos"][m],
            simple[m],
            cash[m],
            PRIMARY_SLIP,
            n_paths=1000,
            seed=BASE_SEED,
            stream=stream,
        )
        print(f"[random] {label} in {time.time()-t0:.1f}s")
        met = all_metrics[src]["full" if label.endswith("full") else label.split("_")[1]]
        # map IS/OOS/full
        key = "full" if label.endswith("full") else ("IS" if label.endswith("IS") else "OOS")
        met = all_metrics[src][key]
        baselines[label] = {
            "sharpe_pct": percentile_of(met["sharpe"], dist["sharpe"], True),
            "cagr_pct": percentile_of(met["cagr"], dist["cagr"], True),
            "max_dd_pct": percentile_of(met["max_dd"], dist["max_dd"], True),
            "random_sharpe_p25": float(np.nanpercentile(dist["sharpe"], 25)),
            "random_sharpe_p50": float(np.nanpercentile(dist["sharpe"], 50)),
            "random_sharpe_p75": float(np.nanpercentile(dist["sharpe"], 75)),
            "random_sharpe_p95": float(np.nanpercentile(dist["sharpe"], 95)),
            "random_cagr_p50": float(np.nanpercentile(dist["cagr"], 50)),
            "random_dd_p50": float(np.nanpercentile(dist["max_dd"], 50)),
            "strategy_sharpe": met["sharpe"],
            "strategy_cagr": met["cagr"],
            "strategy_max_dd": met["max_dd"],
        }
        # store dist summaries only (not 1000 full paths) plus raw arrays for audit
        np.savez(RESULTS / f"random_{label}.npz", **dist)
    (RESULTS / "random_baseline.json").write_text(json.dumps(baselines, indent=2, default=jdefault))

    # ---------------- Implementation audit ----------------
    # B&H one-liner
    adj_start = adj[p_first_fill - 1]  # close before first common day, start of first return
    adj_end = adj[-1]
    n_bh = int(np.isfinite(simple[p_first_fill:]).sum())
    gross = adj_end / adj_start
    oneliner_end = gross * (1.0 - PRIMARY_SLIP)
    oneliner_cagr = oneliner_end ** (252.0 / n_bh) - 1.0
    bh_end = all_metrics["BH"]["full"]["end_wealth"]
    bh_cagr = all_metrics["BH"]["full"]["cagr"]

    # dividends: latest few ex-dates, compare adj return vs (close_t + div)/close_{t-1}-1
    divs = pd.read_csv(PROC / "spy_dividends.csv", parse_dates=["date"])
    div_checks = []
    for _, row in divs.iterrows():
        dt = pd.Timestamp(row["date"])
        if dt not in dates:
            continue
        t = int(dates.get_loc(dt))
        if t == 0:
            continue
        adj_r = simple[t]
        raw_incl = (close[t] + float(row["amount"])) / close[t - 1] - 1.0
        raw_ex = close[t] / close[t - 1] - 1.0
        div_checks.append(
            {
                "date": str(dt.date()),
                "div": float(row["amount"]),
                "adj_simple_ret": float(adj_r) if np.isfinite(adj_r) else None,
                "raw_plus_div_ret": float(raw_incl),
                "raw_ex_div_ret": float(raw_ex),
                "adj_minus_rawplus": float(adj_r - raw_incl) if np.isfinite(adj_r) else None,
            }
        )
    # focus on a known recent date and a few others
    recent_div_audit = [d for d in div_checks if d["date"] >= "2020-01-01"]

    # splits
    split_note = "Yahoo events.splits is empty; no SPY split in this sample."

    # capital conservation
    cap = {}
    for name in ("P", "C", "SMA200", "BH"):
        eq = sims[name]["equity"][p_first_fill:]
        pos = sims[name]["pos"][p_first_fill:]
        cap[name] = {
            "min_equity": float(np.nanmin(eq)),
            "any_non_01_pos": bool(np.any((pos != 0) & (pos != 1))),
            "any_nonfinite_eq": bool(np.any(~np.isfinite(eq))),
        }

    # representative switches from P
    sw_idx = np.where(sims["P"]["switched"] == 1)[0]
    def describe_switch(t):
        return {
            "fill_date": str(dates[t].date()),
            "signal_date": str(dates[t - 1].date()) if t >= 1 else None,
            "new_pos": int(sims["P"]["pos"][t + 1]) if t + 1 < len(dates) else None,
            "pos_during_fill_day": int(sims["P"]["pos"][t]),
            "state_on_signal_day": int(walk["P"]["state"][t - 1]) if t >= 1 else None,
            "investable_on_signal_day": int(walk["P"]["investable_id"][t - 1]) if t >= 1 else None,
            "p_inv_on_signal_day": float(walk["P"]["p_inv"][t - 1]) if t >= 1 else None,
            "spy_ret_fill_day": float(simple[t]) if np.isfinite(simple[t]) else None,
            "strat_ret_fill_day": float(sims["P"]["strat_ret"][t]) if np.isfinite(sims["P"]["strat_ret"][t]) else None,
        }

    def pick_switch_in(start, end, prefer="any"):
        m = [i for i in sw_idx if dates[i] >= pd.Timestamp(start) and dates[i] <= pd.Timestamp(end)]
        return describe_switch(m[0]) if m else None

    switches_audit = {
        "n_switches_common": int(((dates >= common_start) & (dates <= common_end) & (sims["P"]["switched"] == 1)).sum()),
        "switch_2008_09": pick_switch_in("2008-01-01", "2009-12-31"),
        "switch_2020": pick_switch_in("2020-01-01", "2020-12-31"),
        "switch_OOS": pick_switch_in("2017-01-01", str(common_end.date())),
        "first_switch": describe_switch(sw_idx[0]) if len(sw_idx) else None,
        "last_switch": describe_switch(sw_idx[-1]) if len(sw_idx) else None,
    }

    audit = {
        "bh_oneliner_end": oneliner_end,
        "bh_sim_end": bh_end,
        "bh_end_rel_diff": (bh_end / oneliner_end - 1.0) if oneliner_end else None,
        "bh_oneliner_cagr": oneliner_cagr,
        "bh_sim_cagr": bh_cagr,
        "split_note": split_note,
        "n_dividend_events": int(len(divs)),
        "div_checks_recent": recent_div_audit[-8:],
        "max_abs_adj_minus_rawplus_all": float(np.nanmax(np.abs([d["adj_minus_rawplus"] or 0 for d in div_checks]))) if div_checks else None,
        "capital": cap,
        "switches": switches_audit,
        "primary_first_refit": str(dates[p_first_refit].date()),
        "primary_first_fill": str(dates[p_first_fill].date()),
        "common_start": str(common_start.date()),
        "common_end": str(common_end.date()),
        "n_common_days": n_bh,
    }
    (RESULTS / "audit.json").write_text(json.dumps(audit, indent=2, default=jdefault))
    print("BH one-liner vs sim end rel diff", audit["bh_end_rel_diff"])

    # ---------------- Gates ----------------
    p_oos = all_metrics["P"]["OOS"]
    sma_oos = all_metrics["SMA200"]["OOS"]
    bh_oos = all_metrics["BH"]["OOS"]
    p_oos_6 = all_metrics["S8"]["OOS"]
    a1 = p_oos["sharpe"] > sma_oos["sharpe"]
    a2 = p_oos["max_dd"] >= sma_oos["max_dd"] - 0.01  # signed: HMM not worse than SMA by more than 1 pp
    a3 = p_oos["cagr"] >= sma_oos["cagr"] - 0.005
    gate_a = bool(a1 and a2 and a3)
    sharpe_pct_oos = baselines["P_OOS"]["sharpe_pct"]
    gate_b = bool(np.isfinite(sharpe_pct_oos) and sharpe_pct_oos >= 75.0)
    c1_a1 = p_oos_6["sharpe"] > sma_oos["sharpe"]
    c1_a2 = p_oos_6["max_dd"] >= sma_oos["max_dd"] - 0.01
    gate_c1 = bool(c1_a1 and c1_a2)
    sset = ["C", "S1", "S3", "S5", "S6"]
    sset_pass = {k: bool(all_metrics[k]["OOS"]["sharpe"] >= sma_oos["sharpe"]) for k in sset}
    gate_c2 = sum(sset_pass.values()) >= 3
    gate_c = bool(gate_c1 and gate_c2)
    cagr_edge = p_oos["cagr"] - sma_oos["cagr"]
    dd_edge = p_oos["max_dd"] - sma_oos["max_dd"]  # positive if HMM DD is better (less negative)
    gate_d = bool((cagr_edge >= 0.005) or (dd_edge >= 0.05 and cagr_edge >= -0.005))
    if not (gate_a and gate_b and gate_c):
        verdict = "REJECT"
        standard = "REJECT"
    elif not gate_d:
        verdict = "NEEDS MORE"
        standard = "RESEARCH ONLY"
    else:
        verdict = "ADOPT"
        standard = "PAPER CANDIDATE"

    gates = {
        "A1_sharpe_gt": a1,
        "A2_dd": a2,
        "A3_cagr": a3,
        "GateA": gate_a,
        "B_sharpe_percentile_OOS": sharpe_pct_oos,
        "GateB": gate_b,
        "C1_6bp_A1": c1_a1,
        "C1_6bp_A2": c1_a2,
        "GateC1": gate_c1,
        "C2_cells": sset_pass,
        "C2_n_pass": int(sum(sset_pass.values())),
        "GateC2": gate_c2,
        "GateC": gate_c,
        "D_cagr_edge": cagr_edge,
        "D_dd_edge": dd_edge,
        "GateD": gate_d,
        "verdict": verdict,
        "standard_verdict": standard,
        "p_oos": p_oos,
        "sma_oos": sma_oos,
        "bh_oos": bh_oos,
        "p_oos_6bp": p_oos_6,
        "sma_oos_6bp": all_metrics["SMA200_6bp"]["OOS"],
    }
    (RESULTS / "gates.json").write_text(json.dumps(gates, indent=2, default=jdefault))
    print("VERDICT", verdict, standard)

    # ---------------- Charts ----------------
    def equity_from(start, end, strat_ret):
        m = (dates >= pd.Timestamp(start)) & (dates <= pd.Timestamp(end)) & np.isfinite(strat_ret)
        eq = np.cumprod(1.0 + strat_ret[m])
        return dates[m], eq

    fig, ax = plt.subplots(figsize=(11, 6))
    for name, label, color in [
        ("BH", "Buy-and-hold SPY", "#1f77b4"),
        ("SMA200", "Monthly 200-day rule", "#ff7f0e"),
        ("P", "HMM 2-state (primary)", "#2ca02c"),
        ("C", "HMM 3-state", "#d62728"),
    ]:
        x, y = equity_from(common_start, common_end, sims[name]["strat_ret"])
        ax.plot(x, y, label=label, color=color, lw=1.3)
    ax.axvline(OOS_START, color="gray", ls="--", lw=1, label="OOS start 2017-01-01")
    ax.set_yscale("log")
    ax.set_title(f"Growth of $1, after 3 bp costs, {common_start.date()} to {common_end.date()}")
    ax.set_ylabel("Equity (log scale)")
    ax.legend(loc="upper left")
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(CHARTS / "equity_full.png", dpi=140)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(11, 6))
    for name, label, color in [
        ("BH", "Buy-and-hold SPY", "#1f77b4"),
        ("SMA200", "Monthly 200-day rule", "#ff7f0e"),
        ("P", "HMM 2-state (primary)", "#2ca02c"),
        ("C", "HMM 3-state", "#d62728"),
    ]:
        x, y = equity_from(OOS_START, common_end, sims[name]["strat_ret"])
        ax.plot(x, y, label=label, color=color, lw=1.3)
    ax.set_yscale("log")
    ax.set_title(f"Out-of-sample growth of $1, after 3 bp costs, 2017-01-01 to {common_end.date()}")
    ax.set_ylabel("Equity (log scale)")
    ax.legend(loc="upper left")
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(CHARTS / "equity_oos.png", dpi=140)
    plt.close(fig)

    # Drawdown comparison OOS
    fig, ax = plt.subplots(figsize=(11, 5))
    for name, label, color in [
        ("BH", "Buy-and-hold", "#1f77b4"),
        ("SMA200", "200-day", "#ff7f0e"),
        ("P", "HMM 2-state", "#2ca02c"),
    ]:
        x, y = equity_from(OOS_START, common_end, sims[name]["strat_ret"])
        dd = y / np.maximum.accumulate(y) - 1.0
        ax.plot(x, 100 * dd, label=label, color=color, lw=1.2)
    ax.set_title("Out-of-sample drawdowns (%)")
    ax.set_ylabel("Drawdown")
    ax.legend(loc="lower left")
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(CHARTS / "drawdown_oos.png", dpi=140)
    plt.close(fig)

    # Save daily series for the official four
    daily = pd.DataFrame(
        {
            "date": dates,
            "spy_simple_ret": simple,
            "cash_ret": cash,
            "spy_adj_close": adj,
            "hmm2_signal": walk["P"]["signal"],
            "hmm2_state": walk["P"]["state"],
            "hmm2_pos": sims["P"]["pos"],
            "hmm2_ret": sims["P"]["strat_ret"],
            "hmm3_pos": sims["C"]["pos"],
            "hmm3_ret": sims["C"]["strat_ret"],
            "sma200_pos": sims["SMA200"]["pos"],
            "sma200_ret": sims["SMA200"]["strat_ret"],
            "bh_ret": sims["BH"]["strat_ret"],
        }
    )
    daily.to_csv(RESULTS / "daily_series.csv", index=False)

    meta = {
        "finished_at_local": datetime.now().astimezone().strftime("%Y-%m-%d %H:%M:%S %Z"),
        "elapsed_sec": time.time() - t_all,
        "common_start": str(common_start.date()),
        "common_end": str(common_end.date()),
        "verdict": verdict,
        "prereg_sha256": Path(ROOT / "PREREGISTRATION.sha256").read_text().split()[0],
    }
    (RESULTS / "run_meta.json").write_text(json.dumps(meta, indent=2, default=jdefault))
    print("Done in", f"{meta['elapsed_sec']:.1f}s", "verdict", verdict)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
