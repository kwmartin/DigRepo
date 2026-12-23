"""Unit tests for the display decimation of analog waveforms (lib/wave_decimate.py)
and SpiceRawPipeline.window / generate_buffer / value_at (view_waveforms.py).

    vy -m unittest tests/test_wave_decimate.py

Plan: ~/.claude/plans/vectorized-marinating-snail.md (step 4).
"""
from __future__ import annotations

import os
import sys
import unittest
from pathlib import Path

import numpy as np

os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import view_waveforms as V  # noqa: E402  (puts SimLib/lib first on sys.path)
from wave_decimate import BUCKETS, RAW_LIMIT, decimate  # noqa: E402


def _uniform(n, dt=1e-12):
    t = np.arange(n) * dt
    return t, np.sin(2 * np.pi * t / (n * dt / 5))


def _adaptive(n):
    """Steps from 5 fs to 0.5 ps, crowded around the edges like ngspice's."""
    rng = np.random.default_rng(1)
    dt = np.where(rng.random(n) < 0.3, 5e-15, 5e-13)
    t = np.concatenate(([0.0], np.cumsum(dt[:-1])))
    return t, np.tanh(np.sin(2 * np.pi * t / (t[-1] / 7)) * 8)


class CountTest(unittest.TestCase):

    def test_raw_below_limit(self):
        for n in (10, 999, 1000, 1999):
            t, y = _uniform(n)
            xt, xy = decimate(t, y, t[0], t[-1])
            self.assertEqual(len(xt), n, n)
            np.testing.assert_array_equal(xy, y)

    def test_decimated_at_and_above_limit(self):
        for n in (RAW_LIMIT, 6414, 2_000_000):
            for t, y in (_uniform(n), _adaptive(n)):
                xt, xy = decimate(t, y, t[0], t[-1])
                self.assertLessEqual(len(xt), 2 * BUCKETS + 2, n)
                self.assertGreater(len(xt), BUCKETS // 2, n)
                self.assertTrue(np.all(np.diff(xt) >= 0), n)

    def test_window_inside_plus_one_sample(self):
        t, y = _adaptive(50_000)
        lo, hi = t[10_000], t[40_000]
        xt, _ = decimate(t, y, lo, hi)
        i_lo = np.searchsorted(t, lo) - 1
        i_hi = np.searchsorted(t, hi, side='right')
        self.assertGreaterEqual(xt[0], t[i_lo])
        self.assertLessEqual(xt[-1], t[i_hi])
        self.assertLessEqual(xt[0], lo)
        self.assertGreaterEqual(xt[-1], hi)


class ShapeTest(unittest.TestCase):

    def test_one_sample_glitch_survives(self):
        t, y = _uniform(1_000_000)
        y = np.zeros_like(y)
        y[123_457] = 1.0
        y[765_433] = -1.0
        _, xy = decimate(t, y, t[0], t[-1])
        self.assertEqual(xy.max(), 1.0)
        self.assertEqual(xy.min(), -1.0)

    def test_crossings_within_one_bucket(self):
        t, y = _adaptive(400_000)
        xt, xy = decimate(t, y, t[0], t[-1])

        def rising(tt, yy):
            i = np.flatnonzero((yy[:-1] < 0) & (yy[1:] >= 0))
            return tt[i] - yy[i] * (tt[i + 1] - tt[i]) / (yy[i + 1] - yy[i])

        full, dec = rising(t, y), rising(xt, xy)
        self.assertEqual(len(full), len(dec))
        bucket = (t[-1] - t[0]) / BUCKETS
        self.assertLess(np.max(np.abs(full - dec)), bucket)


class PipelineTest(unittest.TestCase):

    def test_generate_buffer_keeps_interface(self):
        t, y = _adaptive(6414)
        p = V.SpiceRawPipeline(t, y)
        x, yy, ok = p.generate_buffer(0, 8000)
        self.assertTrue(ok)
        self.assertEqual(len(x), len(yy))
        self.assertEqual(x[0], t[0])
        self.assertEqual(x[-1], t[-1])

    def test_window_and_value_at_use_full_data(self):
        t, y = _uniform(100_000)
        p = V.SpiceRawPipeline(t, y)
        x, _ = p.window(t[0], t[-1])
        self.assertLessEqual(len(x), 2 * BUCKETS + 2)
        tm = (t[5000] + t[5001]) / 2
        self.assertAlmostEqual(p.value_at(tm), (y[5000] + y[5001]) / 2, places=12)


if __name__ == '__main__':
    unittest.main()
