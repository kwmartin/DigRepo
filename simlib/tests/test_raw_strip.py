"""Tests for lib/raw_strip.py (device-internal vectors dropped from a raw file)
and lib/raw_load.py (all traces read in one pass).

    vy -m unittest tests/test_raw_strip.py

Plan: ~/.claude/plans/vectorized-marinating-snail.md (part 3, A and B).
"""
from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'lib'))

from raw_load import open_raw  # noqa: E402
from raw_strip import strip_internal  # noqa: E402

NAMES = [('time', 'time'), ('v(a)', 'voltage'), ('v(x1.m1#di)', 'voltage'),
         ('v(x1.n2)', 'voltage'), ('v(x1.m1#si)', 'voltage'), ('i(vdd)', 'current')]
HEADER = ('Title: * test\nDate: today\nCommand: ngspice-46, Build test\nPlotname: Transient Analysis\nFlags: real\n'
          'No. Variables: $nv\nNo. Points: $np\nVariables:\n$vars\nBinary:\n')


def _write_raw(path: Path, n_points=50):
    from string import Template
    vars_txt = '\n'.join(f'\t{i}\t{n}\t{t}' for i, (n, t) in enumerate(NAMES))
    head = Template(HEADER).substitute(nv=len(NAMES), np=n_points, vars=vars_txt)
    t = np.linspace(0, 1e-9, n_points)
    table = np.column_stack([t] + [np.sin(t * 1e9 * (k + 1)) for k in range(len(NAMES) - 1)])
    path.write_bytes(head.encode() + table.astype('<f8').tobytes())
    return table


class StripTest(unittest.TestCase):

    def test_drops_internal_keeps_values(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / 'x.raw'
            table = _write_raw(p)
            self.assertEqual(strip_internal(p)[:2], (6, 4))
            raw = open_raw(p)
            self.assertEqual(raw.get_trace_names(), ['time', 'v(a)', 'v(x1.n2)', 'i(vdd)'])
            np.testing.assert_array_equal(raw.get_trace('v(x1.n2)').get_wave(0), table[:, 3])
            np.testing.assert_array_equal(raw.get_trace('i(vdd)').get_wave(0), table[:, 5])
            np.testing.assert_array_equal(raw.get_trace('time').get_wave(0), table[:, 0])

    def test_second_run_and_odd_files_unchanged(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / 'x.raw'
            _write_raw(p)
            strip_internal(p)
            before = p.read_bytes()
            self.assertIsNone(strip_internal(p))               # nothing left to drop
            self.assertEqual(p.read_bytes(), before)
            q = Path(d) / 'y.raw'
            _write_raw(q)
            q.write_bytes(q.read_bytes() + b'\0' * 8)           # size doesn't match header
            data = q.read_bytes()
            self.assertIsNone(strip_internal(q))
            self.assertEqual(q.read_bytes(), data)


if __name__ == '__main__':
    unittest.main()
