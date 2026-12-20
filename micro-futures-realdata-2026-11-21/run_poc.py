"""POC pullback strategy runner (IS then OOS). Cached processed bars only. $0 Databento spend."""
from __future__ import annotations

import argparse
import fcntl
import hashlib
import json
import sys
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd

assert "databento" not in sys.modules, "Databento must not be imported"

import poc_engine as E
import run_orb5fvg_families as R
from run_zones import COMM, COMM_STRESS, SEED, TZ, bootstrap_pvalue, lucky_windows, mc_fixed_n, net_of, pf_num

ROOT = Path("micro-futures-realdata-2026-11-21")
PROC = ROOT / "data" / "processed"
TRADES = ROOT / "trades"
TRADES.mkdir(exist_ok=True)

N_PRIOR = 114  # ORB5 (46) + ONH (68)
N_NEW = 8
N_CUM = N_PRIOR + N_NEW  # 122
BONFERRONI = 0.05 / N_CUM  # 0.000409836...
WR_BAR_POC = 0.40


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def verify_prereg() -> str:
    p = ROOT / "PREREG_ADDENDUM_POC.md"
    sp = ROOT / "PREREG_ADDENDUM_POC.sha256"
    expected = sp.read_text().strip().split()[0]
    got = sha256(p)
    if got != expected:
        raise SystemExit(f"PREREG_ADDENDUM_POC.md hash mismatch: {got} != {expected}")
    print(f"prereg sha256 ok: {got}", flush=True)
    return got


def load_tf(inst: str, tf: str) -> pd.DataFrame:
    d = pd.read_parquet(PROC / f"{inst}_{tf}_rth.parquet")
    d.index = pd.DatetimeIndex(pd.to_datetime(d.index, utc=True)).tz_convert(TZ)
    d = d.sort_index()
    d["date"] = d.index.date
    return d


def run_one(cfg, data_sig, data_1m, period, slip_ticks=1, parent_cfg=None):
    inst = cfg["inst"]
    tf = cfg["tf"]
    sig = R.split_df(data_sig[(inst, tf)], period)
    m1 = R.split_df(data_1m[inst], period)
    tr = E.run_trial(sig, m1, cfg, slip_ticks=slip_ticks, parent_cfg=parent_cfg)
    days = sorted(set(sig.date))
    comm = COMM_STRESS if slip_ticks == 2 else COMM
    met, daily = R.metrics(tr if len(tr) else pd.DataFrame(), comm, days)
    return tr, met, daily, comm, days


def run_period(data_sig, data_1m, period: str):
    all_cfgs = E.TRIALS + E.CONTROLS
    parent_by_id = {c["id"]: c for c in E.TRIALS}
    rows = []
    trades, dailies, days_map = {}, {}, {}
    for cfg in all_cfgs:
        print(f"  {period} {cfg['id']}", flush=True)
        parent = parent_by_id.get(cfg.get("parent_id")) if cfg["kind"] == "RND" else None
        tr, met, daily, comm, days = run_one(cfg, data_sig, data_1m, period, 1, parent_cfg=parent)
        tr2, met2, _, _, _ = run_one(cfg, data_sig, data_1m, period, 2, parent_cfg=parent)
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
            "inst": cfg["inst"], "tf": cfg["tf"], "stop_kind": cfg["stop_kind"],
            "kind": cfg["kind"], "parent_id": cfg.get("parent_id", ""),
        })
        rows.append(rec)
    df = pd.DataFrame(rows)
    out = ROOT / f"results_poc_{period}.csv"
    df.to_csv(out, index=False)
    print(f"wrote {out}", flush=True)
    return df, trades, dailies, days_map


