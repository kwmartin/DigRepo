"""Unit tests for lib/flip_flops.py (allowed gated/ungated flip-flop pairs).

    vy -m unittest tests/test_flip_flops.py
"""
from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from lib import flip_flops as ff  # noqa: E402

REG = {
    'pairs': [{'name': 'D', 'ungated': {'cell': 'UG', 'testbench': 'TB_UG'},
               'gated': {'cell': 'G', 'testbench': 'TB_G'}}],
    'clock_pins': ['CLK', 'CP', 'CN'],
    'kinds': [{'kind': 'latch', 'pattern': '^LTCH'}],
}
SYNC = {'UG', 'G', 'OTHER', 'LTCH1'}


class FlipFlopsTest(unittest.TestCase):

    def test_allowed_and_partner(self):
        self.assertEqual(set(ff.allowed_cells(REG)), {'UG', 'G'})
        self.assertEqual(ff.partner('UG', REG), 'G')
        self.assertEqual(ff.partner('G', REG), 'UG')
        self.assertIsNone(ff.partner('OTHER', REG))

    def test_violations(self):
        tbs = {(0, 0): 'TOP', (0, 0, 0): 'UG', (0, 0, 1): 'OTHER', (0, 0, 2): 'OTHER',
               (0, 0, 3): 'ASYNC_GATE', (0, 0, 4): 'G'}
        self.assertEqual(ff.violations(tbs, REG, SYNC), {'OTHER': [(0, 0, 1), (0, 0, 2)]})
        self.assertEqual(ff.violations({(0, 0, 0): 'UG'}, REG, SYNC), {})

    def test_exempt_block_and_top(self):
        reg = {**REG, 'exempt': [{'module': 'BLK', 'reason': 'CML'}]}
        tbs = {(0, 0): 'TOP', (0, 0, 0): 'BLK', (0, 0, 0, 0): 'OTHER',
               (0, 0, 1): 'OTHER', (0, 0, 2): 'UG'}
        # OTHER inside the exempt block is allowed; the one outside isn't.
        self.assertEqual(ff.violations(tbs, reg, SYNC), {'OTHER': [(0, 0, 1)]})
        self.assertEqual(ff.exempt_scopes(tbs, reg), {'BLK': [(0, 0, 0)]})
        top_ex = {**REG, 'exempt': [{'module': 'TOP'}]}
        self.assertEqual(ff.violations(tbs, top_ex, SYNC), {})

    def test_quiet_window(self):
        calib = {'windows': [
            {'n_periods': 2.0, 'measured_power_w': 3e-6, 'transitions': {'CLK': 4}},
            {'n_periods': 2.0, 'measured_power_w': 200e-6,
             'transitions': {'CLK': 4, 'STATE': 2, 'CLKB': 4}},
            {'n_periods': 6.0, 'measured_power_w': 1e-6, 'transitions': {'CP': 12, 'CN': 12}}]}
        self.assertAlmostEqual(ff.quiet_power_w(calib, REG['clock_pins']), (3e-6 * 2 + 1e-6 * 6) / 8)
        self.assertIsNone(ff.quiet_power_w({'windows': calib['windows'][1:2]}, REG['clock_pins']))

    def test_pair_leakage_from_gated_testbench(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / 'TB_G').mkdir()
            (Path(d) / 'TB_G' / 'spice_calibration.yml').write_text(yaml.safe_dump({'windows': [
                {'n_periods': 2.0, 'measured_power_w': 3.08e-6, 'transitions': {'CLK': 4}}]}))
            for cell in ('UG', 'G'):
                w, src = ff.pair_leakage_w(cell, REG, Path(d))
                self.assertAlmostEqual(w, 3.08e-6)
                self.assertIn('TB_G', src)
            self.assertIsNone(ff.pair_leakage_w('OTHER', REG, Path(d)))

    def test_kind(self):
        self.assertEqual(ff.kind_of('LTCH1', REG), 'latch')
        self.assertEqual(ff.kind_of('DG_JKR_4X2', REG), 'flip-flop')

    def test_registry_file_is_consistent(self):
        reg = ff.registry()
        cells = [p[s]['cell'] for p in reg['pairs'] for s in ('ungated', 'gated')]
        self.assertEqual(len(cells), len(set(cells)))
        lib = ff.library_modules()
        for c in cells:
            self.assertEqual(lib.get(c), 'sync', c)


if __name__ == '__main__':
    unittest.main()
