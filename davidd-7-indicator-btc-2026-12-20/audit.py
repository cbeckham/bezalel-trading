import pandas as pd, numpy as np, backtest as b
pd.set_option('display.width',250); pd.set_option('display.max_columns',30)
d=b.load_daily(); x=b.indicators(d)
cols=['open','high','low','close','md','md_prev','adx','stDir','rsi','bbw','bbw_sma','atr14','dc_low_prev','long_sig']
t=pd.read_csv('outputs/trades_daily_long_only.csv')
def show(sig, ent, around_exit_from, exitd, label):
    print('=====', label)
    print(x.loc[sig, cols].to_string())
    print('-- entry bar'); print(x.loc[ent, ['open','high','low','close']].to_string())
    print('-- around exit'); print(x.loc[around_exit_from:exitd, ['open','high','low','close','dc_low_prev']].to_string())
show('2020-10-17','2020-10-18','2021-05-14','2021-05-18','WINNER #7')
show('2025-03-02','2025-03-03','2025-03-03','2025-03-03','STOP #21')
show('2023-10-18','2023-10-19','2024-01-19','2024-01-23','DONCHIAN #17')
for i in [7,21,17]: print(t.loc[i].to_string()); print()
