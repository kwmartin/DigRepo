"""Bits-Ascending / Bits-Descending rows of the waveform viewer (wave_view.py).

    vy tests/test_wave_view_bits.py [data_dir]

data_dir: a NativeViewerData/<bench> folder (default TST_COEFF_MLTPLY). Checks, on every
bus of the bench and on every word of its 2-d buses, both orders:
  1. one row per bit, labelled <base>[k] from the declared range, LSB (ascending) or MSB
     (descending) on top, right under the bus;
  2. every bit row equals bit k of the bus over the whole run, X and Z included;
  3. the other rows are unchanged, before and after;
  4. Esc closes them, after first cancelling an armed marker; a click on another row
     closes them; a click on the bus or a bit row, a drag-pan and a zoom do not;
  5. opening takes under 0.2 s (figure of merit).
"""
from __future__ import annotations

import os
import sys
import time
from pathlib import Path

os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.argv = ['wave_view.py']

import tempfile                                                     # noqa: E402
from PySide6.QtCore import Qt, QPoint, QPointF, QSettings          # noqa: E402

# The viewer saves its window size on close; keep that out of the designer's
# ~/.config/verilogParse/wave_view.conf (designer 2026-12-05).
_SETTINGS_DIR = tempfile.TemporaryDirectory(prefix='wave_view_test_settings_')
QSettings.setPath(QSettings.NativeFormat, QSettings.UserScope, _SETTINGS_DIR.name)
from PySide6.QtGui import QWheelEvent                               # noqa: E402
from PySide6.QtTest import QTest                                    # noqa: E402
from PySide6.QtWidgets import QApplication                          # noqa: E402

DATA = sys.argv[1:] and sys.argv[1] or str(ROOT / 'NativeViewerData' / 'TST_COEFF_MLTPLY')


def value_bit(v, pos: int, nbits: int):
    """Bit pos (0 = LSB) of a bus value, computed independently of wave_view."""
    if isinstance(v, int):
        return int(format(v, f'0{nbits}b')[::-1][pos]) if pos < nbits else 0
    s = str(v).rjust(nbits, '0')[::-1]
    ch = s[pos]
    return int(ch) if ch in '01' else ch


def value_at(segs, t):
    for s in segs:
        if s.start <= t < s.end:
            return s.value
    return segs[-1].value


def row_y(cv, wave) -> int:
    lbl = cv.ensure_label(wave)
    return lbl.geometry().center().y()


def main() -> int:
    app = QApplication.instance() or QApplication([])
    import wave_view as wv
    wv._glbls.data_dir = DATA
    w = wv.MainWindow()
    w.resize(1800, 2400)
    w.show()
    for _ in range(10):
        app.processEvents()
    cv = w.viewer
    for g in [x for x in cv.waves if isinstance(x, wv.GroupWaveRow)]:
        if not g.expanded:
            cv.toggle_group(g)                      # its words become rows (and buses)
    buses = [x for x in cv.waves if isinstance(x, wv.DigitalWaveRow) and x.nbits > 1]
    fails, worst = [], 0.0
    for bus in buses:
        before = list(cv.waves)
        msb, lsb = wv.bus_bit_range(bus)
        for asc in (True, False):
            t0 = time.perf_counter()
            cv.open_bits(bus, asc)
            worst = max(worst, time.perf_counter() - t0)
            rows = cv._bit_rows
            i = cv.waves.index(bus)
            base = bus.label_text.rsplit('.', 1)[-1]
            step = 1 if msb >= lsb else -1
            nums = list(range(lsb, msb + step, step))
            if not asc:
                nums.reverse()
            if [r.label_text for r in rows] != [f'{base}[{k}]' for k in nums]:
                fails.append((bus.label_text, asc, 'labels/order', [r.label_text for r in rows][:3]))
            if cv.waves[i + 1:i + 1 + len(rows)] != rows:
                fails.append((bus.label_text, asc, 'not right under the bus'))
            for r, k in zip(rows, nums):
                pos = abs(k - lsb)
                times = sorted({s.start for s in bus.segments} | {s.start for s in r.segments})
                for t in times:
                    want = value_bit(value_at(bus.segments, t), pos, bus.nbits)
                    got = value_at(r.segments, t)
                    if want != got:
                        fails.append((r.label_text, asc, t, want, got))
                        break
            others = [x for x in cv.waves if x not in rows]
            if others != before:
                fails.append((bus.label_text, asc, 'other rows changed'))
        cv.close_bits()
        if cv.waves != before:
            fails.append((bus.label_text, 'rows not restored after close'))

    # 4. closing rules, on the first bus and a row that isn't it
    bus = buses[0]
    other = next(x for x in cv.waves if x is not bus and not isinstance(x, wv._BitRow))
    cv.setFocus()

    def is_open():
        return bool(cv._bit_rows)

    def check(name, expect_open):
        app.processEvents()
        if is_open() != expect_open:
            fails.append(('close rule', name, 'open' if is_open() else 'closed'))

    x_wave = cv.waveform_left_x() + 200
    cv.open_bits(bus, True)
    QTest.keyClick(cv, Qt.Key_Escape)
    check('Esc closes', False)

    cv.open_bits(bus, True)
    cv.arm_marker()
    QTest.keyClick(cv, Qt.Key_Escape)
    check('first Esc only cancels the armed marker', True)
    QTest.keyClick(cv, Qt.Key_Escape)
    check('second Esc closes', False)

    cv.open_bits(bus, True)
    QTest.mouseClick(cv, Qt.LeftButton, Qt.NoModifier, QPoint(x_wave, row_y(cv, bus)))
    check('click on the bus keeps', True)
    QTest.mouseClick(cv, Qt.LeftButton, Qt.NoModifier, QPoint(x_wave, row_y(cv, cv._bit_rows[2])))
    check('click on a bit row keeps', True)
    y = row_y(cv, other)
    QTest.mousePress(cv, Qt.LeftButton, Qt.NoModifier, QPoint(x_wave, y))
    QTest.mouseMove(cv, QPoint(x_wave + 80, y))
    QTest.mouseRelease(cv, Qt.LeftButton, Qt.NoModifier, QPoint(x_wave + 80, y))
    check('drag-pan on another row keeps', True)
    ev = QWheelEvent(QPointF(x_wave, y), cv.mapToGlobal(QPointF(x_wave, y)), QPoint(0, 0),
                     QPoint(0, 120), Qt.NoButton, Qt.ControlModifier, Qt.NoScrollPhase, False)
    QApplication.sendEvent(cv, ev)
    check('Ctrl+wheel zoom keeps', True)
    QTest.mouseClick(cv, Qt.LeftButton, Qt.NoModifier, QPoint(x_wave, row_y(cv, other)))
    check('click on another row closes', False)

    cv.open_bits(bus, True)
    QTest.mouseClick(cv.ensure_label(other), Qt.LeftButton, Qt.NoModifier, QPoint(30, 10))
    check("click on another row's name closes", False)

    w.close()
    print(f'{len(buses)} buses x 2 orders; slowest open {worst * 1000:.0f} ms (limit 200 ms)')
    if worst > 0.2:
        fails.append(('too slow', worst))
    for f in fails[:20]:
        print('FAIL', f)
    print('PASS' if not fails else f'{len(fails)} failure(s)')
    return 1 if fails else 0


if __name__ == '__main__':
    sys.exit(main())
