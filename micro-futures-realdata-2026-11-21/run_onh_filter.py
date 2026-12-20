"""Second-stage go/no-go filter study. IS ranking first; selection frozen; then OOS.

Does not change official trial verdicts. No Databento requests. No API key access.
"""
from __future__ import annotations

import fcntl
import json
from datetime import date, datetime, time as dtime
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path("micro-futures-realdata-2026-11-21")
PROC = ROOT / "data" / "processed"
TRADES = ROOT / "trades"
EXT = ROOT / "data" / "external"
TZ = "America/New_York"
IS_END = pd.Timestamp("2023-12-29").date()
OOS_START = pd.Timestamp("2024-01-02").date()
RNG_SEED = 20261121
BASE_IDS = [
    f"ONH_{inst}_{tf}_{mode}_VOL_R1"
    for inst in ("MES", "MNQ")
    for tf in ("2m", "5m")
    for mode in ("CONT", "FAIL")
]


def append_ledger(text: str) -> None:
    lockp = ROOT / ".trial_ledger.lock"
    with lockp.open("a+") as lf:
        fcntl.flock(lf.fileno(), fcntl.LOCK_EX)
        try:
            with (ROOT / "TRIAL_LEDGER.md").open("a") as f:
                f.write(text if text.endswith("\n") else text + "\n")
        finally:
            fcntl.flock(lf.fileno(), fcntl.LOCK_UN)


def load_bars(inst, tf):
    if tf == "1m":
        path = PROC / f"{inst}_1m_rth.parquet"
    elif tf == "5m":
        path = PROC / f"{inst}_5m_rth.parquet"
    else:
        path = PROC / f"{inst}_2m_rth_ONH.parquet"
    d = pd.read_parquet(path)
    d.index = pd.DatetimeIndex(pd.to_datetime(d.index, utc=True)).tz_convert(TZ)
    d = d.sort_index()
    d = d[~d.index.duplicated(keep="last")]
    return d


def wilder_like_vol_ma(df):
    df = df.copy()
    df["vol_ma20"] = df.volume.shift(1).rolling(20, min_periods=20).mean()
    high, low, close = df.high.to_numpy(float), df.low.to_numpy(float), df.close.to_numpy(float)
    m = len(df)
    tr = np.empty(m)
    tr[0] = high[0] - low[0]
    for i in range(1, m):
        tr[i] = max(high[i] - low[i], abs(high[i] - close[i - 1]), abs(low[i] - close[i - 1]))
    atr = np.full(m, np.nan)
    if m >= 14:
        atr[13] = tr[:14].mean()
        for i in range(14, m):
            atr[i] = (atr[i - 1] * 13 + tr[i]) / 14
    df["atr"] = atr
    typ = (df.high + df.low + df.close) / 3.0
    return df, typ


print("loading feature data...", flush=True)
SESS = {}
SIG = {}
M1 = {}
RTH_CLOSE = {}
OR15 = {}
for inst in ("MES", "MNQ"):
    sess = pd.read_parquet(PROC / f"{inst}_sessions_ONH.parquet")
    sess["date"] = pd.to_datetime(sess["date"]).dt.date
    sess = sess.set_index("date").sort_index()
    # trailing median |gap| from prior valid sessions with a gap
    med = []
    hist = []
    for d, row in sess.iterrows():
        if len(hist) >= 20 and np.isfinite(row.get("gap", np.nan)):
            med.append(float(np.median(hist[-20:])))
        else:
            med.append(np.nan)
        g = row.get("gap", np.nan)
        if np.isfinite(g):
            hist.append(abs(float(g)))
    sess["gap_abs_med20"] = med
    m1 = load_bars(inst, "1m")
    m1["date"] = m1.index.date
    m1["typ"] = (m1.high + m1.low + m1.close) / 3.0
    # RTH close and 20-session SMA of those closes
    last_close = m1.groupby("date").close.last()
    sma = last_close.shift(1).rolling(20, min_periods=20).mean()  # wait: SMA through prior close for session D
    # For session D, SMA uses RTH closes of the prior 20 sessions, i.e. last_close through D-1.
    # last_close.rolling(20) at D-1 = mean of 20 sessions ending D-1. So sma_at_D = last_close.rolling(20).mean().shift(1) if indexed by D...
    # At index D, last_close.shift(1).rolling(20) uses closes of D-1, D-2, ... and 20 of them ending at D-1. Yes if there are no gaps in the index.
    sess["rth_close"] = last_close.reindex(sess.index)
    sess["sma20_prior"] = last_close.rolling(20, min_periods=20).mean().shift(1).reindex(sess.index)
    # OR15: 09:30 open vs last 1m close starting before 09:45
    opens = m1.groupby("date").open.first()
    m1["tm"] = m1.index.time
    c15 = m1[m1.tm < dtime(9, 45)].groupby("date").close.last()
    or_dir = (c15 - opens).reindex(sess.index)
    sess["or15"] = or_dir
    SESS[inst] = sess
    M1[inst] = m1
    for tf in ("2m", "5m"):
        s, _ = wilder_like_vol_ma(load_bars(inst, tf))
        SIG[inst, tf] = s
    print(inst, "sessions", len(sess), flush=True)

