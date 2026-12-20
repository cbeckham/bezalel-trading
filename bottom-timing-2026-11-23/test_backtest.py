import unittest
import numpy as np
import pandas as pd
from backtest_bottom_timing import (
    prepare_data, find_episodes, simulate_rule_on_episode, compute_wilder_rsi
)

class TestBottomTimingBacktest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.df = prepare_data()
        cls.episodes = find_episodes(cls.df)

    def test_no_future_leakage_episodes_and_signals(self):
        # Verify signals execute strictly AFTER signal day (t+1 open >= t0+1)
        for ep in self.episodes[:5]:
            t0 = ep['t0_idx']
            for rule in ['BL_NOW', 'BL_DCA3', 'R1_VIX_LT25', 'R2_VIX_DROP20', 'R3_SMA20_RECLAIM', 'R4_DD_LADDER', 'R5_RSI2_HL']:
                res = simulate_rule_on_episode(self.df, t0, rule, tmax=30, cost_bps=2.0)
                weights_sum = sum(w for _, w, _ in res['trades'])
                self.assertAlmostEqual(weights_sum, 1.0, places=9, msg=f"{rule} weights != 1")
                for idx, w, rsn in res['trades']:
                    self.assertGreaterEqual(idx, t0 + 1, msg=f"{rule} traded before t0+1")
                    self.assertLessEqual(idx, t0 + 30, msg=f"{rule} traded after tmax")

    def test_vix_spike_retreat_logic_synthetic(self):
        # Synthetic 40-day df where t0=10 has dd=-12%, VIX=32; day 12 VIX=24 -> buys day 13 open
        n = 50
        dates = pd.date_range('2020-01-01', periods=n, freq='B')
        close = np.full(n, 100.0)
        close[10] = 88.0
        close[11:] = 90.0
        df = pd.DataFrame({
            'date': dates,
            'open': close,
            'high': close + 1.0,
            'low': close - 1.0,
            'close': close,
            'adjclose': close,
            'vix_close': np.full(n, 20.0),
            'vix_high': np.full(n, 21.0),
            'roll_252_high': np.full(n, 100.0),
            'dd': close / 100.0 - 1.0,
            'sma10': np.full(n, 95.0),
            'sma20': np.full(n, 95.0),
            'rsi2': np.full(n, 50.0),
        })
        df.loc[10, 'vix_close'] = 32.0
        df.loc[11, 'vix_close'] = 28.0
        df.loc[12, 'vix_close'] = 24.0
        res1 = simulate_rule_on_episode(df, 10, 'R1_VIX_LT25', tmax=30, cost_bps=0.0)
        self.assertEqual(res1['trades'], [(13, 1.0, 'vix<25')])
        # 20% drop from 32 is 25.6 -> first <=25.6 is day 12 -> buys day 13 open
        res2 = simulate_rule_on_episode(df, 10, 'R2_VIX_DROP20', tmax=30, cost_bps=0.0)
        self.assertEqual(res2['trades'], [(13, 1.0, 'vix_drop20')])

    def test_harmonic_entry_price_exactness(self):
        # 1/3 at 100, 1/3 at 80, 1/3 at 100 -> shares = 1/300 + 1/240 + 1/300 = 0.0108333 -> avg = 92.30769
        n = 45
        dates = pd.date_range('2020-01-01', periods=n, freq='B')
        opens = np.full(n, 100.0)
        opens[15] = 80.0
        close = np.full(n, 90.0)
        close[14] = 85.0  # dd = -15% triggers day 15 open
        df = pd.DataFrame({
            'date': dates,
            'open': opens,
            'high': opens + 1.0,
            'low': opens - 1.0,
            'close': close,
            'adjclose': close,
            'vix_close': np.full(n, 20.0),
            'vix_high': np.full(n, 21.0),
            'roll_252_high': np.full(n, 100.0),
            'dd': close / 100.0 - 1.0,
            'sma10': np.full(n, 95.0),
            'sma20': np.full(n, 95.0),
            'rsi2': np.full(n, 50.0),
        })
        df.loc[10, 'dd'] = -0.10
        res = simulate_rule_on_episode(df, 10, 'R4_DD_LADDER', tmax=20, cost_bps=0.0)
        expected = 1.0 / (1/(3*100.0) + 1/(3*80.0) + 1/(3*100.0))
        self.assertAlmostEqual(res['avg_entry_px'], expected, places=6)

    def test_benchmark_total_return_reconciliation(self):
        # Independent check of BL_NOW 12m total return on 2020-02-27 episode
        ep20 = [e for e in self.episodes if e['t0_date'] == '2020-02-27'][0]
        t0 = ep20['t0_idx']
        res = simulate_rule_on_episode(self.df, t0, 'BL_NOW', tmax=30, cost_bps=0.0)
        exec_idx = t0 + 1
        end_idx = exec_idx + 252
        manual_tr = (self.df.loc[exec_idx, 'close'] / self.df.loc[exec_idx, 'open']) * (self.df.loc[end_idx, 'adjclose'] / self.df.loc[exec_idx, 'adjclose']) - 1.0
        self.assertAlmostEqual(res['fwd_12m'], manual_tr, places=9)

if __name__ == '__main__':
    unittest.main(verbosity=2)
