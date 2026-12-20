import numpy as np, pandas as pd
COST_BP = 10.0  # 5 bp commission/fees-equivalent + 5 bp slippage per unit one-way turnover (ETF, $0-commission broker)
START, IS_END, OOS_START = '2004-01-02', '2015-12-31', '2016-01-04'
def month_ends(idx):
    s = pd.Series(idx, index=idx); return set(s.groupby([idx.year, idx.month]).max())
def monthly(sig_df):
    """keep target weights only on month-end rows, forward fill."""
    me = month_ends(sig_df.index); w = sig_df.copy(); w.loc[~w.index.isin(me)] = np.nan
    return w.ffill()
def backtest(w, rets, cost_bp=COST_BP):
    """w: target weights decided at close t (cols subset of rets incl. CASH). Executed at close t+1."""
    w = w.reindex(rets.index).ffill().fillna(0.0)
    held = w.shift(2).fillna(0.0)          # traded at t+1 close, earns from t+2
    gross = (held * rets[w.columns]).sum(axis=1)
    trade = w.shift(1).fillna(0.0).diff().abs().sum(axis=1)
    net = gross - trade * cost_bp / 1e4
    return net, trade, held
def metrics(r, rf, trade=None, held=None):
    r = r.dropna(); rf = rf.reindex(r.index).fillna(0)
    if len(r) < 60: return {}
    yrs = len(r)/252; eq = (1+r).cumprod(); ex = r - rf
    dd = eq/eq.cummax()-1; dn = ex[ex<0]
    m = (1+r).groupby([r.index.year, r.index.month]).prod()-1
    out = dict(start=str(r.index[0].date()), end=str(r.index[-1].date()),
        CAGR=eq.iloc[-1]**(1/yrs)-1, MaxDD=dd.min(), Vol=r.std()*np.sqrt(252),
        Sharpe=ex.mean()/ex.std()*np.sqrt(252), Sortino=ex.mean()/np.sqrt((np.minimum(ex,0)**2).mean())*np.sqrt(252),
        WinRate_months=(m>0).mean())
    if trade is not None:
        t = trade.reindex(r.index).fillna(0); out['Turnover_1way_per_yr']=t.sum()/yrs
        out['Trades_per_yr']=(t>1e-9).sum()/yrs
    if held is not None:
        h = held.reindex(r.index).fillna(0); out['Exposure_risk']=h.drop(columns=[c for c in h if c in('CASH','IEF')]).sum(axis=1).mean()
    return out
def active_t(r, b):
    a = (r-b).dropna(); return a.mean()/a.std()*np.sqrt(len(a))