# VIX
vix_path = EXT / "VIXCLS_fred.csv"
VIX_OK = False
VIX = None
if vix_path.exists():
    vx = pd.read_csv(vix_path)
    vx.columns = ["date", "vix"]
    vx = vx[vx.vix != "."].copy()
    vx["date"] = pd.to_datetime(vx["date"]).dt.date
    vx["vix"] = pd.to_numeric(vx["vix"], errors="coerce")
    vx = vx.dropna().sort_values("date")
    # coverage check
    if vx.date.min() <= date(2019, 5, 1) and vx.date.max() >= date(2026, 11, 19):
        VIX = vx.set_index("date")["vix"]
        VIX_OK = True
        print("VIX loaded", VIX.index.min(), "to", VIX.index.max(), "n", len(VIX), flush=True)
    else:
        print("VIX coverage incomplete; skipping VIX filters", vx.date.min(), vx.date.max(), flush=True)
else:
    print("no VIX file; skipping VIX filters", flush=True)

# Event calendar: skipped (no complete free 2019-2026 CPI/FOMC/NFP calendar easily available)
EVENT_OK = False
print("EVENT calendar: skipped (complete free calendar not easily available)", flush=True)


def load_base(period: str) -> pd.DataFrame:
    rows = []
    for tid in BASE_IDS:
        path = TRADES / f"{period}_{tid}.csv"
        if not path.exists():
            raise SystemExit(f"missing {path}; run official trials first")
        tr = pd.read_csv(path)
        if len(tr) == 0:
            continue
        tr["trial"] = tid
        parts = tid.split("_")
        tr["inst"] = parts[1]
        tr["tf"] = parts[2]
        tr["mode"] = parts[3]
        rows.append(tr)
    if not rows:
        return pd.DataFrame()
    out = pd.concat(rows, ignore_index=True)
    out["date"] = pd.to_datetime(out["date"]).dt.date
    out["entry_time"] = pd.to_datetime(out["entry_time"], utc=True).dt.tz_convert(TZ)
    out["break_time"] = pd.to_datetime(out["break_time"], utc=True).dt.tz_convert(TZ)
    out["signal_time"] = pd.to_datetime(out["signal_time"], utc=True).dt.tz_convert(TZ)
    out["pnl"] = out["usd_gross_slip"] - 1.30 * out.get("n_units", 1)
    # n_units may be 1 for these 1-contract R1 trials; size may exist
    if "size" in out.columns:
        # already multiplied into usd_gross_slip in runner; n_units also scaled. Commission was not subtracted in the file.
        # net = usd_gross_slip - comm * n_units, and usd already includes size in gross, n_units includes size.
        pass
    out["tid"] = out["trial"] + "|" + out["date"].astype(str) + "|" + out["entry_time"].astype(str)
    return out


def prior_vix(d):
    if not VIX_OK:
        return np.nan
    # last observation strictly before D
    loc = VIX.index.searchsorted(d, side="left") - 1
    if loc < 0:
        return np.nan
    return float(VIX.iloc[loc])


