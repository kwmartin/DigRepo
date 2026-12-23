"""Unit tests for characterize_library.py's plan (which stage runs for what).

    vy -m unittest tests/test_characterize_library.py
"""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import characterize_library as L  # noqa: E402


def _status(async_rows, pairs):
    return {'async': async_rows, 'pairs': pairs, 'unpaired_flip_flops': {}, 'exempt': {}}


class PlanTest(unittest.TestCase):

    def stages(self, st, redo=False):
        return [(s, cmd[1]) for s, _d, cmd in L.plan(st, redo)]

    def test_nothing_to_do_runs_only_the_doc(self):
        st = _status([{'cell': 'DG_A', 'tb': 'TST_A', 'state': 'calibrated'}],
                     [{'pair': 'X / XE', 'ungated': 'X', 'state': 'calibrated', 'missing_tb': []}])
        self.assertEqual(self.stages(st), [('S7', 'flip_flops.py')])

    def test_async_to_do_gets_testbench_and_run(self):
        st = _status([{'cell': 'DG_ZZ_NEW', 'tb': 'TST_ZZ_NEW', 'state': 'to do'}], [])
        self.assertEqual(self.stages(st)[:2], [('S2', 'gen_tst_schematic.py'),
                                               ('S3', 'characterize_cells.py')])

    def test_pair_to_do_and_hand_only_with_redo(self):
        st = _status([], [
            {'pair': 'A / AE', 'ungated': 'A', 'state': 'to do', 'missing_tb': ['TST_A']},
            {'pair': 'B / BE', 'ungated': 'B', 'state': 'calibrated (hand)', 'missing_tb': []},
            {'pair': 'C / CE', 'ungated': 'C', 'state': 'needs model', 'missing_tb': ['TST_C']}])
        plain = L.plan(st, False)
        self.assertEqual([c[-1] for s, _d, c in plain if s == 'S6'], ['A'])
        self.assertIn('DG_A', [x for s, _d, c in plain if s == 'S2' for x in c])
        # A pair whose model is incomplete gets no testbench and no run.
        self.assertNotIn('DG_C', [x for s, _d, c in plain for x in c])
        redo = L.plan(st, True)
        self.assertEqual([c[-1] for s, _d, c in redo if s == 'S6'], ['A', 'B'])


if __name__ == '__main__':
    unittest.main()
