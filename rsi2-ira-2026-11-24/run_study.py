#!/usr/bin/env python3
"""Run the preregistered RSI(2) tax-advantaged IRA study and write artifacts. Research only."""

from __future__ import annotations

import json
import math
from dataclasses import asdict
from datetime import date
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import numpy as np
import pandas as pd

from backtest import (
    CHARTS,
    DATA,
    PREREG_SHA256,
    ROOT,
    START_CAPITAL,
    add_indicators,
    build_clean_frames,
    corroborate,
    independent_bh_cagr,
    metrics_to_row,
    run_buy_and_hold,
    run_monthly_200,
    run_rsi2,
    sha256_file,
    slice_run,
    window_bounds,
)

OUT = ROOT


def eval_all(path, trades, bounds, label):
    rows = []
    for w, (a, b) in bounds.items():
        rows.append(slice_run(path, trades, w, a, b, label))
    return rows


def decision(metrics_index):
    """Apply frozen gates A–D. metrics_index keyed by (label, window)."""

    def m(label, window):
        return metrics_index[(label, window)]

    primary = "RSI2_p10_sma5_close_2bp"
    m200 = "MONTHLY_200"
    bh = "BH"
    p_oos = m(primary, "oos")
    m_oos = m(m200, "oos")
    b_oos = m(bh, "oos")
    p_l5 = m(primary, "last5")
    m_l5 = m(m200, "last5")

    gate_a = {
        "cagr_edge_vs_m200_pp": (p_oos.cagr - m_oos.cagr) * 100 if p_oos.cagr is not None else None,
        "cagr_pass": p_oos.cagr is not None and m_oos.cagr is not None and (p_oos.cagr - m_oos.cagr) >= 0.005,
        "sharpe_pass": p_oos.sharpe is not None and m_oos.sharpe is not None and p_oos.sharpe >= m_oos.sharpe,
        "last5_sharpe_pass": p_l5.sharpe is not None and m_l5.sharpe is not None and p_l5.sharpe >= m_l5.sharpe,
    }
    gate_a["pass"] = gate_a["cagr_pass"] and gate_a["sharpe_pass"] and gate_a["last5_sharpe_pass"]

    gate_b = {
        "sharpe_pass": p_oos.sharpe is not None and b_oos.sharpe is not None and p_oos.sharpe >= b_oos.sharpe,
        "dd_pass": p_oos.max_dd is not None and b_oos.max_dd is not None and p_oos.max_dd >= (b_oos.max_dd - 0.05),
        # max_dd is negative; "no worse than BH + 5pp" means p.max_dd >= b.max_dd - 0.05
        # e.g. BH -40%, allowed down to -45%.
        "dd_gap_pp": (p_oos.max_dd - b_oos.max_dd) * 100 if p_oos.max_dd is not None else None,
    }
    gate_b["pass"] = gate_b["sharpe_pass"] and gate_b["dd_pass"]

    # Gate C: 2 of 3 thresholds with main exit beat BH Sharpe OOS; 4bp primary CAGR >= m200 2bp CAGR
    thresh_ok = 0
    thresh_detail = {}
    for thr in (5, 10, 15):
        lab = f"RSI2_p{thr}_sma5_close_2bp"
        sh = m(lab, "oos").sharpe
        ok = sh is not None and b_oos.sharpe is not None and sh >= b_oos.sharpe
        thresh_detail[thr] = {"oos_sharpe": sh, "pass": ok}
        if ok:
            thresh_ok += 1
    p4 = m("RSI2_p10_sma5_close_4bp", "oos")
    cost_pass = p4.cagr is not None and m_oos.cagr is not None and p4.cagr >= m_oos.cagr
    gate_c = {
        "thresholds_passing": thresh_ok,
        "threshold_detail": thresh_detail,
        "threshold_pass": thresh_ok >= 2,
        "cost_stress_cagr": p4.cagr,
        "cost_stress_pass": cost_pass,
    }
    gate_c["pass"] = gate_c["threshold_pass"] and gate_c["cost_stress_pass"]

    better_cagr = max(b_oos.cagr, m_oos.cagr)
    adv = p_oos.cagr - better_cagr
    dollar = START_CAPITAL * adv
    gate_d = {
        "better_benchmark_cagr": better_cagr,
        "cagr_advantage_vs_better": adv,
        "dollar_edge_approx_annual": dollar,
        "pass": adv >= 0.01 and dollar >= 150.0,
    }

    if not (gate_a["pass"] and gate_b["pass"] and gate_c["pass"]):
        verdict = "REJECT"
    elif not gate_d["pass"]:
        verdict = "NOT WORTH IT"
    else:
        verdict = "PAPER CANDIDATE"

    return {
        "verdict": verdict,
        "gate_a": gate_a,
        "gate_b": gate_b,
        "gate_c": gate_c,
        "gate_d": gate_d,
    }


