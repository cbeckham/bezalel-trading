"""Run Video 1 and Video 2 official families. IS for both, then OOS for both.

Cached processed bars only. Does not import or call Databento.
Combined Bonferroni N=32, per PREREG_AMENDMENT_ORB5FVG_BONFERRONI.md.
"""
from __future__ import annotations

import fcntl
import hashlib
import json
import sys
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd

assert "databento" not in sys.modules, "Databento must not be imported"

import orb5fvg_engine as V1
import orb5fvg2_engine as V2
from run_zones import (
    COMM,
    COMM_STRESS,
    IS_END,
    OOS_START,
    SEED,
    TZ,
    bootstrap_pvalue,
    lucky_windows,
    mc_fixed_n,
    metrics,
    net_of,
    pf_num,
    split_dates,
)

ROOT = Path("micro-futures-realdata-2026-11-21")
PROC = ROOT / "data" / "processed"
TRADES = ROOT / "trades"
TRADES.mkdir(exist_ok=True)

V1_SHA = "47035398a4ca44dbb3a7d41923349b62b12f60414a27afbe6e5c1e81302d78b1"
AMEND_SHA = "41edb4e11aebc998bc7e997a713cb323918a18c91ca2489d533801ec7877ae5e"
V2_SHA = "8a92418bb88db961e20d1ae2b90be33047214d603bd83f91bbf07fb4661c89e4"
N40_SHA = "385704a48a72ee17c43fae366d5b720c659099fd341a7e4f2b2c4285abebeaf5"
V3_SHA = "4787ecf49344d5bdf40c8ddda0244c37349a032e5d391965d50741d30ec1bacb"
N46_SHA = "dff376e47f2f7c57c539eca2498a7e9d4fdd24b82015bb01bc98901992430155"
V4_SHA = "4acddd91818a1cd91d9f2689688f300775c89c9a90ef8d491e8f3d61db258cdf"
N_COMBINED = 46
BONFERRONI = 0.05 / N_COMBINED  # 0.05/46
WR_BAR = {1: 0.60, 2: 0.50, 3: 0.40}

PROMOTABLE = {
    "v1": lambda cfg: cfg["kind"] != "RND",
    "v2": lambda cfg: cfg["kind"] not in ("RND",),  # NOENG booked but cannot promote engulfing
}


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def verify_prereg():
    checks = [
        (ROOT / "PREREG_ADDENDUM_ORB5FVG.md", V1_SHA),
        (ROOT / "PREREG_AMENDMENT_ORB5FVG_BONFERRONI.md", AMEND_SHA),
        (ROOT / "PREREG_ADDENDUM_ORB5FVG2.md", V2_SHA),
        (ROOT / "PREREG_AMENDMENT_ORB5_BONFERRONI_N40.md", N40_SHA),
        (ROOT / "PREREG_ADDENDUM_ORB5SWP.md", V3_SHA),
        (ROOT / "PREREG_AMENDMENT_ORB5_BONFERRONI_N46.md", N46_SHA),
        (ROOT / "PREREG_ADDENDUM_ORB5OB.md", V4_SHA),
    ]
    for path, expected in checks:
        got = sha256(path)
        if got != expected:
            raise SystemExit(f"prereg hash mismatch for {path.name}: {got} != {expected}")
    print("prereg hashes ok", flush=True)


def append_ledger(text: str) -> None:
    lockp = ROOT / ".trial_ledger.lock"
    with lockp.open("a+") as lf:
        fcntl.flock(lf.fileno(), fcntl.LOCK_EX)
        try:
            with (ROOT / "TRIAL_LEDGER.md").open("a") as f:
                f.write(text)
                if not text.endswith("\n"):
                    f.write("\n")
        finally:
            fcntl.flock(lf.fileno(), fcntl.LOCK_UN)


def load_1m(inst: str) -> pd.DataFrame:
    d = pd.read_parquet(PROC / f"{inst}_1m_rth.parquet")
    d.index = pd.DatetimeIndex(pd.to_datetime(d.index, utc=True)).tz_convert(TZ)
    d = d.sort_index()
    d["date"] = d.index.date
    return d


def keep_dates_5m(inst: str) -> set:
    d = pd.read_parquet(PROC / f"{inst}_5m_rth.parquet")
    idx = pd.DatetimeIndex(pd.to_datetime(d.index, utc=True)).tz_convert(TZ)
    return set(idx.date)