def attach_features(tr: pd.DataFrame) -> pd.DataFrame:
    recs = []
    for r in tr.itertuples():
        inst = r.inst
        sess = SESS[inst]
        d = r.date
        if d not in sess.index:
            recs.append({})
            continue
        row = sess.loc[d]
        gap = row.get("gap", np.nan)
        direction = int(r.dir)
        # break RV
        sig = SIG[inst, r.tf]
        brk_rv = ret_rv = np.nan
        try:
            if r.break_time in sig.index:
                brk_rv = float(r.v_brk) / float(sig.loc[r.break_time, "vol_ma20"]) if sig.loc[r.break_time, "vol_ma20"] else np.nan
            if r.signal_time in sig.index:
                ma = sig.loc[r.signal_time, "vol_ma20"]
                ret_rv = float(r.v_ret) / float(ma) if np.isfinite(ma) and ma else np.nan
        except Exception:
            pass
        # wick
        rng = float(r.sig_h) - float(r.sig_l)
        if rng > 0:
            if direction == 1:
                wick = (min(float(r.sig_o), float(r.sig_c)) - float(r.sig_l)) / rng
            else:
                wick = (float(r.sig_h) - max(float(r.sig_o), float(r.sig_c))) / rng
        else:
            wick = np.nan
        # VWAP at signal bar close: RTH 1m up through last 1m of the signal bar
        tf_min = 2 if r.tf == "2m" else 5
        sig_end = r.signal_time + pd.Timedelta(minutes=tf_min)  # exclusive
        m1 = M1[inst]
        day_m = m1[m1.date == d]
        upto = day_m[day_m.index < sig_end]
        vwap = np.nan
        if len(upto) and upto.volume.sum() > 0:
            vwap = float((upto.typ * upto.volume).sum() / upto.volume.sum())
        # stretch uses atr at break if available
        atr_b = float(r.atr_b) if np.isfinite(getattr(r, "atr_b", np.nan)) else np.nan
        recs.append(dict(
            on_range=row.get("on_range", np.nan),
            on_range_med20=row.get("on_range_med20", np.nan),
            gap=gap,
            gap_abs_med20=row.get("gap_abs_med20", np.nan),
            or15=row.get("or15", np.nan),
            brk_rv=brk_rv,
            ret_rv=ret_rv,
            wick=wick,
            vix_prior=prior_vix(d),
            rth_close_prior=row.get("prior_rth_close", np.nan),
            sma20_prior=row.get("sma20_prior", np.nan),
            break_hm=r.break_time.hour * 60 + r.break_time.minute,
            entry_hm=r.entry_time.hour * 60 + r.entry_time.minute,
            vwap=vwap,
            dow=int(pd.Timestamp(d).day_of_week),  # 0=Mon
        ))
    feat = pd.DataFrame(recs, index=tr.index)
    overlap = [c for c in feat.columns if c in tr.columns]
    if overlap:
        feat = feat.drop(columns=overlap)
    return pd.concat([tr, feat], axis=1)


def candidate_masks(df: pd.DataFrame, skipped):
    d = df
    long = d.dir == 1
    masks = {}
    masks["F_ON_GE_MED"] = d.on_range >= d.on_range_med20
    masks["F_ON_LT_MED"] = d.on_range < d.on_range_med20
    masks["F_GAP_AGREE"] = (np.sign(d.gap) == np.sign(d.dir)) & (d.gap != 0) & np.isfinite(d.gap)
    masks["F_GAP_LARGE"] = d.gap.abs() >= d.gap_abs_med20
    # OR15 known at 09:45; entry before 09:45 is no-go
    or_known = d.entry_hm >= (9 * 60 + 45)
    masks["F_OR15_AGREE"] = or_known & (np.sign(d.or15) == np.sign(d.dir)) & (d.or15 != 0) & np.isfinite(d.or15)
    masks["F_BRK_RV10"] = d.brk_rv >= 1.0
    masks["F_RET_RV_LE1"] = d.ret_rv <= 1.0
    masks["F_RET_WICK"] = d.wick >= 0.50
    if "F_VIX_GE20" not in skipped:
        masks["F_VIX_GE20"] = d.vix_prior >= 20
        masks["F_VIX_LT20"] = d.vix_prior < 20
    masks["F_TREND_AGREE"] = (
        ((d.dir == 1) & (d.rth_close_prior > d.sma20_prior))
        | ((d.dir == -1) & (d.rth_close_prior < d.sma20_prior))
    ) & np.isfinite(d.sma20_prior) & np.isfinite(d.rth_close_prior)
    masks["F_BREAK_AM"] = d.break_hm < (10 * 60 + 30)
    masks["F_BREAK_LATE"] = d.break_hm >= (10 * 60 + 30)
    masks["F_VWAP_SIDE"] = (
        ((d.dir == 1) & (d.sig_c > d.vwap)) | ((d.dir == -1) & (d.sig_c < d.vwap))
    ) & np.isfinite(d.vwap)
    masks["F_VWAP_STRETCH"] = (d.sig_c - d.vwap).abs() >= (0.50 * d.atr_b)
    masks["F_MON"] = d.dow == 0
    masks["F_TUE_THU"] = d.dow.isin([1, 2, 3])
    # events skipped
    for k, m in list(masks.items()):
        masks[k] = m.fillna(False).astype(bool)
    return masks


