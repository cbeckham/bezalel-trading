"""Volume-filter addendum on frozen zone+Fib bases. Cached processed bars only. No Databento."""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

import fib_engine as F
import volume_filters as V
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
from run_zones_fib import load_bars, load_calibration, write_trades

assert "databento" not in sys.modules, "Databento must not be imported"

ROOT = Path("micro-futures-realdata-2026-11-21")
TRADES = ROOT / "trades"
TRADES.mkdir(exist_ok=True)
PREREG = ROOT / "PREREG_ADDENDUM_ZONES_FIB_VOLUME.md"
PREREG_SHA = "f8c1066c6bc1d34d3d8aef2a62f8b0bd288478562ea73eec149f503f1200845c"
N_TRIALS = 15
BONFERRONI = 0.05 / N_TRIALS

BASES = [
    {
        "short": "MNQ_GP",
        "parent": "ZF_MNQ_5m_GP_T40",
        "inst": "MNQ", "tf": "5m", "entry": "GP", "tgt": "T40",
        "is_trades": 3558, "is_net": 1797.80, "oos_trades": 2227, "oos_net": 6581.77,
    },
    {
        "short": "MNQ_F618",
        "parent": "ZF_MNQ_5m_F618_T40",
        "inst": "MNQ", "tf": "5m", "entry": "F618", "tgt": "T40",
        "is_trades": 3741, "is_net": 2268.67, "oos_trades": 2315, "oos_net": 5933.60,
    },
    {
        "short": "MES_F618",
        "parent": "ZF_MES_15m_F618_T40",
        "inst": "MES", "tf": "15m", "entry": "F618", "tgt": "T40",
        "is_trades": 547, "is_net": 391.75, "oos_trades": 359, "oos_net": 555.87,
    },
]

SINGLES = ("PB", "IMP", "REJ", "VWAP")
OFFICIAL = []
for b in BASES:
    for filt in (*SINGLES, "COMBO"):
        OFFICIAL.append({
            "id": f"ZFV_{b['inst']}_{b['tf']}_{b['entry']}_{b['tgt']}_{filt}",
            "base": b["short"],
            "parent": b["parent"],
            "inst": b["inst"], "tf": b["tf"], "entry": b["entry"], "tgt": b["tgt"],
            "filter_name": filt,
            "index": len(OFFICIAL) + 1,
        })
assert len(OFFICIAL) == 15


def verify_prereg():
    h = hashlib.sha256(PREREG.read_bytes()).hexdigest()
    if h != PREREG_SHA:
        raise SystemExit(f"prereg hash changed: {h}")
    stored = (ROOT / "PREREG_ADDENDUM_ZONES_FIB_VOLUME.sha256").read_text().split()[0]
    if stored != PREREG_SHA:
        raise SystemExit("sha256 file mismatch")
    return h


def needed_pairs():
    return sorted({(b["inst"], b["tf"]) for b in BASES})


def build_needed_universe(k, M, adj):
    print(f"loading cached bars only; impulses k={k} M={M} adj={adj} (no Databento)...", flush=True)
    uni = {}
    for inst, tf in needed_pairs():
        if inst not in uni:
            d1 = load_bars(inst, "1m")
            days_1m = {dt: g.drop(columns=["date"]) for dt, g in d1.groupby("date", sort=True)}
            uni[inst] = {"1m": d1, "days_1m": days_1m, "tf": {}}
        sig = load_bars(inst, tf)
        sig["atr"] = F.wilder_atr(sig.high.values, sig.low.values, sig.close.values, 14)
        sig = V.add_prior_vol_sma(sig, V.VOL_LOOKBACK)
        days_sig = {dt: g.drop(columns=["date"]) for dt, g in sig.groupby("date", sort=True)}
        impulses_by_date = {}
        for dt, day in days_sig.items():
            zs = F.find_impulses_day(day, tf, k, M, adj)
            for z in zs:
                z["date"] = dt
            impulses_by_date[dt] = zs
        dates = sorted(uni[inst]["days_1m"])
        armed = {}
        for entry in ("F618", "GP"):
            by_date = {}
            sid = 0
            for dt, zs in impulses_by_date.items():
                day = days_sig[dt]
                armed_list = []
                for z in F.arm_setups(zs, entry):
                    z = V.attach_static_volume(z, sig, day)
                    z["zid"] = sid
                    z["date"] = dt
                    sid += 1
                    armed_list.append(z)
                by_date[dt] = armed_list
            armed[entry] = by_date
        uni[inst]["tf"][tf] = {
            "sig": sig,
            "days_sig": days_sig,
            "impulses_by_date": impulses_by_date,
            "armed": armed,
            "dates": dates,
        }
        print(
            inst, tf, "sessions", len(dates),
            "impulses", sum(len(v) for v in impulses_by_date.values()),
            "F618", sum(len(v) for v in armed["F618"].values()),
            "GP", sum(len(v) for v in armed["GP"].values()),
            flush=True,
        )
    assert "databento" not in sys.modules
    return uni


