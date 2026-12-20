#!/usr/bin/env python3
"""Walk-forward HMM regime rule and benchmarks. Timing and labelling follow PREREGISTRATION.md."""
from __future__ import annotations

import os
# Limit BLAS threads so process-pool EM jobs do not oversubscribe.
for _k in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_k, "1")

import warnings
import os
import sys
from contextlib import contextmanager, redirect_stderr, redirect_stdout
from dataclasses import dataclass, asdict
from typing import Iterable
from concurrent.futures import ProcessPoolExecutor
import multiprocessing as mp

import numpy as np
import pandas as pd
from hmmlearn.hmm import GaussianHMM
from scipy.special import logsumexp

BASE_SEED = 20261130
MIN_TRAIN = 1260
ROLLING_TRAIN = 2520
N_INITS = 5
N_ITER = 200
TOL = 1e-4
MIN_COVAR = 1e-6
MIN_VAR_KEEP = 1e-12
PRIMARY_SLIP = 0.0003  # 3 bp
STRESS_SLIP = 0.0006  # 6 bp


@dataclass(frozen=True)
class HMMConfig:
    name: str
    n_states: int
    use_vol: bool
    window: str  # "expanding" or "rolling10y"
    refit: str  # "monthly" | "quarterly" | "weekly"
    fill: str  # "next_close" | "next_open"
    slip: float


def month_end_mask(dates: pd.DatetimeIndex | pd.Index) -> np.ndarray:
    di = pd.DatetimeIndex(pd.to_datetime(dates))
    month = np.array(di.year) * 12 + np.array(di.month)
    return np.r_[month[1:] != month[:-1], True]


