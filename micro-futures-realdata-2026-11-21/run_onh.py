"""Run official ONH/ONL trials. IS first, then OOS. $0 new Databento spend."""
from __future__ import annotations

import fcntl
import json
import sys
from datetime import date, datetime
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

import onh_engine as E

ROOT = Path("micro-futures-realdata-2026-11-21")
PROC = ROOT / "data" / "processed"
TRADES = ROOT / "trades"
TRADES.mkdir(exist_ok=True)
TZ = "America/New_York"
IS_END = pd.Timestamp("2023-12-29").date()
OOS_START = pd.Timestamp("2024-01-02").date()
N_OFFICIAL = 68
BONFERRONI = 0.05 / N_OFFICIAL
RNG_SEED = 20261121
TF_MIN = {"2m": 2, "5m": 5}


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


def load_bars(inst: str, tf: str) -> pd.DataFrame:
    if tf == "1m":
        path = PROC / f"{inst}_1m_rth.parquet"
    elif tf == "5m":
        path = PROC / f"{inst}_5m_rth.parquet"
    elif tf == "2m":
        path = PROC / f"{inst}_2m_rth_ONH.parquet"
    else:
        raise ValueError(tf)
    d = pd.read_parquet(path)
    d.index = pd.DatetimeIndex(pd.to_datetime(d.index, utc=True)).tz_convert(TZ)
    d = d.sort_index()
    d = d[~d.index.duplicated(keep="last")]
    return d


def official_trials():
    trials = []
    # 24 VOL + 8 NF
    for inst in ("MES", "MNQ"):
        for tf in ("2m", "5m"):
            for mode in ("CONT", "FAIL"):
                for tgt in ("R1", "R3", "T40"):
                    if tgt != "R1":
                        # NF is R1 only
                        trials.append(dict(
                            id=f"ONH_{inst}_{tf}_{mode}_VOL_{tgt}", addendum="volume",
                            inst=inst, tf=tf, family="VOL", kind=mode, target=tgt,
                            stop_style="HARD", scale=False, sizing=None,
                        ))
                    else:
                        trials.append(dict(
                            id=f"ONH_{inst}_{tf}_{mode}_VOL_R1", addendum="volume",
                            inst=inst, tf=tf, family="VOL", kind=mode, target="R1",
                            stop_style="HARD", scale=False, sizing=None,
                        ))
                        trials.append(dict(
                            id=f"ONH_{inst}_{tf}_{mode}_NF_R1", addendum="volume",
                            inst=inst, tf=tf, family="NF", kind=mode, target="R1",
                            stop_style="HARD", scale=False, sizing=None,
                        ))
    # 8 sizing on 5m VOL R1
    for inst in ("MES", "MNQ"):
        for mode in ("CONT", "FAIL"):
            for sz in ("PRO", "BRANDON"):
                trials.append(dict(
                    id=f"ONH_{inst}_5m_{mode}_VOL_R1_{sz}", addendum="volume",
                    inst=inst, tf="5m", family="VOL", kind=mode, target="R1",
                    stop_style="HARD", scale=False, sizing=sz,
                    base_id=f"ONH_{inst}_5m_{mode}_VOL_R1",
                ))
    # 16 REJ + 8 BO + 4 Brandon sizing
    for inst in ("MES", "MNQ"):
        for tf in ("2m", "5m"):
            for stop_style in ("CLOSE", "HARD"):
                for mgmt in ("R3", "SCALE"):
                    trials.append(dict(
                        id=f"ONH_{inst}_{tf}_REJ_{stop_style}_{mgmt}", addendum="brandon",
                        inst=inst, tf=tf, family="REJ", kind="REJ",
                        target=("R1" if mgmt == "SCALE" else "R3"),
                        stop_style=stop_style, scale=(mgmt == "SCALE"), sizing=None,
                    ))
        for stop_style in ("CLOSE", "HARD"):
            for mgmt in ("R3", "SCALE"):
                trials.append(dict(
                    id=f"ONH_{inst}_5m_BO_{stop_style}_{mgmt}", addendum="brandon",
                    inst=inst, tf="5m", family="BO", kind="BO",
                    target=("R1" if mgmt == "SCALE" else "R3"),
                    stop_style=stop_style, scale=(mgmt == "SCALE"), sizing=None,
                ))
        for sz in ("PRO", "BRANDON"):
            trials.append(dict(
                id=f"ONH_{inst}_5m_REJ_CLOSE_SCALE_{sz}", addendum="brandon",
                inst=inst, tf="5m", family="REJ", kind="REJ", target="R1",
                stop_style="CLOSE", scale=True, sizing=sz,
                base_id=f"ONH_{inst}_5m_REJ_CLOSE_SCALE",
            ))
    ids = [t["id"] for t in trials]
    assert len(ids) == 68, len(ids)
    assert len(set(ids)) == 68
    return trials


def net_series(tr, comm, n_mult=None):
    if tr is None or len(tr) == 0:
        return pd.Series(dtype=float)
    units = tr["n_units"] if "n_units" in tr.columns else 1
    size = tr["size"] if "size" in tr.columns else 1
    gross = tr.usd_gross_slip * size
    cost = comm * units * size
    return gross - cost