def plot_equity(paths: dict, bounds, out_png: Path):
    """Two-panel equity chart: full history (log) and OOS (log), $8,100 start."""
    fig, axes = plt.subplots(2, 1, figsize=(11.5, 8.2), sharex=False)
    colors = {
        "BH": "#1f4e79",
        "MONTHLY_200": "#7a7a7a",
        "RSI2_p10_sma5_close_2bp": "#c0392b",
    }
    labels = {
        "BH": "SPY buy-and-hold",
        "MONTHLY_200": "Monthly 200-day filter (baseline monthly 200-day rule)",
        "RSI2_p10_sma5_close_2bp": "RSI(2)<10, exit SMA5 (primary)",
    }
    oos_start, oos_end = bounds["oos"]

    def _draw(ax, window_start, window_end, title):
        for key in ("BH", "MONTHLY_200", "RSI2_p10_sma5_close_2bp"):
            df = paths[key].copy()
            d = pd.to_datetime(df["date"])
            mask = (d.dt.date >= window_start) & (d.dt.date <= window_end)
            sub = df.loc[mask].copy()
            # Restart $8,100 at window start
            eq = START_CAPITAL * (1.0 + sub["ret"]).cumprod()
            ax.plot(pd.to_datetime(sub["date"]), eq, color=colors[key], lw=1.6, label=labels[key])
        ax.set_yscale("log")
        ax.set_title(title, loc="left", fontsize=11, pad=8)
        ax.set_ylabel("Growth of $8,100 (log)")
        ax.grid(True, which="both", ls="--", alpha=0.35)
        ax.legend(loc="upper left", frameon=False, fontsize=8.5)
        ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)

    full_start, full_end = bounds["full"]
    _draw(axes[0], full_start, full_end, "Full common window (in-sample through 2012, out-of-sample from 2013)")
    # Vertical line at OOS start
    axes[0].axvline(pd.Timestamp("2013-01-01"), color="#333333", ls=":", lw=1.0)
    axes[0].annotate(
        "OOS starts 2013",
        xy=(pd.Timestamp("2013-01-01"), axes[0].get_ylim()[0]),
        xytext=(8, 12),
        textcoords="offset points",
        fontsize=8,
        color="#333333",
    )
    _draw(axes[1], oos_start, oos_end, "Out-of-sample only (2013 through last close) — decision window")
    axes[1].set_xlabel("")
    fig.suptitle("Connors RSI(2) on SPY, tax-advantaged assumption (no taxes), 2 bp/side", fontsize=13, y=0.995)
    fig.tight_layout(rect=[0, 0.01, 1, 0.98])
    fig.savefig(out_png, dpi=150)
    plt.close(fig)


