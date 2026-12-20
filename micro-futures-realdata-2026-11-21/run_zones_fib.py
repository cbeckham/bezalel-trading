"""Loose-zone + Fibonacci official trials. Cached processed bars only. No Databento."""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

import fib_engine as F
from run_zones import (
    COMM,
    COMM_STRESS,
    IS_END,
    KEYS,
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

assert "databento" not in sys.modules, "Databento must not be imported"

ROOT = Path("micro-futures-realdata-2026-11-21")
PROC = ROOT / "data" / "processed"
TRADES = ROOT / "trades"
TRADES.mkdir(exist_ok=True)
PREREG = ROOT / "PREREG_ADDENDUM_ZONES_FIB.md"
PREREG_SHA = "ccb4c16112ad8004d00f19a8b61ab5c8b941e751c610fdde7f1f1839fbbde54b"
N_TRIALS = 24
BONFERRONI = 0.05 / N_TRIALS

OFFICIAL = []
for inst in ("MES", "MNQ"):
    for tf in ("5m", "15m"):
        for entry in ("F50", "F618", "GP"):
            for tgt in ("IMP", "T40"):
                OFFICIAL.append({
                    "id": f"ZF_{inst}_{tf}_{entry}_{tgt}",
                    "inst": inst, "tf": tf, "entry": entry, "tgt": tgt,
                    "exploratory": False,
                })
assert len(OFFICIAL) == 24

EXPLORATORY_R1 = []
for inst in ("MES", "MNQ"):
    for tf in ("5m", "15m"):
        for entry in ("F618", "GP"):
            EXPLORATORY_R1.append({
                "id": f"ZF_{inst}_{tf}_{entry}_R1",
                "inst": inst, "tf": tf, "entry": entry, "tgt": "R1",
                "exploratory": True,
            })
assert len(EXPLORATORY_R1) == 8

TRADE_COLS = [
    "entry_time", "exit_time", "dir", "entry", "exit", "pts", "usd_gross_slip",
    "reason", "risk_usd", "tgt_kind", "confirm_time", "entry_level", "proximal",
    "distal", "anchor", "stop", "target", "impulse_extreme", "entry_kind", "date",
]


def verify_prereg():
    h = hashlib.sha256(PREREG.read_bytes()).hexdigest()
    if h != PREREG_SHA:
        raise SystemExit(f"prereg hash changed: {h}")
    stored = (ROOT / "PREREG_ADDENDUM_ZONES_FIB.sha256").read_text().split()[0]
    if stored != PREREG_SHA:
        raise SystemExit("sha256 file mismatch")
    return h


def load_calibration():
    p = ROOT / "CALIBRATION_ZONES_FIB.json"
    if not p.exists():
        raise SystemExit("CALIBRATION_ZONES_FIB.json missing; run calibrate_zones_fib.py first")
    cal = json.loads(p.read_text())
    if cal.get("prereg_sha256") != PREREG_SHA:
        raise SystemExit("calibration prereg hash mismatch")
    return int(cal["chosen_k"]), float(cal["chosen_M"]), float(cal["chosen_adj"]), cal


def load_bars(inst: str, tf: str) -> pd.DataFrame:
    p = PROC / f"{inst}_{tf}_rth.parquet"
    if not p.exists():
        raise SystemExit(f"MISSING cached file {p}; stopping. No download attempted. $0 spend.")
    d = pd.read_parquet(p)
    d.index = pd.DatetimeIndex(pd.to_datetime(d.index, utc=True)).tz_convert(TZ)
    d = d.sort_index()
    d["date"] = d.index.date
    return d


def write_trades(path, tr):
    if tr is None or len(tr) == 0:
        pd.DataFrame(columns=TRADE_COLS).to_csv(path, index=False)
    else:
        cols = [c for c in TRADE_COLS if c in tr.columns] + [c for c in tr.columns if c not in TRADE_COLS]
        tr[cols].to_csv(path, index=False)


def read_trades(path):
    tr = pd.read_csv(path)
    if len(tr) == 0:
        return pd.DataFrame(columns=TRADE_COLS)
    return tr


def build_universe(k, M, adj):
    print(f"loading cached bars; forming impulses k={k} M={M} adj={adj} (no Databento)...", flush=True)
    uni = {}
    for inst in ("MES", "MNQ"):
        d1 = load_bars(inst, "1m")
        days_1m = {dt: g.drop(columns=["date"]) for dt, g in d1.groupby("date", sort=True)}
        uni[inst] = {"1m": d1, "days_1m": days_1m, "tf": {}}
        for tf in ("5m", "15m"):
            sig = load_bars(inst, tf)
            sig["atr"] = F.wilder_atr(sig.high.values, sig.low.values, sig.close.values, 14)
            days_sig = {dt: g.drop(columns=["date"]) for dt, g in sig.groupby("date", sort=True)}
            impulses_by_date = {}
            recs = []
            zid = 0
            for dt, day in days_sig.items():
                zs = F.find_impulses_day(day, tf, k, M, adj)
                for z in zs:
                    z["zid_imp"] = zid
                    z["date"] = dt
                    zid += 1
                    recs.append(z)
                impulses_by_date[dt] = zs
            dates = sorted(days_1m)
            armed = {}
            for entry in ("F50", "F618", "GP"):
                by_date = {}
                sid = 0
                for dt, zs in impulses_by_date.items():
                    armed_list = F.arm_setups(zs, entry)
                    for z in armed_list:
                        z["zid"] = sid
                        z["date"] = dt
                        sid += 1
                    by_date[dt] = armed_list
                armed[entry] = by_date
            uni[inst]["tf"][tf] = {
                "sig": sig,
                "days_sig": days_sig,
                "impulses_by_date": impulses_by_date,
                "impulses": recs,
                "armed": armed,
                "dates": dates,
            }
            n_is = sum(1 for d in dates if d <= IS_END)
            n_oos = sum(1 for d in dates if d >= OOS_START)
            print(
                inst, tf, "sessions", len(dates), "IS", n_is, "OOS", n_oos,
                "impulses", len(recs),
                "F50", sum(len(v) for v in armed["F50"].values()),
                "F618", sum(len(v) for v in armed["F618"].values()),
                "GP", sum(len(v) for v in armed["GP"].values()),
                flush=True,
            )
    assert "databento" not in sys.modules
    return uni


def setup_skip_stats(setups_by_date, inst, slip, tgt, dates):
    cap = imp = formed = 0
    risks = []
    date_set = set(dates)
    for dt, zs in setups_by_date.items():
        if dt not in date_set:
            continue
        for z in zs:
            formed += 1
            plan = F._target_and_risk(z, inst, slip, tgt)
            if plan is None:
                stop = z["anchor"] - z["d"] * F.TICK
                planned_entry = z["entry_level"] + z["d"] * slip
                risk_pts = z["d"] * (planned_entry - stop)
                risk_usd = risk_pts * F.PV[inst] if risk_pts > 0 else 0.0
                if risk_pts <= 0 or risk_usd > F.MAX_RISK:
                    cap += 1
                else:
                    imp += 1
            else:
                risks.append(plan["risk_usd"])
    return {
        "setups_armed": formed,
        "skipped_cap": cap,
        "skipped_imp": imp,
        "median_planned_risk_usd": (round(float(np.median(risks)), 2) if risks else None),
    }


def run_period(uni, cfg, period, slip_ticks, control=False, control_idx=None):
    inst, tf, entry, tgt = cfg["inst"], cfg["tf"], cfg["entry"], cfg["tgt"]
    pack = uni[inst]["tf"][tf]
    dates = split_dates(pack["dates"], period)
    date_set = set(dates)
    days_1m = uni[inst]["days_1m"]
    slip = F.TICK * slip_ticks
    setups_by_date = pack["armed"][entry]
    trades = []
    for dt in dates:
        day1 = days_1m.get(dt)
        if day1 is None or not len(day1):
            continue
        today = list(setups_by_date.get(dt, []))
        day_tr = F.simulate_day(
            day1, today, inst, slip, tgt,
            control_idx=control_idx if control else None,
        )
        for tr in day_tr:
            tr["date"] = dt
        trades.extend(day_tr)
    tdf = pd.DataFrame(trades)
    skips = setup_skip_stats(setups_by_date, inst, slip, tgt, date_set)
    return tdf, dates, skips


def assign_controls(uni, cfg):
    inst, tf, entry = cfg["inst"], cfg["tf"], cfg["entry"]
    pack = uni[inst]["tf"][tf]
    rng = np.random.default_rng(SEED)
    return F.assign_control_indices(pack["armed"][entry], uni[inst]["days_1m"], rng)


def verdict(is_row, oos_row, boot_p):
    gates = {
        "is_net_pos": bool(is_row["net_usd"] > 0),
        "is_net_2x_pos": bool(is_row["net_usd_2x"] > 0),
        "oos_net_pos": bool(oos_row["net_usd"] > 0),
        "oos_net_2x_pos": bool(oos_row["net_usd_2x"] > 0),
        "oos_pf_gt_1_2": bool(pf_num(oos_row["pf"]) > 1.2),
        "oos_trades_ge_200": bool(oos_row["trades"] >= 200),
        "boot_bonferroni": bool(boot_p < BONFERRONI),
    }
    if all(gates.values()):
        v = "SURVIVES -> review only"
    elif is_row["net_usd"] > 0 and oos_row["net_usd"] > 0:
        v = "MARGINAL (net>0 both periods at base, failed other gate)"
    else:
        v = "REJECT"
    return v, gates


def audit_is(uni, is_trades):
    lines = [
        "# Implementation audit samples — loose zones + Fibonacci (IS)",
        "",
        "Checked after IS results were written and before OOS was treated as final.",
        "",
    ]
    picks = []
    for tid in ("ZF_MES_5m_F618_T40", "ZF_MES_15m_F50_IMP", "ZF_MNQ_5m_GP_T40"):
        tr = is_trades.get(tid)
        if tr is None or len(tr) == 0:
            lines += [f"## {tid}", "No IS trades.", ""]
            continue
        # prefer a target, a stop, and a time exit if available
        reasons = list(tr["reason"]) if "reason" in tr.columns else []
        idxs = [0]
        if len(tr) >= 3:
            idxs.append(len(tr) // 2)
        for reason in ("stop", "target", "time"):
            hits = [i for i, r in enumerate(reasons) if r == reason]
            if hits and hits[0] not in idxs:
                idxs.append(hits[0])
        for k in idxs[:3]:
            picks.append((tid, tr.iloc[k], k))

    for tid, row, k in picks:
        inst = "MES" if "MES" in tid else "MNQ"
        tf = "5m" if "_5m_" in tid else "15m"
        lines.append(f"## {tid} IS trade #{k + 1}")
        lines.append(
            f"dir={int(row['dir'])} entry={row['entry']} exit={row['exit']} pts={row['pts']} "
            f"usd_gross_slip={row['usd_gross_slip']} reason={row['reason']} "
            f"entry_time={row['entry_time']} exit_time={row['exit_time']} "
            f"confirm_time={row['confirm_time']} entry_level={row['entry_level']} "
            f"anchor={row['anchor']} stop={row['stop']} target={row['target']} "
            f"risk_usd={row['risk_usd']} impulse_extreme={row['impulse_extreme']}"
        )
        sig = uni[inst]["tf"][tf]["sig"]
        ct = pd.Timestamp(row["confirm_time"])
        ct = ct.tz_localize(TZ) if ct.tzinfo is None else ct.tz_convert(TZ)
        tfm = 5 if tf == "5m" else 15
        win = sig[(sig.index >= ct - pd.Timedelta(minutes=tfm * 10)) &
                  (sig.index <= ct + pd.Timedelta(minutes=tfm * 4))]
        lines.append(f"### {tf} bars around confirmation")
        lines.append(win[["open", "high", "low", "close", "volume"]].to_string())
        d1 = uni[inst]["1m"]
        et = pd.Timestamp(row["entry_time"])
        xt = pd.Timestamp(row["exit_time"])
        et = et.tz_localize(TZ) if et.tzinfo is None else et.tz_convert(TZ)
        xt = xt.tz_localize(TZ) if xt.tzinfo is None else xt.tz_convert(TZ)
        w1 = d1[(d1.index >= et - pd.Timedelta(minutes=5)) &
                (d1.index <= min(et + pd.Timedelta(minutes=8), xt + pd.Timedelta(minutes=1)))]
        lines.append("### 1m bars around entry")
        lines.append(w1[["open", "high", "low", "close", "volume"]].to_string())
        d = int(row["dir"])
        slip = 0.25
        planned_entry = float(row["entry_level"]) + d * slip
        lines.append(
            f"Check: planned entry entry_level+1 tick = {planned_entry}; "
            f"recorded entry {row['entry']}; match={abs(planned_entry - float(row['entry'])) < 1e-9}."
        )
        if row["reason"] == "target":
            lines.append(f"Check: target fill should equal target {row['target']}; recorded exit {row['exit']}.")
        if row["reason"] == "stop":
            lines.append("Check: stop-first convention; entry-bar stop fill is stop − d×tick.")
        if row["reason"] == "time":
            lines.append("Check: time exit should be last 1m close − d×tick.")
        lines.append("")
    (ROOT / "AUDIT_SAMPLES_ZONES_FIB.md").write_text("\n".join(lines) + "\n")
    print("wrote AUDIT_SAMPLES_ZONES_FIB.md", flush=True)


def run_is(uni, trials):
    is_rows = []
    is_trades = {}
    is_daily = {}
    t0 = time.time()
    for cfg in trials:
        tr, days, skips = run_period(uni, cfg, "IS", 1, control=False)
        m, daily = metrics(tr, COMM, days)
        trs, _, _ = run_period(uni, cfg, "IS", 2, control=False)
        ms, _ = metrics(trs, COMM_STRESS, days)
        write_trades(TRADES / f"IS_{cfg['id']}.csv", tr)
        row = {
            "trial": cfg["id"], "inst": cfg["inst"], "tf": cfg["tf"],
            "entry": cfg["entry"], "tgt": cfg["tgt"],
            **{k: m.get(k) for k in KEYS},
            "net_usd_2x": ms.get("net_usd"), "pf_2x": ms.get("pf"),
            **{f"z_{k}": skips[k] for k in skips},
        }
        is_rows.append(row)
        is_trades[cfg["id"]] = tr
        is_daily[cfg["id"]] = daily
        print(
            cfg["id"], "IS trades", m["trades"], "net", m["net_usd"], "wr", m["win_rate"],
            "be", m["be_win_rate"], "pf", m["pf"], "2x", ms.get("net_usd"),
            "armed", skips["setups_armed"], "cap", skips["skipped_cap"],
            flush=True,
        )
    IS = pd.DataFrame(is_rows)
    IS.to_csv(ROOT / "results_zonesfib_IS.csv", index=False)
    print("wrote results_zonesfib_IS.csv in", round(time.time() - t0, 1), "s", flush=True)
    audit_is(uni, is_trades)
    (ROOT / "trades" / "_zonesfib_is_ready.json").write_text(json.dumps({"ok": True, "trials": list(is_trades)}))
    return IS, is_trades, is_daily


def run_oos(uni, IS, is_trades, is_daily, trials, extras_path, csv_path, official=True):
    oos_rows = []
    extras = {}
    t0 = time.time()
    for cfg in trials:
        tid = cfg["id"]
        tr, days, skips = run_period(uni, cfg, "OOS", 1, control=False)
        m, daily = metrics(tr, COMM, days)
        trs, _, _ = run_period(uni, cfg, "OOS", 2, control=False)
        ms, _ = metrics(trs, COMM_STRESS, days)
        write_trades(TRADES / f"OOS_{tid}.csv", tr)
        p = net_of(tr, COMM)
        boot_p = bootstrap_pvalue(p)
        is_row = IS.set_index("trial").loc[tid]
        v, gates = verdict(is_row, {**m, "net_usd_2x": ms.get("net_usd")}, boot_p)

        full_days = uni[cfg["inst"]]["tf"][cfg["tf"]]["dates"]
        parts = [x for x in (is_trades[tid], tr) if x is not None and len(x)]
        full_tr = pd.concat(parts, ignore_index=True) if parts else pd.DataFrame()
        if len(full_tr):
            pfull = net_of(full_tr, COMM)
            dfull = pfull.groupby(pd.to_datetime(full_tr["date"]).dt.date).sum().reindex(full_days, fill_value=0.0)
        else:
            dfull = pd.Series(0.0, index=full_days)
        lucky_all = lucky_windows(dfull, full_tr)
        lucky_is = lucky_windows(is_daily[tid], is_trades[tid])
        lucky_oos = lucky_windows(daily, tr)
        mc = {f"n{n}": mc_fixed_n(daily.values if len(daily) else np.array([0.0]), n) for n in (1, 2, 3)}

        cidx = assign_controls(uni, cfg)
        ctr_is, days_is, _ = run_period(uni, cfg, "IS", 1, control=True, control_idx=cidx)
        ctr_oos, days_oos, _ = run_period(uni, cfg, "OOS", 1, control=True, control_idx=cidx)
        cm_is, _ = metrics(ctr_is, COMM, days_is)
        cm_oos, _ = metrics(ctr_oos, COMM, days_oos)
        write_trades(TRADES / f"IS_C_{tid}.csv", ctr_is)
        write_trades(TRADES / f"OOS_C_{tid}.csv", ctr_oos)

        oos_exp = m["avg_trade"]
        ctrl_exp = cm_oos["avg_trade"]
        beats = (oos_exp is not None and ctrl_exp is not None and oos_exp > ctrl_exp)

        extras[tid] = {
            "lucky_full": lucky_all,
            "lucky_IS": lucky_is,
            "lucky_OOS": lucky_oos,
            "mc": mc,
            "boot_p": boot_p,
            "gates": {k: bool(vv) for k, vv in gates.items()},
            "skips_oos": skips,
            "control_IS": {k: cm_is.get(k) for k in ("trades", "net_usd", "avg_trade", "pf", "win_rate")},
            "control_OOS": {k: cm_oos.get(k) for k in ("trades", "net_usd", "avg_trade", "pf", "win_rate")},
            "official_IS_avg": None if pd.isna(is_row["avg_trade"]) else float(is_row["avg_trade"]),
            "control_IS_avg": cm_is["avg_trade"],
            "official_OOS_avg": oos_exp,
            "control_OOS_avg": ctrl_exp,
            "oos_beats_ctrl": bool(beats),
            "verdict": v,
            "exploratory": (not official),
        }
        row = {
            "trial": tid, "inst": cfg["inst"], "tf": cfg["tf"],
            "entry": cfg["entry"], "tgt": cfg["tgt"],
            **{k: m.get(k) for k in KEYS},
            "net_usd_2x": ms.get("net_usd"), "pf_2x": ms.get("pf"),
            "boot_p": boot_p,
            "lucky_frac_all_windows": lucky_all["frac_all_windows"],
            "lucky_frac_active": lucky_all["frac_of_active"],
            "lucky_n": lucky_all["n_lucky"],
            "lucky_windows": lucky_all["n_windows"],
            "P500_1ct": mc["n1"]["P_plus500pct"],
            "P500_2ct": mc["n2"]["P_plus500pct"],
            "P500_3ct": mc["n3"]["P_plus500pct"],
            "Pruin_1ct": mc["n1"]["P_ruin_lt500"],
            "Pruin_2ct": mc["n2"]["P_ruin_lt500"],
            "Pruin_3ct": mc["n3"]["P_ruin_lt500"],
            "ctrl_oos_avg": ctrl_exp,
            "ctrl_oos_net": cm_oos["net_usd"],
            "ctrl_oos_trades": cm_oos["trades"],
            "oos_beats_ctrl": beats,
            "verdict": v,
            **{f"z_{k}": skips[k] for k in skips},
        }
        oos_rows.append(row)
        print(
            tid, "OOS trades", m["trades"], "net", m["net_usd"], "wr", m["win_rate"],
            "pf", m["pf"], "2x", ms.get("net_usd"), "boot_p", round(boot_p, 5),
            "beats_ctrl", beats, v, flush=True,
        )
    OOS = pd.DataFrame(oos_rows)
    OOS.to_csv(csv_path, index=False)
    (ROOT / extras_path).write_text(json.dumps(extras, indent=1, default=str))
    print("wrote", csv_path, "and", extras_path, "in", round(time.time() - t0, 1), "s", flush=True)
    return OOS, extras


def reload_is(uni, trials, is_path):
    IS = pd.read_csv(is_path)
    is_trades, is_daily = {}, {}
    for cfg in trials:
        tr = read_trades(TRADES / f"IS_{cfg['id']}.csv")
        is_trades[cfg["id"]] = tr
        days = split_dates(uni[cfg["inst"]]["tf"][cfg["tf"]]["dates"], "IS")
        _, daily = metrics(tr, COMM, days) if len(tr) else (None, pd.Series(0.0, index=days))
        is_daily[cfg["id"]] = daily
    return IS, is_trades, is_daily


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", choices=["is", "oos", "all", "r1"], default="all")
    args = ap.parse_args()
    verify_prereg()
    k, M, adj, cal = load_calibration()
    print("prereg ok; calibrated k,M,adj =", k, M, adj, flush=True)
    uni = build_universe(k, M, adj)
    is_path = ROOT / "results_zonesfib_IS.csv"

    if args.stage in ("is", "all"):
        IS, is_trades, is_daily = run_is(uni, OFFICIAL)
        print("IS stage complete. Audit AUDIT_SAMPLES_ZONES_FIB.md before treating OOS as final.", flush=True)
        if args.stage == "is":
            assert "databento" not in sys.modules
            print("CONFIRMED: databento was never imported. $0 new spend.", flush=True)
            return
    else:
        IS, is_trades, is_daily = reload_is(uni, OFFICIAL, is_path)

    if args.stage in ("oos", "all"):
        OOS, extras = run_oos(
            uni, IS, is_trades, is_daily, OFFICIAL,
            extras_path="extras_zonesfib.json",
            csv_path=ROOT / "results_zonesfib_OOS.csv",
            official=True,
        )
        print(OOS[["trial", "trades", "win_rate", "net_usd", "pf", "boot_p",
                   "lucky_frac_all_windows", "P500_1ct", "ctrl_oos_avg",
                   "oos_beats_ctrl", "verdict"]].to_string(), flush=True)

    if args.stage in ("r1", "all"):
        # Exploratory R1 after official results exist
        if args.stage == "r1":
            # still need IS for R1
            pass
        print("running exploratory R1 family (cannot pass)...", flush=True)
        IS_r1, is_tr_r1, is_d_r1 = run_is_exploratory(uni, EXPLORATORY_R1)
        run_oos(
            uni, IS_r1, is_tr_r1, is_d_r1, EXPLORATORY_R1,
            extras_path="extras_zonesfib_R1_exploratory.json",
            csv_path=ROOT / "results_zonesfib_R1_exploratory.csv",
            official=False,
        )

    assert "databento" not in sys.modules
    print("CONFIRMED: databento was never imported. $0 new spend.", flush=True)


def run_is_exploratory(uni, trials):
    is_rows = []
    is_trades = {}
    is_daily = {}
    for cfg in trials:
        tr, days, skips = run_period(uni, cfg, "IS", 1, control=False)
        m, daily = metrics(tr, COMM, days)
        trs, _, _ = run_period(uni, cfg, "IS", 2, control=False)
        ms, _ = metrics(trs, COMM_STRESS, days)
        write_trades(TRADES / f"IS_{cfg['id']}.csv", tr)
        row = {
            "trial": cfg["id"], "inst": cfg["inst"], "tf": cfg["tf"],
            "entry": cfg["entry"], "tgt": cfg["tgt"],
            **{k: m.get(k) for k in KEYS},
            "net_usd_2x": ms.get("net_usd"), "pf_2x": ms.get("pf"),
            **{f"z_{k}": skips[k] for k in skips},
        }
        is_rows.append(row)
        is_trades[cfg["id"]] = tr
        is_daily[cfg["id"]] = daily
        print(cfg["id"], "EXPL IS trades", m["trades"], "net", m["net_usd"], "pf", m["pf"], flush=True)
    IS = pd.DataFrame(is_rows)
    IS.to_csv(ROOT / "results_zonesfib_R1_IS_exploratory.csv", index=False)
    return IS, is_trades, is_daily


if __name__ == "__main__":
    main()
