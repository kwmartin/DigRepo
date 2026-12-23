"""Offscreen timing of the analog waveform viewer (no files written).

    systemd-run --user --scope -q -p MemoryMax=8G \
        vy tests/bench_viewer.py [RAW] [--waves N]

Loads only the named signals (never every trace of the raw file: loading all
1169 traces of TST_OSC_GF.raw used 55 GB), builds one AnalogSubplotWidget and
times: buffer load, 2x zoom in, a pan, and 20 repaints with a moving cursor.
Plan: ~/.claude/plans/vectorized-marinating-snail.md (steps 0 and 5).
"""
from __future__ import annotations

import argparse
import os
import sys
import time
from pathlib import Path

os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import view_waveforms as V  # noqa: E402  (puts SimLib/lib first on sys.path)
from PySide6.QtGui import QImage, QPainter  # noqa: E402
from PySide6.QtWidgets import QApplication  # noqa: E402
from lib.raw_load import RawRead  # noqa: E402
from analog_subplot import AnalogSubplotWidget  # noqa: E402

DEFAULT_RAW = ROOT.parent / 'TST_OSC_GF' / 'TST_OSC_GF.raw'


def _ms(t0: float) -> str:
    return f'{(time.perf_counter() - t0) * 1e3:8.1f} ms'


def _settle(app, sp, timeout=5.0):
    """Wait for a background buffer reload to finish."""
    t_end = time.perf_counter() + timeout
    while sp._loading and time.perf_counter() < t_end:
        app.processEvents()
        time.sleep(0.001)
    app.processEvents()


def _render(sp, img):
    p = QPainter(img)
    sp._draw(p)
    p.end()


def _refine_all(app, sp, label, timeout=10.0):
    """Process events until the idle refiner has drawn every wave at full
    width; print the total time and the longest single tick."""
    ticks = []
    orig = sp.refine_one

    def timed():
        t = time.perf_counter()
        r = orig()
        ticks.append(time.perf_counter() - t)
        return r
    sp.refine_one = timed
    t0 = time.perf_counter()
    t_end = t0 + timeout
    while sp.has_pending_refine() and time.perf_counter() < t_end:
        app.processEvents()
    sp.refine_one = orig
    longest = max(ticks) * 1e3 if ticks else 0.0
    print(f'  {label}: all thick after {_ms(t0)}, {len(ticks)} ticks, longest {longest:.1f} ms')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('raw', nargs='?', default=str(DEFAULT_RAW))
    ap.add_argument('--waves', type=int, default=50)
    a = ap.parse_args()

    app = QApplication.instance() or QApplication([])
    raw = RawRead(a.raw)
    names = [n for n in raw.get_trace_names() if n.lower().startswith('v(')]
    ph = [n for n in names if 'xosc.ph' in n.lower()]
    names = (ph + [n for n in names if n not in ph])[:a.waves]
    tm = raw.get_trace('time').get_wave(step=0)
    t0 = time.perf_counter()
    waves = [V.SpiceWaveRow(n, V.SpiceRawPipeline(tm, raw.get_trace(n).get_wave(step=0)),
                            raw_trace_name=n) for n in names]
    print(f'read {len(waves)} traces x {len(tm)} points  {_ms(t0)}')

    sp = AnalogSubplotWidget(waves, per_s=1e-9)
    sp.resize(2000, 600)
    sp.show()
    app.processEvents()
    t0 = time.perf_counter()
    sp._load_buffers()
    print(f'load buffers                     {_ms(t0)}  ({len(sp._bufs[0][0])} pts/wave)')

    img = QImage(2000, 600, QImage.Format_ARGB32)
    t0 = time.perf_counter()
    _render(sp, img)
    print(f'first repaint (thin)             {_ms(t0)}')
    _refine_all(app, sp, 'first paint')

    t0 = time.perf_counter()
    for i in range(20):
        sp.set_cursor_time(sp.view_x_lo + (i + 1) / 21 * (sp.view_x_hi - sp.view_x_lo))
        _render(sp, img)
    print(f'repaint, moving cursor (mean)    {(time.perf_counter() - t0) / 20 * 1e3:8.1f} ms')

    mid = (sp.view_x_lo + sp.view_x_hi) / 2
    q = (sp.view_x_hi - sp.view_x_lo) / 4
    t0 = time.perf_counter()
    sp.set_x_range(mid - q, mid + q)
    _settle(app, sp)
    print(f'zoom in 2x: data reload          {_ms(t0)}')
    t0 = time.perf_counter()
    _render(sp, img)
    print(f'zoom in 2x: repaint (thin)       {_ms(t0)}')
    _refine_all(app, sp, 'zoom')

    span = sp.view_x_hi - sp.view_x_lo
    t0 = time.perf_counter()
    sp.set_x_range(sp.data_x_hi - span, sp.data_x_hi)
    _settle(app, sp)
    print(f'pan to end: data reload          {_ms(t0)}')
    t0 = time.perf_counter()
    _render(sp, img)
    print(f'pan to end: repaint (thin)       {_ms(t0)}')
    _refine_all(app, sp, 'pan')


if __name__ == '__main__':
    main()
