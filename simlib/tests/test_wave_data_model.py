"""Unit tests for lib/wave_data_model.py's sequence generators.

    vy -m unittest tests/test_wave_data_model.py
"""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'lib'))

from wave_data_model import clock_sequence_values, counting_sequence_values, snap01  # noqa: E402


class ClockSequenceTest(unittest.TestCase):

    def test_clock_starts_at_delay(self):
        # Initial held for Delay, first edge at Delay + Period/2.
        seq = clock_sequence_values(0, 1.0, 2.0, 6.0)
        self.assertEqual(seq, [(0.0, 0), (2.0, 1), (3.0, 0), (4.0, 1), (5.0, 0)])

    def test_zero_delay_keeps_initial_at_t0(self):
        seq = clock_sequence_values(1, 0.0, 2.0, 6.0)
        self.assertEqual(seq, [(0.0, 1), (1.0, 0), (2.0, 1), (3.0, 0), (4.0, 1), (5.0, 0)])

    def test_edges_on_tenth_grid_and_alternate(self):
        seq = clock_sequence_values(0, 0.3, 0.2, 3.0)
        for t, _ in seq:
            self.assertEqual(t, snap01(t))
        vals = [v for _, v in seq]
        self.assertTrue(all(a != b for a, b in zip(vals, vals[1:])))
        self.assertLess(seq[-1][0], 3.0)



class CountingSequenceTest(unittest.TestCase):
    """Generate Counting Sequence, with and without Keep counting (designer, 2026-11-14)."""

    def test_stops_after_final_values(self):
        seq = counting_sequence_values(0, 16, 1, 1.0, 4)
        self.assertEqual(len(seq), 16)
        self.assertEqual(seq[-1], (15.0, 15))

    def test_keep_counting_wraps_to_start(self):
        seq = counting_sequence_values(0, 16, 1, 1.0, 4, repeat_until=40.0)
        self.assertEqual([v for _, v in seq], [i % 16 for i in range(40)])
        self.assertEqual(seq[-1][0], 39.0)                       # last change before the end
        self.assertEqual(seq[16], (16.0, 0))                     # 0xf -> 0x0

    def test_keep_counting_restarts_at_start_not_zero(self):
        seq = counting_sequence_values(3, 4, 2, 0.5, 4, repeat_until=5.0)
        self.assertEqual([v for _, v in seq], [3, 5, 7, 9] * 2 + [3, 5])
        self.assertTrue(all(t < 5.0 for t, _ in seq))

    def test_keep_counting_shorter_than_one_pass(self):
        seq = counting_sequence_values(0, 16, 1, 1.0, 4, repeat_until=5.0)
        self.assertEqual([v for _, v in seq], [0, 1, 2, 3, 4])

if __name__ == '__main__':
    unittest.main()