def main():
    prereg = ROOT / "PREREGISTRATION.md"
    actual = sha256_file(prereg)
    if actual != PREREG_SHA256:
        raise SystemExit(f"Preregistration hash mismatch: {actual} != {PREREG_SHA256}")

    spy, notes, valid, raw_valid = build_clean_frames()
    DATA.mkdir(exist_ok=True)
    CHARTS.mkdir(exist_ok=True)
    valid.to_csv(DATA / "spy_clean_primary.csv", index=False)
    spy.to_csv(DATA / "spy_full_unfiltered.csv", index=False)

    cor = corroborate(spy)
    indep = independent_bh_cagr(valid)

    bounds = window_bounds(valid["date"])

    configs = []
    # Benchmarks
    configs.append(("BH", lambda: run_buy_and_hold(valid, 2.0)))
    configs.append(("MONTHLY_200", lambda: run_monthly_200(valid, 2.0)))
    # Primary
    configs.append(
        (
            "RSI2_p10_sma5_close_2bp",
            lambda: run_rsi2(valid, 10.0, "sma5", "close", 2.0, False),
        )
    )
    # Sensitivity grid: thresholds 5/10/15 × exits sma5/rsi70 (10/sma5 already run)
    for thr in (5, 10, 15):
        for ex in ("sma5", "rsi70"):
            lab = f"RSI2_p{thr}_{ex}_close_2bp"
            if lab == "RSI2_p10_sma5_close_2bp":
                continue
            configs.append(
                (lab, lambda t=thr, e=ex: run_rsi2(valid, t, e, "close", 2.0, False))
            )
    # Next-open and 2x cost on primary
    configs.append(
        (
            "RSI2_p10_sma5_nextopen_2bp",
            lambda: run_rsi2(valid, 10.0, "sma5", "next_open", 2.0, False),
        )
    )
    configs.append(
        (
            "RSI2_p10_sma5_close_4bp",
            lambda: run_rsi2(valid, 10.0, "sma5", "close", 4.0, False),
        )
    )
    # Raw-close signals, adj returns, primary params
    configs.append(
        (
            "RSI2_p10_sma5_close_2bp_rawsignals",
            lambda: run_rsi2(raw_valid, 10.0, "sma5", "close", 2.0, False),
        )
    )
    # Optional combo
    configs.append(
        (
            "COMBO_monthly_gate_rsi2",
            lambda: run_rsi2(valid, 10.0, "sma5", "close", 2.0, True),
        )
    )

    all_metrics = []
    paths = {}
    trade_log = {}
    trial_lines = []
    for lab, fn in configs:
        path, trades = fn()
        paths[lab] = path
        trade_log[lab] = trades
        rows = eval_all(path, trades, bounds, lab)
        all_metrics.extend(rows)
        # BH reconcile on full window
        if lab == "BH":
            full_m = [r for r in rows if r.window == "full"][0]
            trial_lines.append(
                {
                    "config": lab,
                    "kind": "benchmark",
                    "full_cagr": full_m.cagr,
                    "full_terminal": full_m.end_equity,
                    "independent_cagr": indep["cagr"],
                    "independent_terminal": indep["terminal_wealth_8100"],
                    "cagr_match": abs(full_m.cagr - indep["cagr"]) < 1e-14,
                    "terminal_match": abs(full_m.end_equity - indep["terminal_wealth_8100"]) < 1e-6,
                }
            )
        else:
            trial_lines.append(
                {
                    "config": lab,
                    "kind": "primary"
                    if lab == "RSI2_p10_sma5_close_2bp"
                    else ("benchmark" if lab == "MONTHLY_200" else "sensitivity"),
                    "n_trades_full": len(trades),
                }
            )

        # Save path and trades
        path.to_csv(DATA / f"path_{lab}.csv", index=False)
        if trades:
            pd.DataFrame([asdict(t) for t in trades]).to_csv(DATA / f"trades_{lab}.csv", index=False)

    metrics_df = pd.DataFrame([metrics_to_row(m) for m in all_metrics])
    metrics_df.to_csv(DATA / "metrics.csv", index=False)

    idx = {(m.label, m.window): m for m in all_metrics}
    gates = decision(idx)

    # Representative trades from primary for the audit
    prim_trades = trade_log["RSI2_p10_sma5_close_2bp"]
    prim_path = paths["RSI2_p10_sma5_close_2bp"]

    def pick_trade_near(year_prefix, prefer="first"):
        cands = [t for t in prim_trades if t.entry_date.startswith(year_prefix) or t.exit_date.startswith(year_prefix)]
        if not cands:
            cands = [t for t in prim_trades if t.entry_date[:4] == year_prefix[:4]]
        if not cands:
            return None
        return cands[0] if prefer == "first" else cands[-1]

    def trade_detail(t):
        if t is None:
            return None
        row_e = prim_path.loc[pd.to_datetime(prim_path["date"]).dt.date.astype(str) == t.entry_date].iloc[0]
        row_x = prim_path.loc[pd.to_datetime(prim_path["date"]).dt.date.astype(str) == t.exit_date].iloc[0]
        return {
            "entry_date": t.entry_date,
            "exit_date": t.exit_date,
            "entry_rsi2": float(row_e["rsi2"]),
            "entry_close": float(row_e["close_sig"]),
            "entry_sma200": float(row_e["sma200"]),
            "entry_sma5": float(row_e["sma5"]),
            "entry_close_gt_sma200": bool(row_e["close_sig"] > row_e["sma200"]),
            "entry_close_gt_sma5": bool(row_e["close_sig"] > row_e["sma5"]),
            "exit_rsi2": float(row_x["rsi2"]),
            "exit_close": float(row_x["close_sig"]),
            "exit_sma5": float(row_x["sma5"]),
            "exit_close_gt_sma5": bool(row_x["close_sig"] > row_x["sma5"]),
            "entry_px": t.entry_px,
            "exit_px": t.exit_px,
            "entry_eff": t.entry_eff,
            "exit_eff": t.exit_eff,
            "net_return": t.net_return,
            "reason_exit": t.reason_exit,
        }

    # 2008, 2020, last 5 years, plus first and worst
    worst = min(prim_trades, key=lambda t: t.net_return) if prim_trades else None
    audit_trades = {
        "first": trade_detail(prim_trades[0] if prim_trades else None),
        "y2008": trade_detail(pick_trade_near("2008")),
        "y2020": trade_detail(pick_trade_near("2020")),
        "last5": trade_detail(pick_trade_near("2024") or pick_trade_near("2023") or pick_trade_near("2025") or pick_trade_near("2022")),
        "worst": trade_detail(worst),
        "last": trade_detail(prim_trades[-1] if prim_trades else None),
    }

    plot_equity(paths, bounds, CHARTS / "equity_curve.png")

    manifest = {
        "preregistration_sha256_frozen": PREREG_SHA256,
        "preregistration_sha256_checked": actual,
        "download_timestamp_utc": (DATA / "DOWNLOAD_TIMESTAMP_UTC.txt").read_text().strip(),
        "yahoo_spy_sha256": sha256_file(DATA / "yahoo_SPY_chart.json"),
        "yahoo_irx_sha256": sha256_file(DATA / "yahoo_IRX_chart.json"),
        "yahoo_sgov_sha256": sha256_file(DATA / "yahoo_SGOV_chart.json"),
        "notes": notes,
        "common_window": {"start": str(bounds["full"][0]), "end": str(bounds["full"][1]), "n": int(len(valid))},
        "windows": {k: [str(a), str(b)] for k, (a, b) in bounds.items()},
        "corroboration": cor,
        "bh_independent_check": indep,
        "n_configs": len(configs),
    }
    (DATA / "DATA_MANIFEST.json").write_text(json.dumps(manifest, indent=2, default=str))
    (DATA / "gates.json").write_text(json.dumps(gates, indent=2, default=str))
    (DATA / "audit_trades.json").write_text(json.dumps(audit_trades, indent=2, default=str))
    (DATA / "trial_ledger.json").write_text(json.dumps(trial_lines, indent=2, default=str))

    # Pretty print summary to stdout
    print("PREREG HASH OK", actual)
    print("COMMON WINDOW", bounds["full"], "n", len(valid))
    print("BH independent match", trial_lines[0])
    print("CORROBORATION close max diff", cor["max_abs_close_diff"], "rel adj", cor["max_abs_rel_adj_diff"])
    print("EX-DIV", cor["ex_div_check"])
    print("SGOV vs IRX", cor["sgov_vs_irx"])
    print("\n==== METRICS ====")
    show = [
        "BH",
        "MONTHLY_200",
        "RSI2_p10_sma5_close_2bp",
        "RSI2_p10_sma5_nextopen_2bp",
        "RSI2_p10_sma5_close_4bp",
        "COMBO_monthly_gate_rsi2",
    ]
    cols = ["label", "window", "cagr", "max_dd", "sharpe", "pct_time_invested", "trades", "trades_per_year", "win_rate", "avg_win", "avg_loss", "worst_trade", "terminal_wealth_8100"]
    sub = metrics_df[metrics_df["label"].isin(show) & metrics_df["window"].isin(["full", "is", "oos", "last5"])][cols]
    pd.set_option("display.width", 220)
    pd.set_option("display.max_columns", 20)
    pd.set_option("display.float_format", lambda x: f"{x:0.4f}")
    print(sub.to_string(index=False))
    print("\n==== GRID OOS ====")
    grid = metrics_df[(metrics_df["window"] == "oos") & metrics_df["label"].str.startswith("RSI2")][
        cols
    ]
    print(grid.to_string(index=False))
    print("\n==== GATES ====")
    print(json.dumps(gates, indent=2, default=str))
    print("\n==== AUDIT TRADES ====")
    print(json.dumps(audit_trades, indent=2, default=str))
    print("WROTE", CHARTS / "equity_curve.png")


if __name__ == "__main__":
    main()