def data_checks(data: dict) -> None:
    lines = [
        "# DATA CHECKS — ORB5FVG / ORB5FVG2",
        "",
        "Written before any official P&L. Local processed files only. No Databento client.",
        f"- Video 1 prereg sha256 `{V1_SHA}`",
        f"- Bonferroni amendment sha256 `{AMEND_SHA}`",
        f"- Video 2 prereg sha256 `{V2_SHA}`",
        "- 1-minute bars reused from existing `MES_1m_rth.parquet` / `MNQ_1m_rth.parquet` (same cached DBN, parent keep-dates).",
        "",
    ]
    for inst, df in data.items():
        keep = keep_dates_5m(inst)
        have = set(df.date.unique())
        missing = sorted(keep - have)
        extra = sorted(have - keep)
        lines.append(f"## {inst}")
        lines.append(f"- 1-minute rows: {len(df):,}")
        lines.append(f"- 1-minute sessions: {len(have):,}")
        lines.append(f"- Parent 5-minute keep sessions: {len(keep):,}")
        lines.append(f"- Sessions in 5m keep but missing from 1m: {len(missing)}" + (f" — {missing[:12]}" if missing else ""))
        lines.append(f"- Extra 1m sessions not in 5m keep: {len(extra)}" + (f" — {extra[:12]}" if extra else ""))
        is_n = sum(1 for d in have if d <= IS_END)
        oos_n = sum(1 for d in have if d >= OOS_START)
        lines.append(f"- IS sessions: {is_n}; OOS sessions: {oos_n}")
        lines.append(f"- Coverage: {df.index.min()} to {df.index.max()}")
        lines.append("")
        if missing or extra:
            raise SystemExit(f"{inst} 1m session dates do not match parent 5m keep-set")
    lines.append("Session dates match the parent keep-set. No trade P&L was computed in this check.")
    (ROOT / "DATA_CHECKS_ORB5FVG.md").write_text("\n".join(lines) + "\n")
    print("wrote DATA_CHECKS_ORB5FVG.md", flush=True)


def split_df(df: pd.DataFrame, period: str) -> pd.DataFrame:
    if period == "IS":
        return df[pd.Index(df.date) <= IS_END]
    return df[pd.Index(df.date) >= OOS_START]


def run_one(engine, cfg, df, period, slip_ticks=1):
    part = split_df(df, period)
    tr = engine.run_trial(part, cfg, slip_ticks=slip_ticks)
    days = sorted(set(part.date))
    comm = COMM_STRESS if slip_ticks == 2 else COMM
    met, daily = metrics(tr if len(tr) else pd.DataFrame(), comm, days)
    return tr, met, daily, comm, days


def direction_metrics(tr, comm, alldays, d):
    if tr is None or len(tr) == 0 or "dir" not in tr.columns:
        return metrics(pd.DataFrame(), comm, alldays)[0]
    sub = tr[tr.dir == d]
    return metrics(sub if len(sub) else pd.DataFrame(), comm, alldays)[0]


def row_from(trial_id, met, met2, boot_p=None):
    r = {"trial": trial_id}
    r.update(met)
    r["net_usd_2x"] = met2["net_usd"]
    r["avg_trade_2x"] = met2["avg_trade"]
    r["pf_2x"] = met2["pf"]
    r["trades_2x"] = met2["trades"]
    if boot_p is not None:
        r["boot_p"] = boot_p
    return r


def select_primary(is_rows: pd.DataFrame, allowed: set[str], label: str):
    pool = is_rows[is_rows.trial.isin(allowed)]
    eligible = pool[(pool.trades >= 200) & (pool.net_usd > 0)]
    if len(eligible):
        b = eligible.sort_values("net_usd", ascending=False).iloc[0]
        return {"family": label, "trial": b.trial, "reason": "highest IS net $ among promotable trials with IS trades>=200 and IS net>0", "eligible": True, "is_net_usd": float(b.net_usd), "is_trades": int(b.trades)}
    have = pool[pool.trades >= 200]
    if len(have):
        b = have.sort_values("net_usd", ascending=False).iloc[0]
        return {"family": label, "trial": b.trial, "reason": "no IS-eligible trial; highest IS net $ among promotable trades>=200 (descriptive only)", "eligible": False, "is_net_usd": float(b.net_usd), "is_trades": int(b.trades)}
    if len(pool):
        b = pool.sort_values("net_usd", ascending=False).iloc[0]
        return {"family": label, "trial": b.trial, "reason": "no promotable trial with 200 IS trades; highest IS net $ overall (descriptive only)", "eligible": False, "is_net_usd": float(b.net_usd), "is_trades": int(b.trades)}
    return {"family": label, "trial": None, "reason": "no trials", "eligible": False}


