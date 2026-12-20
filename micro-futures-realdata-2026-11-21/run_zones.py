"""Zone addendum backtest. Cached processed bars only. Does not import or call Databento."""
from __future__ import annotations

import argparse
import json
import sys
from datetime import time as dtime
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

import zone_engine as Z

assert "databento" not in sys.modules, "Databento must not be imported"

ROOT = Path("micro-futures-realdata-2026-11-21")
PROC = ROOT / "data" / "processed"
TRADES = ROOT / "trades"
TRADES.mkdir(exist_ok=True)
TZ = "America/New_York"

IS_END = pd.Timestamp("2023-12-29").date()
OOS_START = pd.Timestamp("2024-01-02").date()
N_TRIALS = 16
BONFERRONI = 0.05 / N_TRIALS
SEED = 20261121
COMM = 1.30
COMM_STRESS = 2.60
PREREG_SHA = "000fa8951f8f73b380c30127cc1b7cba635b915f2e8dbc8cb0095e340fb4ad79"

TRIALS = []
for inst in ("MES", "MNQ"):
    for tf in ("5m", "15m"):
        for tgt in ("T40", "R1", "R2", "IMP"):
            TRIALS.append({
                "id": f"Z_{inst}_{tf}_{tgt}",
                "inst": inst,
                "tf": tf,
                "tgt": tgt,
            })
assert len(TRIALS) == 16


def load_bars(inst: str, tf: str) -> pd.DataFrame:
    p = PROC / f"{inst}_{tf}_rth.parquet"
    d = pd.read_parquet(p)
    d.index = pd.DatetimeIndex(pd.to_datetime(d.index, utc=True)).tz_convert(TZ)
    d = d.sort_index()
    d["date"] = d.index.date
    return d


def split_dates(dates, period):
    if period == "IS":
        return [x for x in dates if x <= IS_END]
    if period == "OOS":
        return [x for x in dates if x >= OOS_START]
    return list(dates)


def net_of(tr, comm):
    if tr is None or len(tr) == 0:
        return pd.Series(dtype=float)
    return (tr.usd_gross_slip - comm).astype(float)


def losing_streak(p: pd.Series) -> int:
    if len(p) == 0:
        return 0
    longest = cur = 0
    for x in p.values:
        if x <= 0:
            cur += 1
            longest = max(longest, cur)
        else:
            cur = 0
    return int(longest)


def metrics(tr, comm, alldays):
    p = net_of(tr, comm)
    empty = {
        "trades": 0, "win_rate": None, "avg_win": None, "avg_loss": None,
        "be_win_rate": None, "pf": None, "net_usd": 0.0, "avg_trade": None,
        "t_stat": None, "max_dd_usd": 0.0, "sharpe_ann": None, "sr_daily": 0.0,
        "skew": 0.0, "kurt": 3.0, "ndays": len(alldays),
        "longest_lose_streak": 0, "worst_day_usd": 0.0,
        "median_risk_usd": None,
    }
    if len(p) == 0:
        return empty, pd.Series(0.0, index=alldays)
    w, ls = p[p > 0], p[p <= 0]
    dates = pd.to_datetime(tr["date"]).dt.date
    daily = p.groupby(dates).sum().reindex(alldays, fill_value=0.0)
    eq = daily.cumsum()
    dd = float((eq - eq.cummax()).min()) if len(eq) else 0.0
    sr_d = float(daily.mean() / daily.std()) if daily.std() > 0 else 0.0
    pf = float(w.sum() / -ls.sum()) if ls.sum() < 0 else (np.inf if w.sum() > 0 else None)
    t_stat = float(p.mean() / (p.std(ddof=1) / np.sqrt(len(p)))) if len(p) > 2 and p.std(ddof=1) > 0 else 0.0
    aw = float(w.mean()) if len(w) else 0.0
    al = float(ls.mean()) if len(ls) else 0.0
    be = abs(al) / (aw + abs(al)) if (aw + abs(al)) > 0 else None
    med_risk = float(tr["risk_usd"].median()) if "risk_usd" in tr.columns and len(tr) else None
    return {
        "trades": int(len(p)),
        "win_rate": round(float(len(w) / len(p)), 3),
        "avg_win": round(aw, 2),
        "avg_loss": round(al, 2),
        "be_win_rate": (round(be, 3) if be is not None else None),
        "pf": None if pf is None else (round(pf, 3) if np.isfinite(pf) else "inf"),
        "net_usd": round(float(p.sum()), 2),
        "avg_trade": round(float(p.mean()), 2),
        "t_stat": round(t_stat, 2),
        "max_dd_usd": round(dd, 2),
        "sharpe_ann": round(sr_d * np.sqrt(252), 2),
        "sr_daily": sr_d,
        "skew": float(stats.skew(daily)),
        "kurt": float(stats.kurtosis(daily, fisher=False)),
        "ndays": int(len(daily)),
        "longest_lose_streak": losing_streak(p),
        "worst_day_usd": round(float(daily.min()), 2),
        "median_risk_usd": (round(med_risk, 2) if med_risk is not None else None),
    }, daily


