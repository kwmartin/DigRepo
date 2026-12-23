from __future__ import annotations

import copy
import math
import re as _re

import numpy as np
from PySide6.QtCore import QObject, QPoint, QPointF, QRectF, Qt, QThread, Signal
from PySide6.QtGui import (
    QColor, QDrag, QFont, QFontMetrics, QKeySequence, QMouseEvent, QPainter,
    QPen, QPixmap, QPolygonF, QShortcut, QWheelEvent,
)
from PySide6.QtWidgets import QInputDialog, QMenu, QWidget
from PySide6.QtCore import QMimeData

from analog_graph import AnalogWaveRow, BUFFER_MULTIPLIER

LABEL_PANEL_WIDTH = 150
RIGHT_MARGIN      = 20
TOP_MARGIN        = 15
BOTTOM_MARGIN     = 35
Y_PAD_FRAC        = 0.08

VISIBLE_PERIODS   = 8
PTS_PER_PERIOD    = 1000

SIGNAL_COLORS = [
    "#7ee787",  # green
    "#ff9f43",  # orange
    "#54a0ff",  # blue
    "#ff6b6b",  # red
    "#a29bfe",  # purple
    "#00d2d3",  # cyan
]

PRINT_SIGNAL_COLORS = [
    "#22863a",  # dark green
    "#e36209",  # dark orange
    "#0366d6",  # dark blue
    "#d73a49",  # dark red
    "#6f42c1",  # dark purple
    "#006d77",  # dark cyan
]

# Cross-subplot Ctrl+drag-to-copy payload. The dragged wave object itself is
# stashed here (QMimeData can't easily carry a live Python object with numpy
# buffers attached) -- QDrag.exec() blocks until drop/cancel, so the source
# widget instance is still on the call stack for the whole drag, making a
# module-level global safe (only one such drag can be in flight at a time).
_CROSS_DRAG_MIME = 'application/x-analogsubplot-wave'
_cross_drag_wave = None


def _remap_highlight(hl: set[int], src: int, dst: int) -> set[int]:
    """Remap highlighted-wave indices after moving wave from src to dst."""
    result = set()
    for i in hl:
        if i == src:
            result.add(dst)
        elif src < dst:
            result.add(i - 1 if src < i <= dst else i)
        else:
            result.add(i + 1 if dst <= i < src else i)
    return result


_TIME_RE = _re.compile(
    r'^\s*([-+]?\d*\.?\d+(?:[eE][-+]?\d+)?)\s*([a-zµ]*)\s*$',
    _re.IGNORECASE,
)
_TIME_SCALES = {
    'ps': 1e-12, 'ns': 1e-9, 'us': 1e-6, 'µs': 1e-6, 'ms': 1e-3, 's': 1.0,
}


def _parse_time(text: str, default_unit: str = 'ns') -> float | None:
    """Parse '5.3 ns', '0.5us', '100ps', or a bare number (uses default_unit)."""
    m = _TIME_RE.match(text)
    if not m:
        return None
    val   = float(m.group(1))
    unit  = m.group(2).lower() or default_unit.lower()
    scale = _TIME_SCALES.get(unit)
    return val * scale if scale is not None else None


def _nice_ticks(lo: float, hi: float, max_ticks: int = 8) -> list[float]:
    span = hi - lo
    if span == 0:
        return [lo]
    raw_step  = span / max_ticks
    magnitude = 10.0 ** math.floor(math.log10(raw_step))
    norm      = raw_step / magnitude
    if norm <= 1.0:
        step = magnitude
    elif norm <= 2.0:
        step = 2.0 * magnitude
    elif norm <= 5.0:
        step = 5.0 * magnitude
    else:
        step = 10.0 * magnitude
    first = math.ceil(lo / step) * step
    ticks, t = [], first
    while t <= hi + step * 1e-9:
        ticks.append(round(t / step) * step)
        t += step
    return ticks


def _x_scale(x_range_s: float) -> tuple[float, str]:
    if x_range_s < 1e-9:
        return 1e12, "ps"
    if x_range_s < 1e-6:
        return 1e9,  "ns"
    if x_range_s < 1e-3:
        return 1e6,  "µs"
    return 1e3, "ms"