def run_period(uni, inst, tf, entry, tgt, period, slip_ticks, filters: frozenset[str] | None):
    pack = uni[inst]["tf"][tf]
    dates = split_dates(pack["dates"], period)
    days_1m = uni[inst]["days_1m"]
    days_sig = pack["days_sig"]
    sig = pack["sig"]
    slip = F.TICK * slip_ticks
    setups_by_date = pack["armed"][entry]
    trades = []
    for dt in dates:
        day1 = days_1m.get(dt)
        day_sig = days_sig.get(dt)
        if day1 is None or not len(day1) or day_sig is None or not len(day_sig):
            continue
        today = list(setups_by_date.get(dt, []))
        if filters is None:
            day_tr = F.simulate_day(day1, today, inst, slip, tgt, control_idx=None)
        else:
            day_tr = V.simulate_day_filtered(
                day1, today, inst, slip, tgt, filters, day_sig, sig, tf,
            )
        for tr in day_tr:
            tr["date"] = dt
        trades.extend(day_tr)
    return pd.DataFrame(trades), dates


def replay_bases(uni):
    print("replaying unfiltered bases against published counts/nets...", flush=True)
    base_trades = {}
    rows = []
    for b in BASES:
        for period, exp_n, exp_net in (
            ("IS", b["is_trades"], b["is_net"]),
            ("OOS", b["oos_trades"], b["oos_net"]),
        ):
            tr, days = run_period(uni, b["inst"], b["tf"], b["entry"], b["tgt"], period, 1, None)
            m, daily = metrics(tr, COMM, days)
            n_ok = m["trades"] == exp_n
            net_ok = abs(m["net_usd"] - exp_net) <= 0.02
            print(
                f"  {b['parent']} {period}: trades {m['trades']} (expect {exp_n}) "
                f"net {m['net_usd']} (expect {exp_net}) ok={n_ok and net_ok}",
                flush=True,
            )
            if not (n_ok and net_ok):
                raise SystemExit(f"unfiltered replay mismatch for {b['parent']} {period}")
            base_trades[(b["short"], period)] = (tr, days, daily, m)
            rows.append({"base": b["short"], "parent": b["parent"], "period": period, **m})
        # also confirm empty-filter engine matches parent engine on IS
        tr_f, _ = run_period(
            uni, b["inst"], b["tf"], b["entry"], b["tgt"], "IS", 1, frozenset()
        )
        tr_u = base_trades[(b["short"], "IS")][0]
        if len(tr_f) != len(tr_u):
            raise SystemExit(f"empty-filter engine trade-count mismatch on {b['short']}: {len(tr_f)} vs {len(tr_u)}")
        if len(tr_u):
            if not np.allclose(tr_f["usd_gross_slip"].astype(float), tr_u["usd_gross_slip"].astype(float), atol=1e-9):
                raise SystemExit(f"empty-filter engine P&L mismatch on {b['short']}")
        print(f"  {b['short']} empty-filter engine matches parent IS fills", flush=True)
    return base_trades


def filters_of(cfg, selection):
    name = cfg["filter_name"]
    if name == "COMBO":
        name = selection[cfg["base"]]["chosen"]
    return name, V.parse_combo(name)