def bootstrap_pvalue(p, n=20000, seed=SEED):
    if len(p) == 0:
        return 1.0
    m = float(p.mean())
    if m <= 0:
        return 1.0
    z = p.values - m
    rng = np.random.default_rng(seed)
    means = np.array([rng.choice(z, size=len(z), replace=True).mean() for _ in range(n)])
    return float((1 + np.sum(means >= m)) / (n + 1))


def lucky_windows(daily: pd.Series, tr: pd.DataFrame, comm=COMM, window=40, min_trades=10, wr=0.70):
    if tr is None or len(tr) == 0 or len(daily) < window:
        return {"n_windows": max(0, len(daily) - window + 1) if len(daily) else 0,
                "n_with_min_trades": 0, "n_lucky": 0,
                "frac_all_windows": (0.0 if len(daily) >= window else None),
                "frac_of_active": None}
    dates = list(daily.index)
    td = pd.to_datetime(tr["date"]).dt.date
    pnl = (tr.usd_gross_slip - comm).astype(float)
    recs = list(zip(td, pnl))
    lucky = active = 0
    n = len(dates) - window + 1
    for i in range(n):
        wdates = set(dates[i:i + window])
        trades = [x for x in recs if x[0] in wdates]
        if len(trades) < min_trades:
            continue
        active += 1
        wins = sum(1 for x in trades if x[1] > 0)
        net = sum(x[1] for x in trades)
        if wins / len(trades) >= wr and net > 0:
            lucky += 1
    return {
        "n_windows": int(n),
        "n_with_min_trades": int(active),
        "n_lucky": int(lucky),
        "frac_all_windows": (round(lucky / n, 4) if n else None),
        "frac_of_active": (round(lucky / active, 4) if active else None),
    }


def mc_fixed_n(daily, n_contracts, start=2000, n_paths=10000, sessions=40, seed=SEED):
    rng = np.random.default_rng(seed)
    arr = np.asarray(daily, dtype=float) * n_contracts
    if len(arr) == 0:
        arr = np.array([0.0])
    ruin = hit = 0
    ends = np.empty(n_paths)
    for i in range(n_paths):
        eq = float(start)
        path = rng.choice(arr, sessions)
        for d in path:
            eq += d
            if eq < 500:
                break
        ruin += eq < 500
        hit += eq >= 6 * start
        ends[i] = eq
    return {
        "n_contracts": n_contracts,
        "P_ruin_lt500": round(ruin / n_paths, 4),
        "P_plus500pct": round(hit / n_paths, 4),
        "median_end": round(float(np.median(ends)), 0),
    }


def pf_num(x):
    try:
        v = float(x)
        return v if np.isfinite(v) else 0.0
    except (TypeError, ValueError):
        return 0.0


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


def verify_prereg():
    import hashlib
    h = hashlib.sha256((ROOT / "PREREG_ADDENDUM_ZONES.md").read_bytes()).hexdigest()
    if h != PREREG_SHA:
        raise SystemExit(f"prereg hash changed: {h}")
    stored = (ROOT / "PREREG_ADDENDUM_ZONES.sha256").read_text().split()[0]
    if stored != PREREG_SHA:
        raise SystemExit("sha256 file mismatch")
    return h