def stats_of(pnl, mask=None):
    if mask is None:
        p = pnl.to_numpy(float)
    else:
        p = pnl[mask].to_numpy(float)
    if len(p) == 0:
        return dict(n=0, wr=None, exp=None, pf=None, net=0.0)
    w, l = p[p > 0], p[p <= 0]
    pf = float(w.sum() / -l.sum()) if l.sum() < 0 else (np.inf if w.sum() > 0 else None)
    return dict(
        n=int(len(p)),
        wr=round(float((p > 0).mean()), 3),
        exp=round(float(p.mean()), 4),
        pf=(None if pf is None else (round(pf, 3) if np.isfinite(pf) else "inf")),
        net=round(float(p.sum()), 2),
    )


def pf_num(x):
    if x is None:
        return -np.inf
    if x == "inf":
        return 999.0
    return float(x)


def score_candidates(df, masks, unf):
    rows = []
    n_all = len(df)
    for name, mask in masks.items():
        kept = stats_of(df.pnl, mask)
        ret = kept["n"] / n_all if n_all else 0.0
        lift = (kept["exp"] - unf["exp"]) if kept["exp"] is not None and unf["exp"] is not None else None
        eligible = (
            ret >= 0.40
            and kept["n"] >= 100
            and kept["exp"] is not None
            and unf["exp"] is not None
            and kept["exp"] > unf["exp"]
            and pf_num(kept["pf"]) > pf_num(unf["pf"])
        )
        rows.append(dict(
            candidate=name, is_n_kept=kept["n"], is_retention=round(ret, 4),
            is_wr=kept["wr"], is_exp=kept["exp"], is_pf=kept["pf"], is_net=kept["net"],
            is_unf_exp=unf["exp"], is_unf_pf=unf["pf"], is_unf_wr=unf["wr"], is_unf_n=unf["n"],
            lift=None if lift is None else round(lift, 4),
            eligible=bool(eligible),
        ))
    return pd.DataFrame(rows)


def select_filters(score_df, masks, df):
    elig = score_df[score_df.eligible].sort_values(["lift", "is_retention", "candidate"], ascending=[False, False, True])
    selected = []
    if len(elig) == 0:
        return selected, "none eligible on IS"
    first = elig.iloc[0]
    selected.append(first.candidate)
    reason = f"top eligible by expectancy lift ({first.lift})"
    if len(elig) >= 2:
        second = elig.iloc[1]
        m1 = set(df.loc[masks[first.candidate], "tid"])
        m2 = set(df.loc[masks[second.candidate], "tid"])
        jac = len(m1 & m2) / len(m1 | m2) if (m1 | m2) else 1.0
        if second.lift >= 0.50 * first.lift and jac <= 0.80:
            selected.append(second.candidate)
            reason += f"; second {second.candidate} lift={second.lift} Jaccard={jac:.2f}"
        else:
            reason += f"; second {second.candidate} not added (lift={second.lift}, Jaccard={jac:.2f})"
    return selected, reason


def shuffled_lift_percentile(pnl, mask, observed_lift, n=10000, seed=RNG_SEED):
    p = pnl.to_numpy(float)
    k = int(mask.sum())
    if k == 0 or k == len(p):
        return None
    rng = np.random.default_rng(seed)
    unf = p.mean()
    # shuffle P&L against fixed mask
    count = 0
    for _ in range(n):
        sh = rng.permutation(p)
        lift = sh[mask.to_numpy()].mean() - unf
        if lift >= observed_lift:
            count += 1
    # percentile of observed in null (higher lift is more extreme): 1 - p
    pval = (1 + count) / (n + 1)
    return round(float(pval), 5)