def verdict_of(is_row, oos_row, boot_p, *, is_rnd=False, is_noeng=False):
    gates = {
        "is_net_pos": bool(is_row["net_usd"] > 0),
        "is_net_2x_pos": bool(is_row["net_usd_2x"] > 0),
        "oos_net_pos": bool(oos_row["net_usd"] > 0),
        "oos_net_2x_pos": bool(oos_row["net_usd_2x"] > 0),
        "oos_pf_gt_1_2": bool(pf_num(oos_row["pf"]) > 1.2),
        "oos_trades_ge_200": bool(oos_row["trades"] >= 200),
        "boot_bonferroni": bool(boot_p < BONFERRONI),
    }
    if is_rnd:
        label = "CONTROL (RND, not eligible for review)"
        if all(gates.values()):
            label = "CONTROL (RND booked as passing gates; cannot promote)"
        elif is_row["net_usd"] > 0 and oos_row["net_usd"] > 0:
            label = "CONTROL (RND MARGINAL bookkeeping; cannot promote)"
        else:
            label = "CONTROL (RND REJECT bookkeeping; cannot promote)"
        return label, gates
    if is_noeng:
        if all(gates.values()):
            return "CONTROL (NOENG booked as passing gates; cannot promote engulfing)", gates
        if is_row["net_usd"] > 0 and oos_row["net_usd"] > 0:
            return "CONTROL (NOENG MARGINAL bookkeeping; cannot promote engulfing)", gates
        return "CONTROL (NOENG REJECT bookkeeping)", gates
    if all(gates.values()):
        return "SURVIVES -> review only", gates
    if is_row["net_usd"] > 0 and oos_row["net_usd"] > 0:
        return "MARGINAL (net>0 both periods at base, failed other gate)", gates
    return "REJECT", gates


def extras_for(tr_is, tr_oos, daily_is, daily_oos, days_is, days_oos, comm, r_mult):
    if tr_is is None or len(tr_is) == 0:
        tr_is = pd.DataFrame(columns=["date", "usd_gross_slip"])
    if tr_oos is None or len(tr_oos) == 0:
        tr_oos = pd.DataFrame(columns=["date", "usd_gross_slip"])
    full_tr = pd.concat([tr_is, tr_oos], ignore_index=True)
    # daily indexed by date
    all_days = list(days_is) + [d for d in days_oos if d not in set(days_is)]
    # build full daily from both
    d_is = daily_is if daily_is is not None else pd.Series(0.0, index=days_is)
    d_oos = daily_oos if daily_oos is not None else pd.Series(0.0, index=days_oos)
    dfull = pd.concat([d_is, d_oos])
    wr = WR_BAR[int(r_mult)]
    lucky_all = lucky_windows(dfull, full_tr, comm=comm, wr=wr)
    lucky_oos = lucky_windows(d_oos, tr_oos, comm=comm, wr=wr)
    mc = {f"n{n}": mc_fixed_n(d_oos.values if len(d_oos) else [0.0], n) for n in (1, 2, 3)}
    return {
        "lucky_full": lucky_all,
        "lucky_OOS": lucky_oos,
        "wr_bar": wr,
        "mc": mc,
    }


def fmt_money(x):
    if x is None or (isinstance(x, float) and not np.isfinite(x)):
        return "—"
    return f"{x:+,.2f}" if isinstance(x, (int, float)) else str(x)