def quarter_end_mask(dates: pd.DatetimeIndex | pd.Index) -> np.ndarray:
    di = pd.DatetimeIndex(pd.to_datetime(dates))
    q = np.array(di.year) * 4 + np.array((di.month - 1) // 3)
    return np.r_[q[1:] != q[:-1], True]


def week_end_mask(dates: pd.DatetimeIndex | pd.Index) -> np.ndarray:
    """Last trading day of each ISO week."""
    di = pd.DatetimeIndex(pd.to_datetime(dates))
    iso = di.isocalendar()
    key = (iso["year"].astype("int64") * 100 + iso["week"].astype("int64")).to_numpy()
    return np.r_[key[1:] != key[:-1], True]


def refit_mask_for(dates, freq: str) -> np.ndarray:
    if freq == "monthly":
        return month_end_mask(dates)
    if freq == "quarterly":
        return quarter_end_mask(dates)
    if freq == "weekly":
        return week_end_mask(dates)
    raise ValueError(freq)


def _covar_diag(covars: np.ndarray) -> np.ndarray:
    """Return (K, F) diagonal variances from hmmlearn covars_."""
    if covars.ndim == 3:
        return np.diagonal(covars, axis1=1, axis2=2).copy()
    return np.asarray(covars, dtype=float)


def log_emit_diag(X: np.ndarray, means: np.ndarray, var: np.ndarray) -> np.ndarray:
    """X (T,F), means (K,F), var (K,F) -> log density (T,K)."""
    var = np.maximum(var, MIN_COVAR)
    log_norm = 0.5 * (np.log(2.0 * np.pi) + np.log(var)).sum(axis=1)  # (K,)
    diff = X[:, None, :] - means[None, :, :]
    quad = (diff * diff / var[None, :, :]).sum(axis=2)
    return -0.5 * quad - log_norm[None, :]


def forward_filter(log_emit: np.ndarray, startprob: np.ndarray, transmat: np.ndarray) -> np.ndarray:
    T, K = log_emit.shape
    log_pi = np.log(np.clip(startprob, 1e-300, 1.0))
    log_A = np.log(np.clip(transmat, 1e-300, 1.0))
    log_alpha = np.empty((T, K))
    log_alpha[0] = log_pi + log_emit[0]
    log_alpha[0] -= logsumexp(log_alpha[0])
    for t in range(1, T):
        log_alpha[t] = logsumexp(log_alpha[t - 1][:, None] + log_A, axis=0) + log_emit[t]
        log_alpha[t] -= logsumexp(log_alpha[t])
    return log_alpha


def filter_step(prev_prob: np.ndarray, log_emit_t: np.ndarray, transmat: np.ndarray) -> np.ndarray:
    log_prev = np.log(np.clip(prev_prob, 1e-300, 1.0))
    log_A = np.log(np.clip(transmat, 1e-300, 1.0))
    log_pred = logsumexp(log_prev[:, None] + log_A, axis=0)
    log_post = log_pred + log_emit_t
    log_post -= logsumexp(log_post)
    return np.exp(log_post)


def investable_state(means_ret: np.ndarray, std_ret: np.ndarray) -> int | None:
    """Lowest-vol state among those with positive mean log-return. None if all μ<=0."""
    cand = np.where(means_ret > 0.0)[0]
    if cand.size == 0:
        return None
    # smallest σ, then highest μ, then lowest index
    order = sorted(cand, key=lambda i: (std_ret[i], -means_ret[i], i))
    return int(order[0])


def fit_hmm(X: np.ndarray, n_states: int, refit_serial: int) -> dict | None:
    """Multiple random inits; return best finite-likelihood model params or None."""
    best = None
    best_ll = -np.inf
    for i in range(N_INITS):
        seed = BASE_SEED + 10007 * refit_serial + i
        model = GaussianHMM(
            n_components=n_states,
            covariance_type="diag",
            min_covar=MIN_COVAR,
            n_iter=N_ITER,
            tol=TOL,
            random_state=seed,
            init_params="stmc",
            params="stmc",
            implementation="log",
            verbose=False,
        )
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                devnull = open(os.devnull, "w")
                try:
                    with redirect_stderr(devnull), redirect_stdout(devnull):
                        model.fit(X)
                finally:
                    devnull.close()
            ll = float(model.score(X))
        except Exception:
            continue
        if not np.isfinite(ll):
            continue
        var = _covar_diag(model.covars_)
        if np.any(var < MIN_VAR_KEEP) or not np.all(np.isfinite(var)):
            continue
        if not np.all(np.isfinite(model.means_)):
            continue
        if ll > best_ll:
            best_ll = ll
            best = {
                "means": np.array(model.means_, dtype=float, copy=True),
                "var": var,
                "startprob": np.array(model.startprob_, dtype=float, copy=True),
                "transmat": np.array(model.transmat_, dtype=float, copy=True),
                "ll": ll,
                "n_iter": int(model.monitor_.iter),
                "converged": bool(model.monitor_.converged),
                "seed": seed,
            }
    return best


def _fit_hmm_job(args):
    """Module-level worker for process-pool refits. Seeds unchanged."""
    serial, X, n_states = args
    return serial, fit_hmm(X, n_states, serial)


def _train_window_indices(feat_ok: np.ndarray, t: int, window: str) -> np.ndarray | None:
    available = np.where(feat_ok[: t + 1])[0]
    if available.size < MIN_TRAIN:
        return None
    if window == "rolling10y" and available.size >= ROLLING_TRAIN:
        return available[-ROLLING_TRAIN:]
    return available


def _design_matrix(log_ret, rv20, train_idx, use_vol):
    n_features = 2 if use_vol else 1
    X_raw = np.empty((train_idx.size, n_features), dtype=float)
    X_raw[:, 0] = log_ret[train_idx]
    if use_vol:
        X_raw[:, 1] = rv20[train_idx]
        mu = X_raw.mean(axis=0)
        sd = X_raw.std(axis=0, ddof=0)
        if np.any(sd <= 0) or not np.all(np.isfinite(sd)):
            return None, None
        X = (X_raw - mu) / sd
        return X, (mu, sd)
    return X_raw, None


def walk_forward_hmm(panel: pd.DataFrame, cfg: HMMConfig, n_jobs: int = 1) -> dict:
    """Return daily signal (decision at close t) and diagnostics. No fills here.

    n_jobs > 1 fits eligible refits in parallel with the same seeds as the
    serial path; the causal filter still runs in date order.
    """
    dates = pd.DatetimeIndex(pd.to_datetime(panel.index))
    log_ret = panel["log_ret"].to_numpy(dtype=float)
    rv20 = panel["rv20"].to_numpy(dtype=float)
    n = len(panel)
    use_vol = cfg.use_vol

    feat_ok = np.isfinite(log_ret)
    if use_vol:
        feat_ok = feat_ok & np.isfinite(rv20)

    refit_m = refit_mask_for(dates, cfg.refit)
    signal = np.zeros(n, dtype=np.int8)
    state = np.full(n, -1, dtype=int)
    investable_id = np.full(n, -1, dtype=int)
    p_inv = np.full(n, np.nan)
    n_features = 2 if use_vol else 1

    # Precompute eligible refits so EM can be farmed out without changing seeds.
    jobs = []  # (serial, t, X, scale, train_idx)
    serial = 0
    for t in range(n):
        if refit_m[t] and feat_ok[t]:
            train_idx = _train_window_indices(feat_ok, t, cfg.window)
            if train_idx is not None:
                X, scale = _design_matrix(log_ret, rv20, train_idx, use_vol)
                jobs.append((serial, t, X, scale, train_idx))
                serial += 1
    fitted_by_serial = {}
    fit_args = [(s, X, cfg.n_states) for s, t, X, scale, idx in jobs if X is not None]
    if n_jobs and n_jobs > 1 and len(fit_args) > 1:
        ctx = mp.get_context("fork")
        with ProcessPoolExecutor(max_workers=int(n_jobs), mp_context=ctx) as ex:
            for s, fitted in ex.map(_fit_hmm_job, fit_args, chunksize=1):
                fitted_by_serial[s] = fitted
    else:
        for s, X, ns in fit_args:
            fitted_by_serial[s] = fit_hmm(X, ns, s)

    current = None  # dict with model + scaling + train_slice start
    filt_prob = None
    first_refit_idx = None
    refit_log = []
    jobs_by_t = {t: (s, X, scale, idx) for s, t, X, scale, idx in jobs}

    for t in range(n):
        if t in jobs_by_t:
            refit_serial, X, scale, train_idx = jobs_by_t[t]
            fitted = fitted_by_serial.get(refit_serial) if X is not None else None
            if fitted is not None:
                means = fitted["means"].copy()
                stds = np.sqrt(fitted["var"])
                # undo z-score for labelling (return feature = col 0)
                if scale is not None:
                    mu, sd = scale
                    means_ret = means[:, 0] * sd[0] + mu[0]
                    std_ret = stds[:, 0] * sd[0]
                else:
                    means_ret = means[:, 0]
                    std_ret = stds[:, 0]
                inv = investable_state(means_ret, std_ret)
                # Filter from the start of this training window through t
                log_e = log_emit_diag(X, fitted["means"], fitted["var"])
                log_a = forward_filter(log_e, fitted["startprob"], fitted["transmat"])
                filt_prob = np.exp(log_a[-1])
                current = {
                    "params": fitted,
                    "scale": scale,
                    "investable": inv,
                    "train_start": int(train_idx[0]),
                    "train_end": t,
                    "means_ret": means_ret,
                    "std_ret": std_ret,
                }
                refit_log.append(
                    {
                        "date": str(dates[t].date()),
                        "t": t,
                        "serial": refit_serial,
                        "n_train": int(train_idx.size),
                        "ll": fitted["ll"],
                        "converged": fitted["converged"],
                        "n_iter": fitted["n_iter"],
                        "investable": inv,
                        "means_ret": means_ret.tolist(),
                        "std_ret": std_ret.tolist(),
                    }
                )
                if first_refit_idx is None:
                    first_refit_idx = t

        # Label day t with the current model (including a model just fitted at t)
        if current is None or not feat_ok[t]:
            # stay at default: signal 0, state -1
            continue
        # If we just refit at t, filt_prob is already the filtered prob at t.
        # If not, update from previous day's filter (t-1 may have been a non-feature day — shouldn't happen)
        # After a refit we already have filt_prob at t. Need a flag.
        # Simpler: if last refit was today, already set; else one-step update.
        if current["train_end"] == t:
            post = filt_prob
        else:
            # build today's observation in model space
            if not feat_ok[t]:
                continue
            x_raw = np.empty((1, n_features), dtype=float)
            x_raw[0, 0] = log_ret[t]
            if use_vol:
                x_raw[0, 1] = rv20[t]
            if current["scale"] is not None:
                mu, sd = current["scale"]
                x = (x_raw - mu) / sd
            else:
                x = x_raw
            le = log_emit_diag(x, current["params"]["means"], current["params"]["var"])[0]
            post = filter_step(filt_prob, le, current["params"]["transmat"])
            filt_prob = post

        k = int(np.argmax(post))
        # ties: keep previous target (signal[t-1]) if close probs
        ties = np.where(np.abs(post - post[k]) <= 1e-15)[0]
        if ties.size > 1:
            prev = int(signal[t - 1]) if t > 0 else 0
            inv = current["investable"]
            # previous target state: if we were invested, prefer investable if tied
            if inv is not None and ((prev == 1 and inv in ties) or (prev == 0 and inv not in ties)):
                # keep previous target by choosing a tied state consistent with prev
                k = inv if prev == 1 else int(ties[0] if ties[0] != inv else ties[-1])
            # else leave argmax (lowest index of max, numpy)
        state[t] = k
        inv = current["investable"]
        investable_id[t] = -1 if inv is None else inv
        if inv is not None:
            p_inv[t] = float(post[inv])
            signal[t] = 1 if k == inv else 0
        else:
            p_inv[t] = 0.0
            signal[t] = 0

    return {
        "signal": signal,
        "state": state,
        "investable_id": investable_id,
        "p_inv": p_inv,
        "first_refit_idx": first_refit_idx,
        "refit_log": refit_log,
        "n_refits": len(refit_log),
    }


def simulate_next_close(
    signal: np.ndarray,
    first_refit_idx: int | None,
    simple_ret: np.ndarray,
    cash_ret: np.ndarray,
    slip: float,
) -> dict:
    n = len(signal)
    pos = np.zeros(n, dtype=np.int8)
    strat_ret = np.zeros(n, dtype=float)
    switched = np.zeros(n, dtype=np.int8)
    equity = np.ones(n, dtype=float)
    if first_refit_idx is None:
        # always cash, no fills
        for t in range(n):
            r = cash_ret[t] if np.isfinite(cash_ret[t]) else 0.0
            # first day may have no return
            if not np.isfinite(simple_ret[t]):
                strat_ret[t] = np.nan
                if t > 0:
                    equity[t] = equity[t - 1]
                continue
            strat_ret[t] = r if np.isfinite(r) else 0.0
            prev = 1.0 if t == 0 else equity[t - 1]
            equity[t] = prev * (1.0 + strat_ret[t])
        return {
            "pos": pos,
            "strat_ret": strat_ret,
            "switched": switched,
            "equity": equity,
            "first_fill_idx": None,
        }

    first_fill_idx = first_refit_idx + 1
    current_pos = 0
    eq = 1.0
    for t in range(n):
        pos[t] = current_pos
        if not np.isfinite(simple_ret[t]):
            strat_ret[t] = np.nan
            equity[t] = eq
            continue
        r_asset = current_pos * simple_ret[t] + (1 - current_pos) * (
            cash_ret[t] if np.isfinite(cash_ret[t]) else 0.0
        )
        eq = eq * (1.0 + r_asset)
        # fill at close t if we are at or past the first fill date
        if t >= first_fill_idx:
            new_pos = int(signal[t - 1])
            if new_pos != current_pos:
                eq = eq * (1.0 - slip)
                switched[t] = 1
                current_pos = new_pos
        strat_ret[t] = eq / (equity[t - 1] if t > 0 else 1.0) - 1.0
        equity[t] = eq
    return {
        "pos": pos,
        "strat_ret": strat_ret,
        "switched": switched,
        "equity": equity,
        "first_fill_idx": first_fill_idx,
    }


def simulate_next_open(
    signal: np.ndarray,
    first_refit_idx: int | None,
    adj_close: np.ndarray,
    adj_open: np.ndarray,
    cash_ret: np.ndarray,
    slip: float,
) -> dict:
    """Next-open fill per preregistration S10."""
    n = len(signal)
    pos_intraday = np.zeros(n, dtype=np.int8)  # open t -> close t
    pos_on = np.zeros(n, dtype=np.int8)  # close t-1 -> open t
    strat_ret = np.zeros(n, dtype=float)
    switched = np.zeros(n, dtype=np.int8)
    equity = np.ones(n, dtype=float)
    # overnight and intraday SPY legs
    r_on = np.full(n, np.nan)
    r_in = np.full(n, np.nan)
    r_on[1:] = adj_open[1:] / adj_close[:-1] - 1.0
    r_in[:] = adj_close / adj_open - 1.0

    if first_refit_idx is None:
        for t in range(n):
            if t == 0 or not np.isfinite(r_in[t]):
                strat_ret[t] = np.nan
                if t > 0:
                    equity[t] = equity[t - 1]
                continue
            cr = cash_ret[t] if np.isfinite(cash_ret[t]) else 0.0
            strat_ret[t] = cr
            equity[t] = equity[t - 1] * (1.0 + cr)
        return {
            "pos": pos_intraday,
            "strat_ret": strat_ret,
            "switched": switched,
            "equity": equity,
            "first_fill_idx": None,
        }

    # First fill: open of the day after first_refit (or next day with a valid open)
    # Decision at close first_refit; fill at next valid open.
    current_pos = 0  # position after previous close (also overnight until next open)
    eq = 1.0
    first_fill_idx = None
    pending = None  # target after a signal, waiting for an open fill
    # A pending target is set after each close t >= first_refit (the signal at t)
    # and filled at the next valid open.

    for t in range(n):
        pos_on[t] = current_pos
        # try to fill a pending signal at today's open
        filled_today = False
        if pending is not None and t > 0 and np.isfinite(adj_open[t]) and np.isfinite(r_on[t]):
            if first_fill_idx is None and t >= first_refit_idx + 1:
                first_fill_idx = t
            if first_fill_idx is not None and t >= first_fill_idx:
                if pending != current_pos:
                    # apply overnight with old pos first, then cost, then new pos for intraday
                    filled_today = True
                    switched[t] = 1
                current_pos = int(pending)
                pending = None

        pos_intraday[t] = current_pos

        if t == 0 or not np.isfinite(r_on[t]) or not np.isfinite(r_in[t]):
            strat_ret[t] = np.nan
            equity[t] = eq
        else:
            cr = cash_ret[t] if np.isfinite(cash_ret[t]) else 0.0
            old = int(pos_on[t])
            new = int(pos_intraday[t])
            if old == 1 and new == 1:
                gross = (1.0 + r_on[t]) * (1.0 + r_in[t])
            elif old == 0 and new == 0:
                gross = 1.0 + cr
            elif old == 0 and new == 1:
                # enter at open: no overnight SPY, then intraday SPY; cash not earned today
                gross = 1.0 * (1.0 + r_in[t])
            else:
                # exit at open: earn overnight SPY, then cash for the rest of the day (approx full cash would double-count)
                # Earn overnight gap only; cash accrual assigned 0 for the residual to avoid inventing a split.
                gross = 1.0 + r_on[t]
            if filled_today:
                # charge slippage at the open: after overnight, before intraday
                # Reconstruct: (1 + old*r_on) * (1-slip) * (1 + new*r_in or cash residual)
                if old == 1:
                    after_on = 1.0 + r_on[t]
                else:
                    after_on = 1.0
                after_on *= 1.0 - slip
                if new == 1:
                    gross = after_on * (1.0 + r_in[t])
                else:
                    gross = after_on  # exited; residual cash not split
            eq = eq * gross
            strat_ret[t] = eq / (equity[t - 1] if t > 0 else 1.0) - 1.0
            equity[t] = eq

        # after close t, if we have a model signal (t >= first_refit), queue fill for next open
        if first_refit_idx is not None and t >= first_refit_idx:
            pending = int(signal[t])

    return {
        "pos": pos_intraday,
        "strat_ret": strat_ret,
        "switched": switched,
        "equity": equity,
        "first_fill_idx": first_fill_idx,
    }


def sma200_signal(adj_close: np.ndarray) -> np.ndarray:
    s = pd.Series(adj_close).rolling(200, min_periods=200).mean().to_numpy()
    sig = np.zeros(len(adj_close), dtype=np.int8)
    valid = np.isfinite(s)
    sig[valid] = (adj_close[valid] > s[valid]).astype(np.int8)
    # only the month-end value is a *decision*; we still return daily comparison for startup
    return sig, s


def simulate_sma200_monthly(
    adj_close: np.ndarray,
    dates,
    simple_ret: np.ndarray,
    cash_ret: np.ndarray,
    slip: float,
) -> dict:
    n = len(adj_close)
    daily_cmp, sma = sma200_signal(adj_close)
    me = month_end_mask(dates)
    decision = np.full(n, -1, dtype=int)  # last decided target known at close t
    last = -1
    for t in range(n):
        if me[t] and np.isfinite(sma[t]):
            last = int(daily_cmp[t])
        decision[t] = last
    # Decision at month-end T is filled at close T+1, so treat "signal" as the month-end decision
    # and reuse simulate_next_close with first_refit_idx = first month-end that has a decision.
    signal = np.zeros(n, dtype=np.int8)
    first = None
    last = 0
    for t in range(n):
        if me[t] and np.isfinite(sma[t]):
            last = int(daily_cmp[t])
            if first is None:
                first = t
        signal[t] = last  # persist, so signal[t-1] at fill t is the last decision on or before t-1
    # For next-close sim: fill at t uses signal[t-1], which is the last month-end decision on or before t-1.
    # If month-end is T, signal[T] is already updated that day, fill at T+1 uses signal[T]. Correct.
    return {
        **simulate_next_close(signal, first, simple_ret, cash_ret, slip),
        "signal": signal,
        "sma": sma,
        "first_decision_idx": first,
    }


def simulate_buy_hold(
    simple_ret: np.ndarray,
    start_idx: int,
    end_idx: int,
    slip: float,
) -> dict:
    """B&H on [start_idx, end_idx] inclusive, 1x entry slip on the first invested day (start_idx)."""
    n = end_idx - start_idx + 1
    rets = simple_ret[start_idx : end_idx + 1].copy()
    # days without a return should not occur inside the common window
    strat = rets.copy()
    # charge slip on first day after that day's return
    if n > 0 and np.isfinite(strat[0]):
        strat[0] = (1.0 + strat[0]) * (1.0 - slip) - 1.0
    eq = np.cumprod(np.where(np.isfinite(strat), 1.0 + strat, 1.0))
    return {"strat_ret": strat, "equity": eq}


def metrics(rets: np.ndarray, cash_ret: np.ndarray, pos: np.ndarray | None, switched: np.ndarray | None) -> dict:
    """rets/cash/pos/switched already sliced to the window; first may be the first return day."""
    m = np.isfinite(rets)
    r = rets[m]
    if r.size == 0:
        return {k: np.nan for k in ("cagr", "max_dd", "sharpe", "sortino", "time_invested", "switches_per_year", "n_days", "n_switches", "end_wealth")}
    # cash aligned
    if cash_ret is not None:
        rf = np.asarray(cash_ret)[m]
        rf = np.where(np.isfinite(rf), rf, 0.0)
    else:
        rf = np.zeros_like(r)
    eq = np.cumprod(1.0 + r)
    end = float(eq[-1])
    n = int(r.size)
    cagr = end ** (252.0 / n) - 1.0 if end > 0 else np.nan
    peak = np.maximum.accumulate(eq)
    dd = eq / peak - 1.0
    max_dd = float(dd.min())
    excess = r - rf
    sd = float(excess.std(ddof=1)) if n > 1 else np.nan
    sharpe = float(excess.mean() / sd * np.sqrt(252.0)) if sd and sd > 0 else np.nan
    down = np.minimum(excess, 0.0)
    ddev = float(np.sqrt(np.mean(down * down)))
    sortino = float(excess.mean() / ddev * np.sqrt(252.0)) if ddev > 0 else np.nan
    if pos is not None:
        p = np.asarray(pos)[m]
        time_inv = float(p.mean())
    else:
        time_inv = 1.0
    if switched is not None:
        sw = np.asarray(switched)[m]
        n_sw = int(sw.sum())
        sw_yr = n_sw / (n / 252.0)
    else:
        n_sw = 0
        sw_yr = 0.0
    return {
        "cagr": cagr,
        "max_dd": max_dd,
        "sharpe": sharpe,
        "sortino": sortino,
        "time_invested": time_inv,
        "switches_per_year": sw_yr,
        "n_days": n,
        "n_switches": n_sw,
        "end_wealth": end,
    }


def shuffle_runs(pos: np.ndarray, rng: np.random.Generator) -> np.ndarray:
    pos = np.asarray(pos, dtype=np.int8)
    if pos.size == 0:
        return pos.copy()
    runs = []
    start = 0
    for i in range(1, pos.size + 1):
        if i == pos.size or pos[i] != pos[start]:
            runs.append((int(pos[start]), i - start))
            start = i
    inv = [L for typ, L in runs if typ == 1]
    cash = [L for typ, L in runs if typ == 0]
    rng.shuffle(inv)
    rng.shuffle(cash)
    out = []
    i_inv = i_cash = 0
    typ = runs[0][0]
    for _ in range(len(runs)):
        if typ == 1:
            L = inv[i_inv]
            i_inv += 1
        else:
            L = cash[i_cash]
            i_cash += 1
        out.append(np.full(L, typ, dtype=np.int8))
        typ = 1 - typ
    return np.concatenate(out)


def random_baseline(
    pos_window: np.ndarray,
    simple_ret_window: np.ndarray,
    cash_ret_window: np.ndarray,
    slip: float,
    n_paths: int = 1000,
    seed: int = BASE_SEED,
    stream: int = 0,
) -> dict:
    """Shuffle run lengths; apply same-day close switch costs (switch at close of last day of a run)."""
    rng = np.random.default_rng(seed + stream)
    pos0 = np.asarray(pos_window, dtype=np.int8)
    r = np.asarray(simple_ret_window, dtype=float)
    c = np.asarray(cash_ret_window, dtype=float)
    # Precompute whether the original window starts mid-series: cost when pos[t+1]!=pos[t] at close t
    sharpes, cagrs, dds = [], [], []
    n = pos0.size
    if n == 0:
        return {"sharpe": np.array([]), "cagr": np.array([]), "max_dd": np.array([])}
    # If only one unique position (no switches possible to shuffle meaningfully), all paths identical
    for i in range(n_paths):
        pos = shuffle_runs(pos0, rng)
        # daily strategy returns
        cr = np.where(np.isfinite(c), c, 0.0)
        asset = pos * r + (1 - pos) * cr
        # cost at close t if next day's position differs
        slip_mult = np.ones(n)
        if n > 1:
            chg = pos[1:] != pos[:-1]
            slip_mult[:-1][chg] = 1.0 - slip
            # no fill after last day
        strat = (1.0 + asset) * slip_mult - 1.0
        met = metrics(strat, c, pos, np.r_[pos[1:] != pos[:-1], False].astype(np.int8) if n > 1 else np.zeros(n, np.int8))
        sharpes.append(met["sharpe"])
        cagrs.append(met["cagr"])
        dds.append(met["max_dd"])
    return {
        "sharpe": np.array(sharpes, dtype=float),
        "cagr": np.array(cagrs, dtype=float),
        "max_dd": np.array(dds, dtype=float),
    }


def percentile_of(value: float, dist: np.ndarray, higher_is_better: bool = True) -> float:
    d = dist[np.isfinite(dist)]
    if not np.isfinite(value) or d.size == 0:
        return np.nan
    if not higher_is_better:
        # less-severe drawdown: value (e.g. -0.2) is better than -0.4
        return float((d >= value).mean() * 100.0)  # share of random DDs at least as bad (more negative or equal)
        # wait: if higher_is_better False and value is max_dd (-0.2), we want % of random paths with equal or worse (more negative) DD?
        # "higher percentile = less-severe drawdown". If strategy DD is -0.10 and random is mostly -0.20, strategy is better.
        # percentile = % of random with DD <= strategy (more negative or equal), i.e. (d <= value).mean()?
        # d = -0.20, value = -0.10: d <= value => -0.20 <= -0.10 True, so high percentile. Yes (d <= value) if DD is signed negative? 
        # -0.20 <= -0.10 is True, so the worse random path counts as "below or equal" if we used d<=value for raw DD... 
        # Actually for signed DD (negative), LOWER is worse. Percentile as "% of random that are worse or equal (more negative or equal)":
        # (d <= value).mean() * 100: value=-0.10, d=-0.20: -0.20 <= -0.10 True -> counts. Good, high percentile.
        # I'll compute that.
    if higher_is_better:
        return float((d <= value).mean() * 100.0)
    return float((d <= value).mean() * 100.0)  # for max_dd (negative), d<=value means random is worse or equal


# Fix the confusing comment: both branches are the same for signed metrics where higher is better
# For max_dd, higher (closer to 0) is better, so (d <= value) is correct for "random worse or equal".


PERIODS = {
    "full": None,  # placeholder, filled by caller
    "IS": ("2016-12-31", "le"),  # start=common, end=2016-12-31
    "OOS": ("2017-01-01", "ge"),
    "2000-02": ("2000-01-01", "2002-12-31"),
    "2008-09": ("2008-01-01", "2009-12-31"),
    "2020": ("2020-01-01", "2020-12-31"),
    "2022": ("2022-01-01", "2022-12-31"),
}


def slice_window(dates, start, end):
    di = pd.DatetimeIndex(pd.to_datetime(dates))
    m = (di >= pd.Timestamp(start)) & (di <= pd.Timestamp(end))
    return m


def fmt_pct(x, digits=2):
    if x is None or not np.isfinite(x):
        return "NA"
    return f"{100.0 * x:.{digits}f}%"


def fmt_num(x, digits=2):
    if x is None or not np.isfinite(x):
        return "NA"
    return f"{x:.{digits}f}"