def build_universe():
    print("loading cached 1m/5m/15m bars (no Databento)...", flush=True)
    uni = {}
    for inst in ("MES", "MNQ"):
        d1 = load_bars(inst, "1m")
        days_1m = {dt: g.drop(columns=["date"]) for dt, g in d1.groupby("date", sort=True)}
        uni[inst] = {"1m": d1, "days_1m": days_1m, "tf": {}}
        for tf in ("5m", "15m"):
            sig = load_bars(inst, tf)
            sig["atr"] = Z.wilder_atr(sig.high.values, sig.low.values, sig.close.values, 14)
            days_sig = {dt: g.drop(columns=["date"]) for dt, g in sig.groupby("date", sort=True)}
            zones_by_date = {}
            recs = []
            zid = 0
            for dt, day in days_sig.items():
                zs = Z.find_zones_day(day, tf)
                for z in zs:
                    z["zid"] = zid
                    z["date"] = dt
                    zid += 1
                    recs.append(z)
                zones_by_date[dt] = zs
            dates = sorted(days_1m)
            uni[inst]["tf"][tf] = {
                "sig": sig,
                "days_sig": days_sig,
                "zones_by_date": zones_by_date,
                "zones": recs,
                "dates": dates,
            }
            print(inst, tf, "sessions", len(dates), "zones", len(recs),
                  "IS", sum(1 for d in dates if d <= IS_END),
                  "OOS", sum(1 for d in dates if d >= OOS_START), flush=True)
    assert "databento" not in sys.modules
    return uni


def zone_skip_stats(zones, inst, slip, tgt, dates):
    cap = imp = formed = 0
    risks = []
    for z in zones:
        if z["date"] not in dates and not (hasattr(dates, "__contains__") and z["date"] in set(dates)):
            continue
        formed += 1
        plan = Z._target_and_risk(z["d"], z["proximal"], z["distal"], z["impulse_extreme"], inst, slip, tgt)
        if plan is None:
            stop = z["distal"] - z["d"] * Z.TICK
            planned_entry = z["proximal"] + z["d"] * slip
            risk_pts = z["d"] * (planned_entry - stop)
            risk_usd = risk_pts * Z.PV[inst] if risk_pts > 0 else 0.0
            if risk_pts <= 0 or risk_usd > Z.MAX_RISK:
                cap += 1
            else:
                imp += 1
        else:
            risks.append(plan["risk_usd"])
    return {
        "zones_formed": formed,
        "skipped_cap": cap,
        "skipped_imp": imp,
        "median_planned_risk_usd": (round(float(np.median(risks)), 2) if risks else None),
    }


def run_period(uni, cfg, period, slip_ticks, control=False, carry=False, control_idx=None):
    inst, tf, tgt = cfg["inst"], cfg["tf"], cfg["tgt"]
    pack = uni[inst]["tf"][tf]
    dates = split_dates(pack["dates"], period)
    date_set = set(dates)
    days_1m = uni[inst]["days_1m"]
    slip = Z.TICK * slip_ticks
    trades = []
    pending_carry = []
    prev_close = None
    prev_in_period = False
    all_dates = pack["dates"]
    for dt in all_dates:
        day1 = days_1m.get(dt)
        if day1 is None or not len(day1):
            pending_carry = []
            prev_close = None
            continue
        in_period = dt in date_set
        today = list(pack["zones_by_date"].get(dt, []))
        if carry and pending_carry:
            nxt_open = float(day1.open.iloc[0])
            if prev_close is not None and Z.overnight_gap_ok(prev_close, nxt_open):
                carried = []
                for z in pending_carry:
                    z2 = dict(z)
                    z2["first_watch_time"] = day1.index[0]
                    z2["carried"] = True
                    carried.append(z2)
                today = carried + today
            pending_carry = []
        if in_period:
            day_tr = Z.simulate_day(day1, today, inst, slip, tgt, control_idx=control_idx if control else None)
            for tr in day_tr:
                tr["date"] = dt
            trades.extend(day_tr)
        if carry and not control:
            pending_carry = Z._unused_fresh_end_of_day(day1, today)
        else:
            pending_carry = []
        prev_close = float(day1.close.iloc[-1])
    tdf = pd.DataFrame(trades)
    skips = zone_skip_stats(pack["zones"], inst, slip, tgt, date_set)
    return tdf, dates, skips