def run_one(uni, cfg, period, slip_ticks, selection):
    _, filt = filters_of(cfg, selection)
    return run_period(
        uni, cfg["inst"], cfg["tf"], cfg["entry"], cfg["tgt"],
        period, slip_ticks, filt,
    )


def choose_combos(single_is):
    """IS-only combo selection, frozen before OOS. single_is[base][cand] = metrics dict plus trades/days."""
    out = {}
    for b in BASES:
        short = b["short"]
        recs = single_is[short]
        eligible = [n for n in V.CANDIDATES if recs[n]["metrics"]["trades"] >= 100]
        relaxed = False
        if not eligible:
            relaxed = True
            mx = max(recs[n]["metrics"]["trades"] for n in V.CANDIDATES)
            eligible = [n for n in V.CANDIDATES if recs[n]["metrics"]["trades"] == mx]
        pos = [n for n in eligible if recs[n]["metrics"]["net_usd"] > 0]
        pool = pos if pos else eligible

        def sort_key(n):
            m = recs[n]["metrics"]
            exp = m["avg_trade"] if m["avg_trade"] is not None else float("-inf")
            n_filters = 1 if "+" not in n else 2
            return (-float(exp), n_filters, V.CANDIDATES.index(n))

        chosen = min(pool, key=sort_key)
        out[short] = {
            "base": short,
            "parent": b["parent"],
            "chosen": chosen,
            "filters": sorted(V.parse_combo(chosen)),
            "eligible": eligible,
            "positive_net_pool": pos,
            "count_relaxed": relaxed,
            "candidates": {
                n: {
                    "trades": recs[n]["metrics"]["trades"],
                    "net_usd": recs[n]["metrics"]["net_usd"],
                    "avg_trade": recs[n]["metrics"]["avg_trade"],
                    "pf": recs[n]["metrics"]["pf"],
                }
                for n in V.CANDIDATES
            },
        }
        print(
            f"COMBO selected for {short}: {chosen} "
            f"(IS n={recs[chosen]['metrics']['trades']} exp={recs[chosen]['metrics']['avg_trade']} "
            f"net={recs[chosen]['metrics']['net_usd']})",
            flush=True,
        )
    return out


def random_drop_control(base_tr, n_filt, filt_exp, seed, n=1000):
    p = net_of(base_tr, COMM)
    if n_filt <= 0 or len(p) == 0:
        return {
            "n_draws": n, "k": int(n_filt), "n_base": int(len(p)),
            "mean_exp": None, "median_exp": None, "p": 1.0, "beats": False,
        }
    k = min(int(n_filt), len(p))
    arr = p.values.astype(float)
    rng = np.random.default_rng(seed)
    exps = np.empty(n, dtype=float)
    for i in range(n):
        exps[i] = rng.choice(arr, size=k, replace=False).mean()
    filt_exp = float(filt_exp) if filt_exp is not None else float("nan")
    if not np.isfinite(filt_exp):
        pval = 1.0
        beats = False
    else:
        pval = float((1 + np.sum(exps >= filt_exp)) / (n + 1))
        beats = bool(filt_exp > float(np.median(exps)) and pval < 0.05)
    return {
        "n_draws": n,
        "k": k,
        "n_base": int(len(p)),
        "mean_exp": round(float(exps.mean()), 4),
        "median_exp": round(float(np.median(exps)), 4),
        "p": pval,
        "beats": beats,
        "filt_exp": None if not np.isfinite(filt_exp) else round(float(filt_exp), 4),
    }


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


