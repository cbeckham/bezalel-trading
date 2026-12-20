import json, pandas as pd
R='../results'; M=pd.read_csv(f'{R}/metrics_all.csv'); S=json.load(open(f'{R}/robustness.json')); G=json.load(open(f'{R}/current_signals.json'))
PX=pd.read_csv('../data/prices_yahoo_adjclose.csv',index_col=0,parse_dates=True); last=PX.index[-1].date()
px=lambda t: f"${PX[t].dropna().iloc[-1]:,.2f}"
def row(st,w,s):
    r=M[(M.strategy==st)&(M.window==w)&(M.series==s)]
    if r.empty: return None
    r=r.iloc[0]; f=lambda x,p=True: '—' if pd.isna(x) else (f"{x*100:.1f}%" if p else f"{x:.2f}")
    return f"| {w} | {s} | {r.start}→{r.end} | {f(r.CAGR)} | {f(r.MaxDD)} | {f(r.Sharpe,0)} | {f(r.Sortino,0)} | {f(r.WinRate_months)} | {f(r.get('Turnover_1way_per_yr'),0)} | {f(r.get('Trades_per_yr'),0)} |"
LIVE_COMMON=f"""- Closing prices {last} (Yahoo): SPY {px('SPY')}, QQQ {px('QQQ')}, QQQM {px('QQQM')}, XLK {px('XLK')}, XLF {px('XLF')}, IEF {px('IEF')}, SGOV {px('SGOV')}. This is paper-only until new cash arrives.
- **Options policy:** these are stock/ETF rules with no options, so the options risk policy is not binding.
- **Tax/wash sale:** each switch out of a held position (e.g. QQQM) realizes gains, mostly short-term. Run it as a paper signal or on new cash, not by churning the core."""
CARDS={
'S1_real_yield_switch':dict(title='Real-yield switch on QQQ (QQQM proxy)',verdict='MARGINAL (best of batch; not statistically significant)',
 rules="""- **Signal:** FRED DFII10 (10y TIPS real yield), lagged 1 business day for publication. At each month-end close, compute the change over the last 63 trading days (~3 months).
- **Entry:** if the change is ≤ +0.25 pts, hold 100% QQQ (QQQM live) for the next month.
- **Exit:** if the change is > +0.25 pts, hold 100% T-bills (DTB3 in the backtest; SGOV/BIL live) for the next month.
- **Sizing:** 100% of the sleeve, no leverage. **Stop:** none beyond the monthly rule; the switch is the risk control.
- **Execution:** traded at the next day's close.""",
 flags="""- **Post-hoc provenance:** this rule was designed (2026-09-28 tech run) after looking at 2008 and 2022, so the 2016–26 "OOS" isn't clean. The edge rests on a few exits (2008, 2022 and some smaller ones).
- 100% of the 9-variant grid beat SPY OOS Sharpe, and IS→OOS rank corr is +0.33, so it's robust to parameters. But the active t-stat vs SPY is only {t1:.2f} OOS and {t2:.2f} walk-forward, so it's not significant. Walk-forward Sharpe roughly *ties* QQQ buy & hold, which means most of the gain over SPY is just holding Nasdaq-100.
- The "win rate" in 2022 is inflated because T-bill months count as small wins.
- Survivorship: QQQ is an index ETF, so there's little survivorship bias at fund level. The Nasdaq-100's own winner bias is a structural tailwind.
- **It's been OUT (T-bills) since 7/31.** DFII10 was 2.78% on 10/15 (FRED), and it has missed the rally since then. In real time this rule can be wrong for months."""),
'S2_vol_target_qqq':dict(title='Volatility-targeted QQQ',verdict='MARGINAL (risk overlay, not alpha)',
 rules="""- **Signal:** 60-day realized volatility of QQQ daily returns, annualized.
- **Sizing:** QQQ weight = min(1, 20% ÷ realized vol); the rest goes to T-bills. Rebalanced on Fridays only when the target weight moves by more than 10 pts (to limit churn).
- **Entry/exit:** continuous scaling, no binary signal. **Stop:** none; the vol scaling is the stop.
- **Execution:** traded at the next day's close.""",
 flags="""- OOS Sharpe ties SPY (active t {t1:.2f}). The walk-forward beat SPY (t {t2:.2f}), but that's below significance. It lagged QQQ buy & hold OOS.
- **It did worse than SPY in 2022** (−25.7% vs −18.2%): a slow grind lower doesn't spike volatility enough to cut exposure. It helps in fast crashes (2008, 2020), not in rate bears.
- 6 of 9 grid variants beat SPY OOS, and IS→OOS rank corr is +0.58, so it's reasonably stable.
- Frequent small trades (~3/yr on default) are impractical for a very small cash balance unless fractional shares are available."""),
'S3_xlk_trend':dict(title='XLK 250-day trend → IEF',verdict='FAIL (walk-forward below SPY)',
 rules="""- **Signal:** XLK close vs its 250-day simple moving average, checked at month-end.
- **Entry:** XLK above its SMA → hold 100% XLK next month. **Exit:** below it → hold 100% IEF.
- **Sizing:** 100% of the sleeve. **Stop:** monthly check only, no intramonth stop.
- **Execution:** traded at the next day's close.""",
 flags="""- **IS→OOS rank correlation is −0.50:** the best in-sample lookback doesn't stay best. The walk-forward (lookback re-picked yearly) has Sharpe 0.65 vs SPY's 0.78 (t {t2:.2f}).
- In 2022 IEF fell together with stocks, so the "safe" leg failed (−21.4% vs SPY −18.2%).
- It trails XLK buy & hold in OOS and walk-forward. The gain is only drawdown trimming in 2008.
- Survivorship: same as QQQ; sector ETF with no delisting issue."""),
'S4_sector_momentum':dict(title='Sector momentum (top-4 of 9 SPDRs, 12m) + SPY 200-day filter',verdict='FAIL (0% of grid beats SPY OOS)',
 rules="""- **Universe:** XLB XLE XLF XLI XLK XLP XLU XLV XLY (fixed since 1998, no survivorship issue; excludes the later XLC/XLRE).
- **Entry:** at month-end, rank sectors by 12-month total return and hold the top 4 at 25% each.
- **Exit:** sectors drop out when they leave the top 4. If SPY is below its 200-day SMA → hold 100% IEF.
- **Sizing:** equal weight. **Stop:** the trend filter. **Execution:** traded at the next day's close.""",
 flags="""- **0 of 9 variants beat SPY OOS Sharpe.** Active t is {t1:.2f} OOS and {t2:.2f} walk-forward (negative). The 2020 result was good, but the edge is gone since 2016.
- Highest turnover in the batch (~7 trades/yr). Four positions in a very small cash balance is impossible without fractional shares."""),
'S5_xlf_rate_tilt':dict(title='XLF rate tilt (XLF when 10y yield rising, else SPY)',verdict='MARGINAL (OOS/WF slightly > SPY; fails moderate-risk on drawdown)',
 rules="""- **Signal:** FRED DGS10 (10y Treasury), lagged 1 business day. At month-end, compute the 63-day change.
- **Entry:** change > +0.25 pts → hold 100% XLF next month. **Exit:** otherwise → hold 100% SPY.
- **Sizing:** always 100% invested. **Stop:** none, which is why drawdown equals the worst of SPY/XLF.
- **Execution:** traded at the next day's close.""",
 flags="""- Always fully invested, so it gives **no crash protection**: full-period max drawdown is −59% (2008 financials). That fails a moderate-risk mandate as a whole-book rule.
- OOS Sharpe 0.84 vs SPY 0.74 (t {t1:.2f}), walk-forward 0.81 vs 0.78 (t {t2:.2f}). Only 3 of 9 grid variants beat SPY OOS, so the result depends on its parameters.
- **Concentration note:** sector tilts (e.g. S5 XLF) can add to an existing financials concentration; S4 can pick XLY. Check overlap with your own holdings before use.
}
ORDER=['S1_real_yield_switch','S5_xlf_rate_tilt','S2_vol_target_qqq','S3_xlk_trend','S4_sector_momentum']
for st in ORDER:
    c=CARDS[st]; s=S[st]; g=G[st]; und={'S1_real_yield_switch':'QQQ','S2_vol_target_qqq':'QQQ','S3_xlk_trend':'XLK'}.get(st)
    tab=["| Window | Series | Dates | CAGR | MaxDD | Sharpe | Sortino | Win (months) | Turnover/yr (1-way) | Trades/yr |","|---|---|---|---|---|---|---|---|---|---|"]
    for w in ['FULL','IS','OOS','WF','2020','2022']:
        for ser in ['strategy','SPY_buyhold']+([f'{und}_buyhold'] if und else []):
            x=row(st,w,ser); x and tab.append(x)
    tab.append(row(st,'FULL','strategy_cost_x3'))
    md=f"""# {st}: {c['title']}
**Verdict: {c['verdict']}** · Research and paper only, no execution · Data through {last} close (Yahoo Finance adjusted closes; FRED DFII10/DGS10/DTB3 through 2026-10-15)

## Rules
{c['rules']}

## Data window and method
- Backtest {M[(M.strategy==st)&(M.window=='FULL')].iloc[0].start} → {last} (~22.8 yrs, includes 2008, 2020 and 2022). **IS** 2004-2015, **OOS** 2016-01-04 → {last}, with default params fixed in the 2026-09-28 runs (except S1, see flags).
- **Walk-forward:** each January from 2010, re-pick the best-Sharpe variant from the {s['n_variants']}-variant grid on data from 2004 through the prior year, then trade it for that year.
- **Costs:** 10 bp per unit of one-way turnover (5 bp fees/spread + 5 bp slippage). A 3x-cost (30 bp) row is included. Cash earns the 3m T-bill rate (FRED DTB3). Sharpe and Sortino are measured on returns over T-bills.

## Results (net of costs)
{chr(10).join(tab)}

Robustness: grid share beating SPY OOS Sharpe = {s['grid_frac_OOS_beats_SPY']:.0%}; IS→OOS Sharpe rank corr = {s['IS_OOS_rank_corr']:.2f}; active-return t vs SPY: OOS {s['t_active_vs_SPY_OOS']:.2f}, WF {s['t_active_vs_SPY_WF']:.2f} (|t|<2 means not significant).

![chart](../charts/{st}.png)

## Overfitting and survivorship flags
{c['flags'].format(t1=s['t_active_vs_SPY_OOS'],t2=s['t_active_vs_SPY_WF'])}
- Multiple testing: about 1,100 trials across the 09-28 runs plus 45 here. Expect the best-of-batch to look better than it really is.

## Current signal ({g['as_of_close']} close)
Target: **{', '.join(f'{k} {v:.0%}' for k,v in g['target_weights'].items())}** · last rule flip: {g['last_flip']}

## Live-fit note
{LIVE_COMMON}
"""
    open(f'../cards/{st}.md','w').write(md)
print('cards done')
