"""Video 4 official + exploratory trials. Cached bars only. No Databento.

Run after Videos 1 and 2 have finished, or standalone once those IS/OOS files exist.
Promotion threshold is the combined N=46 value (0.05/46).
"""
from __future__ import annotations

import json
import sys
from datetime import datetime
from pathlib import Path

import pandas as pd

assert "databento" not in sys.modules, "Databento must not be imported"

import orb5ob_engine as E
import run_orb5fvg_families as R
from run_zones import COMM, bootstrap_pvalue, net_of

ROOT = R.ROOT
PROC = R.PROC
TRADES = R.TRADES
N46_SHA = R.N46_SHA
V4_SHA = R.V4_SHA
BONFERRONI = R.BONFERRONI


def load_tf(inst: str, tf: str) -> pd.DataFrame:
    if tf == "1m":
        return R.load_1m(inst)
    d = pd.read_parquet(PROC / f"{inst}_5m_rth.parquet")
    d.index = pd.DatetimeIndex(pd.to_datetime(d.index, utc=True)).tz_convert(R.TZ)
    d = d.sort_index()
    d["date"] = d.index.date
    return d


def run_one(cfg, data_sig, data_fill, period, slip_ticks=1):
    inst = cfg["inst"]
    sig = R.split_df(data_sig[inst], period)
    fill = R.split_df(data_fill[inst], period)
    tr = E.run_trial(sig, fill, cfg, slip_ticks=slip_ticks)
    days = sorted(set(sig.date))
    comm = R.COMM_STRESS if slip_ticks == 2 else R.COMM
    met, daily = R.metrics(tr if len(tr) else pd.DataFrame(), comm, days)
    return tr, met, daily, comm, days


def run_period(cfgs, data_sig, data_fill, period, prefix, exploratory=False):
    rows = []
    trades, dailies, days_map = {}, {}, {}
    for cfg in cfgs:
        tag = "EXPL " if exploratory else ""
        print(f"  {tag}{period} {cfg['id']}", flush=True)
        tr, met, daily, comm, days = run_one(cfg, data_sig, data_fill, period, 1)
        tr2, met2, _, _, _ = run_one(cfg, data_sig, data_fill, period, 2)
        path = TRADES / f"{period}_{cfg['id']}.csv"
        (tr if len(tr) else pd.DataFrame(columns=["date"])).to_csv(path, index=False)
        trades[cfg["id"]] = tr
        dailies[cfg["id"]] = daily
        days_map[cfg["id"]] = days
        long_m = R.direction_metrics(tr, comm, days, 1)
        short_m = R.direction_metrics(tr, comm, days, -1)
        rec = R.row_from(cfg["id"], met, met2)
        rec.update({
            "long_trades": long_m["trades"], "long_net_usd": long_m["net_usd"],
            "long_avg_trade": long_m["avg_trade"], "long_pf": long_m["pf"],
            "long_win_rate": long_m["win_rate"],
            "short_trades": short_m["trades"], "short_net_usd": short_m["net_usd"],
            "short_avg_trade": short_m["avg_trade"], "short_pf": short_m["pf"],
            "short_win_rate": short_m["win_rate"],
            "inst": cfg["inst"], "R": cfg.get("R", 2 if cfg.get("tgt")=="2R" else 3), "kind": cfg["kind"], "tgt": cfg.get("tgt"),
            "tf": cfg["tf"], "exploratory": exploratory,
        })
        rows.append(rec)
    df = pd.DataFrame(rows)
    suffix = "_exploratory" if exploratory else ""
    out = ROOT / f"results_{prefix}_{period}{suffix}.csv"
    df.to_csv(out, index=False)
    print(f"wrote {out}", flush=True)
    return df, trades, dailies, days_map


