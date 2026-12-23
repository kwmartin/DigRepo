"""Tests for lib/raw_load.py, SimLib's own reader of ngspice raw files (replaced spicelib, 2026-12-18).

    vy -m unittest tests/test_raw_load.py

Each test writes a small raw file as ngspice does (binary or text values, real or complex) and checks that every
value comes back exactly.
"""
from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path
from string import Template

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'lib'))

from raw_load import open_raw  # noqa: E402

HEADER = ('Title: * test\nDate: today\nCommand: ngspice-46\nPlotname: $plot\nFlags: $flags\nNo. Variables: 3\n'
          'No. Points: 4\nVariables:\n\t0\t$x\t$x\n\t1\tv(a)\tvoltage\n\t2\ti(vdd)\tcurrent\n$marker\n')


def table(cplx):
    """4 points of 3 variables; the first column (time or frequency) rises."""
    rng = np.random.default_rng(7)
    t = rng.normal(size=(4, 3)) + (1j * rng.normal(size=(4, 3)) if cplx else 0)
    t[:, 0] = np.arange(1, 5) * (1e6 if cplx else 1e-12)
    return t


def write(path, cplx, marker):
    """A raw file of table(cplx), with values after 'Binary:' or 'Values:'; returns the table."""
    tab = table(cplx)
    head = Template(HEADER).substitute(plot='AC Analysis' if cplx else 'Transient Analysis',
                                       flags='complex' if cplx else 'real',
                                       x='frequency' if cplx else 'time', marker=marker)
    if marker == 'Binary:':
        body = tab.astype('<c16' if cplx else '<f8').tobytes()
    else:
        text = (lambda v: f'{float(v.real)!r},{float(v.imag)!r}') if cplx else (lambda v: repr(float(v)))
        body = ''.join(f'{p}\t' + '\n\t'.join(text(v) for v in row) + '\n\n' for p, row in enumerate(tab)).encode()
    Path(path).write_bytes(head.encode() + body)
    return tab


class RawLoadTest(unittest.TestCase):

    def setUp(self):
        self.dir = Path(tempfile.mkdtemp(prefix='raw_load_test_'))

    def check(self, cplx, marker):
        path = self.dir / 'a.raw'
        tab = write(path, cplx, marker)
        raw = open_raw(path)
        x = 'frequency' if cplx else 'time'
        self.assertEqual(raw.get_trace_names(), [x, 'v(a)', 'i(vdd)'])
        for k, name in enumerate(raw.get_trace_names()):
            np.testing.assert_array_equal(raw.get_trace(name).get_wave(0), tab[:, k])
        return raw

    def test_binary_real(self):
        self.check(False, 'Binary:')

    def test_text_real(self):
        self.check(False, 'Values:')

    def test_binary_complex(self):
        raw = self.check(True, 'Binary:')
        self.assertEqual(raw.get_trace('v(a)').get_wave(0).dtype, np.complex128)

    def test_text_complex(self):
        self.check(True, 'Values:')

    def test_names_any_case_and_by_number(self):
        raw = self.check(False, 'Binary:')
        np.testing.assert_array_equal(raw.get_trace('V(A)').get_wave(0), raw.get_trace('v(a)').get_wave(0))
        np.testing.assert_array_equal(raw.get_trace(0).get_wave(0), raw.get_trace('time').get_wave(0))

    def test_missing_name_and_step(self):
        raw = self.check(False, 'Binary:')
        with self.assertRaises(IndexError):
            raw.get_trace('v(nowhere)')
        with self.assertRaises(IndexError):
            raw.get_trace('v(a)').get_wave(1)

    def test_only_first_plot(self):
        path = self.dir / 'two.raw'
        tab = write(path, False, 'Binary:')
        path.write_bytes(path.read_bytes() * 2)
        np.testing.assert_array_equal(open_raw(path).get_trace('i(vdd)').get_wave(0), tab[:, 2])

    def test_short_file_and_not_raw(self):
        path = self.dir / 'short.raw'
        write(path, False, 'Binary:')
        path.write_bytes(path.read_bytes()[:-8])
        with self.assertRaises(ValueError):
            open_raw(path)
        path.write_bytes(b'not a raw file\n')
        with self.assertRaises(ValueError):
            open_raw(path)


if __name__ == '__main__':
    unittest.main()