def write_audit(data_sig, data_1m, is_trades: dict) -> None:
    lines = [
        "# Implementation Audit Samples — POC Pullback (IS, before OOS)",
        "",
        "Verifies zero look-ahead, independent 1-minute volume profile POC match, conservative touch-through, and PB causal stop.",
        "",
    ]
    picks = [
        ("POC_MES_5m_HL", 1, "5m MES HL long"),
        ("POC_MES_5m_HL", -1, "5m MES HL short"),
        ("POC_MNQ_5m_HL", 1, "5m MNQ HL long"),
        ("POC_MNQ_5m_HL", -1, "5m MNQ HL short"),
        ("POC_MES_5m_PB", 1, "5m MES PB long"),
        ("POC_MES_5m_PB", -1, "5m MES PB short"),
        ("POC_MNQ_5m_PB", 1, "5m MNQ PB long"),
        ("POC_MES_15m_HL", 1, "15m MES HL long"),
        ("POC_MNQ_15m_HL", -1, "15m MNQ HL short"),
        ("POC_MNQ_15m_PB", 1, "15m MNQ PB long"),
    ]
    checked = 0
    for tid, want_dir, note in picks:
        tr = is_trades.get(tid)
        lines.append(f"## {tid} ({note})")
        if tr is None or len(tr) == 0:
            lines.append("No IS trades.")
            lines.append("")
            continue
        sub = tr[tr.dir == want_dir]
        if len(sub) == 0:
            sub = tr
            lines.append(f"(no dir={want_dir} trade; showing first available)")
        # pick first trade (or second if same day already picked, for variety)
        row = sub.iloc[min(checked, len(sub) - 1)]
        checked += 1
        inst = row["inst"]
        tf = row["tf"]
        day = pd.Timestamp(row["date"]).date()
        bars1 = data_1m[inst][pd.Index(data_1m[inst].date) == day]

        t_leg_s = pd.Timestamp(row["leg_start"])
        t_leg_e = pd.Timestamp(row["leg_end"])
        t_bos = pd.Timestamp(row["t_bos"])
        t_fw = pd.Timestamp(row["first_watch"])
        t_ent = pd.Timestamp(row["entry_time"])
        t_ext = pd.Timestamp(row["exit_time"])
        for ts_name in ("t_leg_s", "t_leg_e", "t_bos", "t_fw", "t_ent", "t_ext"):
            pass

        # Independent POC check from 1m bars in [leg_start, leg_end)
        leg_1m = bars1[(bars1.index >= t_leg_s) & (bars1.index < t_leg_e)]
        poc_re = E.compute_poc_1m(
            leg_1m.low.values, leg_1m.high.values, leg_1m.volume.values,
            float(min(row["inval_level"], row["target"])),
            float(max(row["inval_level"], row["target"])),
        )
        ok_poc = poc_re is not None and abs(poc_re - float(row["poc"])) < 1e-9
        ok_time = (t_leg_e < t_fw) and (t_bos < t_fw) and (t_ent >= t_fw) and (t_ext >= t_ent)
        ok_rr = float(row["rr_planned"]) >= 1.0 - 1e-9
        ok_risk = 0 < float(row["risk_usd"]) <= 150.0 + 1e-9

        bar_ent = bars1.loc[t_ent]
        if int(row["dir"]) == 1:
            ok_touch = (bar_ent["high"] >= float(row["poc"]) - 1e-9) and (bar_ent["low"] <= float(row["poc"]) - 0.25 + 1e-9)
        else:
            ok_touch = (bar_ent["low"] <= float(row["poc"]) + 1e-9) and (bar_ent["high"] >= float(row["poc"]) + 0.25 - 1e-9)

        ok_pb = True
        if row["stop_kind"] == "PB":
            pb_bars = bars1[(bars1.index >= t_bos) & (bars1.index < t_ent)]
            if int(row["dir"]) == 1:
                ok_pb = len(pb_bars) > 0 and abs(float(row["stop"]) - (float(pb_bars.low.min()) - 0.25)) < 1e-9
            else:
                ok_pb = len(pb_bars) > 0 and abs(float(row["stop"]) - (float(pb_bars.high.max()) + 0.25)) < 1e-9

        lines.append(
            f"- date={day} dir={int(row['dir'])} leg=[{t_leg_s.strftime('%H:%M')}, {t_leg_e.strftime('%H:%M')}) "
            f"t_bos={t_bos.strftime('%H:%M')} first_watch={t_fw.strftime('%H:%M')} "
            f"entry_time={t_ent.strftime('%H:%M')} exit_time={t_ext.strftime('%H:%M')} reason={row['reason']}"
        )
        lines.append(
            f"- poc={row['poc']:.2f} (recheck={poc_re:.2f}) inval={row['inval_level']:.2f} "
            f"entry={row['entry']:.2f} stop={row['stop']:.2f} target={row['target']:.2f} "
            f"exit={row['exit']:.2f} pts={row['pts']:+.2f} risk_usd=${row['risk_usd']:.2f} RR={row['rr_planned']:.2f}"
        )
        lines.append(
            f"- checks: no_lookahead_time={ok_time} poc_match={ok_poc} conservative_touch={ok_touch} "
            f"rr_ge_1={ok_rr} risk_le_150={ok_risk} pb_causal={ok_pb}"
        )
        assert ok_time and ok_poc and ok_touch and ok_rr and ok_risk and ok_pb, f"Audit failed for {tid}"
        win = bars1[(bars1.index >= t_ent - pd.Timedelta(minutes=3)) & (bars1.index <= t_ent + pd.Timedelta(minutes=3))]
        lines.append(win[["open", "high", "low", "close", "volume"]].to_string())
        lines.append("")
    (ROOT / "AUDIT_SAMPLES_POC.md").write_text("\n".join(lines) + "\n")
    print("wrote AUDIT_SAMPLES_POC.md (all checks passed)", flush=True)