def audit(data_5m, data_1m, is_trades):
    lines = [
        "# Implementation audit samples — ORB5OB (Video 4), IS, before OOS",
        "",
        "All swing, sweep, and window choices are our assumptions.",
        "",
    ]
    picks = [
        ("ORB5OB_MES_5m_OB_SWING", 1, "primary 5m OB+FVG long"),
        ("ORB5OB_MES_5m_NOOB_SWING", None, "no-OB control"),
    ]
    for tid, want_dir, note in picks:
        tr = is_trades.get(tid)
        lines.append(f"## {tid} ({note})")
        if tr is None or len(tr) == 0:
            lines.append("No IS trades.")
            lines.append("")
            continue
        sub = tr[tr.dir == want_dir] if want_dir is not None else tr
        if len(sub) == 0:
            sub = tr
            lines.append(f"(no dir={want_dir} trade; using first of any direction)")
        row = sub.iloc[0]
        inst = "MES" if "MES" in tid else "MNQ"
        day = pd.Timestamp(row["date"]).date()
        bars = data_1m[inst][pd.Index(data_1m[inst].date) == day]
        lines.append(
            f"dir={row.dir} entry={row.entry} exit={row['exit']} pts={row.pts} "
            f"usd_gross_slip={row.usd_gross_slip} reason={row.reason} "
            f"entry_time={row.entry_time} exit_time={row.exit_time} stop={row.stop} target={row.target} "
            f"sweep_time={row.get('sweep_time')} break_time={row.get('break_time')} break_level={row.get('break_level')} sweep_ext={row.get('sweep_ext')}"
        )
        et = pd.Timestamp(row.entry_time)
        if et.tzinfo is None:
            et = et.tz_localize(R.TZ)
        else:
            et = et.tz_convert(R.TZ)
        window = bars[(bars.index >= et - pd.Timedelta(minutes=40)) & (bars.index <= et + pd.Timedelta(minutes=15))]
        if len(window):
            lines.append(window[["open", "high", "low", "close", "volume"]].to_string())
        # 5m context
        bars5 = data_5m[inst][pd.Index(data_5m[inst].date) == day]
        if len(bars5):
            lines.append("5-minute bars around the break:")
            bt = pd.Timestamp(row["break_time"]) if pd.notna(row.get("break_time", None)) else et
            if bt.tzinfo is None:
                bt = bt.tz_localize(R.TZ)
            w5 = bars5[(bars5.index >= bt - pd.Timedelta(minutes=60)) & (bars5.index <= bt + pd.Timedelta(minutes=20))]
            if len(w5):
                lines.append(w5[["open", "high", "low", "close", "volume"]].to_string())
        lines.append("")
    (ROOT / "AUDIT_SAMPLES_ORB5OB.md").write_text("\n".join(lines) + "\n")
    print("wrote AUDIT_SAMPLES_ORB5OB.md", flush=True)