def assign_controls(uni, cfg):
    inst, tf = cfg["inst"], cfg["tf"]
    pack = uni[inst]["tf"][tf]
    rng = np.random.default_rng(SEED)
    return Z.assign_control_indices(pack["zones_by_date"], uni[inst]["days_1m"], rng)


TRADE_COLS = [
    "entry_time", "exit_time", "dir", "entry", "exit", "pts", "usd_gross_slip",
    "reason", "risk_usd", "tgt_kind", "confirm_time", "proximal", "distal",
    "stop", "target", "date",
]

def write_trades(path, tr):
    if tr is None or len(tr) == 0:
        pd.DataFrame(columns=TRADE_COLS).to_csv(path, index=False)
    else:
        tr.to_csv(path, index=False)


def read_trades(path):
    tr = pd.read_csv(path)
    if len(tr) == 0:
        return pd.DataFrame(columns=TRADE_COLS)
    return tr


def audit_is(uni, is_trades):
    lines = ["# Implementation audit samples — zone addendum (IS)", "",
             "Checked after IS results were written and before OOS was treated as final.", ""]
    picks = []
    for tid in ("Z_MES_5m_T40", "Z_MES_15m_T40"):
        tr = is_trades.get(tid)
        if tr is None or len(tr) == 0:
            lines += [f"## {tid}", "No IS trades.", ""]
            continue
        # first trade and a later mid-sample trade if at least 3 exist
        idxs = [0]
        if len(tr) >= 3:
            idxs.append(len(tr) // 2)
        for k in idxs:
            row = tr.iloc[k]
            picks.append((tid, row, k))

    for tid, row, k in picks:
        inst = "MES" if "MES" in tid else "MNQ"
        tf = "5m" if "_5m_" in tid else "15m"
        lines.append(f"## {tid} IS trade #{k + 1}")
        lines.append(
            f"dir={int(row['dir'])} entry={row['entry']} exit={row['exit']} pts={row['pts']} "
            f"usd_gross_slip={row['usd_gross_slip']} reason={row['reason']} "
            f"entry_time={row['entry_time']} exit_time={row['exit_time']} "
            f"confirm_time={row['confirm_time']} proximal={row['proximal']} distal={row['distal']} "
            f"stop={row['stop']} target={row['target']} risk_usd={row['risk_usd']}"
        )
        # signal bars around confirm
        sig = uni[inst]["tf"][tf]["sig"]
        ct = pd.Timestamp(row["confirm_time"])
        if ct.tzinfo is None:
            ct = ct.tz_localize(TZ)
        else:
            ct = ct.tz_convert(TZ)
        win = sig[(sig.index >= ct - pd.Timedelta(minutes=TF_window(tf) * 8)) &
                  (sig.index <= ct + pd.Timedelta(minutes=TF_window(tf) * 4))]
        lines.append(f"### {tf} bars around confirmation")
        lines.append(win[["open", "high", "low", "close", "volume"]].to_string())
        d1 = uni[inst]["1m"]
        et = pd.Timestamp(row["entry_time"])
        xt = pd.Timestamp(row["exit_time"])
        if et.tzinfo is None:
            et = et.tz_localize(TZ)
        else:
            et = et.tz_convert(TZ)
        if xt.tzinfo is None:
            xt = xt.tz_localize(TZ)
        else:
            xt = xt.tz_convert(TZ)
        w1 = d1[(d1.index >= et - pd.Timedelta(minutes=5)) & (d1.index <= min(et + pd.Timedelta(minutes=8), xt + pd.Timedelta(minutes=1)))]
        lines.append("### 1m bars around entry")
        lines.append(w1[["open", "high", "low", "close", "volume"]].to_string())
        # manual expectation
        d = int(row["dir"])
        slip = 0.25
        planned_entry = row["proximal"] + d * slip
        lines.append(
            f"Check: planned entry proximal+1 tick = {planned_entry}; recorded entry {row['entry']}; "
            f"match={abs(planned_entry - row['entry']) < 1e-9}."
        )
        if row["reason"] == "target":
            lines.append(f"Check: target fill should equal target {row['target']}; recorded exit {row['exit']}.")
        if row["reason"] == "stop":
            lines.append("Check: stop-first convention; entry-bar stop fill is stop − d×tick.")
        lines.append("")
    (ROOT / "AUDIT_SAMPLES_ZONES.md").write_text("\n".join(lines) + "\n")
    print("wrote AUDIT_SAMPLES_ZONES.md", flush=True)


def TF_window(tf):
    return 5 if tf == "5m" else 15


KEYS = ["trades", "win_rate", "avg_win", "avg_loss", "be_win_rate", "pf",
        "net_usd", "avg_trade", "t_stat", "max_dd_usd", "sharpe_ann",
        "longest_lose_streak", "worst_day_usd", "sr_daily", "skew", "kurt", "ndays",
        "median_risk_usd"]


def run_is(uni):
    is_rows = []
    is_trades = {}
    is_daily = {}
    is_skips = {}
    for cfg in TRIALS:
        tr, days, skips = run_period(uni, cfg, "IS", 1, control=False, carry=False)
        m, daily = metrics(tr, COMM, days)
        trs, _, _ = run_period(uni, cfg, "IS", 2, control=False, carry=False)
        ms, _ = metrics(trs, COMM_STRESS, days)
        write_trades(TRADES / f"IS_{cfg['id']}.csv", tr)
        row = {
            "trial": cfg["id"], "inst": cfg["inst"], "tf": cfg["tf"], "tgt": cfg["tgt"],
            **{k: m.get(k) for k in KEYS},
            "net_usd_2x": ms.get("net_usd"), "pf_2x": ms.get("pf"),
            **{f"z_{k}": skips[k] for k in skips},
        }
        is_rows.append(row)
        is_trades[cfg["id"]] = tr
        is_daily[cfg["id"]] = daily
        is_skips[cfg["id"]] = skips
        print(cfg["id"], "IS trades", m["trades"], "net", m["net_usd"], "wr", m["win_rate"],
              "be", m["be_win_rate"], "pf", m["pf"], "2x", ms.get("net_usd"),
              "zones", skips["zones_formed"], "cap", skips["skipped_cap"], flush=True)
    IS = pd.DataFrame(is_rows)
    IS.to_csv(ROOT / "results_zones_IS.csv", index=False)
    print("wrote results_zones_IS.csv", flush=True)
    audit_is(uni, is_trades)
    # persist daily index / trades references for later oos lucky windows
    (ROOT / "trades" / "_zones_is_ready.json").write_text(json.dumps({"ok": True, "trials": list(is_trades)}))
    return IS, is_trades, is_daily


def run_oos(uni, IS, is_trades, is_daily):
    oos_rows = []
    extras = {}
    for cfg in TRIALS:
        tid = cfg["id"]
        tr, days, skips = run_period(uni, cfg, "OOS", 1, control=False, carry=False)
        m, daily = metrics(tr, COMM, days)
        trs, _, _ = run_period(uni, cfg, "OOS", 2, control=False, carry=False)
        ms, _ = metrics(trs, COMM_STRESS, days)
        write_trades(TRADES / f"OOS_{tid}.csv", tr)
        p = net_of(tr, COMM)
        boot_p = bootstrap_pvalue(p)
        is_row = IS.set_index("trial").loc[tid]
        v, gates = verdict(is_row, {**m, "net_usd_2x": ms.get("net_usd")}, boot_p)

        full_days = uni[cfg["inst"]]["tf"][cfg["tf"]]["dates"]
        full_tr = pd.concat([is_trades[tid], tr], ignore_index=True) if (len(is_trades[tid]) or len(tr)) else pd.DataFrame()
        if len(full_tr):
            pfull = net_of(full_tr, COMM)
            dfull = pfull.groupby(pd.to_datetime(full_tr["date"]).dt.date).sum().reindex(full_days, fill_value=0.0)
        else:
            dfull = pd.Series(0.0, index=full_days)
        lucky_all = lucky_windows(dfull, full_tr)
        lucky_is = lucky_windows(is_daily[tid], is_trades[tid])
        lucky_oos = lucky_windows(daily, tr)
        mc = {f"n{n}": mc_fixed_n(daily.values if len(daily) else np.array([0.0]), n) for n in (1, 2, 3)}

        # control (base costs only)
        cidx = assign_controls(uni, cfg)
        ctr_is, days_is, _ = run_period(uni, cfg, "IS", 1, control=True, control_idx=cidx)
        ctr_oos, days_oos, _ = run_period(uni, cfg, "OOS", 1, control=True, control_idx=cidx)
        cm_is, _ = metrics(ctr_is, COMM, days_is)
        cm_oos, _ = metrics(ctr_oos, COMM, days_oos)
        write_trades(TRADES / f"IS_C_{tid}.csv", ctr_is)
        write_trades(TRADES / f"OOS_C_{tid}.csv", ctr_oos)

        extras[tid] = {
            "lucky_full": lucky_all,
            "lucky_IS": lucky_is,
            "lucky_OOS": lucky_oos,
            "mc": mc,
            "boot_p": boot_p,
            "gates": {k: bool(vv) for k, vv in gates.items()},
            "skips_oos": skips,
            "control_IS": cm_is,
            "control_OOS": cm_oos,
            "zone_exp_minus_ctrl_IS": (None if m["avg_trade"] is None or cm_is["avg_trade"] is None else round(m["avg_trade"] - 0, 2)),
        }
        # fix the last field with actual IS already known
        is_exp = is_row["avg_trade"]
        extras[tid]["official_IS_avg"] = None if pd.isna(is_exp) else float(is_exp)
        extras[tid]["control_IS_avg"] = cm_is["avg_trade"]
        extras[tid]["official_OOS_avg"] = m["avg_trade"]
        extras[tid]["control_OOS_avg"] = cm_oos["avg_trade"]
        extras[tid]["oos_exp_beats_control"] = (
            m["avg_trade"] is not None and cm_oos["avg_trade"] is not None and m["avg_trade"] > cm_oos["avg_trade"]
        )
        extras[tid]["is_exp_beats_control"] = (
            (not pd.isna(is_exp)) and cm_is["avg_trade"] is not None and float(is_exp) > cm_is["avg_trade"]
        )

        oos_rows.append({
            "trial": tid, "inst": cfg["inst"], "tf": cfg["tf"], "tgt": cfg["tgt"],
            **{k: m.get(k) for k in KEYS},
            "net_usd_2x": ms.get("net_usd"), "pf_2x": ms.get("pf"),
            "boot_p": boot_p, "verdict": v,
            "lucky_frac_all_windows": lucky_all["frac_all_windows"],
            "lucky_frac_of_active": lucky_all["frac_of_active"],
            "lucky_n": lucky_all["n_lucky"],
            "lucky_n_windows": lucky_all["n_windows"],
            "lucky_n_active": lucky_all["n_with_min_trades"],
            "P500_1ct": mc["n1"]["P_plus500pct"], "Pruin_1ct": mc["n1"]["P_ruin_lt500"],
            "P500_2ct": mc["n2"]["P_plus500pct"], "Pruin_2ct": mc["n2"]["P_ruin_lt500"],
            "P500_3ct": mc["n3"]["P_plus500pct"], "Pruin_3ct": mc["n3"]["P_ruin_lt500"],
            **{f"z_{k}": skips[k] for k in skips},
            "ctrl_oos_trades": cm_oos["trades"], "ctrl_oos_net": cm_oos["net_usd"],
            "ctrl_oos_avg": cm_oos["avg_trade"], "ctrl_oos_pf": cm_oos["pf"],
            "ctrl_oos_wr": cm_oos["win_rate"],
            "ctrl_is_net": cm_is["net_usd"], "ctrl_is_avg": cm_is["avg_trade"],
            "oos_beats_ctrl": extras[tid]["oos_exp_beats_control"],
        })
        print(tid, "OOS trades", m["trades"], "net", m["net_usd"], "wr", m["win_rate"],
              "be", m["be_win_rate"], "pf", m["pf"], "p", round(boot_p, 4), v,
              "ctrl_avg", cm_oos["avg_trade"], flush=True)

    OOS = pd.DataFrame(oos_rows)
    OOS.to_csv(ROOT / "results_zones_OOS.csv", index=False)
    (ROOT / "extras_zones.json").write_text(json.dumps(extras, indent=1, default=str))
    print("wrote results_zones_OOS.csv and extras_zones.json", flush=True)
    return OOS, extras


def run_carry(uni, extras):
    print("exploratory prior-session carry (cannot pass)...", flush=True)
    rows = []
    for cfg in TRIALS:
        tid = cfg["id"]
        tr_is, days_is, _ = run_period(uni, cfg, "IS", 1, carry=True)
        m_is, _ = metrics(tr_is, COMM, days_is)
        tr_oos, days_oos, _ = run_period(uni, cfg, "OOS", 1, carry=True)
        m_oos, _ = metrics(tr_oos, COMM, days_oos)
        trs_is, _, _ = run_period(uni, cfg, "IS", 2, carry=True)
        ms_is, _ = metrics(trs_is, COMM_STRESS, days_is)
        trs_oos, _, _ = run_period(uni, cfg, "OOS", 2, carry=True)
        ms_oos, _ = metrics(trs_oos, COMM_STRESS, days_oos)
        row = {
            "trial": f"PCarry_{tid}",
            "official": tid,
            "IS_trades": m_is["trades"], "IS_net": m_is["net_usd"], "IS_pf": m_is["pf"],
            "IS_avg": m_is["avg_trade"], "IS_wr": m_is["win_rate"], "IS_2x": ms_is["net_usd"],
            "OOS_trades": m_oos["trades"], "OOS_net": m_oos["net_usd"], "OOS_pf": m_oos["pf"],
            "OOS_avg": m_oos["avg_trade"], "OOS_wr": m_oos["win_rate"], "OOS_2x": ms_oos["net_usd"],
            "note": "exploratory; cannot pass",
        }
        rows.append(row)
        print(row["trial"], "IS", m_is["trades"], m_is["net_usd"], "OOS", m_oos["trades"], m_oos["net_usd"], flush=True)
    df = pd.DataFrame(rows)
    df.to_csv(ROOT / "results_zones_PCarry_exploratory.csv", index=False)
    extras["PCarry"] = rows
    (ROOT / "extras_zones.json").write_text(json.dumps(extras, indent=1, default=str))
    print("wrote results_zones_PCarry_exploratory.csv", flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", choices=["is", "oos", "carry", "all"], default="all")
    args = ap.parse_args()
    h = verify_prereg()
    print("prereg sha256 verified", h, "Bonferroni", BONFERRONI, flush=True)
    uni = build_universe()

    is_path = ROOT / "results_zones_IS.csv"
    if args.stage in ("is", "all"):
        IS, is_trades, is_daily = run_is(uni)
        if args.stage == "is":
            # cache for oos stage
            import pickle
            cache = {"IS": IS, "is_trades": is_trades, "is_daily": is_daily}
            with open(ROOT / "trades" / "_zones_is_cache.pkl", "wb") as f:
                pickle.dump(cache, f)
            print("IS stage complete. Audit AUDIT_SAMPLES_ZONES.md before running --stage oos.", flush=True)
            assert "databento" not in sys.modules
            print("CONFIRMED: databento was never imported. $0 new spend.", flush=True)
            return
    else:
        import pickle
        with open(ROOT / "trades" / "_zones_is_cache.pkl", "rb") as f:
            cache = pickle.load(f)
        IS, is_trades, is_daily = cache["IS"], cache["is_trades"], cache["is_daily"]
        # reload IS csv as source of truth
        IS = pd.read_csv(is_path)
        is_trades = {}
        is_daily = {}
        for cfg in TRIALS:
            tr = read_trades(TRADES / f"IS_{cfg['id']}.csv")
            is_trades[cfg["id"]] = tr
            days = split_dates(uni[cfg["inst"]]["tf"][cfg["tf"]]["dates"], "IS")
            _, daily = metrics(tr, COMM, days) if len(tr) else (None, pd.Series(0.0, index=days))
            is_daily[cfg["id"]] = daily

    if args.stage in ("oos", "all"):
        OOS, extras = run_oos(uni, IS, is_trades, is_daily)
        run_carry(uni, extras)
        print(OOS[["trial", "trades", "win_rate", "be_win_rate", "net_usd", "pf", "boot_p",
                   "lucky_frac_all_windows", "P500_1ct", "ctrl_oos_avg", "oos_beats_ctrl", "verdict"]].to_string(),
              flush=True)
    elif args.stage == "carry":
        extras = json.loads((ROOT / "extras_zones.json").read_text())
        run_carry(uni, extras)

    assert "databento" not in sys.modules
    print("CONFIRMED: databento was never imported. $0 new spend.", flush=True)


if __name__ == "__main__":
    main()