def audit_v1(data, is_trades: dict) -> None:
    lines = ["# Implementation audit samples — ORB5FVG (Video 1), IS, before OOS", ""]
    picks = [
        ("ORB5FVG_MES_MKT_BO_2R_1100", 1, "primary FVG market long"),
        ("ORB5FVG_MES_LMT_BO_2R_1100", None, "limit pullback (any direction)"),
        ("ORB5FVG_MES_CLS_BO_2R_1100", None, "close-based control"),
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
            lines.append(f"(no dir={want_dir} trade; using first trade of any direction)")
        row = sub.iloc[0]
        inst = tid.split("_")[1]
        day = pd.Timestamp(row["date"]).date()
        bars = data[inst][pd.Index(data[inst].date) == day]
        lines.append(
            f"dir={row.dir} entry={row.entry} exit={row['exit']} pts={row.pts} "
            f"usd_gross_slip={row.usd_gross_slip} reason={row.reason} "
            f"entry_time={row.entry_time} exit_time={row.exit_time} stop={row.stop} target={row.target}"
        )
        if row.get("entry_kind") == "MKT" and row.dir == 1 and pd.notna(row.get("c3_close", np.nan)):
            ok_or = (row.c1_high <= row.orh + 1e-12) and (row.c2_high > row.orh + 1e-12)
            ok_fvg = (row.c3_low > row.c1_high + 1e-12) and (row.c3_low > row.orh + 1e-12)
            ok_fill = abs(row.entry - (row.c3_close + 0.25)) < 1e-9
            ok_stop = abs(row.stop - (row.c2_low - 0.25)) < 1e-9
            lines.append(f"programmatic checks (long MKT BO): inside+through={ok_or} fvg+clear={ok_fvg} fill=c3.close+tick={ok_fill} stop=c2.low-tick={ok_stop}")
        et = pd.Timestamp(row.entry_time)
        if et.tzinfo is None:
            et = et.tz_localize(TZ)
        else:
            et = et.tz_convert(TZ)
        window = bars[(bars.index >= et - pd.Timedelta(minutes=10)) & (bars.index <= et + pd.Timedelta(minutes=10))]
        if len(window):
            lines.append(window[["open", "high", "low", "close", "volume"]].to_string())
        lines.append("")
    (ROOT / "AUDIT_SAMPLES_ORB5FVG.md").write_text("\n".join(lines) + "\n")
    print("wrote AUDIT_SAMPLES_ORB5FVG.md", flush=True)


def audit_v2(data, is_trades: dict) -> None:
    lines = ["# Implementation audit samples — ORB5FVG2 (Video 2), IS, before OOS", ""]
    picks = [
        ("ORB5FVG2_MNQ_ENGW_C1_3R_1100", -1, "primary short ENGW (video direction)"),
        ("ORB5FVG2_MES_NOENG_C1_3R_1100", None, "retest-only control"),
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
            lines.append(f"(no dir={want_dir} trade; using first trade of any direction)")
        row = sub.iloc[0]
        inst = "MNQ" if "MNQ" in tid else "MES"
        day = pd.Timestamp(row["date"]).date()
        bars = data[inst][pd.Index(data[inst].date) == day]
        lines.append(
            f"dir={row.dir} entry={row.entry} exit={row['exit']} pts={row.pts} "
            f"usd_gross_slip={row.usd_gross_slip} reason={row.reason} "
            f"entry_time={row.entry_time} exit_time={row.exit_time} stop={row.stop} target={row.target}"
        )
        et = pd.Timestamp(row.entry_time)
        if et.tzinfo is None:
            et = et.tz_localize(TZ)
        else:
            et = et.tz_convert(TZ)
        window = bars[(bars.index >= et - pd.Timedelta(minutes=20)) & (bars.index <= et + pd.Timedelta(minutes=15))]
        if len(window):
            lines.append(window[["open", "high", "low", "close", "volume"]].to_string())
        lines.append("")
    (ROOT / "AUDIT_SAMPLES_ORB5FVG2.md").write_text("\n".join(lines) + "\n")
    print("wrote AUDIT_SAMPLES_ORB5FVG2.md", flush=True)


def run_family_period(engine, trials, data, period, prefix):
    rows = []
    trades = {}
    dailies = {}
    days_map = {}
    for cfg in trials:
        inst = cfg["inst"]
        print(f"  {period} {cfg['id']}", flush=True)
        tr, met, daily, comm, days = run_one(engine, cfg, data[inst], period, slip_ticks=1)
        tr2, met2, _, _, _ = run_one(engine, cfg, data[inst], period, slip_ticks=2)
        path = TRADES / f"{period}_{cfg['id']}.csv"
        if len(tr):
            tr.to_csv(path, index=False)
        else:
            pd.DataFrame(columns=["date"]).to_csv(path, index=False)
        trades[cfg["id"]] = tr
        dailies[cfg["id"]] = daily
        days_map[cfg["id"]] = days
        long_m = direction_metrics(tr, comm, days, 1)
        short_m = direction_metrics(tr, comm, days, -1)
        rec = row_from(cfg["id"], met, met2)
        rec["long_trades"] = long_m["trades"]
        rec["long_net_usd"] = long_m["net_usd"]
        rec["long_avg_trade"] = long_m["avg_trade"]
        rec["long_pf"] = long_m["pf"]
        rec["long_win_rate"] = long_m["win_rate"]
        rec["short_trades"] = short_m["trades"]
        rec["short_net_usd"] = short_m["net_usd"]
        rec["short_avg_trade"] = short_m["avg_trade"]
        rec["short_pf"] = short_m["pf"]
        rec["short_win_rate"] = short_m["win_rate"]
        rec["inst"] = inst
        rec["R"] = cfg.get("R")
        rec["kind"] = cfg.get("kind")
        rec["window"] = cfg.get("window")
        rec["entry"] = cfg.get("entry") or cfg.get("trigger")
        rec["stop_kind"] = cfg.get("stop") or "C1"
        rows.append(rec)
    df = pd.DataFrame(rows)
    out = ROOT / f"results_{prefix}_{period}.csv"
    df.to_csv(out, index=False)
    print(f"wrote {out}", flush=True)
    return df, trades, dailies, days_map


def attach_oos(engine, trials, data, is_rows, is_trades, is_daily, is_days, prefix, family):
    oos_rows, oos_trades, oos_daily, oos_days = run_family_period(engine, trials, data, "OOS", prefix)
    extras = {}
    out_rows = []
    cfg_by_id = {c["id"]: c for c in trials}
    for _, oos in oos_rows.iterrows():
        tid = oos.trial
        cfg = cfg_by_id[tid]
        isr = is_rows[is_rows.trial == tid].iloc[0]
        tr = oos_trades[tid]
        p = net_of(tr, COMM) if len(tr) else pd.Series(dtype=float)
        boot = bootstrap_pvalue(p)
        is_rnd = cfg.get("kind") == "RND"
        is_noeng = cfg.get("kind") == "NOENG"
        verdict, gates = verdict_of(isr, oos, boot, is_rnd=is_rnd, is_noeng=is_noeng)
        r_mult = int(cfg.get("R") or 2)
        ex = extras_for(
            is_trades[tid], tr, is_daily[tid], oos_daily[tid],
            is_days[tid], oos_days[tid], COMM, r_mult,
        )
        extras[tid] = {"lucky": ex, "gates": gates, "verdict": verdict, "boot_p": boot}
        rec = oos.to_dict()
        rec["boot_p"] = boot
        rec["verdict"] = verdict
        rec["lucky_frac_all_windows"] = ex["lucky_full"]["frac_all_windows"]
        rec["lucky_frac_active"] = ex["lucky_full"]["frac_of_active"]
        rec["lucky_n"] = ex["lucky_full"]["n_lucky"]
        rec["lucky_windows"] = ex["lucky_full"]["n_windows"]
        rec["P500_1ct"] = ex["mc"]["n1"]["P_plus500pct"]
        rec["P500_2ct"] = ex["mc"]["n2"]["P_plus500pct"]
        rec["P500_3ct"] = ex["mc"]["n3"]["P_plus500pct"]
        rec["median_end_1ct"] = ex["mc"]["n1"]["median_end"]
        rec["Pruin_1ct"] = ex["mc"]["n1"]["P_ruin_lt500"]
        rec["Pruin_2ct"] = ex["mc"]["n2"]["P_ruin_lt500"]
        rec["Pruin_3ct"] = ex["mc"]["n3"]["P_ruin_lt500"]
        rec["IS_trades"] = int(isr.trades)
        rec["IS_net_usd"] = float(isr.net_usd)
        rec["IS_net_usd_2x"] = float(isr.net_usd_2x)
        rec["IS_pf"] = isr.pf
        rec["IS_avg_trade"] = isr.avg_trade
        rec["IS_win_rate"] = isr.win_rate
        rec["IS_avg_win"] = isr.avg_win
        rec["IS_avg_loss"] = isr.avg_loss
        rec["IS_max_dd_usd"] = isr.max_dd_usd
        rec["IS_long_net"] = isr.long_net_usd
        rec["IS_short_net"] = isr.short_net_usd
        rec["IS_long_trades"] = isr.long_trades
        rec["IS_short_trades"] = isr.short_trades
        out_rows.append(rec)
    oos_full = pd.DataFrame(out_rows)
    oos_full.to_csv(ROOT / f"results_{prefix}_OOS.csv", index=False)
    (ROOT / f"extras_{prefix}.json").write_text(json.dumps(extras, indent=1, default=str))
    return oos_full, extras


def write_results_md(title, intro, is_rows, oos_rows, selection, extras, prefix, family_key, compare_notes):
    lines = [
        f"# {title}",
        "",
        f"Written: {datetime.now().strftime('%Y-%m-%d %H:%M')} America/Los_Angeles.",
        "",
        intro,
        "",
        "Status: RESEARCH ONLY. No trading authority. Combined official program N = 46; Bonferroni threshold 0.05/46 ≈ 0.0010870. New Databento spend: $0.",
        "",
        f"IS primary (illustrations only), frozen before OOS: **{selection.get('trial')}** — {selection.get('reason')}.",
        "",
        "## Official results",
        "",
        "| Trial | IS n | IS WR | IS PF | IS net $ | IS 2x | IS exp $ | OOS n | OOS WR | OOS PF | OOS net $ | OOS 2x | OOS exp $ | OOS DD $ | boot p | lucky frac | P500 1/2/3 | Verdict |",
        "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    for _, r in oos_rows.iterrows():
        lucky = r.get("lucky_frac_all_windows")
        lucky_s = "—" if lucky is None or (isinstance(lucky, float) and not np.isfinite(lucky)) else f"{lucky:.4f}"
        p500 = f"{r.P500_1ct}/{r.P500_2ct}/{r.P500_3ct}"
        lines.append(
            f"| {r.trial} | {int(r.IS_trades)} | {r.IS_win_rate} | {r.IS_pf} | {fmt_money(r.IS_net_usd)} | {fmt_money(r.IS_net_usd_2x)} | {fmt_money(r.IS_avg_trade)} "
            f"| {int(r.trades)} | {r.win_rate} | {r.pf} | {fmt_money(r.net_usd)} | {fmt_money(r.net_usd_2x)} | {fmt_money(r.avg_trade)} "
            f"| {fmt_money(r.max_dd_usd)} | {r.boot_p:.5f} | {lucky_s} | {p500} | {r.verdict} |"
        )
    lines.append("")
    lines.append("## Directional slices (descriptive, cannot promote)")
    lines.append("")
    lines.append("| Trial | IS long n / net | IS short n / net | OOS long n / net / WR / PF | OOS short n / net / WR / PF |")
    lines.append("|---|---|---|---|---|")
    for _, r in oos_rows.iterrows():
        lines.append(
            f"| {r.trial} | {int(r.IS_long_trades)} / {fmt_money(r.IS_long_net)} | {int(r.IS_short_trades)} / {fmt_money(r.IS_short_net)} "
            f"| {int(r.long_trades)} / {fmt_money(r.long_net_usd)} / {r.long_win_rate} / {r.long_pf} "
            f"| {int(r.short_trades)} / {fmt_money(r.short_net_usd)} / {r.short_win_rate} / {r.short_pf} |"
        )
    lines.extend(["", compare_notes, ""])
    # best 2-3 by OOS expectancy among non-RND
    pool = oos_rows[~oos_rows.trial.str.contains("_RND_")]
    if len(pool):
        top = pool.sort_values("avg_trade", ascending=False).head(3)
        lines.append("## Closest official trials by OOS expectancy (excluding RND)")
        lines.append("")
        for _, r in top.iterrows():
            lines.append(
                f"- **{r.trial}**: IS {int(r.IS_trades)} trades, net {fmt_money(r.IS_net_usd)} ({fmt_money(r.IS_avg_trade)}/trade, PF {r.IS_pf}); "
                f"OOS {int(r.trades)} trades, net {fmt_money(r.net_usd)} ({fmt_money(r.avg_trade)}/trade, PF {r.pf}, WR {r.win_rate}), "
                f"2x {fmt_money(r.net_usd_2x)}, max DD {fmt_money(r.max_dd_usd)}, boot p = {r.boot_p:.5f}, "
                f"lucky-window share {r.lucky_frac_all_windows}, +500% odds at 1/2/3 contracts {r.P500_1ct}/{r.P500_2ct}/{r.P500_3ct}, "
                f"median 40-session end (1 ct) ${r.median_end_1ct:,.0f}. Verdict: {r.verdict}."
            )
        lines.append("")
    lines.append("## Promotion gates")
    lines.append("A non-control trial SURVIVES only if IS and OOS nets are positive at base and 2x costs, OOS PF > 1.2, OOS trades >= 200, and bootstrap p < 0.0010870. Passing is eligibility for Independent Review only.")
    lines.append("")
    lines.append("Prior related result, for comparison only: `R2_MNQ_NF` (30-minute opening range, 5-minute close breakout, fixed 40-point stop, 2R) was MARGINAL in the parent study (IS +$2,025, OOS +$2,146, OOS PF 1.06, p = 0.23). That is a different rule.")
    lines.append("")
    lines.append("## Next permitted action")
    lines.append("Research only. No paper alerts, no live rule, no sizing change.")
    (ROOT / f"RESULTS_{prefix.upper()}.md").write_text("\n".join(lines) + "\n")
    print(f"wrote RESULTS_{prefix.upper()}.md", flush=True)


def compare_block_v1(oos_rows: pd.DataFrame) -> str:
    lines = ["## Did the FVG beat the close-based and random controls?", ""]
    pairs = [
        ("ORB5FVG_MES_MKT_BO_2R_1100", "ORB5FVG_MES_CLS_BO_2R_1100", "ORB5FVG_MES_RND_BO_2R_1100"),
        ("ORB5FVG_MNQ_MKT_BO_2R_1100", "ORB5FVG_MNQ_CLS_BO_2R_1100", "ORB5FVG_MNQ_RND_BO_2R_1100"),
        ("ORB5FVG_MES_MKT_BO_2R_FULL", "ORB5FVG_MES_CLS_BO_2R_FULL", None),
        ("ORB5FVG_MNQ_MKT_BO_2R_FULL", "ORB5FVG_MNQ_CLS_BO_2R_FULL", None),
        ("ORB5FVG_MES_LMT_BO_2R_1100", "ORB5FVG_MES_CLS_BO_2R_1100", "ORB5FVG_MES_RND_BO_2R_1100"),
        ("ORB5FVG_MNQ_LMT_BO_2R_1100", "ORB5FVG_MNQ_CLS_BO_2R_1100", "ORB5FVG_MNQ_RND_BO_2R_1100"),
    ]
    idx = oos_rows.set_index("trial")
    for fvg, cls, rnd in pairs:
        if fvg not in idx.index:
            continue
        a = idx.loc[fvg]
        parts = [f"- {fvg} OOS exp {fmt_money(a.avg_trade)} (n={int(a.trades)})"]
        if cls in idx.index:
            b = idx.loc[cls]
            beat = "YES" if (a.avg_trade is not None and b.avg_trade is not None and a.avg_trade > b.avg_trade) else "no"
            parts.append(f"vs {cls} {fmt_money(b.avg_trade)} (n={int(b.trades)}): FVG beats CLS? {beat}")
        if rnd and rnd in idx.index:
            c = idx.loc[rnd]
            beat = "YES" if (a.avg_trade is not None and c.avg_trade is not None and a.avg_trade > c.avg_trade) else "no"
            parts.append(f"vs {rnd} {fmt_money(c.avg_trade)} (n={int(c.trades)}): FVG beats RND? {beat}")
        lines.append("; ".join(parts) + ".")
    return "\n".join(lines)


def compare_block_v2(oos_rows: pd.DataFrame) -> str:
    lines = ["## Did the engulfing trigger beat the retest-only and random controls?", ""]
    pairs = [
        ("ORB5FVG2_MES_ENGW_C1_3R_1100", "ORB5FVG2_MES_NOENG_C1_3R_1100", "ORB5FVG2_MES_RND_C1_3R_1100"),
        ("ORB5FVG2_MNQ_ENGW_C1_3R_1100", "ORB5FVG2_MNQ_NOENG_C1_3R_1100", "ORB5FVG2_MNQ_RND_C1_3R_1100"),
        ("ORB5FVG2_MES_ENGB_C1_3R_1100", "ORB5FVG2_MES_NOENG_C1_3R_1100", "ORB5FVG2_MES_RND_C1_3R_1100"),
        ("ORB5FVG2_MNQ_ENGB_C1_3R_1100", "ORB5FVG2_MNQ_NOENG_C1_3R_1100", "ORB5FVG2_MNQ_RND_C1_3R_1100"),
        ("ORB5FVG2_MES_ENGW_C1_2R_1100", "ORB5FVG2_MES_NOENG_C1_3R_1100", "ORB5FVG2_MES_RND_C1_3R_1100"),
        ("ORB5FVG2_MNQ_ENGW_C1_2R_1100", "ORB5FVG2_MNQ_NOENG_C1_3R_1100", "ORB5FVG2_MNQ_RND_C1_3R_1100"),
    ]
    idx = oos_rows.set_index("trial")
    for eng, noeng, rnd in pairs:
        if eng not in idx.index:
            continue
        a = idx.loc[eng]
        parts = [f"- {eng} OOS exp {fmt_money(a.avg_trade)} (n={int(a.trades)})"]
        if noeng in idx.index:
            b = idx.loc[noeng]
            beat = "YES" if (a.avg_trade is not None and b.avg_trade is not None and a.avg_trade > b.avg_trade) else "no"
            parts.append(f"vs NOENG {fmt_money(b.avg_trade)} (n={int(b.trades)}): engulfing beats retest-only? {beat}")
        if rnd in idx.index:
            c = idx.loc[rnd]
            beat = "YES" if (a.avg_trade is not None and c.avg_trade is not None and a.avg_trade > c.avg_trade) else "no"
            parts.append(f"vs RND {fmt_money(c.avg_trade)} (n={int(c.trades)}): engulfing beats RND? {beat}")
        lines.append("; ".join(parts) + ".")
    return "\n".join(lines)


def ledger_table(oos_rows: pd.DataFrame) -> str:
    lines = [
        "",
        "| Trial | IS n | IS WR | IS PF | IS net $ | IS 2x | IS exp | OOS n | OOS WR | OOS PF | OOS net $ | OOS 2x | OOS exp | boot p | lucky frac | P500 1/2/3 | Verdict |",
        "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    for _, r in oos_rows.iterrows():
        lucky = r.get("lucky_frac_all_windows")
        lucky_s = "—" if lucky is None or (isinstance(lucky, float) and not np.isfinite(lucky)) else f"{lucky:.4f}"
        lines.append(
            f"| {r.trial} | {int(r.IS_trades)} | {r.IS_win_rate} | {r.IS_pf} | {fmt_money(r.IS_net_usd)} | {fmt_money(r.IS_net_usd_2x)} | {fmt_money(r.IS_avg_trade)} "
            f"| {int(r.trades)} | {r.win_rate} | {r.pf} | {fmt_money(r.net_usd)} | {fmt_money(r.net_usd_2x)} | {fmt_money(r.avg_trade)} "
            f"| {r.boot_p:.5f} | {lucky_s} | {r.P500_1ct}/{r.P500_2ct}/{r.P500_3ct} | {r.verdict} |"
        )
    return "\n".join(lines) + "\n"


def main():
    if "databento" in sys.modules:
        raise SystemExit("databento was imported; aborting")
    verify_prereg()
    print("loading 1-minute bars...", flush=True)
    data = {"MES": load_1m("MES"), "MNQ": load_1m("MNQ")}
    data_checks(data)

    print("=== Video 1 IS ===", flush=True)
    is_v1, tr_is_v1, d_is_v1, days_is_v1 = run_family_period(V1, V1.TRIALS, data, "IS", "orb5fvg")
    allowed_v1 = {c["id"] for c in V1.TRIALS if c["kind"] != "RND"}
    sel_v1 = select_primary(is_v1, allowed_v1, "ORB5FVG")
    (ROOT / "SELECTION_FROZEN_ORB5FVG.json").write_text(json.dumps(sel_v1, indent=2, default=str))
    print("froze", sel_v1, flush=True)
    audit_v1(data, tr_is_v1)

    print("=== Video 2 IS ===", flush=True)
    is_v2, tr_is_v2, d_is_v2, days_is_v2 = run_family_period(V2, V2.TRIALS, data, "IS", "orb5fvg2")
    allowed_v2 = {c["id"] for c in V2.TRIALS if c["kind"] not in ("RND", "NOENG")}
    sel_v2 = select_primary(is_v2, allowed_v2, "ORB5FVG2")
    (ROOT / "SELECTION_FROZEN_ORB5FVG2.json").write_text(json.dumps(sel_v2, indent=2, default=str))
    print("froze", sel_v2, flush=True)
    audit_v2(data, tr_is_v2)

    print("=== Video 1 OOS ===", flush=True)
    oos_v1, ex_v1 = attach_oos(V1, V1.TRIALS, data, is_v1, tr_is_v1, d_is_v1, days_is_v1, "orb5fvg", "v1")
    intro1 = (
        "Video 1: first 5-minute RTH candle range (wicks included) and a 1-minute FVG-defined break "
        "(not a close, not a wick alone), entered at candle 3's close in the primary, stop at the breakout "
        "candle wick, 2R primary. Shorts are an extrapolation. The 11:00 ET cutoff and one-trade-per-day cap "
        "are our assumptions. Close-based breakout and random-entry trials are controls."
    )
    write_results_md(
        "RESULTS — Video 1: 5-minute opening candle + 1-minute FVG breakout (ORB5FVG)",
        intro1, is_v1, oos_v1, sel_v1, ex_v1, "orb5fvg", "v1", compare_block_v1(oos_v1),
    )

    print("=== Video 2 OOS ===", flush=True)
    oos_v2, ex_v2 = attach_oos(V2, V2.TRIALS, data, is_v2, tr_is_v2, d_is_v2, days_is_v2, "orb5fvg2", "v2")
    intro2 = (
        "Video 2: FVG retest + engulfing. Same 09:30 ET 5-minute wick range and the same FVG-through-the-level "
        "definition as Video 1's primary. Then wait for a 1-minute retrace into the gap and a next-bar engulfing "
        "candle in the breakout direction; enter at that close; stop at FVG candle 1's wick; 3R primary. "
        "The video showed a short; longs are the exact mirror. The 15:55 window variant is our assumption. "
        "Retest-without-engulfing and random-entry trials are controls."
    )
    write_results_md(
        "RESULTS — Video 2: FVG retest + engulfing (ORB5FVG2)",
        intro2, is_v2, oos_v2, sel_v2, ex_v2, "orb5fvg2", "v2", compare_block_v2(oos_v2),
    )

    def counts(oos):
        v = oos.verdict.astype(str)
        surv = int(v.str.startswith("SURVIVES").sum())
        marg = int(v.str.contains("MARGINAL").sum())
        rej = int((v.str.startswith("REJECT") | v.str.contains("REJECT bookkeeping")).sum())
        return surv, marg, rej

    s1, m1, r1 = counts(oos_v1)
    s2, m2, r2 = counts(oos_v2)
    ledger = f"""
# Addendum 6+7 results — Video 1 ORB5FVG (20/20) and Video 2 ORB5FVG2 (12/12); none added

Frozen specifications hashed before any official P&L (see freeze notes above). Combined Bonferroni N = 46; threshold 0.05/46 ≈ 0.0010870. New Databento spend: $0. IS for both families, selection files, and audit samples were written before either family's OOS loop. Video 1 IS primary: `{sel_v1.get('trial')}`. Video 2 IS primary: `{sel_v2.get('trial')}`.

## Video 1 — 5-minute opening candle + 1-minute FVG breakout
{ledger_table(oos_v1)}
Evidence state (Video 1 official bookkeeping, including RND controls): {s1} SURVIVES, {m1} MARGINAL, remainder REJECT or control-bookkeeping. RND cannot be promoted. This family grants no trading, paper-alert, or live-rule authority.

## Video 2 — FVG retest + engulfing
{ledger_table(oos_v2)}
Evidence state (Video 2 official bookkeeping, including NOENG/RND controls): {s2} SURVIVES, {m2} MARGINAL, remainder REJECT or control-bookkeeping. RND cannot be promoted; NOENG cannot promote the engulfing rule. This family grants no trading, paper-alert, or live-rule authority.

Process note: No rule, parameter, cost, or threshold was changed after OOS was viewed. No new Databento request was made ($0 spend). Do not modify any *ONH* file.
"""
    append_ledger(ledger)
    print("appended ledger results", flush=True)
    print("DONE", flush=True)


if __name__ == "__main__":
    main()