def main():
    if "databento" in sys.modules:
        raise SystemExit("databento was imported; aborting")
    R.verify_prereg()
    print("loading bars...", flush=True)
    data_1m = {"MES": R.load_1m("MES"), "MNQ": R.load_1m("MNQ")}
    data_5m = {"MES": load_tf("MES", "5m"), "MNQ": load_tf("MNQ", "5m")}

    print("=== Video 4 IS ===", flush=True)
    is_rows, tr_is, d_is, days_is = run_period(E.TRIALS, data_5m, data_1m, "IS", "orb5ob")
    allowed = {c["id"] for c in E.TRIALS if c["kind"] not in ("NOOB",)}
    sel = R.select_primary(is_rows, allowed, "ORB5OB")
    (ROOT / "SELECTION_FROZEN_ORB5OB.json").write_text(json.dumps(sel, indent=2, default=str))
    print("froze", sel, flush=True)
    audit(data_5m, data_1m, tr_is)

    print("=== Video 4 exploratory 1m IS (cannot pass) ===", flush=True)
    run_period(E.EXPLORATORY, data_1m, data_1m, "IS", "orb5ob", exploratory=True)

    print("=== Video 4 OOS ===", flush=True)
    oos_part, tr_oos, d_oos, days_oos = run_period(E.TRIALS, data_5m, data_1m, "OOS", "orb5ob")
    out_rows = []
    extras = {}
    cfg_by = {c["id"]: c for c in E.TRIALS}
    for _, oos in oos_part.iterrows():
        tid = oos.trial
        cfg = cfg_by[tid]
        isr = is_rows[is_rows.trial == tid].iloc[0]
        tr = tr_oos[tid]
        p = net_of(tr, COMM) if len(tr) else pd.Series(dtype=float)
        boot = bootstrap_pvalue(p)
        verdict, gates = R.verdict_of(
            isr, oos, boot,
            is_rnd=False,
            is_noeng=(cfg["kind"] == "NOOB"),
        )
        if cfg["kind"] == "NOOB":
            verdict = verdict.replace("NOENG", "NOOB").replace("engulfing", "order-block")
        ex = R.extras_for(tr_is[tid], tr, d_is[tid], d_oos[tid], days_is[tid], days_oos[tid], COMM, (2 if cfg.get('tgt')=='2R' else 3))
        extras[tid] = {"lucky": ex, "gates": gates, "verdict": verdict, "boot_p": boot}
        rec = oos.to_dict()
        rec.update({
            "boot_p": boot, "verdict": verdict,
            "lucky_frac_all_windows": ex["lucky_full"]["frac_all_windows"],
            "lucky_frac_active": ex["lucky_full"]["frac_of_active"],
            "lucky_n": ex["lucky_full"]["n_lucky"],
            "lucky_windows": ex["lucky_full"]["n_windows"],
            "P500_1ct": ex["mc"]["n1"]["P_plus500pct"],
            "P500_2ct": ex["mc"]["n2"]["P_plus500pct"],
            "P500_3ct": ex["mc"]["n3"]["P_plus500pct"],
            "median_end_1ct": ex["mc"]["n1"]["median_end"],
            "Pruin_1ct": ex["mc"]["n1"]["P_ruin_lt500"],
            "Pruin_2ct": ex["mc"]["n2"]["P_ruin_lt500"],
            "Pruin_3ct": ex["mc"]["n3"]["P_ruin_lt500"],
            "IS_trades": int(isr.trades), "IS_net_usd": float(isr.net_usd),
            "IS_net_usd_2x": float(isr.net_usd_2x), "IS_pf": isr.pf,
            "IS_avg_trade": isr.avg_trade, "IS_win_rate": isr.win_rate,
            "IS_avg_win": isr.avg_win, "IS_avg_loss": isr.avg_loss,
            "IS_max_dd_usd": isr.max_dd_usd,
            "IS_long_net": isr.long_net_usd, "IS_short_net": isr.short_net_usd,
            "IS_long_trades": isr.long_trades, "IS_short_trades": isr.short_trades,
        })
        out_rows.append(rec)
    oos_full = pd.DataFrame(out_rows)
    oos_full.to_csv(ROOT / "results_orb5ob_OOS.csv", index=False)
    (ROOT / "extras_orb5ob.json").write_text(json.dumps(extras, indent=1, default=str))

    print("=== Video 4 exploratory 1m OOS (cannot pass) ===", flush=True)
    run_period(E.EXPLORATORY, data_1m, data_1m, "OOS", "orb5ob", exploratory=True)

    compare = ["## Did the order-block filter beat the no-OB FVG control?", ""]
    idx = oos_full.set_index("trial")
    for inst in ("MES", "MNQ"):
        for tag in ("OB_SWING", "OB_2R"):
            ob = f"ORB5OB_{inst}_5m_{tag}"
            nos = f"ORB5OB_{inst}_5m_NOOB_SWING"
            if ob not in idx.index:
                continue
            a = idx.loc[ob]
            parts = [f"- {ob} OOS exp {R.fmt_money(a.avg_trade)} (n={int(a.trades)})"]
            if nos in idx.index:
                b = idx.loc[nos]
                beat = "YES" if a.avg_trade is not None and b.avg_trade is not None and a.avg_trade > b.avg_trade else "no"
                parts.append(f"vs NOOB {R.fmt_money(b.avg_trade)} (n={int(b.trades)}): OB beats no-OB? {beat}")
            compare.append("; ".join(parts) + ".")
    compare_notes = "\n".join(compare) + "\n\nAll timeframe, session, stop, and target choices not stated in the video are our assumptions.\n"

    intro = (
        "Video 4: order block + FVG limit entry. The source video gave no timeframe, session, instrument, "
        "or stop; every such choice here is our assumption. Official trials use 5-minute FVG and order-block "
        "detection and 1-minute limit fills, a stop one tick beyond the order-block extreme, a swing-high/low "
        "target at least 1R away (with a fixed 2R variant), RTH 09:30–15:55 ET, at most two trades per day, "
        "and a $150 risk cap. Shorts are an extrapolation. 1-minute signal trials and the candle1-wick stop "
        "variant are pre-specified exploratory and cannot pass."
    )
    # reuse write_results_md but filename uses prefix.upper() -> ORB5OB
    R.write_results_md(
        "RESULTS — Video 4: order block + FVG limit entry (ORB5OB)",
        intro, is_rows, oos_full, sel, extras, "orb5ob", "v3", compare_notes,
    )

    v = oos_full.verdict.astype(str)
    surv = int(v.str.startswith("SURVIVES").sum())
    marg = int(v.str.contains("MARGINAL").sum())
    ledger = f"""
# Addendum 8 results — Video 4 ORB5OB (8/8 official; 2 exploratory 1m, cannot pass)

Frozen specification: `PREREG_ADDENDUM_ORB5OB.md` sha256 `{V4_SHA}`. Combined Bonferroni N = 46; threshold 0.05/46 ≈ 0.0010870 (`PREREG_AMENDMENT_ORB5_BONFERRONI_N46.md` sha256 `{N46_SHA}`). New Databento spend: $0. All Video 4 rules are our assumptions. IS primary: `{sel.get('trial')}`.
{R.ledger_table(oos_full)}
Evidence state (including NOOB bookkeeping): {surv} SURVIVES, {marg} MARGINAL, remainder REJECT or control-bookkeeping. NOOB cannot promote the order-block rule. Exploratory 1-minute and C1-stop trials cannot pass and are in `results_orb5ob_*_exploratory.csv`. This family grants no trading, paper-alert, or live-rule authority.

Process note: IS, selection, and audit samples were written before OOS. No rule, parameter, cost, or threshold was changed after OOS was viewed. No new Databento request was made ($0 spend). Do not modify any *ONH* file.
"""
    R.append_ledger(ledger)
    print("appended Video 4 ledger", flush=True)
    print("DONE VIDEO 3", flush=True)


if __name__ == "__main__":
    main()