EDGE_TRIGGER = 0.20   # reload when view reaches within 20% of buffer edge


class _MultiBufferWorker(QObject):
    # emits list[tuple[np.ndarray, np.ndarray] | None], buf_x_lo, buf_x_hi
    finished = Signal(object, float, float)

    def __init__(self, waves: list, start_sample: int, n_visible: int):
        super().__init__()
        self._waves        = waves
        self._start_sample = start_sample
        self._n_visible    = n_visible

    def run(self):
        results = []
        buf_lo = buf_hi = 0.0
        for wave in self._waves:
            x, y, ok = wave.pipeline.generate_buffer(self._start_sample, self._n_visible)
            if ok:
                results.append((x, y))
                if buf_lo == buf_hi == 0.0:
                    buf_lo, buf_hi = float(x[0]), float(x[-1])
            else:
                results.append(None)
        if any(r is not None for r in results):
            self.finished.emit(results, buf_lo, buf_hi)


class AnalogSubplotWidget(QWidget):

    # Emitted when "Copy selected to new subplot" is chosen; carries list of wave objects.
    copy_selected_rq = Signal(list)

    def __init__(self, waves: list[AnalogWaveRow], parent=None, per_s: float = 0.0):
        super().__init__(parent)
        self.analog_waves = waves
        self.per_s = per_s
        self.setMinimumHeight(120)
        self.setMouseTracking(True)
        self.setFocusPolicy(Qt.StrongFocus)
        self.setAcceptDrops(True)

        self._bufs: list[tuple[np.ndarray, np.ndarray]] = []
        self._ready = False

        self.buf_x_lo:  float = 0.0
        self.buf_x_hi:  float = 0.0
        self.view_x_lo: float = 0.0
        self.view_x_hi: float = 0.0
        self.view_y_lo: float = 0.0
        self.view_y_hi: float = 0.0

        self._pan_last_x: float | None = None
        self._pan_last_y: float | None = None
        self.current_action_key: str | None = None
        self._zoom_start_px: QPoint | None = None
        self._zoom_end_px:   QPoint | None = None

        self._loading = False
        self._thread:  QThread | None = None
        self._worker:  _MultiBufferWorker | None = None

        self._initial_view_span: float = 0.0
        self._initial_y_lo:      float = 0.0
        self._initial_y_hi:      float = 1.0
        self._last_click_x:      float | None = None
        self._view_history:      list[tuple[float, float, float, float]] = []

        # label highlight state (multi-select)
        self._highlighted_indices:   set[int] = set()
        self._label_press_idx:       int | None = None
        self._last_highlight_anchor: int | None = None

        # wave drag-reorder state (within this subplot)
        self._drag_wave_src: int | None = None
        self._drag_wave_dst: int | None = None

        self._print_mode: bool = False

        sc_f = QShortcut(QKeySequence("Ctrl+F"), self, context=Qt.WidgetShortcut)
        sc_f.activated.connect(self._zoom_to_initial)
        sc_b = QShortcut(QKeySequence("Ctrl+B"), self, context=Qt.WidgetShortcut)
        sc_b.activated.connect(self._zoom_back)
        sc_0 = QShortcut(QKeySequence("Ctrl+0"), self, context=Qt.WidgetShortcut)
        sc_0.activated.connect(self.pan_to_start)
        sc_g = QShortcut(QKeySequence("Ctrl+G"), self, context=Qt.WidgetShortcut)
        sc_g.activated.connect(self._goto_dialog)
        sc_n = QShortcut(QKeySequence("Ctrl+N"), self, context=Qt.WidgetShortcut)
        sc_n.activated.connect(self._zoom_normalize)

        self._load_buffers()

    # ------------------------------------------------------------------
    # data

    def _load_buffers(self):
        n_visible = VISIBLE_PERIODS * PTS_PER_PERIOD
        self._bufs = []
        for wave in self.analog_waves:
            x, y, ok = wave.pipeline.generate_buffer(0, n_visible)
            self._bufs.append((x, y) if ok else (np.array([]), np.array([])))

        valid = [(x, y) for x, y in self._bufs if len(x) > 0]
        if not valid:
            return
        self._ready = True
        x0, _ = valid[0]
        self.buf_x_lo = float(x0[0])
        self.buf_x_hi = float(x0[-1])
        n_view = len(x0) // BUFFER_MULTIPLIER
        self.view_x_lo = self.buf_x_lo
        self.view_x_hi = float(x0[n_view - 1])
        y_min = min(float(y.min()) for _, y in valid)
        y_max = max(float(y.max()) for _, y in valid)
        y_pad = (y_max - y_min) * Y_PAD_FRAC
        self.view_y_lo = y_min - y_pad
        self.view_y_hi = y_max + y_pad
        self._initial_view_span = self.view_x_hi - self.view_x_lo
        self._initial_y_lo = self.view_y_lo
        self._initial_y_hi = self.view_y_hi

    def _push_view(self):
        self._view_history.append(
            (self.view_x_lo, self.view_x_hi, self.view_y_lo, self.view_y_hi)
        )
        if len(self._view_history) > 50:
            self._view_history.pop(0)

    def _px_to_data_x(self, px: float) -> float:
        plot_w = self.width() - LABEL_PANEL_WIDTH - RIGHT_MARGIN
        if plot_w <= 0:
            return self.view_x_lo
        frac = (px - LABEL_PANEL_WIDTH) / plot_w
        return self.view_x_lo + frac * (self.view_x_hi - self.view_x_lo)

    def _label_index_at(self, py: int) -> int | None:
        """Return the wave index whose label row the y-pixel falls in."""
        y_start = TOP_MARGIN + 14
        idx = (py - y_start) // 16
        if 0 <= idx < len(self.analog_waves):
            return int(idx)
        return None

    def _toggle_highlight(self, idx: int, shift: bool, ctrl: bool = False):
        if shift and self._last_highlight_anchor is not None:
            lo = min(self._last_highlight_anchor, idx)
            hi = max(self._last_highlight_anchor, idx)
            if ctrl:
                self._highlighted_indices |= set(range(lo, hi + 1))
            else:
                self._highlighted_indices = set(range(lo, hi + 1))
        elif ctrl:
            if idx in self._highlighted_indices:
                self._highlighted_indices.discard(idx)
            else:
                self._highlighted_indices.add(idx)
            self._last_highlight_anchor = idx
        else:
            if self._highlighted_indices == {idx}:
                self._highlighted_indices.clear()
                self._last_highlight_anchor = None
            else:
                self._highlighted_indices = {idx}
                self._last_highlight_anchor = idx

    def _check_buffer_edge(self):
        if not self._ready or self._loading:
            return
        buf_span = self.buf_x_hi - self.buf_x_lo
        if buf_span <= 0:
            return
        near_right = self.view_x_hi > self.buf_x_lo + (1.0 - EDGE_TRIGGER) * buf_span
        near_left  = self.view_x_lo < self.buf_x_lo + EDGE_TRIGGER * buf_span
        if near_right or near_left:
            self._trigger_buffer_reload()

    def _trigger_buffer_reload(self):
        sample_step  = self.analog_waves[0].pipeline.sample_step
        view_center  = (self.view_x_lo + self.view_x_hi) / 2.0
        view_span    = max(self.view_x_hi - self.view_x_lo, sample_step)
        n_visible    = max(1, int(view_span / sample_step))
        start_t      = view_center - view_span * BUFFER_MULTIPLIER / 2.0
        start_sample = max(0, int(start_t / sample_step))

        self._loading = True
        worker = _MultiBufferWorker(self.analog_waves, start_sample, n_visible)
        thread = QThread(self)
        worker.moveToThread(thread)
        thread.started.connect(worker.run)
        worker.finished.connect(self._on_buffer_ready)
        worker.finished.connect(thread.quit)
        thread.finished.connect(thread.deleteLater)
        thread.start()
        self._thread = thread
        self._worker = worker

    def _on_buffer_ready(self, results, buf_lo: float, buf_hi: float):
        self._bufs    = [r if r is not None else (np.array([]), np.array([]))
                         for r in results]
        self._ready   = True
        self.buf_x_lo = buf_lo
        self.buf_x_hi = buf_hi
        self._loading = False
        self._clamp_view()
        self.update()

    # ------------------------------------------------------------------
    # interaction

    def wheelEvent(self, event: QWheelEvent):
        if not (event.modifiers() & Qt.ControlModifier):
            event.ignore()
            return
        event.accept()

        shift  = bool(event.modifiers() & Qt.ShiftModifier)
        plot_w = self.width() - LABEL_PANEL_WIDTH - RIGHT_MARGIN
        plot_b = self.height() - BOTTOM_MARGIN
        plot_h = plot_b - TOP_MARGIN
        if plot_w <= 0 or plot_h <= 0:
            return

        factor = 0.8 if event.angleDelta().y() > 0 else 1.25

        # x zoom
        self._push_view()
        cursor_px  = float(event.position().x())
        frac_x     = max(0.0, min(1.0, (cursor_px - LABEL_PANEL_WIDTH) / plot_w))
        t_cursor   = self.view_x_lo + frac_x * (self.view_x_hi - self.view_x_lo)
        new_x_w    = (self.view_x_hi - self.view_x_lo) * factor
        self.view_x_lo = t_cursor - frac_x * new_x_w
        self.view_x_hi = self.view_x_lo + new_x_w
        self._clamp_view()
        self._check_buffer_edge()

        # y zoom (Shift+Ctrl)
        if shift:
            cursor_py  = float(event.position().y())
            frac_y     = max(0.0, min(1.0, (plot_b - cursor_py) / plot_h))
            v_cursor   = self.view_y_lo + frac_y * (self.view_y_hi - self.view_y_lo)
            new_y_h    = (self.view_y_hi - self.view_y_lo) * factor
            self.view_y_lo = v_cursor - frac_y * new_y_h
            self.view_y_hi = v_cursor + (1.0 - frac_y) * new_y_h

        self.update()

    def mousePressEvent(self, event: QMouseEvent):
        if event.button() == Qt.LeftButton:
            self.setFocus(Qt.MouseFocusReason)
            px = float(event.position().x())
            self._last_click_x = self._px_to_data_x(px)
            if self.current_action_key == "z":
                self._zoom_start_px = event.position().toPoint()
                self._zoom_end_px   = event.position().toPoint()
            elif px < LABEL_PANEL_WIDTH:
                py = float(event.position().y())
                idx = self._label_index_at(int(py))
                if idx is not None:
                    self._label_press_idx = idx
                    if (not bool(event.modifiers() & Qt.ControlModifier)
                            and len(self.analog_waves) > 1):
                        # Plain drag → within-subplot reorder
                        self._drag_wave_src = idx
                        self._drag_wave_dst = idx
                        self.setCursor(Qt.SizeVerCursor)
                    # Ctrl held → cross-subplot copy starts on first mouse move
                return
            else:
                self._pan_last_x = px
                self._pan_last_y = float(event.position().y())
                self.setCursor(Qt.ClosedHandCursor)

    def mouseMoveEvent(self, event: QMouseEvent):
        if self._zoom_start_px is not None:
            self._zoom_end_px = event.position().toPoint()
            self.update()
            return

        # Ctrl+drag on a label → cross-subplot copy (blocks until drop)
        if (self._label_press_idx is not None
                and self._drag_wave_src is None
                and bool(event.modifiers() & Qt.ControlModifier)):
            self._start_cross_drag(self._label_press_idx)
            return

        # Wave drag-reorder in label panel
        if self._drag_wave_src is not None:
            py = float(event.position().y())
            idx = self._label_index_at(int(py))
            if idx is not None:
                self._drag_wave_dst = idx
            elif py < TOP_MARGIN:
                self._drag_wave_dst = 0
            elif self.analog_waves:
                self._drag_wave_dst = len(self.analog_waves) - 1
            self.update()
            return

        if self._pan_last_x is not None:
            dx = float(event.position().x()) - self._pan_last_x
            dy = float(event.position().y()) - self._pan_last_y
            self._pan_last_x = float(event.position().x())
            self._pan_last_y = float(event.position().y())

            plot_w = self.width() - LABEL_PANEL_WIDTH - RIGHT_MARGIN
            plot_h = self.height() - TOP_MARGIN - BOTTOM_MARGIN
            if plot_w > 0:
                dt = -dx / plot_w * (self.view_x_hi - self.view_x_lo)
                self.view_x_lo += dt
                self.view_x_hi += dt
                self._clamp_view()
                self._check_buffer_edge()
            if plot_h > 0:
                dv = dy / plot_h * (self.view_y_hi - self.view_y_lo)
                self.view_y_lo += dv
                self.view_y_hi += dv
            self.update()

    def mouseReleaseEvent(self, event: QMouseEvent):
        if event.button() == Qt.LeftButton and self._drag_wave_src is not None:
            src = self._drag_wave_src
            dst = self._drag_wave_dst if self._drag_wave_dst is not None else src
            self._drag_wave_src = None
            self._drag_wave_dst = None
            self._label_press_idx = None
            self.unsetCursor()
            if src != dst:
                wave = self.analog_waves.pop(src)
                self.analog_waves.insert(dst, wave)
                if src < len(self._bufs):
                    buf = self._bufs.pop(src)
                    self._bufs.insert(min(dst, len(self._bufs)), buf)
                self._highlighted_indices = _remap_highlight(self._highlighted_indices, src, dst)
                if self._last_highlight_anchor is not None:
                    tmp = _remap_highlight({self._last_highlight_anchor}, src, dst)
                    self._last_highlight_anchor = next(iter(tmp), None)
            else:
                self._toggle_highlight(src, bool(event.modifiers() & Qt.ShiftModifier))
            self.update()
            return
        if event.button() == Qt.LeftButton:
            if self._zoom_start_px is not None:
                self._apply_zoom_rect()
                self._zoom_start_px = None
                self._zoom_end_px   = None
                self.update()
            else:
                self._pan_last_x = None
                self._pan_last_y = None
                if self._label_press_idx is not None:
                    self._toggle_highlight(self._label_press_idx,
                                           bool(event.modifiers() & Qt.ShiftModifier),
                                           bool(event.modifiers() & Qt.ControlModifier))
                    self._label_press_idx = None
                    self.update()
                self.unsetCursor()

    def keyPressEvent(self, event):
        if event.key() == Qt.Key_Z:
            self.current_action_key = "z"
            event.accept()
            return

        super().keyPressEvent(event)

    def keyReleaseEvent(self, event):
        if event.key() == Qt.Key_Z and self.current_action_key == "z":
            self.current_action_key = None
            if self._zoom_start_px is None:
                self._zoom_end_px = None
                self.update()
            event.accept()
            return
        super().keyReleaseEvent(event)

    def _apply_zoom_rect(self):
        p1, p2 = self._zoom_start_px, self._zoom_end_px
        plot_l = LABEL_PANEL_WIDTH
        plot_r = self.width() - RIGHT_MARGIN
        plot_t = TOP_MARGIN
        plot_b = self.height() - BOTTOM_MARGIN
        plot_w = plot_r - plot_l
        plot_h = plot_b - plot_t
        if plot_w <= 0 or plot_h <= 0:
            return

        px_lo = max(plot_l, min(p1.x(), p2.x()))
        px_hi = min(plot_r, max(p1.x(), p2.x()))
        py_top = max(plot_t, min(p1.y(), p2.y()))
        py_bot = min(plot_b, max(p1.y(), p2.y()))

        if px_hi - px_lo < 4 or py_bot - py_top < 4:
            return

        x_range = self.view_x_hi - self.view_x_lo
        y_range = self.view_y_hi - self.view_y_lo
        new_x_lo = self.view_x_lo + (px_lo - plot_l) / plot_w * x_range
        new_x_hi = self.view_x_lo + (px_hi - plot_l) / plot_w * x_range
        new_y_hi = self.view_y_lo + (plot_b - py_top) / plot_h * y_range
        new_y_lo = self.view_y_lo + (plot_b - py_bot)  / plot_h * y_range

        self._push_view()
        self.view_x_lo, self.view_x_hi = new_x_lo, new_x_hi
        self.view_y_lo, self.view_y_hi = new_y_lo, new_y_hi
        self._clamp_view()

    def _zoom_to_initial(self):
        if self._initial_view_span <= 0:
            return
        center = self._last_click_x if self._last_click_x is not None \
                 else (self.view_x_lo + self.view_x_hi) / 2.0
        self._push_view()
        half = self._initial_view_span / 2.0
        self.view_x_lo = center - half
        self.view_x_hi = center + half
        self._clamp_view()
        self._check_buffer_edge()
        self.update()

    def pan_to_start(self):
        self._push_view()
        self.view_x_lo = self.buf_x_lo
        self.view_x_hi = self.buf_x_lo + self._initial_view_span
        self.view_y_lo = self._initial_y_lo
        self.view_y_hi = self._initial_y_hi
        self._clamp_view()
        self._check_buffer_edge()
        self.update()

    def _zoom_back(self):
        if not self._view_history:
            return
        x_lo, x_hi, y_lo, y_hi = self._view_history.pop()
        self.view_x_lo, self.view_x_hi = x_lo, x_hi
        self.view_y_lo, self.view_y_hi = y_lo, y_hi
        self._clamp_view()
        self._check_buffer_edge()
        self.update()

    def _zoom_normalize(self):
        """Zoom to 2 periods centred on the current view; shift if needed to stay within data."""
        if self.per_s <= 0:
            return
        span = 2.0 * self.per_s
        data_span = self.buf_x_hi - self.buf_x_lo
        if span > data_span:
            span = data_span
        center = (self.view_x_lo + self.view_x_hi) / 2.0
        lo = center - span / 2.0
        hi = center + span / 2.0
        if lo < self.buf_x_lo:
            lo, hi = self.buf_x_lo, self.buf_x_lo + span
        if hi > self.buf_x_hi:
            hi = self.buf_x_hi
            lo = max(self.buf_x_lo, self.buf_x_hi - span)
        self._push_view()
        self.view_x_lo = lo
        self.view_x_hi = hi
        self._check_buffer_edge()
        self.update()

    def _goto_dialog(self):
        """Show an input dialog and pan so the entered time is centred in view."""
        _, unit = _x_scale(self.view_x_hi - self.view_x_lo)
        dlg = QInputDialog(self)
        dlg.setWindowTitle('Go to time')
        dlg.setLabelText(f'Time ({unit}):')
        ok   = dlg.exec()
        text = dlg.textValue()
        if not ok or not text.strip():
            return
        t_s = _parse_time(text.strip(), default_unit=unit)
        if t_s is None:
            return
        half = (self.view_x_hi - self.view_x_lo) / 2.0
        self._push_view()
        self.view_x_lo = t_s - half
        self.view_x_hi = t_s + half
        self._check_buffer_edge()
        self.update()

    def _start_cross_drag(self, wave_idx: int):
        global _cross_drag_wave
        wave = self.analog_waves[wave_idx]
        _cross_drag_wave = wave
        self._label_press_idx = None   # prevent spurious highlight toggle on release
        self.unsetCursor()

        label = wave.label_text
        fm = QFontMetrics(self.font())
        pm_w = fm.horizontalAdvance(label) + 20
        pm_h = fm.height() + 8
        pm = QPixmap(pm_w, pm_h)
        pm.fill(Qt.transparent)
        p = QPainter(pm)
        p.setPen(QColor('#e2e8f0'))
        p.drawText(pm.rect(), Qt.AlignCenter, label)
        p.end()

        drag = QDrag(self)
        md = QMimeData()
        md.setData(_CROSS_DRAG_MIME, b'1')
        drag.setMimeData(md)
        drag.setPixmap(pm)
        drag.setHotSpot(QPoint(pm_w // 2, pm_h // 2))
        drag.exec(Qt.CopyAction)          # blocks until drop or cancel
        _cross_drag_wave = None

    def dragEnterEvent(self, event):
        if event.mimeData().hasFormat(_CROSS_DRAG_MIME) and _cross_drag_wave is not None:
            event.acceptProposedAction()
        else:
            event.ignore()

    def dragMoveEvent(self, event):
        if event.mimeData().hasFormat(_CROSS_DRAG_MIME):
            event.acceptProposedAction()

    def dropEvent(self, event):
        wave = _cross_drag_wave
        if wave is None:
            event.ignore()
            return
        if any(wave is w for w in self.analog_waves):
            event.ignore()
            return
        self.analog_waves.append(copy.copy(wave))
        self._load_buffers()
        self.update()
        event.acceptProposedAction()

    def contextMenuEvent(self, event):
        pos = event.pos()
        menu = QMenu(self)
        menu.setStyleSheet("""
            QMenu            { background: #2d3748; color: #e2e8f0;
                               border: 1px solid #4a5568; }
            QMenu::item:selected { background: #4a5568; color: #ffffff; }
            QMenu::separator { height: 1px; background: #4a5568; margin: 2px 0; }
        """)

        if pos.x() < LABEL_PANEL_WIDTH:
            sel = sorted(i for i in self._highlighted_indices if i < len(self.analog_waves))
            if sel:
                copy_act = menu.addAction(
                    f'Copy {len(sel)} selected signal{"s" if len(sel) != 1 else ""} to new subplot'
                )
                selected_waves = [copy.copy(self.analog_waves[i]) for i in sel]
                copy_act.triggered.connect(
                    lambda checked=False, _w=selected_waves: self.copy_selected_rq.emit(_w)
                )

        if not menu.isEmpty():
            menu.exec(event.globalPos())

    def _clamp_view(self):
        view_width = self.view_x_hi - self.view_x_lo
        if self.view_x_lo < self.buf_x_lo:
            self.view_x_lo = self.buf_x_lo
            self.view_x_hi = self.buf_x_lo + view_width
        if self.view_x_hi > self.buf_x_hi:
            self.view_x_hi = self.buf_x_hi
            self.view_x_lo = self.buf_x_hi - view_width
        if self.view_x_lo < self.buf_x_lo:
            self.view_x_lo = self.buf_x_lo

    # ------------------------------------------------------------------
    # drawing

    def _pal(self) -> dict:
        if self._print_mode:
            return {
                'bg':    QColor('#ffffff'),
                'grid':  QColor('#cccccc'),
                'frame': QColor('#888888'),
                'text':  QColor('#000000'),
                'sig':   PRINT_SIGNAL_COLORS,
            }
        return {
            'bg':    QColor('#11161c'),
            'grid':  QColor(45, 60, 72),
            'frame': QColor('#344454'),
            'text':  QColor('#9fb3c8'),
            'sig':   SIGNAL_COLORS,
        }

    def paintEvent(self, event):
        painter = QPainter(self)
        self._draw(painter)

    def _draw(self, painter: QPainter):
        w, h = self.width(), self.height()
        pal = self._pal()

        plot_l = LABEL_PANEL_WIDTH
        plot_r = w - RIGHT_MARGIN
        plot_t = TOP_MARGIN
        plot_b = h - BOTTOM_MARGIN
        plot_w = plot_r - plot_l
        plot_h = plot_b - plot_t

        painter.fillRect(self.rect(), pal['bg'])

        if not self._ready or plot_w <= 0 or plot_h <= 0:
            painter.setPen(QPen(pal['text']))
            painter.drawText(self.rect(), Qt.AlignCenter, "No data")
            return

        x_lo = self.view_x_lo
        x_hi = self.view_x_hi
        y_lo = self.view_y_lo
        y_hi = self.view_y_hi

        def xpx(t: float) -> float:
            return plot_l + (t - x_lo) / (x_hi - x_lo) * plot_w

        def ypx(v: float) -> float:
            return plot_b - (v - y_lo) / (y_hi - y_lo) * plot_h

        x_scale, x_unit = _x_scale(x_hi - x_lo)
        x_ticks_disp    = _nice_ticks(x_lo * x_scale, x_hi * x_scale)
        y_ticks         = _nice_ticks(y_lo, y_hi)

        # grid lines
        painter.setPen(QPen(pal['grid'], 1))
        for td in x_ticks_disp:
            px = xpx(td / x_scale)
            painter.drawLine(QPointF(px, plot_t), QPointF(px, plot_b))
        for v in y_ticks:
            py = ypx(v)
            painter.drawLine(QPointF(plot_l, py), QPointF(plot_r, py))

        # plot frame
        painter.setPen(QPen(pal['frame'], 1))
        painter.drawRect(int(plot_l), int(plot_t), int(plot_w), int(plot_h))

        tick_font = QFont()
        tick_font.setPointSize(9)
        painter.setFont(tick_font)
        fm = painter.fontMetrics()
        painter.setPen(QPen(pal['text']))

        # x-axis tick labels
        for i, td in enumerate(x_ticks_disp):
            px    = xpx(td / x_scale)
            label = f"{td:.3g}"
            if i == len(x_ticks_disp) - 1:
                label += f" {x_unit}"
            painter.drawLine(QPointF(px, plot_b), QPointF(px, plot_b + 4))
            lw = fm.horizontalAdvance(label)
            painter.drawText(QPointF(px - lw / 2, plot_b + 16), label)

        # y-axis tick labels
        for v in y_ticks:
            py    = ypx(v)
            label = f"{v:.2g}"
            lw    = fm.horizontalAdvance(label)
            painter.drawLine(QPointF(plot_l - 4, py), QPointF(plot_l, py))
            painter.drawText(QPointF(plot_l - lw - 8, py + fm.height() / 3), label)

        # signal names (one per row, each in its colour) + drag-reorder highlight
        norm_font = QFont()
        norm_font.setPointSize(10)
        bold_font = QFont()
        bold_font.setPointSize(10)
        bold_font.setBold(True)
        y_lbl = plot_t + 14
        for idx, wave in enumerate(self.analog_waves):
            if self._drag_wave_src is not None:
                row_top = plot_t + 14 + idx * 16
                if idx == self._drag_wave_src:
                    painter.fillRect(QRectF(0, row_top, plot_l - 6, 16), QColor(80, 30, 30, 200))
                elif idx == self._drag_wave_dst:
                    painter.fillRect(QRectF(0, row_top, plot_l - 6, 16), QColor(30, 80, 30, 200))
            color = pal['sig'][idx % len(pal['sig'])]
            highlighted = idx in self._highlighted_indices
            painter.setFont(bold_font if highlighted else norm_font)
            painter.setPen(QPen(QColor(color)))
            painter.drawText(QRectF(4, y_lbl, plot_l - 8, 16),
                             Qt.AlignLeft | Qt.AlignVCenter, wave.label_text)
            y_lbl += 16

        # waveform polylines — one per signal
        painter.setClipRect(plot_l, plot_t, plot_w, plot_h)
        for idx, (wave, (x_buf, y_buf)) in enumerate(zip(self.analog_waves, self._bufs)):
            if len(x_buf) == 0:
                continue
            color = pal['sig'][idx % len(pal['sig'])]
            x_px = plot_l + (x_buf - x_lo) / (x_hi - x_lo) * plot_w
            y_px = plot_b  - (y_buf - y_lo) / (y_hi - y_lo) * plot_h
            poly = QPolygonF([QPointF(float(x_px[i]), float(y_px[i]))
                              for i in range(len(x_px))])
            lw = 5.5 if idx in self._highlighted_indices else 1.5
            painter.setPen(QPen(QColor(color), lw))
            painter.drawPolyline(poly)
        painter.setClipping(False)

        # loading indicator
        if self._loading:
            painter.setPen(QPen(QColor("#ffd166")))
            painter.setFont(QFont())
            painter.drawText(plot_r - 90, plot_t + 16, "reloading…")

        # rubber-band zoom rectangle
        if self._zoom_start_px is not None and self._zoom_end_px is not None:
            x1 = min(self._zoom_start_px.x(), self._zoom_end_px.x())
            x2 = max(self._zoom_start_px.x(), self._zoom_end_px.x())
            y1 = min(self._zoom_start_px.y(), self._zoom_end_px.y())
            y2 = max(self._zoom_start_px.y(), self._zoom_end_px.y())
            painter.fillRect(x1, y1, x2 - x1, y2 - y1, QColor(100, 150, 255, 40))
            painter.setPen(QPen(QColor("#6495ed"), 1, Qt.DashLine))
            painter.drawRect(x1, y1, x2 - x1, y2 - y1)