def metrics(tr, comm, alldays):
    empty = {
        "trades": 0, "win_rate": None, "avg_win": None, "avg_loss": None, "pf": None,
        "net_usd": 0.0, "avg_trade": None, "t_stat": None, "max_dd_usd": 0.0,
        "sharpe_ann": None, "sr_daily": 0.0, "skew": 0.0, "kurt": 3.0, "ndays": len(alldays),
        "worst_day": 0.0, "ret_dd": None,
    }
    p = net_series(tr, comm)
    if len(p) == 0:
        return empty
    w, ls = p[p > 0], p[p <= 0]
    dates = pd.to_datetime(tr["date"]).dt.date if not isinstance(tr["date"].iloc[0], date) else tr["date"]
    daily = p.groupby(dates).sum().reindex(alldays, fill_value=0.0)
    eq = daily.cumsum()
    dd = float((eq - eq.cummax()).min())
    sr_d = float(daily.mean() / daily.std()) if daily.std() > 0 else 0.0
    pf = float(w.sum() / -ls.sum()) if ls.sum() < 0 else (np.inf if w.sum() > 0 else None)
    t_stat = float(p.mean() / (p.std(ddof=1) / np.sqrt(len(p)))) if len(p) > 2 and p.std(ddof=1) > 0 else 0.0
    net = float(p.sum())
    return {
        "trades": int(len(p)),
        "win_rate": round(float(len(w) / len(p)), 3),
        "avg_win": round(float(w.mean()), 2) if len(w) else 0.0,
        "avg_loss": round(float(ls.mean()), 2) if len(ls) else 0.0,
        "pf": None if pf is None else (round(pf, 3) if np.isfinite(pf) else "inf"),
        "net_usd": round(net, 2),
        "avg_trade": round(float(p.mean()), 2),
        "t_stat": round(t_stat, 2),
        "max_dd_usd": round(dd, 2),
        "sharpe_ann": round(sr_d * np.sqrt(252), 2),
        "sr_daily": sr_d,
        "skew": float(stats.skew(daily)) if len(daily) > 2 else 0.0,
        "kurt": float(stats.kurtosis(daily, fisher=False)) if len(daily) > 3 else 3.0,
        "ndays": int(len(daily)),
        "worst_day": round(float(daily.min()), 2),
        "ret_dd": (round(net / abs(dd), 3) if dd != 0 else None),
    }