def random_keep_percentile(pnl, p_keep, observed_exp, n=10000, seed=RNG_SEED):
    p = pnl.to_numpy(float)
    rng = np.random.default_rng(seed)
    count = 0
    for _ in range(n):
        keep = rng.random(len(p)) < p_keep
        if keep.sum() == 0:
            continue
        exp = p[keep].mean()
        if exp >= observed_exp:
            count += 1
    return round(float((1 + count) / (n + 1)), 5)


def lift_bootstrap_p(pnl, mask, n=20000, seed=RNG_SEED):
    """One-sided bootstrap: P(lift_boot >= lift_obs) under resampling of base trades."""
    p = pnl.to_numpy(float)
    m = mask.to_numpy(bool)
    if m.sum() == 0:
        return 1.0
    unf = p.mean()
    kept = p[m].mean()
    lift = kept - unf
    if lift <= 0:
        return 1.0
    rng = np.random.default_rng(seed)
    idx = np.arange(len(p))
    count = 0
    chunk = 2000
    for _ in range(n // chunk):
        draws = rng.choice(idx, size=(chunk, len(p)), replace=True)
        # lift on each resample
        means_all = p[draws].mean(axis=1)
        # kept mean: among resampled trades, those whose *original* mask was True
        # This tests variability of the lift statistic on the same feature mask.
        kept_means = np.array([p[d][m[d]].mean() if m[d].any() else means_all[i] for i, d in enumerate(draws)])
        count += int(np.sum((kept_means - means_all) >= lift))
    return float((1 + count) / (n + 1))


def fmt(x, nd=2):
    if x is None or (isinstance(x, float) and (np.isnan(x) or np.isinf(x))):
        return "—"
    if isinstance(x, str):
        return x
    if isinstance(x, bool):
        return "yes" if x else "no"
    return f"{x:.{nd}f}" if isinstance(x, float) else str(x)


def main():
    skipped = []
    if not VIX_OK:
        skipped += ["F_VIX_GE20", "F_VIX_LT20"]
    skipped += ["F_NOT_EVENT", "F_EVENT"]
    print("scoring IS...", flush=True)
    is_tr = attach_features(load_base("IS"))
    unf = stats_of(is_tr.pnl)
    masks = candidate_masks(is_tr, skipped)
    K = len(masks)
    score = score_candidates(is_tr, masks, unf)
    selected, reason = select_filters(score, masks, is_tr)
    selection = {
        "frozen_at": datetime.now().astimezone().isoformat(),
        "base": BASE_IDS,
        "K": K,
        "skipped": skipped,
        "skip_reasons": {
            "F_VIX_GE20": None if VIX_OK else "VIX series missing or incomplete",
            "F_VIX_LT20": None if VIX_OK else "VIX series missing or incomplete",
            "F_NOT_EVENT": "complete free 2019-2026 CPI/FOMC/NFP calendar not easily available; skipped as preregistered",
            "F_EVENT": "complete free 2019-2026 CPI/FOMC/NFP calendar not easily available; skipped as preregistered",
        },
        "is_unfiltered": unf,
        "selected": selected,
        "reason": reason,
        "bonferroni_filter": 0.05 / K if K else None,
        "is_n": int(len(is_tr)),
    }
    # IS controls for selected or top ineligible
    controls = {}
    if selected:
        targets = selected
    else:
        top = score.sort_values("lift", ascending=False).iloc[0]
        targets = [top.candidate]
        selection["highest_lift_ineligible"] = top.candidate
    for name in targets:
        mask = masks[name]
        kept = stats_of(is_tr.pnl, mask)
        lift = kept["exp"] - unf["exp"] if kept["exp"] is not None else None
        controls[name] = {
            "is_shuffled_label_p": shuffled_lift_percentile(is_tr.pnl, mask, lift) if lift is not None else None,
            "is_random_keep_p": random_keep_percentile(is_tr.pnl, mask.mean(), kept["exp"]) if kept["exp"] is not None else None,
            "is_retention": float(mask.mean()),
        }
    selection["is_controls"] = controls
    (ROOT / "FILTER_SELECTION_ONH.json").write_text(json.dumps(selection, indent=1, default=str))
    (ROOT / "FILTER_SELECTION_ONH.md").write_text(
        "# FILTER SELECTION (frozen from IS only, before official OOS filter results)\n\n"
        + f"Selected: {selected or 'NONE'}\n\nReason: {reason}\n\nK={K}, skipped={skipped}\n"
        + "\nIS candidate table is in FILTER_STUDY_ONH.md after OOS is appended.\n"
    )
    print("FROZE selection", selected, reason, "K", K, flush=True)

    # ---- official OOS only after the selection file exists ----
    print("applying filters to OOS (after freeze)...", flush=True)
    oos_tr = attach_features(load_base("OOS"))
    unf_oos = stats_of(oos_tr.pnl)
    masks_oos = candidate_masks(oos_tr, skipped)
    oos_rows = []
    for name, mask in masks_oos.items():
        kept = stats_of(oos_tr.pnl, mask)
        ret = kept["n"] / len(oos_tr) if len(oos_tr) else 0.0
        lift = (kept["exp"] - unf_oos["exp"]) if kept["exp"] is not None and unf_oos["exp"] is not None else None
        preselected = name in selected
        boot = lift_bootstrap_p(oos_tr.pnl, mask) if preselected else None
        oos_pass = False
        if preselected:
            oos_pass = (
                lift is not None and lift > 0
                and kept["net"] > 0
                and kept["n"] >= 40
                and boot is not None and boot < (0.05 / K)
            )
        oos_rows.append(dict(
            candidate=name, preselected=preselected,
            oos_n_kept=kept["n"], oos_retention=round(ret, 4),
            oos_wr=kept["wr"], oos_exp=kept["exp"], oos_pf=kept["pf"], oos_net=kept["net"],
            oos_unf_exp=unf_oos["exp"], oos_unf_pf=unf_oos["pf"], oos_unf_n=unf_oos["n"],
            oos_lift=None if lift is None else round(lift, 4),
            oos_lift_boot_p=None if boot is None else round(boot, 6),
            oos_pass=oos_pass,
        ))
        if preselected:
            controls.setdefault(name, {})
            controls[name]["oos_random_keep_p"] = random_keep_percentile(
                oos_tr.pnl, float(masks[name].mean()), kept["exp"]
            ) if kept["exp"] is not None else None
    oos_score = pd.DataFrame(oos_rows)
    merged = score.merge(oos_score, on="candidate", how="left")

    any_pass = bool(oos_score["oos_pass"].any()) if len(oos_score) else False
    passed = list(oos_score.loc[oos_score.oos_pass, "candidate"]) if any_pass else []

    lines = []
    lines.append("# FILTER STUDY — go/no-go conditions on base ONH/ONL volume-filter R1 entries")
    lines.append("")
    lines.append("Status: RESEARCH ONLY. Second-stage study. Does not change official trial verdicts and grants no trading authority.")
    lines.append(f"Protocol sha256: `79312bda925581f8832e620ec6a86c42db0ca88e797239b477927814d9fec1b5`. Selection frozen at {selection['frozen_at']} in `FILTER_SELECTION_ONH.json` before official OOS filter lifts were written.")
    lines.append(f"Base set B: 8 official 1-contract trials `ONH_{{MES,MNQ}}_{{2m,5m}}_{{CONT,FAIL}}_VOL_R1`. IS trades={unf['n']}, OOS trades={unf_oos['n']}.")
    lines.append(f"K = {K} non-skipped candidates. Filter-study Bonferroni threshold 0.05/K = {0.05/K:.5f}.")
    lines.append("Skipped: " + ", ".join(skipped) + ".")
    if VIX_OK:
        lines.append("VIX: daily FRED VIXCLS, cached after the protocol was hashed, no Databento request; prior-session close only.")
    lines.append("CPI/FOMC/NFP event-day candidates were skipped because a complete free calendar for 2019-05 through 2026-11 was not easily available.")
    lines.append("New Databento spend: $0.")
    lines.append("")
    lines.append("## IS unfiltered base")
    lines.append(f"n={unf['n']}, win rate={unf['wr']}, expectancy={unf['exp']}, PF={unf['pf']}, net=${unf['net']}")
    lines.append("")
    lines.append("## IS candidate table")
    lines.append("")
    lines.append("| Candidate | kept | ret | wr | exp | PF | net | lift | eligible |")
    lines.append("|---|---|---|---|---|---|---|---|---|")
    for _, r in score.sort_values("lift", ascending=False).iterrows():
        lines.append(
            f"| {r.candidate} | {r.is_n_kept} | {fmt(r.is_retention,3)} | {fmt(r.is_wr,3)} | {fmt(r.is_exp,3)} | "
            f"{fmt(r.is_pf,3)} | {fmt(r.is_net)} | {fmt(r.lift,3)} | {'yes' if r.eligible else 'no'} |"
        )
    lines.append("")
    lines.append("## Selection (IS only)")
    lines.append("")
    lines.append(f"**Selected: {selected or 'NONE'}.** {reason}")
    for name, c in controls.items():
        lines.append(
            f"- {name} IS shuffled-label p (lift as extreme as observed) = {c.get('is_shuffled_label_p')}; "
            f"IS random-keep p = {c.get('is_random_keep_p')}; OOS random-keep p = {c.get('oos_random_keep_p')}."
        )
    lines.append("")
    lines.append("## OOS results")
    lines.append("")
    lines.append(f"Unfiltered OOS: n={unf_oos['n']}, wr={unf_oos['wr']}, exp={unf_oos['exp']}, PF={unf_oos['pf']}, net=${unf_oos['net']}")
    lines.append("")
    lines.append("| Candidate | pre-selected? | kept | ret | wr | exp | PF | net | lift | boot p | PASS? |")
    lines.append("|---|---|---|---|---|---|---|---|---|---|---|")
    for _, r in oos_score.iterrows():
        note = "yes" if r.oos_pass else ("no" if r.preselected else "not pre-selected")
        lines.append(
            f"| {r.candidate} | {'yes' if r.preselected else 'no'} | {r.oos_n_kept} | {fmt(r.oos_retention,3)} | "
            f"{fmt(r.oos_wr,3)} | {fmt(r.oos_exp,3)} | {fmt(r.oos_pf,3)} | {fmt(r.oos_net)} | {fmt(r.oos_lift,3)} | "
            f"{fmt(r.oos_lift_boot_p,5) if r.oos_lift_boot_p is not None else '—'} | {note} |"
        )
    lines.append("")
    lines.append("Unselected candidates' OOS numbers are reported for honesty and cannot pass, even if they look strong.")
    lines.append("")
    lines.append("## Verdict")
    lines.append("")
    if any_pass:
        lines.append(f"**PASS: {passed}.** These pre-selected filter(s) beat unfiltered OOS expectancy after the 0.05/K adjustment, with positive OOS net and at least 40 kept OOS trades.")
        lines.append("")
        lines.append("## Go/no-go checklist (only because a filter passed OOS)")
        lines.append("")
        lines.append("Apply only to the base volume-filter R1 ONH/ONL entries already defined. This is not a live-trading authorization.")
        for name in passed:
            lines.append(f"- GO only if **{name}** is true at or before entry; otherwise NO-GO.")
    else:
        lines.append("**No go/no-go filter passed OOS.** Any IS benefit is labeled data-mined. No checklist is published.")
        if selected:
            lines.append(f"The IS-selected filter(s) {selected} did not meet the pre-specified OOS pass conditions.")
        else:
            lines.append("No candidate met the IS eligibility rule (expectancy lift with ≥40% of trades kept, ≥100 IS trades, and a higher profit factor), so none was applied as an official OOS filter.")
    lines.append("")
    lines.append("New Databento spend: $0. Research only.")
    lines.append("")
    (ROOT / "FILTER_STUDY_ONH.md").write_text("\n".join(lines) + "\n")
    merged.to_csv(ROOT / "results_onh_filter.csv", index=False)
    append_ledger(
        "\n## ONH filter study — IS selection frozen, then OOS evaluated\n\n"
        f"Selected on IS: {selected or 'NONE'} ({reason}). "
        f"OOS pass: {passed or 'NONE'}. K={K}. $0 new spend. Research only.\n\n"
        "Details: FILTER_STUDY_ONH.md and FILTER_SELECTION_ONH.json.\n"
    )
    print("wrote FILTER_STUDY_ONH.md; passed=", passed, flush=True)


if __name__ == "__main__":
    main()