def verdict_of_poc(isr, oosr, boot_p: float, is_rnd: bool):
    gates = {
        "is_net_pos": bool(isr["net_usd"] > 0),
        "is_net_2x_pos": bool(isr["net_usd_2x"] > 0),
        "oos_net_pos": bool(oosr["net_usd"] > 0),
        "oos_net_2x_pos": bool(oosr["net_usd_2x"] > 0),
        "oos_pf_gt_1_2": bool(pf_num(oosr["pf"]) > 1.2),
        "oos_trades_ge_200": bool(oosr["trades"] >= 200),
        "boot_bonferroni": bool(boot_p < BONFERRONI),
    }
    if is_rnd:
        if all(gates.values()):
            return "CONTROL (RND booked passing; cannot promote)", gates
        if isr["net_usd"] > 0 and oosr["net_usd"] > 0:
            return "CONTROL (RND MARGINAL; cannot promote)", gates
        return "CONTROL (RND REJECT; cannot promote)", gates
    if all(gates.values()):
        return "SURVIVES -> review only", gates
    if isr["net_usd"] > 0 and oosr["net_usd"] > 0:
        return "MARGINAL (net>0 both periods at base, failed other gate)", gates
    return "REJECT", gates


def fmt_m(x):
    if x is None or (isinstance(x, float) and not np.isfinite(x)):
        return "—"
    return f"{x:+,.2f}" if isinstance(x, (int, float)) else str(x)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--stage", choices=["is", "oos"], required=True)
    args = parser.parse_args()

    if "databento" in sys.modules:
        raise SystemExit("databento imported; aborting")
    prereg_sha = verify_prereg()

    print("loading cached bars...", flush=True)
    data_1m = {"MES": load_tf("MES", "1m"), "MNQ": load_tf("MNQ", "1m")}
    data_sig = {
        ("MES", "5m"): load_tf("MES", "5m"),
        ("MNQ", "5m"): load_tf("MNQ", "5m"),
        ("MES", "15m"): load_tf("MES", "15m"),
        ("MNQ", "15m"): load_tf("MNQ", "15m"),
    }

    if args.stage == "is":
        print("=== POC IS ===", flush=True)
        is_rows, tr_is, _, _ = run_period(data_sig, data_1m, "IS")
        allowed = {c["id"] for c in E.TRIALS}
        sel = R.select_primary(is_rows, allowed, "POC")
        (ROOT / "SELECTION_FROZEN_POC.json").write_text(json.dumps(sel, indent=2, default=str) + "\n")
        print("froze SELECTION_FROZEN_POC.json:", sel, flush=True)
        write_audit(data_sig, data_1m, tr_is)
        return

    # OOS stage: require IS CSV, SELECTION_FROZEN_POC.json, AUDIT_SAMPLES_POC.md already exist
    is_csv = ROOT / "results_poc_IS.csv"
    sel_json = ROOT / "SELECTION_FROZEN_POC.json"
    audit_md = ROOT / "AUDIT_SAMPLES_POC.md"
    if not (is_csv.exists() and sel_json.exists() and audit_md.exists()):
        raise SystemExit("Must run --stage is before --stage oos")

    is_rows = pd.read_csv(is_csv)
    sel = json.loads(sel_json.read_text())

    # Reload IS trades/dailies for lucky_full
    tr_is, d_is, days_is = {}, {}, {}
    for cfg in E.TRIALS + E.CONTROLS:
        tid = cfg["id"]
        sig_is = R.split_df(data_sig[(cfg["inst"], cfg["tf"])], "IS")
        days_is[tid] = sorted(set(sig_is.date))
        p_csv = TRADES / f"IS_{tid}.csv"
        tr_is[tid] = pd.read_csv(p_csv) if p_csv.exists() and p_csv.stat().st_size > 10 else pd.DataFrame()
        _, d_is[tid] = R.metrics(tr_is[tid], COMM, days_is[tid])

    print("=== POC OOS ===", flush=True)
    oos_part, tr_oos, d_oos, days_oos = run_period(data_sig, data_1m, "OOS")

    out_rows = []
    extras = {}
    cfg_by = {c["id"]: c for c in E.TRIALS + E.CONTROLS}
    for _, oos in oos_part.iterrows():
        tid = oos["trial"]
        cfg = cfg_by[tid]
        isr = is_rows[is_rows.trial == tid].iloc[0]
        tr = tr_oos[tid]
        p = net_of(tr, COMM) if len(tr) else pd.Series(dtype=float)
        boot = bootstrap_pvalue(p)
        verdict, gates = verdict_of_poc(isr, oos, boot, is_rnd=(cfg["kind"] == "RND"))

        full_tr = pd.concat([tr_is[tid], tr], ignore_index=True) if (len(tr_is[tid]) or len(tr)) else pd.DataFrame(columns=["date", "usd_gross_slip"])
        dfull = pd.concat([d_is[tid], d_oos[tid]])
        lucky_all = lucky_windows(dfull, full_tr, comm=COMM, wr=WR_BAR_POC)
        lucky_oos = lucky_windows(d_oos[tid], tr, comm=COMM, wr=WR_BAR_POC)
        mc = {f"n{n}": mc_fixed_n(d_oos[tid].values if len(d_oos[tid]) else [0.0], n) for n in (1, 2, 3)}
        ex = {"lucky_full": lucky_all, "lucky_OOS": lucky_oos, "wr_bar": WR_BAR_POC, "mc": mc}
        extras[tid] = {"lucky": ex, "gates": gates, "verdict": verdict, "boot_p": boot}

        rec = oos.to_dict()
        rec.update({
            "boot_p": boot,
            "verdict": verdict,
            "lucky_frac_all_windows": lucky_all["frac_all_windows"],
            "lucky_frac_oos_windows": lucky_oos["frac_all_windows"],
            "lucky_n": lucky_all["n_lucky"],
            "lucky_windows": lucky_all["n_windows"],
            "P500_1ct": mc["n1"]["P_plus500pct"],
            "P500_2ct": mc["n2"]["P_plus500pct"],
            "P500_3ct": mc["n3"]["P_plus500pct"],
            "median_end_1ct": mc["n1"]["median_end"],
            "Pruin_1ct": mc["n1"]["P_ruin_lt500"],
            "Pruin_2ct": mc["n2"]["P_ruin_lt500"],
            "Pruin_3ct": mc["n3"]["P_ruin_lt500"],
            "IS_trades": int(isr.trades), "IS_net_usd": float(isr.net_usd),
            "IS_net_usd_2x": float(isr.net_usd_2x), "IS_pf": isr.pf,
            "IS_avg_trade": isr.avg_trade, "IS_win_rate": isr.win_rate,
            "IS_max_dd_usd": isr.max_dd_usd,
            "IS_long_trades": int(isr.long_trades), "IS_long_net": float(isr.long_net_usd),
            "IS_short_trades": int(isr.short_trades), "IS_short_net": float(isr.short_net_usd),
        })
        out_rows.append(rec)

    oos_full = pd.DataFrame(out_rows)
    oos_full.to_csv(ROOT / "results_poc_OOS.csv", index=False)
    (ROOT / "extras_poc.json").write_text(json.dumps(extras, indent=1, default=str))

    # Write RESULTS_POC.md
    off_rows = oos_full[oos_full.kind == "POC"].copy()
    rnd_rows = oos_full[oos_full.kind == "RND"].copy()
    rnd_by_parent = rnd_rows.set_index("parent_id")

    surv = int(off_rows.verdict.str.startswith("SURVIVES").sum())
    marg = int(off_rows.verdict.str.contains("MARGINAL").sum())
    rej = int((off_rows.verdict == "REJECT").sum())

    now_str = datetime.now().strftime("%Y-%m-%d %H:%M")
    md = [
        "# RESULTS — BOS Leg Fixed-Range Volume Profile POC Pullback (MES / MNQ)",
        "",
        f"Written: {now_str} America/Los_Angeles.",
        "",
        "Source: Facebook reel `1779474144182202` (watermark ABDIKANI). The reel did not specify instrument (example chart was a ~$65-priced asset), timeframe, session, or trade management; **every operational choice here is our assumption, and MES/MNQ is a SUBSTITUTE test.** Shorts are mirrored from the reel's uptrend rule.",
        "",
        f"Status: RESEARCH ONLY. No trading authority. Cumulative program N = {N_CUM} (prior 114 across ORB5 46 + ONH 68, plus 8 official trials here); Bonferroni threshold `0.05 / {N_CUM} ≈ {BONFERRONI:.7f}`. Frozen preregistration sha256: `{prereg_sha}`. New Databento spend: **$0**.",
        "",
        f"IS primary (illustrations only, frozen before OOS): **{sel.get('trial')}** ({sel.get('reason')}).",
        "",
        f"## Verdict Summary: {surv} SURVIVES, {marg} MARGINAL, {rej} REJECT ({surv}/8 survived)",
        "",
        "## Official Trials (8/8)",
        "",
        "| Trial | IS n | IS WR | IS PF | IS net $ | IS 2x $ | OOS n | OOS WR | OOS PF | OOS net $ | OOS 2x $ | OOS exp $ | OOS DD $ | boot p | lucky frac | P500 1/2/3ct | Ruin 1/2/3ct | Verdict |",
        "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    for _, r in off_rows.iterrows():
        md.append(
            f"| {r.trial} | {int(r.IS_trades)} | {r.IS_win_rate} | {r.IS_pf} | {fmt_m(r.IS_net_usd)} | {fmt_m(r.IS_net_usd_2x)} | "
            f"{int(r.trades)} | {r.win_rate} | {r.pf} | {fmt_m(r.net_usd)} | {fmt_m(r.net_usd_2x)} | {fmt_m(r.avg_trade)} | "
            f"{fmt_m(r.max_dd_usd)} | {r.boot_p:.5f} | {r.lucky_frac_all_windows} | "
            f"{r.P500_1ct}/{r.P500_2ct}/{r.P500_3ct} | {r.Pruin_1ct}/{r.Pruin_2ct}/{r.Pruin_3ct} | {r.verdict} |"
        )

    md.extend([
        "",
        "## Matched Random-Entry Controls (`_RND`, cannot promote)",
        "",
        "| Official Trial | Official OOS n / exp / net | RND OOS n / exp / net / PF | Official beats RND (OOS exp)? | RND IS net $ |",
        "|---|---|---|---|---|",
    ])
    for _, r in off_rows.iterrows():
        rc = rnd_by_parent.loc[r.trial]
        beats = "YES" if (r.avg_trade is not None and rc.avg_trade is not None and r.avg_trade > rc.avg_trade) else "no"
        md.append(
            f"| {r.trial} | {int(r.trades)} / {fmt_m(r.avg_trade)} / {fmt_m(r.net_usd)} | "
            f"{int(rc.trades)} / {fmt_m(rc.avg_trade)} / {fmt_m(rc.net_usd)} / {rc.pf} | {beats} | {fmt_m(rc.IS_net_usd)} |"
        )

    md.extend([
        "",
        "## Long vs Short Split (descriptive only)",
        "",
        "| Trial | IS Long n / net | IS Short n / net | OOS Long n / WR / PF / net | OOS Short n / WR / PF / net |",
        "|---|---|---|---|---|",
    ])
    for _, r in off_rows.iterrows():
        md.append(
            f"| {r.trial} | {int(r.IS_long_trades)} / {fmt_m(r.IS_long_net)} | {int(r.IS_short_trades)} / {fmt_m(r.IS_short_net)} | "
            f"{int(r.long_trades)} / {r.long_win_rate} / {r.long_pf} / {fmt_m(r.long_net_usd)} | "
            f"{int(r.short_trades)} / {r.short_win_rate} / {r.short_pf} / {fmt_m(r.short_net_usd)} |"
        )

    md.extend([
        "",
        "## Promotion Gates",
        f"A non-control trial SURVIVES only if IS and OOS nets > $0 at base and 2x costs, OOS PF > 1.2, OOS trades >= 200, and OOS zero-edge bootstrap p < 0.05/{N_CUM} ({BONFERRONI:.7f}). Passing is eligibility for Independent Review only.",
        "",
        "## Next Permitted Action",
        "Research only. No trading, no sign-ups, no paper alerts, no live-rule changes.",
    ])

    (ROOT / "RESULTS_POC.md").write_text("\n".join(md) + "\n")
    print("wrote RESULTS_POC.md", flush=True)

    # Atomic append to TRIAL_LEDGER.md with flock
    ledger_lines = [
        "",
        f"# Addendum 10 — Video 6 POC Pullback (8/8 official; cumulative N = {N_CUM})",
        "",
        f"Frozen specification: `PREREG_ADDENDUM_POC.md` sha256 `{prereg_sha}`. Substitute test on MES/MNQ RTH bars (source video used ~$65 asset, no TF/session/management). Cumulative Bonferroni N = {N_CUM}; threshold `0.05/{N_CUM} ≈ {BONFERRONI:.7f}`. New Databento spend: $0. IS primary: `{sel.get('trial')}`.",
        "",
        "| Trial | IS n | IS PF | IS net | IS 2x | OOS n | OOS wr | OOS PF | OOS net | OOS 2x | OOS exp | boot p | lucky | P500 1/2/3 | Verdict |",
        "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    for _, r in off_rows.iterrows():
        ledger_lines.append(
            f"| {r.trial} | {int(r.IS_trades)} | {r.IS_pf} | {fmt_m(r.IS_net_usd)} | {fmt_m(r.IS_net_usd_2x)} | "
            f"{int(r.trades)} | {r.win_rate} | {r.pf} | {fmt_m(r.net_usd)} | {fmt_m(r.net_usd_2x)} | "
            f"{fmt_m(r.avg_trade)} | {r.boot_p:.5f} | {r.lucky_frac_all_windows} | {r.P500_1ct}/{r.P500_2ct}/{r.P500_3ct} | {r.verdict} |"
        )
    ledger_lines.extend([
        "",
        f"Evidence state: {surv} SURVIVES, {marg} MARGINAL, {rej} REJECT. Matched RND controls recorded in `results_poc_*.csv` and `RESULTS_POC.md`. Research only; no trading authority.",
        "",
        "Process note: `PREREG_ADDENDUM_POC.md` hashed before any code/results; IS, `SELECTION_FROZEN_POC.json`, and `AUDIT_SAMPLES_POC.md` written before OOS; no rule, parameter, cost, or threshold changed after OOS. $0 new Databento spend.",
        "",
    ])

    lockp = ROOT / ".trial_ledger.lock"
    with lockp.open("a+") as lf:
        fcntl.flock(lf.fileno(), fcntl.LOCK_EX)
        try:
            with (ROOT / "TRIAL_LEDGER.md").open("a") as f:
                f.write("\n".join(ledger_lines))
        finally:
            fcntl.flock(lf.fileno(), fcntl.LOCK_UN)
    print("appended TRIAL_LEDGER.md cleanly", flush=True)


if __name__ == "__main__":
    main()