def write_audit(uni, is_store, selection):
    lines = [
        "# Implementation audit samples — zone+Fib volume filters (IS)",
        "",
        "Checked after official IS results (including COMBO selection) were written and before OOS was treated as final.",
        "",
    ]

    def tzify(ts):
        t = pd.Timestamp(ts)
        return t.tz_localize(TZ) if t.tzinfo is None else t.tz_convert(TZ)

    # One passed limit-entry filter trade (prefer VWAP or PB on MNQ GP).
    limit_id = "ZFV_MNQ_5m_GP_T40_VWAP"
    rej_id = "ZFV_MNQ_5m_GP_T40_REJ"
    if limit_id not in is_store or len(is_store[limit_id]["tr"]) == 0:
        limit_id = "ZFV_MNQ_5m_GP_T40_PB"
    picks = []
    if limit_id in is_store and len(is_store[limit_id]["tr"]):
        picks.append(("limit-entry filter", limit_id, is_store[limit_id]["tr"].iloc[min(10, len(is_store[limit_id]["tr"]) - 1)]))
    if rej_id in is_store and len(is_store[rej_id]["tr"]):
        picks.append(("REJ close entry", rej_id, is_store[rej_id]["tr"].iloc[min(10, len(is_store[rej_id]["tr"]) - 1)]))

    if not picks:
        lines.append("No IS trades available to audit.")
    for label, tid, row in picks:
        inst = "MES" if "MES" in tid else "MNQ"
        tf = "5m" if "_5m_" in tid else "15m"
        tfm = 5 if tf == "5m" else 15
        lines.append(f"## {label}: {tid}")
        lines.append(
            f"dir={int(row['dir'])} entry={row['entry']} exit={row['exit']} pts={row['pts']} "
            f"usd_gross_slip={row['usd_gross_slip']} reason={row['reason']} "
            f"entry_time={row['entry_time']} exit_time={row['exit_time']} "
            f"confirm_time={row['confirm_time']} entry_level={row['entry_level']} "
            f"anchor={row['anchor']} stop={row['stop']} target={row['target']} "
            f"risk_usd={row['risk_usd']}"
        )
        for k in ("filt_pb_ratio", "filt_imp_rel", "filt_vwap", "filt_wick", "filt_entry_rel"):
            if k in row.index and pd.notna(row[k]):
                lines.append(f"{k}={row[k]}")
        sig = uni[inst]["tf"][tf]["sig"]
        et = tzify(row["entry_time"])
        ct = tzify(row["confirm_time"])
        lines.append(f"### {tf} bars around confirmation / entry")
        win = sig[(sig.index >= ct - pd.Timedelta(minutes=tfm * 8)) &
                  (sig.index <= et + pd.Timedelta(minutes=tfm * 2))]
        cols = [c for c in ("open", "high", "low", "close", "volume", "vol_sma20_prior") if c in sig.columns]
        lines.append(win[cols].to_string())
        d1 = uni[inst]["1m"]
        w1 = d1[(d1.index >= et - pd.Timedelta(minutes=6)) & (d1.index <= tzify(row["exit_time"]) + pd.Timedelta(minutes=1))]
        lines.append("### 1-minute bars around entry/exit")
        lines.append(w1[["open", "high", "low", "close", "volume"]].to_string())
        # Independent feature recompute for the audit trail.
        day_sig = uni[inst]["tf"][tf]["days_sig"][row["date"] if "date" in row.index else et.date()]
        if "VWAP" in tid or label.startswith("limit"):
            day1 = uni[inst]["days_1m"][et.date()]
            vwap = V.session_vwap_prior(day1)
            ei = int(day1.index.searchsorted(et))
            if 0 <= ei < len(day1) and day1.index[ei] == et:
                lines.append(
                    f"Recomputed session VWAP prior to entry bar: {vwap[ei]}; "
                    f"entry_level={row['entry_level']}; long requires level > VWAP, short level < VWAP."
                )
        if "REJ" in tid:
            sig_start = V.signal_bar_start(et, tfm)
            if sig_start in day_sig.index:
                bar = day_sig.loc[sig_start]
                wick = V.rejection_wick_fraction(bar["open"], bar["high"], bar["low"], bar["close"], int(row["dir"]))
                base = float(sig.loc[sig_start, "vol_sma20_prior"]) if sig_start in sig.index else float("nan")
                rel = float(bar["volume"]) / base if np.isfinite(base) and base > 0 else float("nan")
                lines.append(
                    f"Recomputed REJ: signal bar {sig_start}, volume={float(bar['volume'])}, "
                    f"sma20_prior={base}, rel={rel}, wick={wick}. "
                    f"Entry should be close plus slip: close={float(bar['close'])}, "
                    f"expected_entry={float(bar['close']) + int(row['dir']) * F.TICK}."
                )
                if abs(float(row["entry"]) - (float(bar["close"]) + int(row["dir"]) * F.TICK)) > 1e-9:
                    lines.append("WARNING: stored entry does not match close + 1 tick slip.")
                else:
                    lines.append("Entry matches signal-bar close plus 1 tick adverse slip.")
        lines.append("")

    lines += [
        "## COMBO selection (IS only, frozen before OOS)",
        "",
        "```json",
        json.dumps({k: {kk: vv for kk, vv in val.items() if kk != "candidates"} | {"chosen_IS": val["candidates"][val["chosen"]]} for k, val in selection.items()}, indent=2, default=str),
        "```",
        "",
        "No rule, threshold, or selection was changed after this audit.",
        "",
    ]
    path = ROOT / "AUDIT_SAMPLES_ZONES_FIB_VOLUME.md"
    path.write_text("\n".join(lines))
    print(f"wrote {path}", flush=True)


