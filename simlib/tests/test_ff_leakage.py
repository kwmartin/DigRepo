"""Unit tests for solve_spice_calibration._leakage_adjust (flip-flop leakage).

    vy -m unittest tests/test_ff_leakage.py
"""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import solve_spice_calibration as ssc  # noqa: E402

HALF = 0.5 * 0.8 ** 2
PER = 100e-12


def _calib(adjust=None):
    # quiet: 4 CLK edges; active: 4 CLK, 2 STATE. 2 periods each.
    c = {'vdd_v': 0.8, 'per_ps': 100.0,
         'windows': [{'name': 'quiet', 'n_periods': 2.0, 'measured_power_w': 10e-6,
                      'transitions': {'CLK': 4}},
                     {'name': 'active', 'n_periods': 2.0, 'measured_power_w': 100e-6,
                      'transitions': {'CLK': 4, 'STATE': 2}}],
         'known_capacitances_f': {'CLK': 10e-6 * 2 * PER / (4 * HALF)},   # all of quiet
         'solve_for': ['STATE'],
         'overrides': {'regs_total_capac': {'STATE': 30e-15}}}
    if adjust:
        c['leakage_adjust_known'] = adjust
    return c


class LeakageAdjustTest(unittest.TestCase):

    def test_windows_lose_leakage(self):
        out = ssc._leakage_adjust(_calib(), 2e-6)
        self.assertAlmostEqual(out['windows'][0]['measured_power_w'], 8e-6)
        self.assertAlmostEqual(out['windows'][1]['measured_power_w'], 98e-6)

    def test_known_refit_and_regs_shift(self):
        c = _calib(['CLK'])
        old_clk = c['known_capacitances_f']['CLK']
        out = ssc._leakage_adjust(c, 2e-6)
        new_clk = out['known_capacitances_f']['CLK']
        self.assertAlmostEqual(new_clk, 8e-6 * 2 * PER / (4 * HALF))
        # The active window's REGS energy (CLK + STATE) still adds up, net of leakage.
        e_old = 4 * HALF * old_clk + 2 * HALF * 30e-15
        e_new = 4 * HALF * new_clk + 2 * HALF * out['overrides']['regs_total_capac']['STATE']
        self.assertAlmostEqual(e_new, e_old - 2e-6 * 2 * PER, delta=1e-22)

    def test_known_clamped_at_zero(self):
        out = ssc._leakage_adjust(_calib(['CLK']), 20e-6)   # leakage above the quiet window
        self.assertEqual(out['known_capacitances_f']['CLK'], 0.0)

    def test_yml_dict_untouched(self):
        c = _calib(['CLK'])
        ssc._leakage_adjust(c, 2e-6)
        self.assertEqual(c['windows'][0]['measured_power_w'], 10e-6)


if __name__ == '__main__':
    unittest.main()