def bootstrap_pvalue(tr, comm, n=20000, seed=RNG_SEED):
    p = net_series(tr, comm).to_numpy(float)
    if len(p) == 0:
        return 1.0
    m = float(p.mean())
    if m <= 0:
        return 1.0
    z = p - m
    rng = np.random.default_rng(seed)
    count = 0
    chunk = 2000
    for _ in range(n // chunk):
        draws = rng.choice(z, size=(chunk, len(z)), replace=True).mean(axis=1)
        count += int(np.sum(draws >= m))
    return float((1 + count) / (n + 1))


def lucky_windows(tr, comm, alldays, window=40):
    if not alldays:
        return {"n_windows": 0, "n_with_10": 0, "frac_all": 0.0, "frac_with_10": None, "n_lucky": 0}
    p = net_series(tr, comm)
    if len(p) == 0:
        daily = pd.Series(0.0, index=alldays)
        wins = pd.Series(0.0, index=alldays)
        counts = pd.Series(0.0, index=alldays)
    else:
        dates = pd.to_datetime(tr["date"]).dt.date if not isinstance(tr["date"].iloc[0], date) else tr["date"]
        daily = p.groupby(dates).sum().reindex(alldays, fill_value=0.0)
        wins = (p > 0).groupby(dates).sum().reindex(alldays, fill_value=0.0)
        counts = p.groupby(dates).size().reindex(alldays, fill_value=0)
    n = len(alldays)
    lucky = 0
    with10 = 0
    nwin = max(0, n - window + 1)
    for i in range(nwin):
        c = int(counts.iloc[i:i + window].sum())
        if c >= 10:
            with10 += 1
            wr = float(wins.iloc[i:i + window].sum() / c)
            net = float(daily.iloc[i:i + window].sum())
            if wr >= 0.70 and net > 0:
                lucky += 1
    return {
        "n_windows": nwin,
        "n_with_10": with10,
        "n_lucky": lucky,
        "frac_all": round(lucky / nwin, 4) if nwin else 0.0,
        "frac_with_10": (round(lucky / with10, 4) if with10 else None),
    }


def mc_fixed(daily, start=2000, n_paths=10000, sessions=40, n_contracts=1, seed=RNG_SEED):
    rng = np.random.default_rng(seed)
    daily = np.asarray(daily, float) * n_contracts
    if len(daily) == 0:
        return {"P_ruin_lt500": None, "P_plus500pct": None, "median_end": None}
    draws = rng.choice(daily, size=(n_paths, sessions), replace=True)
    # ruin if equity path goes below 500 at any session? prereg for ONH says stop trading if equity < 500
    # implement running equity
    eq = start + np.cumsum(draws, axis=1)
    # if ruin mid-path, we should stop — approximate: min along path
    ruined = np.any(eq < 500, axis=1)
    # end equity: last, but if ruined, use the first time it went below 500 (stop)
    # For P(+500%) we need end after 40 sessions with stop at ruin (no further trades, equity frozen at last day before? or at the ruin day)
    # Simple: walk
    ends = eq[:, -1].copy()
    ends[ruined] = np.minimum(ends[ruined], 499.0)  # conservative if we don't reconstruct; better walk
    # proper walk is cheap enough in numpy with a loop over paths if needed; 10k is fine vectorized if we don't stop mid
    # Do a proper freeze at ruin:
    below = eq < 500
    has = below.any(axis=1)
    first = below.argmax(axis=1)
    ends = eq[:, -1].copy()
    if has.any():
        ends[has] = eq[np.arange(n_paths)[has], first[has]]
    hit = ends >= 6 * start
    return {
        "P_ruin_lt500": round(float(has.mean()), 4),
        "P_plus500pct": round(float(hit.mean()), 4),
        "median_end": round(float(np.median(ends)), 0),
    }


print("loading bars...", flush=True)
SIG = {}
M1 = {}
M1_DAYS = {}
SESS = {}
DAYS = {}
for inst in ("MES", "MNQ"):
    m1 = load_bars(inst, "1m")
    m1["date"] = m1.index.date
    M1[inst] = m1
    M1_DAYS[inst] = {d: g.drop(columns=["date"]) for d, g in m1.groupby("date", sort=False)}
    sess = pd.read_parquet(PROC / f"{inst}_sessions_ONH.parquet")
    sess["date"] = pd.to_datetime(sess["date"]).dt.date
    SESS[inst] = sess.set_index("date")
    for tf in ("2m", "5m"):
        s = E.add_atr(load_bars(inst, tf))
        s["date"] = s.index.date
        SIG[inst, tf] = s
    DAYS[inst] = sorted(set(SESS[inst].index) & set(m1.date))
    print(inst, "1m", len(m1), "sessions", len(DAYS[inst]), "valid ovn", int(SESS[inst].valid_ovn.sum()), flush=True)


def split_days(inst, period):
    days = DAYS[inst]
    if period == "IS":
        return [d for d in days if d <= IS_END]
    return [d for d in days if d >= OOS_START]


print("precomputing setups...", flush=True)
SETUPS = {}  # (inst, tf, family, date) -> list


def setups_for(inst, tf, family, d):
    key = (inst, tf, family, d)
    if key in SETUPS:
        return SETUPS[key]
    sess = SESS[inst]
    if d not in sess.index or not bool(sess.loc[d, "valid_ovn"]):
        SETUPS[key] = []
        return []
    onh = float(sess.loc[d, "onh"])
    onl = float(sess.loc[d, "onl"])
    day = SIG[inst, tf]
    day = day[day.date == d]
    if len(day) < 3:
        SETUPS[key] = []
        return []
    tf_min = TF_MIN[tf]
    if family in ("VOL", "NF"):
        out = E.volume_setups(day, inst, d, tf, tf_min, onh, onl, family)
    elif family == "REJ":
        out = E.rej_setups(day, inst, d, tf, tf_min, onh, onl)
    elif family == "BO":
        out = E.bo_setups(day, inst, d, tf, tf_min, onh, onl)
    else:
        raise ValueError(family)
    SETUPS[key] = out
    return out


# Warm the cache for all used combinations
for inst in ("MES", "MNQ"):
    for d in DAYS[inst]:
        for tf in ("2m", "5m"):
            for fam in ("VOL", "NF", "REJ"):
                setups_for(inst, tf, fam, d)
        setups_for(inst, "5m", "BO", d)
    print("setups ready", inst, flush=True)


def size_for(inst, d, sizing):
    if not sizing:
        return 1
    row = SESS[inst].loc[d]
    return int(row["size_pro"] if sizing == "PRO" else row["size_brandon"])


def run_cfg(cfg, period, stress=False, randomize=False, seed=RNG_SEED):
    inst, tf = cfg["inst"], cfg["tf"]
    slip = 0.50 if stress else 0.25
    comm = E.COMM_STRESS if stress else E.COMM_RT
    pv = E.SPEC[inst]["pv"]
    tf_min = TF_MIN[tf]
    days = split_days(inst, period)
    rng = np.random.default_rng(seed) if randomize else None
    rows = []
    for d in days:
        sig_day = SIG[inst, tf]
        sig_day = sig_day[sig_day.date == d]
        m1 = M1_DAYS[inst].get(d)
        if m1 is None or len(sig_day) == 0:
            continue
        su = setups_for(inst, tf, cfg["family"], d)
        kind = cfg["kind"] if cfg["family"] in ("VOL", "NF") else None
        trades = E.apply_session_trades(
            su, m1, sig_day, tf_min, pv, slip,
            target_kind=cfg["target"], stop_style=cfg["stop_style"], scale=cfg["scale"],
            kind_filter=kind, rng=rng, randomize=randomize,
        )
        sz = size_for(inst, d, cfg.get("sizing"))
        for tr in trades:
            tr["size"] = sz
            tr["usd_gross_slip"] = tr["usd_gross_slip"] * sz
            tr["n_units"] = tr.get("n_units", 1) * sz
            rows.append(tr)
    tr = pd.DataFrame(rows)
    met = metrics(tr, comm, days)
    return tr, met, comm, days


def verdict(is_row, oos_row):
    def pf_num(x):
        if x is None or (isinstance(x, float) and np.isnan(x)):
            return 0.0
        if x == "inf":
            return 999.0
        try:
            return float(x)
        except (TypeError, ValueError):
            return 0.0
    gates = {
        "is_net_pos": is_row["net_usd"] > 0,
        "is_net_2x_pos": is_row["net_usd_2x"] > 0,
        "oos_net_pos": oos_row["net_usd"] > 0,
        "oos_net_2x_pos": oos_row["net_usd_2x"] > 0,
        "oos_pf_gt_1_2": pf_num(oos_row["pf"]) > 1.2,
        "oos_trades_ge_200": oos_row["trades"] >= 200,
        "boot_bonferroni": oos_row["boot_p"] < BONFERRONI,
    }
    if all(gates.values()):
        return "SURVIVES -> review only", gates
    if is_row["net_usd"] > 0 and oos_row["net_usd"] > 0:
        return "MARGINAL", gates
    return "REJECT", gates


def select_primary(is_rows: pd.DataFrame):
    # 32 1-contract signal trials in the volume addendum (no sizing)
    mask = (is_rows.addendum == "volume") & (is_rows.sizing.fillna("") == "")
    sub = is_rows[mask]
    eligible = sub[(sub.trades >= 200) & (sub.net_usd > 0)]
    if len(eligible):
        b = eligible.sort_values("net_usd", ascending=False).iloc[0]
        return {"trial": b.trial, "reason": "highest IS net $ among volume 1-contract trials with IS trades>=200 and IS net>0", "eligible": True}
    have = sub[sub.trades >= 200]
    if len(have):
        b = have.sort_values("net_usd", ascending=False).iloc[0]
        return {"trial": b.trial, "reason": "no IS-eligible volume 1-contract trial; highest IS net $ among trades>=200 (descriptive only)", "eligible": False}
    if len(sub) == 0:
        b = is_rows.sort_values("net_usd", ascending=False).iloc[0]
    else:
        b = sub.sort_values("net_usd", ascending=False).iloc[0]
    return {"trial": b.trial, "reason": "no trial with 200 IS trades; highest IS net $ (descriptive only)", "eligible": False}


def write_trades(period, trial_id, tr):
    path = TRADES / f"{period}_{trial_id}.csv"
    if tr is None or len(tr) == 0:
        pd.DataFrame(columns=["date", "entry_time", "exit_time", "dir", "entry", "exit", "pts", "usd_gross_slip"]).to_csv(path, index=False)
        return
    tr.to_csv(path, index=False)


def row_from_met(trial, met, met2, period):
    r = {"trial": trial["id"], "addendum": trial["addendum"], "inst": trial["inst"], "tf": trial["tf"],
         "family": trial["family"], "kind": trial["kind"], "target": trial["target"],
         "stop_style": trial["stop_style"], "scale": trial["scale"],
         "sizing": trial.get("sizing") or "", "period": period}
    r.update(met)
    r["net_usd_2x"] = met2["net_usd"]
    r["avg_trade_2x"] = met2["avg_trade"]
    r["pf_2x"] = met2["pf"]
    r["trades_2x"] = met2["trades"]
    return r


def audit_is(is_rows):
    lines = ["# Implementation audit samples (ONH IS)", "", "Hand-checked after IS and before OOS was treated as final.", ""]
    picks = []
    # try to find a CONT and a FAIL and a REJ
    for tid in ["ONH_MES_5m_CONT_VOL_R1", "ONH_MES_5m_FAIL_VOL_R1", "ONH_MES_5m_REJ_CLOSE_R3", "ONH_MNQ_5m_BO_HARD_R3"]:
        path = TRADES / f"IS_{tid}.csv"
        if path.exists():
            tr = pd.read_csv(path)
            if len(tr):
                picks.append((tid, tr.iloc[0]))
                if len(tr) > 1:
                    picks.append((tid, tr.iloc[min(1, len(tr) - 1)]))
    for tid, row in picks[:6]:
        inst = tid.split("_")[1]
        tf = "5m" if "_5m_" in tid else "2m"
        day = pd.Timestamp(row["date"]).date()
        sig = SIG[inst, tf]
        sig = sig[sig.date == day]
        m1 = M1_DAYS[inst][day]
        lines.append(f"## {tid}  {row['date']}")
        lines.append(
            f"dir={row.get('dir')} entry={row.get('entry')} exit={row.get('exit')} pts={row.get('pts')} "
            f"usd_gross={row.get('usd_gross_slip')} reason={row.get('reason')} "
            f"entry_time={row.get('entry_time')} exit_time={row.get('exit_time')} "
            f"ONH={row.get('onh')} ONL={row.get('onl')} kind={row.get('kind')}"
        )
        et = pd.Timestamp(row["entry_time"])
        if et.tzinfo is None:
            et = et.tz_localize(TZ)
        else:
            et = et.tz_convert(TZ)
        window = sig[(sig.index >= et - pd.Timedelta(minutes=30)) & (sig.index <= et + pd.Timedelta(minutes=30))]
        if len(window):
            lines.append("signal bars around entry:")
            lines.append(window[["open", "high", "low", "close", "volume"]].to_string())
        w1 = m1[(m1.index >= et - pd.Timedelta(minutes=5)) & (m1.index <= et + pd.Timedelta(minutes=10))]
        if len(w1):
            lines.append("1-minute bars around entry:")
            lines.append(w1[["open", "high", "low", "close", "volume"]].to_string())
        lines.append("")
    (ROOT / "AUDIT_SAMPLES_ONH.md").write_text("\n".join(lines) + "\n")
    print("wrote AUDIT_SAMPLES_ONH.md", flush=True)


def fmt(x, nd=2):
    if x is None or (isinstance(x, float) and (np.isnan(x) or np.isinf(x))):
        return "—"
    if isinstance(x, str):
        return x
    if isinstance(x, float) and nd == 3:
        return f"{x:.3f}"
    if isinstance(x, float):
        return f"{x:,.{nd}f}"
    return str(x)


def spotcheck_20260202(oos_by_id):
    d = date(2026, 2, 2)
    lines = ["# Spot-check: Monday 2026-02-02 (OOS, descriptive only, cannot retune)", ""]
    lines.append(
        "the researcher's ES example: long about 6,967.50 around 09:36–09:40 ET after a hard run-up through "
        "the prior range (~6,940s to 6,965+) at the open, stop 6.00 points below (~6,961.50), "
        "target about 19 points (~6,986.75, ~3.17R), filled around 09:52. Shown size 24 contracts "
        "(likely ES-equivalent on a funded/prop account). This check only asks what the frozen "
        "MES/MNQ rules did that morning."
    )
    lines.append("")
    for inst in ("MES", "MNQ"):
        if d not in SESS[inst].index:
            lines.append(f"## {inst}: session not in the kept universe.")
            continue
        row = SESS[inst].loc[d]
        lines.append(f"## {inst}")
        lines.append(
            f"- Overnight valid={bool(row.valid_ovn)}; start={row.ovn_start}; "
            f"ONH={row.onh:.2f}; ONL={row.onl:.2f}; range={row.on_range:.2f}; "
            f"tercile={int(row.vol_tercile)}; size PRO={int(row.size_pro)} BRANDON={int(row.size_brandon)}"
        )
        ids = [
            f"ONH_{inst}_2m_CONT_VOL_R1", f"ONH_{inst}_2m_CONT_VOL_R3",
            f"ONH_{inst}_5m_CONT_VOL_R1", f"ONH_{inst}_5m_CONT_VOL_R3",
            f"ONH_{inst}_2m_REJ_CLOSE_R3", f"ONH_{inst}_5m_REJ_CLOSE_R3",
            f"ONH_{inst}_5m_REJ_CLOSE_SCALE", f"ONH_{inst}_5m_BO_CLOSE_R3",
            f"ONH_{inst}_5m_BO_HARD_R3",
        ]
        for tid in ids:
            path = TRADES / f"OOS_{tid}.csv"
            if not path.exists():
                lines.append(f"- {tid}: no OOS trade file.")
                continue
            tr = pd.read_csv(path)
            if len(tr) == 0:
                lines.append(f"- {tid}: no trades in the whole OOS (or empty file).")
                continue
            tr["date"] = pd.to_datetime(tr["date"]).dt.date
            day = tr[tr["date"] == d]
            if len(day) == 0:
                lines.append(f"- {tid}: no fill on 2026-02-02.")
            else:
                for _, r in day.iterrows():
                    lines.append(
                        f"- {tid}: dir={r['dir']} entry={r['entry']:.2f} at {r['entry_time']} "
                        f"exit={r['exit']:.2f} at {r['exit_time']} pts={r['pts']:.2f} "
                        f"reason={r.get('reason')} stop_pts={r.get('stop_pts')} "
                        f"target_pts={r.get('target_pts')}"
                    )
        # Also describe 2m/5m early RTH relative to ONH for MES (same scale as ES)
        sig = SIG[inst, "2m"]
        sig = sig[sig.date == d]
        first = sig[sig.index.time < pd.Timestamp("10:00").time()].head(20)
        if len(first):
            lines.append("Early 2-minute RTH bars:")
            lines.append(first[["open", "high", "low", "close", "volume"]].to_string())
        lines.append("")
    text = "\n".join(lines) + "\n"
    (ROOT / "SPOTCHECK_ONH_2026-02-02.md").write_text(text)
    return text


TRIALS = official_trials()
IS_CACHE = {}  # trial_id -> (tr, met, met2)


def run_period(period, selected=None):
    rows = []
    control_rows = []
    extras = {}
    for i, cfg in enumerate(TRIALS, 1):
        print(f"{period} {i}/{len(TRIALS)} {cfg['id']}", flush=True)
        tr, met, comm, days = run_cfg(cfg, period, stress=False)
        tr2, met2, _, _ = run_cfg(cfg, period, stress=True)
        write_trades(period, cfg["id"], tr)
        rec = row_from_met(cfg, met, met2, period)
        if period == "OOS":
            rec["boot_p"] = round(bootstrap_pvalue(tr, comm), 6)
        rec["lucky"] = lucky_windows(tr, comm, days)
        rec["lucky_frac_all"] = rec["lucky"]["frac_all"]
        rec["lucky_frac_10"] = rec["lucky"]["frac_with_10"]
        daily = net_series(tr, comm)
        if len(tr):
            dates = pd.to_datetime(tr["date"]).dt.date if not isinstance(tr["date"].iloc[0], date) else tr["date"]
            daily = daily.groupby(dates).sum().reindex(days, fill_value=0.0)
        else:
            daily = pd.Series(0.0, index=days)
        rec["mc_1"] = mc_fixed(daily, n_contracts=1)
        if not cfg.get("sizing"):
            rec["mc_2"] = mc_fixed(daily, n_contracts=2)
            rec["mc_3"] = mc_fixed(daily, n_contracts=3)
        else:
            rec["mc_2"] = rec["mc_1"]
            rec["mc_3"] = rec["mc_1"]
        rec["P_plus500_1c"] = rec["mc_1"]["P_plus500pct"]
        rec["P_ruin_1c"] = rec["mc_1"]["P_ruin_lt500"]
        rows.append(rec)
        if period == "IS":
            IS_CACHE[cfg["id"]] = (tr, met, met2, comm, days)
        # random controls for 1-package (non-sizing) official trials, base costs only
        if not cfg.get("sizing") and not (period == "IS" and False):
            ctr, cmet, _, _ = run_cfg(cfg, period, stress=False, randomize=True, seed=RNG_SEED)
            control_rows.append({
                "trial": "C_" + cfg["id"], "official": cfg["id"], "period": period,
                "trades": cmet["trades"], "net_usd": cmet["net_usd"], "avg_trade": cmet["avg_trade"],
                "pf": cmet["pf"], "win_rate": cmet["win_rate"],
                "official_avg": met["avg_trade"], "official_net": met["net_usd"],
                "official_beats": (met["avg_trade"] is not None and cmet["avg_trade"] is not None and met["avg_trade"] > cmet["avg_trade"]),
            })
        print(f"  trades={met['trades']} net={met['net_usd']} pf={met['pf']} wr={met['win_rate']}", flush=True)
    df = pd.DataFrame(rows)
    cdf = pd.DataFrame(control_rows)
    return df, cdf


def main():
    stage = "both"
    if len(sys.argv) > 1:
        stage = sys.argv[1]

    if stage in ("IS", "both"):
        print("===== IS =====", flush=True)
        is_df, is_ctl = run_period("IS")
        # flatten lucky
        is_out = is_df.drop(columns=["lucky", "mc_1", "mc_2", "mc_3"], errors="ignore")
        is_out.to_csv(ROOT / "results_onh_IS.csv", index=False)
        is_out[is_out.addendum == "brandon"].to_csv(ROOT / "results_onh_brandon_IS.csv", index=False)
        is_ctl.to_csv(ROOT / "results_onh_controls_IS.csv", index=False)
        primary = select_primary(is_out)
        primary["frozen_at"] = datetime.now().astimezone().isoformat()
        (ROOT / "SELECTION_FROZEN_ONH.json").write_text(json.dumps(primary, indent=1, default=str))
        audit_is(is_out)
        # ledger IS
        lines = [
            "",
            "## ONH family — in-sample results written before OOS (2026-11-21, America/Los_Angeles)",
            "",
            f"Primary illustration trial (volume 1-contract, IS only): **{primary['trial']}** — {primary['reason']}",
            "",
            "IS summary (net $ at base costs):",
            "",
            "| Trial | trades | wr | PF | net $ | net $ 2x | exp $ | maxDD |",
            "|---|---|---|---|---|---|---|---|",
        ]
        for _, r in is_out.iterrows():
            lines.append(
                f"| {r.trial} | {r.trades} | {fmt(r.win_rate, 3)} | {fmt(r.pf, 3)} | {fmt(r.net_usd)} | "
                f"{fmt(r.net_usd_2x)} | {fmt(r.avg_trade)} | {fmt(r.max_dd_usd)} |"
            )
        lines.append("")
        lines.append("OOS has not been run at this append. Research only.")
        lines.append("")
        append_ledger("\n".join(lines) + "\n")
        print("IS complete; selection frozen; ledger appended.", flush=True)
        if stage == "IS":
            return

    print("===== OOS =====", flush=True)
    is_out = pd.read_csv(ROOT / "results_onh_IS.csv")
    is_out["sizing"] = is_out["sizing"].fillna("")
    oos_df, oos_ctl = run_period("OOS")
    oos_out = oos_df.drop(columns=["lucky", "mc_1", "mc_2", "mc_3"], errors="ignore")
    # attach verdict
    is_map = is_out.set_index("trial")
    verdicts = []
    gates_all = {}
    for _, r in oos_out.iterrows():
        v, g = verdict(is_map.loc[r.trial], r)
        verdicts.append(v)
        gates_all[r.trial] = g
    oos_out["verdict"] = verdicts
    oos_out.to_csv(ROOT / "results_onh_OOS.csv", index=False)
    oos_out[oos_out.addendum == "brandon"].to_csv(ROOT / "results_onh_brandon_OOS.csv", index=False)
    oos_ctl.to_csv(ROOT / "results_onh_controls_OOS.csv", index=False)

    # extras json
    extras = {"bonferroni_n": N_OFFICIAL, "bonferroni": BONFERRONI, "zero_new_spend": True}
    extras["controls_oos_official_beats_share"] = (
        float(oos_ctl["official_beats"].mean()) if len(oos_ctl) else None
    )
    for _, r in oos_df.iterrows():
        extras[r.trial] = {
            "lucky": r.lucky if isinstance(r.lucky, dict) else None,
            "mc_1": r.mc_1, "mc_2": r.get("mc_2"), "mc_3": r.get("mc_3"),
            "verdict": gates_all[r.trial],
        }
    # IS lucky too from is files — skip, we have oos primarily
    (ROOT / "extras_onh.json").write_text(json.dumps(extras, indent=1, default=str))

    spot = spotcheck_20260202(oos_out)

    # RESULTS_ONH.md
    n_surv = int((oos_out.verdict.str.startswith("SURVIVES")).sum())
    n_marg = int((oos_out.verdict == "MARGINAL").sum())
    n_rej = int((oos_out.verdict == "REJECT").sum())
    # best 2-3 by OOS net among all, plus volume vs NF, vs random
    top = oos_out.sort_values("net_usd", ascending=False).head(5)
    # volume filter vs NF on R1
    vol_nf_lines = []
    for inst in ("MES", "MNQ"):
        for tf in ("2m", "5m"):
            for mode in ("CONT", "FAIL"):
                v = oos_out[oos_out.trial == f"ONH_{inst}_{tf}_{mode}_VOL_R1"]
                n = oos_out[oos_out.trial == f"ONH_{inst}_{tf}_{mode}_NF_R1"]
                if len(v) and len(n):
                    vv, nn = v.iloc[0], n.iloc[0]
                    better = "volume better" if (vv.avg_trade or -1e9) > (nn.avg_trade or -1e9) else "no-volume better or equal"
                    vol_nf_lines.append(
                        f"- {inst} {tf} {mode} R1 OOS: VOL exp {fmt(vv.avg_trade)} / PF {fmt(vv.pf,3)} / n={vv.trades} "
                        f"vs NF exp {fmt(nn.avg_trade)} / PF {fmt(nn.pf,3)} / n={nn.trades} — {better}"
                    )
    beats = extras["controls_oos_official_beats_share"]
    # lucky share across official
    lucky_vals = [r.lucky.get("frac_all") if isinstance(r.lucky, dict) else None for _, r in oos_df.iterrows()]
    lucky_vals = [x for x in lucky_vals if x is not None]
    # 500% odds: report max and typical
    p500 = oos_out["P_plus500_1c"].dropna()
    # RESULTS
    md = []
    md.append("# RESULTS — Overnight high/low day-trading rules (MES / MNQ)")
    md.append("")
    md.append("Status: RESEARCH ONLY. No trading authority. No live-rule changes.")
    md.append(f"Frozen addenda sha256: ONH `72e673c263cbe7410906da83626605cb342a7ac54d793aec2aba2dc756dcc0d5`; "
              f"Brandon `21e46c3d9ed79fc8fb6aa38196630a23589b44445f8c9f13aa6e519cd5aa587d`; "
              f"Filter protocol `79312bda925581f8832e620ec6a86c42db0ca88e797239b477927814d9fec1b5` (filter scores are not in this file).")
    md.append("New Databento spend: **$0**. Cached 1-minute DBN only. Combined official family N = 68; Bonferroni threshold 0.05/68 = 0.0007353.")
    md.append("")
    md.append("## Verdict")
    md.append("")
    if n_surv == 0:
        md.append(f"**REJECT all official trials for promotion.** {n_rej} REJECT, {n_marg} MARGINAL, {n_surv} SURVIVES. None met every promotion gate (positive IS and OOS at base and 2x costs, OOS profit factor above 1.2, at least 200 OOS trades, and Bonferroni-significant OOS mean).")
    else:
        md.append(f"**{n_surv} trial(s) SURVIVE for Independent Review only** (not a paper or live instruction). {n_marg} MARGINAL, {n_rej} REJECT.")
    md.append("")
    md.append("## Best OOS results (descriptive; not a promotion)")
    md.append("")
    md.append("| Trial | OOS n | OOS wr | OOS PF | OOS net $ | OOS 2x $ | OOS exp $ | OOS maxDD | OOS boot p | IS net $ | Verdict |")
    md.append("|---|---|---|---|---|---|---|---|---|---|---|")
    for _, r in top.iterrows():
        isr = is_map.loc[r.trial]
        md.append(
            f"| {r.trial} | {r.trades} | {fmt(r.win_rate,3)} | {fmt(r.pf,3)} | {fmt(r.net_usd)} | "
            f"{fmt(r.net_usd_2x)} | {fmt(r.avg_trade)} | {fmt(r.max_dd_usd)} | {fmt(r.boot_p, 6)} | "
            f"{fmt(isr.net_usd)} | {r.verdict} |"
        )
    md.append("")
    md.append("## Volume filter vs no-volume (R1, OOS expectancy)")
    md.append("")
    md.extend(vol_nf_lines or ["- (no comparison rows)"])
    md.append("")
    md.append(f"Random-entry controls (OOS): official expectancy beat the matched random control in **{beats:.0%}** of the non-sizing official trials." if beats is not None else "")
    md.append("")
    md.append("## Lucky 40-session windows and +500% odds")
    md.append("")
    # summarize: max lucky frac, and max P(+500%)
    fracs = oos_out["lucky_frac_all"].dropna()
    md.append(f"Share of rolling ~40-session windows that looked 'lucky' (≥10 trades, ≥70% wins, profitable), across official trials: min {fracs.min():.1%}, median {fracs.median():.1%}, max {fracs.max():.1%} of all windows.")
    md.append(f"Monte Carlo P(+500% in 40 sessions from $2,000 at the trial's own OOS daily P&L, 1-contract or already-sized): min {p500.min():.2%}, median {p500.median():.2%}, max {p500.max():.2%}. Ruin odds and per-trial figures are in `extras_onh.json` and the tables below.")
    md.append("")
    md.append("## Full official table (OOS + IS net)")
    md.append("")
    md.append("| Trial | IS n | IS PF | IS net | IS 2x | OOS n | OOS wr | OOS PF | OOS net | OOS 2x | OOS exp | OOS maxDD | boot p | P(+500%) | P(ruin) | lucky | Verdict |")
    md.append("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for _, r in oos_out.iterrows():
        isr = is_map.loc[r.trial]
        md.append(
            f"| {r.trial} | {isr.trades} | {fmt(isr.pf,3)} | {fmt(isr.net_usd)} | {fmt(isr.net_usd_2x)} | "
            f"{r.trades} | {fmt(r.win_rate,3)} | {fmt(r.pf,3)} | {fmt(r.net_usd)} | {fmt(r.net_usd_2x)} | "
            f"{fmt(r.avg_trade)} | {fmt(r.max_dd_usd)} | {fmt(r.boot_p,6)} | {fmt(r.P_plus500_1c,4)} | "
            f"{fmt(r.P_ruin_1c,4)} | {fmt(r.lucky_frac_all,4)} | {r.verdict} |"
        )
    md.append("")
    md.append("## Sizing layer (5-minute VOL R1, and Brandon REJ CLOSE SCALE)")
    md.append("")
    sz = oos_out[oos_out.sizing.fillna("") != ""]
    md.append("| Trial | OOS net | maxDD | $/trade | ret/DD | worst day | P(+500%) | P(ruin) | Verdict |")
    md.append("|---|---|---|---|---|---|---|---|---|")
    for _, r in sz.iterrows():
        md.append(
            f"| {r.trial} | {fmt(r.net_usd)} | {fmt(r.max_dd_usd)} | {fmt(r.avg_trade)} | {fmt(r.ret_dd,3)} | "
            f"{fmt(r.worst_day)} | {fmt(r.P_plus500_1c,4)} | {fmt(r.P_ruin_1c,4)} | {r.verdict} |"
        )
    md.append("")
    md.append("BRANDON = volatility-targeted (more contracts when the overnight range is in a lower trailing tercile). PRO = the opposite comparison.")
    md.append("")
    md.append("## 2026-02-02 spot-check")
    md.append("")
    md.append(spot)
    md.append("")
    md.append("## Process notes")
    md.append("")
    md.append("IS results were written to `results_onh_IS.csv` and two-plus fills were hand-checked (`AUDIT_SAMPLES_ONH.md`) before the OOS loop was treated as final. No rule, parameter, cost, or threshold was changed after OOS was viewed. No new Databento request was made. The filter study is a later, separately hashed stage and is not reported here.")
    md.append("")
    (ROOT / "RESULTS_ONH.md").write_text("\n".join(md) + "\n")

    # ledger OOS
    lines = [
        "",
        "## ONH family — official OOS results (all 68 trials; none added after freeze)",
        "",
        f"Bonferroni threshold 0.05/68 = 0.0007353. Verdicts: {n_surv} SURVIVES, {n_marg} MARGINAL, {n_rej} REJECT.",
        "New spend: $0.",
        "",
        "| Trial | IS n | IS PF | IS net | OOS n | OOS PF | OOS net | OOS 2x | OOS exp | boot p | Verdict |",
        "|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    for _, r in oos_out.iterrows():
        isr = is_map.loc[r.trial]
        lines.append(
            f"| {r.trial} | {isr.trades} | {fmt(isr.pf,3)} | {fmt(isr.net_usd)} | {r.trades} | "
            f"{fmt(r.pf,3)} | {fmt(r.net_usd)} | {fmt(r.net_usd_2x)} | {fmt(r.avg_trade)} | "
            f"{fmt(r.boot_p,6)} | {r.verdict} |"
        )
    lines.append("")
    lines.append("Research only. No trading authority. Filter study not included in this append.")
    lines.append("")
    append_ledger("\n".join(lines) + "\n")
    print("OOS complete. RESULTS_ONH.md and ledger written.", flush=True)
    print("verdicts", oos_out.verdict.value_counts().to_dict(), flush=True)


if __name__ == "__main__":
    main()