def metrics_row(cfg, m, ms, period, base_n, combo_name):
    ret = (m["trades"] / base_n) if base_n else None
    return {
        "trial": cfg["id"],
        "base": cfg["base"],
        "parent": cfg["parent"],
        "inst": cfg["inst"], "tf": cfg["tf"], "entry": cfg["entry"],
        "filter_name": cfg["filter_name"],
        "filter_applied": combo_name if cfg["filter_name"] == "COMBO" else cfg["filter_name"],
        "period": period,
        **{k: m.get(k) for k in KEYS},
        "net_usd_2x": ms.get("net_usd"),
        "pf_2x": ms.get("pf"),
        "base_trades": base_n,
        "retention": (None if ret is None else round(ret, 4)),
        "retention_pct": (None if ret is None else round(100 * ret, 2)),
    }


def stage_is(uni, base_trades):
    print("running official IS singles (no OOS)...", flush=True)
    single_is = {b["short"]: {} for b in BASES}
    is_store = {}
    # all 10 candidates per base, including pairs, so combo selection is possible
    for b in BASES:
        for cand in V.CANDIDATES:
            filt = V.parse_combo(cand)
            tr, days = run_period(uni, b["inst"], b["tf"], b["entry"], b["tgt"], "IS", 1, filt)
            m, daily = metrics(tr, COMM, days)
            trs, _ = run_period(uni, b["inst"], b["tf"], b["entry"], b["tgt"], "IS", 2, filt)
            ms, _ = metrics(trs, COMM_STRESS, days)
            single_is[b["short"]][cand] = {"tr": tr, "days": days, "daily": daily, "metrics": m, "metrics_2x": ms, "tr2x": trs}
            print(
                f"  IS {b['short']} {cand}: n={m['trades']} net={m['net_usd']} exp={m['avg_trade']} pf={m['pf']}",
                flush=True,
            )

    selection = choose_combos(single_is)
    sel_path = ROOT / "SELECTION_FROZEN_ZONES_FIB_VOLUME.json"
    payload = {
        "prereg_sha256": PREREG_SHA,
        "frozen_at_note": "IS-only; written before any official OOS P&L was computed",
        "selection": selection,
    }
    sel_path.write_text(json.dumps(payload, indent=2, default=str))
    print(f"wrote {sel_path}", flush=True)

    is_rows = []
    for cfg in OFFICIAL:
        name, filt = filters_of(cfg, selection)
        rec = single_is[cfg["base"]].get(name)
        if rec is None:
            tr, days = run_period(uni, cfg["inst"], cfg["tf"], cfg["entry"], cfg["tgt"], "IS", 1, filt)
            m, daily = metrics(tr, COMM, days)
            trs, _ = run_period(uni, cfg["inst"], cfg["tf"], cfg["entry"], cfg["tgt"], "IS", 2, filt)
            ms, _ = metrics(trs, COMM_STRESS, days)
        else:
            tr, days, daily, m, ms = rec["tr"], rec["days"], rec["daily"], rec["metrics"], rec["metrics_2x"]
        write_trades(TRADES / f"IS_{cfg['id']}.csv", tr)
        base_n = base_trades[(cfg["base"], "IS")][3]["trades"]
        row = metrics_row(cfg, m, ms, "IS", base_n, name)
        is_rows.append(row)
        is_store[cfg["id"]] = {"tr": tr, "days": days, "daily": daily, "metrics": m, "row": row, "applied": name}
        print(cfg["id"], "IS trades", m["trades"], "net", m["net_usd"], "pf", m["pf"], "ret", row["retention_pct"], flush=True)

    IS = pd.DataFrame(is_rows)
    IS.to_csv(ROOT / "results_zonesfibvol_IS.csv", index=False)
    print("wrote results_zonesfibvol_IS.csv", flush=True)
    write_audit(uni, is_store, selection)
    # persist a compact IS store pointer (paths, not huge frames)
    meta = {
        "prereg_sha256": PREREG_SHA,
        "selection": selection,
        "is_trials": {r["trial"]: {"applied": is_store[r["trial"]]["applied"], "trades": r["trades"], "net_usd": r["net_usd"]} for r in is_rows},
    }
    (ROOT / "is_zonesfibvol_meta.json").write_text(json.dumps(meta, indent=2, default=str))
    return IS, is_store, selection


