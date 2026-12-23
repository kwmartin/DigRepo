"""Unit tests for characterize_ff.py's pure parts (automated flip-flop flow).

    vy -m unittest tests/test_characterize_ff.py
"""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import characterize_ff as F  # noqa: E402

CFG = F.load_config()


class PinRolesTest(unittest.TestCase):

    def test_d_flip_flop_with_set(self):
        r = F.pin_roles(['D', 'S', 'CLK'], CFG)
        self.assertEqual((r['clock'], r['async_high'], r['data']), ('CLK', ['S'], ['D']))

    def test_differential_clock(self):
        r = F.pin_roles(['L', 'LI', 'T', 'R', 'CP', 'CN'], CFG)
        self.assertEqual(r['clock'], 'CP')
        self.assertEqual(r['complement'], {'CP': 'CN'})
        self.assertEqual(r['data'], ['L', 'LI', 'T'])

    def test_no_clock(self):
        with self.assertRaises(ValueError):
            F.pin_roles(['A', 'B'], CFG)

    def test_static_pin(self):
        # TST_DX_4X2: D0 is static 0 (the init value sampled while INIT is high)
        r = F.pin_roles(['D', 'D0', 'INIT', 'CLK'], CFG)
        self.assertEqual((r['async_high'], r['static_low'], r['data']),
                         (['INIT'], ['D0'], ['D']))
        _n, st = F.stimulus(r, CFG)
        self.assertEqual(st['D0'], (0, []))


class StimulusTest(unittest.TestCase):

    def test_phases(self):
        roles = F.pin_roles(['D', 'INIT', 'CLK'], CFG)
        n, st = F.stimulus(roles, CFG)
        ff = CFG['flip_flops']
        self.assertEqual(n, 2 + ff['quiet_periods'] + ff['active_periods'] + ff['toggle_periods'])
        self.assertEqual(st['INIT'], (1, [ff['async_pulse_per']]))
        init, tg = st['D']
        self.assertEqual(init, 0)
        first_active = 1 + ff['quiet_periods']
        # every toggle at k + data_phase, none during the quiet periods
        self.assertTrue(all(abs(t - int(t) - ff['data_phase']) < 1e-9 for t in tg))
        self.assertEqual(int(tg[0]), first_active)


    def test_toggle_cell_through_drivers(self):
        # TST_TDER_IN_6X2: LIN/LIIN/TIN/INITIN reach L/LI/T/R.
        traced = {'LIN': ('L', False), 'LIIN': ('LI', False), 'TIN': ('T', False),
                  'INITIN': ('R', False), 'CLK': (None, False)}
        roles = F.tb_roles(['CLK', 'INITIN', 'TIN', 'LIIN', 'LIN'], traced, CFG)
        self.assertEqual(roles['async_high'], ['INITIN'])
        n, st = F.stimulus(roles, CFG)
        ff = CFG['flip_flops']
        tog = 1 + ff['quiet_periods'] + ff['active_periods']
        level = lambda p, k: (st[p][0] + sum(t < k + 0.5 for t in st[p][1])) % 2
        # toggle phase: T = 1, L = 0 -> the cell toggles every period
        self.assertEqual((level('TIN', tog + 1), level('LIN', tog + 1)), (1, 0))

    def test_inverted_path(self):
        roles = F.tb_roles(['D', 'CLK'], {'D': ('D', True), 'CLK': ('CLK', False)}, CFG)
        _n, st = F.stimulus(roles, CFG)
        self.assertEqual(st['D'][0], 1)


class WindowsTest(unittest.TestCase):

    def test_quiet_and_active(self):
        q = {'CLK': 2}
        a = {'CLK': 2, 'D': 1, 'STATE': 1, 'QP': 1}
        per = [{'INIT': 1, 'STATE': 1}, {'CLK': 2, 'STATE': 1}] + [q] * 5 + [a] * 6 + [q]
        still = {'STATE', 'QP', 'D', 'INIT'}
        quiet, active = F.find_windows(per, still, CFG)
        self.assertEqual(quiet, (2, CFG['flip_flops']['window_max']))
        self.assertEqual(active, (7, CFG['flip_flops']['window_max']))

    def test_none(self):
        self.assertEqual(F.find_windows([{'STATE': 1}] * 3, {'STATE'}, CFG)[0], None)


class MergeTest(unittest.TestCase):

    def test_gated_clkb_merges_into_state(self):
        wins = [{'transitions': {'CLK': 8}},
                {'transitions': {'CLK': 8, 'CLKB': 8, 'STATE': 4}}]
        self.assertEqual(F.merge_proportional(['STATE', 'CLKB'], wins), (['STATE'], ['CLKB']))

    def test_ungated_stays_separate(self):
        wins = [{'transitions': {'CLK': 8, 'CLKB': 8}},
                {'transitions': {'CLK': 8, 'CLKB': 8, 'STATE': 4}}]
        self.assertEqual(F.merge_proportional(['STATE', 'CLKB'], wins), (['STATE', 'CLKB'], []))


class CalibrationTest(unittest.TestCase):

    def test_gated_and_ungated(self):
        roles = F.pin_roles(['D', 'S', 'CLK'], CFG)
        wins = [{'transitions': {'CLK': 8}},
                {'transitions': {'CLK': 8, 'CLKB': 8, 'STATE': 4}}]
        g = F.build_calibration('TST_X', CFG, wins, roles, {'QP': 1.84e-15},
                                ['CLKB', 'STATE'], None, ['QP_L'])
        self.assertEqual(g['solve_for'], ['STATE'])
        self.assertEqual(g['known_capacitances_f']['CLKB'], 0.0)
        self.assertEqual(g['known_capacitances_f']['D'], 0.0)
        self.assertEqual(g['leakage_adjust_known'], ['CLK'])
        self.assertEqual(g['overrides']['regs_total_capac'], {'STATE': 'auto'})
        u = F.build_calibration('TST_Y', CFG, [{'transitions': {'CLK': 8, 'CLKB': 8}}] + wins[1:],
                                roles, {}, ['CLKB', 'STATE'], {'CLK': 0.2e-15}, [])
        self.assertEqual(u['known_capacitances_f']['CLK'], 0.2e-15)
        self.assertNotIn('leakage_adjust_known', u)

    def test_spice_value(self):
        self.assertAlmostEqual(F.spice_value('1.84F'), 1.84e-15)
        self.assertAlmostEqual(F.spice_value("'k*0.45F'", {'k': 4}), 1.8e-15)


if __name__ == '__main__':
    unittest.main()
