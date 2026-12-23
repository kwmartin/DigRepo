"""Tests for drawing waves thin first and thickening them in idle time
(lib/analog_subplot.py _draw_waves, refine_one, _REFINER).

    vy -m unittest tests/test_wave_refine.py

Plan: ~/.claude/plans/vectorized-marinating-snail.md (part 2, step 6).
"""
from __future__ import annotations

import os
import sys
import time
import unittest
from pathlib import Path

import numpy as np

os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import view_waveforms as V  # noqa: E402  (puts SimLib/lib first on sys.path)
from PySide6.QtGui import QImage, QPainter  # noqa: E402
from PySide6.QtWidgets import QApplication, QVBoxLayout, QWidget  # noqa: E402
import analog_subplot as AS  # noqa: E402

APP = QApplication.instance() or QApplication([])


def _waves(n=6, pts=20_000):
    t = np.linspace(0, 3.2e-9, pts)
    return [V.SpiceWaveRow(f'v(w{i})', V.SpiceRawPipeline(
        t, 0.4 + 0.35 * np.sin(2 * np.pi * t / 0.4e-9 + i * np.pi / 4))) for i in range(n)]


def _paint(sp):
    img = QImage(sp.width(), sp.height(), QImage.Format_ARGB32)
    p = QPainter(img)
    sp._draw(p)
    p.end()
    return img


def _drain(timeout=5.0):
    t_end = time.perf_counter() + timeout
    while time.perf_counter() < t_end:
        APP.processEvents()
        if not any(sp.has_pending_refine() for sp in list(AS._REFINER._subplots)
                   if sp.isVisible()):
            break


class RefineTest(unittest.TestCase):

    def setUp(self):
        self.box = QWidget()
        lay = QVBoxLayout(self.box)
        self.top = AS.AnalogSubplotWidget(_waves(), per_s=1e-9)
        self.bot = AS.AnalogSubplotWidget(_waves(), per_s=1e-9)
        lay.addWidget(self.top)
        lay.addWidget(self.bot)
        self.box.resize(1200, 800)
        self.box.show()
        APP.processEvents()

    def tearDown(self):
        self.box.close()
        self.box.deleteLater()
        APP.processEvents()

    def test_thin_then_all_thick(self):
        self.top._wave_layer = None
        _paint(self.top)
        layer = self.top._wave_layer
        self.assertEqual({i for i, _, _ in layer['pending']}, set(range(6)))
        _drain()
        self.assertFalse(self.top.has_pending_refine())

    def test_new_view_drops_old_pending(self):
        _drain()
        self.top._wave_layer = None
        _paint(self.top)
        old = self.top._wave_layer
        self.top.refine_one()
        n_old = len(old['pending'])
        self.top.set_x_range(self.top.view_x_lo, (self.top.view_x_lo + self.top.view_x_hi) / 2)
        _paint(self.top)
        new = self.top._wave_layer
        self.assertIsNot(new, old)
        self.assertEqual({i for i, _, _ in new['pending']}, set(range(6)))
        _drain()
        self.assertEqual(len(old['pending']), n_old)      # never touched again

    def test_refined_matches_direct_drawing(self):
        """The thickened layer equals the same waves drawn directly at full
        width on >= 99 % of pixels (only the stacking order may differ)."""
        _drain()
        self.top._wave_layer = None
        _paint(self.top)
        while self.top.refine_one():
            pass
        layer = self.top._wave_layer
        x_lo, x_span, y_lo, y_span, _, _, plot_w, plot_h = layer['key'][:8]
        pal = self.top._pal()
        direct = QImage(layer['img'].size(), QImage.Format_ARGB32_Premultiplied)
        direct.fill(0)
        q = QPainter(direct)
        self.top._print_mode = True          # print path: direct, full width
        try:
            self.top._draw_waves(q, pal, 0, 0, plot_w, plot_h, x_lo, x_span, y_lo, y_span)
        finally:
            self.top._print_mode = False
            q.end()
        a = np.frombuffer(bytes(layer['img'].constBits()), np.uint32)
        b = np.frombuffer(bytes(direct.constBits()), np.uint32)
        self.assertEqual(a.shape, b.shape)
        self.assertGreaterEqual(np.mean(a == b), 0.99)

    def test_top_subplot_first(self):
        _drain()
        for sp in (self.top, self.bot):
            sp._wave_layer = None
            _paint(sp)
        AS._REFINER._tick()
        self.assertLess(len(self.top._wave_layer['pending']),
                        len(self.bot._wave_layer['pending']))


if __name__ == '__main__':
    unittest.main()