def load_selection():
    p = ROOT / "SELECTION_FROZEN_ZONES_FIB_VOLUME.json"
    if not p.exists():
        raise SystemExit("SELECTION_FROZEN_ZONES_FIB_VOLUME.json missing; run --stage is first")
    doc = json.loads(p.read_text())
    if doc.get("prereg_sha256") != PREREG_SHA:
        raise SystemExit("selection prereg hash mismatch")
    return doc["selection"]


def stage_oos(uni, base_trades, selection, is_store=None):
    print("running official OOS (once)...", flush=True)
    IS = pd.read_csv(ROOT / "results_zonesfibvol_IS.csv")
    oos_rows = []
    extras = {}
    oos_store = {}
    for cfg in OFFICIAL:
        name, filt = filters_of(cfg, selection)
        tr, days = run_period(uni, cfg["inst"], cfg["tf"], cfg["entry"], cfg["tgt"], "OOS", 1, filt)
        m, daily = metrics(tr, COMM, days)
        trs, _ = run_period(uni, cfg["inst"], cfg["tf"], cfg["entry"], cfg["tgt"], "OOS", 2, filt)
        ms, _ = metrics(trs, COMM_STRESS, days)
        write_trades(TRADES / f"OOS_{cfg['id']}.csv", tr)
        base_tr, base_days, base_daily, base_m = base_trades[(cfg["base"], "OOS")]
        row = metrics_row(cfg, m, ms, "OOS", base_m["trades"], name)
        p = net_of(tr, COMM)
        boot_p = bootstrap_pvalue(p)
        row["boot_p"] = boot_p
        ctrl = random_drop_control(base_tr, m["trades"], m["avg_trade"], SEED + cfg["index"], 1000)
        row["ctrl_median_exp"] = ctrl["median_exp"]
        row["ctrl_mean_exp"] = ctrl["mean_exp"]
        row["ctrl_p"] = ctrl["p"]
        row["beats_ctrl"] = ctrl["beats"]
        is_row = IS[IS["trial"] == cfg["id"]].iloc[0].to_dict()
        # IS random-drop too (report both periods)
        is_tr_path = TRADES / f"IS_{cfg['id']}.csv"
        is_tr = pd.read_csv(is_tr_path) if is_tr_path.exists() else pd.DataFrame()
        is_base = base_trades[(cfg["base"], "IS")][0]
        is_ctrl = random_drop_control(is_base, is_row["trades"], is_row.get("avg_trade"), SEED + 100 + cfg["index"], 1000)
        oos_rows.append(row)
        v, gates = verdict(is_row, row, boot_p)
        extras[cfg["id"]] = {
            "applied": name,
            "is": {k: is_row.get(k) for k in is_row},
            "oos": row,
            "boot_p": boot_p,
            "gates": gates,
            "verdict": v,
            "ctrl_oos": ctrl,
            "ctrl_is": is_ctrl,
        }
        oos_store[cfg["id"]] = {"tr": tr, "days": days, "daily": daily, "metrics": m}
        print(
            cfg["id"], "OOS n", m["trades"], "net", m["net_usd"], "pf", m["pf"],
            "ret", row["retention_pct"], "boot", boot_p, v, flush=True,
        )

    OOS = pd.DataFrame(oos_rows)
    OOS.to_csv(ROOT / "results_zonesfibvol_OOS.csv", index=False)

    # lucky windows / +500% for the official trial with highest OOS expectancy
    def exp_key(r):
        e = r["avg_trade"]
        return (-np.inf if e is None or (isinstance(e, float) and not np.isfinite(e)) else e, r["net_usd"])

    best_id = max(oos_rows, key=exp_key)["trial"]
    best_cfg = next(c for c in OFFICIAL if c["id"] == best_id)
    # full-sample daily for lucky windows: concat IS+OOS daily
    # load IS trades
    is_tr = pd.read_csv(TRADES / f"IS_{best_id}.csv")
    oos_tr = oos_store[best_id]["tr"]
    pack_dates = uni[best_cfg["inst"]]["tf"][best_cfg["tf"]]["dates"]
    # rebuild daily over all kept sessions
    if len(is_tr):
        is_tr = is_tr.copy()
        is_tr["date"] = pd.to_datetime(is_tr["date"]).dt.date
    all_tr = pd.concat([is_tr, oos_tr], ignore_index=True) if len(is_tr) or len(oos_tr) else pd.DataFrame()
    if len(all_tr):
        all_pnl = net_of(all_tr, COMM)
        dates_all = pd.to_datetime(all_tr["date"]).dt.date
        daily_all = all_pnl.groupby(dates_all).sum().reindex(pack_dates, fill_value=0.0)
    else:
        daily_all = pd.Series(0.0, index=pack_dates)
    lucky_all = lucky_windows(daily_all, all_tr, COMM)
    is_dates = split_dates(pack_dates, "IS")
    oos_dates = split_dates(pack_dates, "OOS")
    lucky_is = lucky_windows(daily_all.reindex(is_dates, fill_value=0.0), is_tr if len(is_tr) else pd.DataFrame(), COMM)
    lucky_oos = lucky_windows(daily_all.reindex(oos_dates, fill_value=0.0), oos_tr, COMM)
    oos_daily = oos_store[best_id]["daily"]
    mc = {n: mc_fixed_n(oos_daily, n) for n in (1, 2, 3)}
    extras["best_official"] = best_id
    extras["lucky"] = {"all": lucky_all, "IS": lucky_is, "OOS": lucky_oos}
    extras["mc_plus500"] = mc
    extras["bonferroni"] = BONFERRONI
    extras["n_trials"] = N_TRIALS
    extras["prereg_sha256"] = PREREG_SHA
    (ROOT / "extras_zonesfibvol.json").write_text(json.dumps(extras, indent=2, default=str))
    print(f"best official by OOS exp: {best_id}", flush=True)
    print("lucky", lucky_all, "mc", mc, flush=True)
    return OOS, extras, oos_store


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", choices=("is", "oos", "all"), default="all")
    args = ap.parse_args()
    h = verify_prereg()
    print("prereg sha256", h, flush=True)
    k, M, adj, cal = load_calibration()
    print(f"using frozen calibration k={k} M={M} adj={adj}", flush=True)
    uni = build_needed_universe(k, M, adj)
    base_trades = replay_bases(uni)

    if args.stage in ("is", "all"):
        if (ROOT / "results_zonesfibvol_IS.csv").exists() and args.stage == "is":
            print("IS already present; re-running official IS as requested", flush=True)
        IS, is_store, selection = stage_is(uni, base_trades)
    else:
        selection = load_selection()
        is_store = None

    if args.stage in ("oos", "all"):
        if args.stage == "oos" and not (ROOT / "results_zonesfibvol_IS.csv").exists():
            raise SystemExit("run --stage is first")
        if args.stage == "all":
            pass
        stage_oos(uni, base_trades, selection, is_store)

    assert "databento" not in sys.modules
    print("CONFIRMED: databento was never imported. $0 new spend.", flush=True)


if __name__ == "__main__":
    main()
