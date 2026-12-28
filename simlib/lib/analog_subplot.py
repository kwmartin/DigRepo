from __future__ import annotations

import copy
import math
import re as _re
import threading
import time
import weakref

import numpy as np
from PySide6.QtCore import QMimeData, QPoint, QPointF, QRectF, Qt, QTimer, Signal
from PySide6.QtGui import QBrush, QColor, QDrag, QFont, QFontMetrics, QImage, QKeySequence, QMouseEvent, QPainter, QPen, QPixmap, QPolygonF, QShortcut, QWheelEvent
from PySide6.QtWidgets import QMenu, QScrollBar, QWidget

from analog_graph import AnalogWaveRow, BUFFER_MULTIPLIER
from wave_selection import SelectionModel
from wave_reorder import move_block_up, move_block_down
from wave_undo import UndoStack
from label_elide import elide_hierarchical_label
from wave_decimate import BUCKETS

# Holds the wave object being dragged across subplots.  Set before QDrag.exec(),
# cleared immediately after.  Only one cross-drag at a time is possible.
_CROSS_DRAG_MIME = 'application/x-analogsubplot-wave'
_cross_drag_wave = None

LABEL_PANEL_WIDTH = 150
RIGHT_MARGIN      = 20
TOP_MARGIN        = 15
BOTTOM_MARGIN     = 35
Y_PAD_FRAC        = 0.08

VISIBLE_PERIODS   = 8
# Wave pen widths: THIN_PEN is drawn first (1 px strokes ~10x faster than
# 1.5 px in Qt), then each wave is drawn again with WAVE_PEN in idle time.
THIN_PEN          = 1.0
WAVE_PEN          = 1.5
SELECTED_PEN      = 5.5
# Refinement work per idle tick: pieces of REFINE_PIECE points, drawn until
# REFINE_BUDGET_S has been spent (at least one piece), so no tick blocks the UI long.
REFINE_PIECE      = 250
REFINE_BUDGET_S   = 0.008
PTS_PER_PERIOD    = 1000

# How far past the full simulation span the view may zoom out before
# _clamp_view snaps it back -- 1.0 would mean "can't zoom out past exactly
# fitting the whole data range"; 32.0 allows up to 32x that width.
ZOOM_OUT_MARGIN   = 32.0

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


def _fmt_y(v: float, ticks: list[float] | None = None) -> str:
    """A y value as text: a plain integer when the value (and, for tick
    labels, the tick step) is whole -- signed buses drawn as curves read
    412345, not 4.1e+05 -- else 4 significant digits."""
    step = abs(ticks[1] - ticks[0]) if ticks and len(ticks) > 1 else None
    whole = abs(v - round(v)) < 1e-9 and (step is None or step >= 1)
    if whole and abs(v) < 1e15:
        return str(int(round(v)))
    return f'{v:.4g}'


def _y_fit_full_data(waves) -> tuple[float, float] | None:
    """(y_lo, y_hi) over every sample of every wave whose pipeline holds its
    whole data array (AnalogDataPipeline.data), padded by Y_PAD_FRAC; None
    when any wave lacks one. Keeps a curve that grows after the first
    buffer window (a sine's rising half) inside the plot."""
    arrs = []
    for w in waves:
        d = getattr(w.pipeline, 'data', None) if w.valid else None
        if d is None or len(d) == 0:
            return None
        arrs.append(d)
    if not arrs:
        return None
    y_min = min(float(np.nanmin(a)) for a in arrs)
    y_max = max(float(np.nanmax(a)) for a in arrs)
    if not (math.isfinite(y_min) and math.isfinite(y_max)):
        return None
    pad = (y_max - y_min) * Y_PAD_FRAC if y_max > y_min else max(abs(y_min) * 0.1, 1e-9)
    return y_min - pad, y_max + pad


def _x_scale(x_range_s: float) -> tuple[float, str]:
    if x_range_s < 1e-9:
        return 1e12, "ps"
    if x_range_s < 1e-6:
        return 1e9,  "ns"
    if x_range_s < 1e-3:
        return 1e6,  "µs"
    return 1e3, "ms"


_TIME_RE = _re.compile(
    r'^\s*([-+]?\d*\.?\d+(?:[eE][-+]?\d+)?)\s*([a-zµ]*)\s*$',
    _re.IGNORECASE,
)
_TIME_SCALES = {
    'ps': 1e-12, 'ns': 1e-9, 'us': 1e-6, 'µs': 1e-6, 'ms': 1e-3, 's': 1.0,
}

def _parse_time(text: str, default_unit: str = 'ns') -> float | None:
    """Parse '5.3 ns', '0.5us', '100ps', or bare number (uses default_unit)."""
    m = _TIME_RE.match(text)
    if not m:
        return None
    val   = float(m.group(1))
    unit  = m.group(2).lower() or default_unit.lower()
    scale = _TIME_SCALES.get(unit)
    return val * scale if scale is not None else None


EDGE_TRIGGER = 0.20   # reload when view reaches within 20% of buffer edge



class AnalogSubplotWidget(QWidget):
    x_ticks_fn = None       # (lo_s, hi_s) -> [(time in s, label)] or None: ticks shared with another pane

    # Emitted after any pan/zoom when not syncing — carries new x view bounds.
    x_range_changed = Signal(float, float)
    # Emitted when user drops a marker in M-mode.
    marker_dropped  = Signal(float)
    # Emitted when user requests deleting this entire subplot.
    delete_self_rq  = Signal()
    # Emitted on Shift+double-click in label panel — viewer hides this subplot.
    hide_self_requested = Signal()
    # Emitted on double-click in label panel — viewer toggles expand/collapse.
    expand_requested = Signal(object)
    # Emitted when the mouse cursor moves over the plot area (float seconds)
    # or leaves the widget (None).  Viewer connects siblings for a shared crosshair.
    cursor_moved = Signal(object)   # float | None
    # Emitted when a wave is deleted, carrying its raw_trace_name (or '').
    wave_deleted = Signal(str)
    wave_restored = Signal(str)   # emitted for each wave an undo/redo brings back
    # Emitted when the user drags the label panel divider; carries new width in px.
    label_width_changed = Signal(int)
    # Emitted while dragging a measurement line; carries (x1, y1, x2, y2) in data coords.
    measurement_updated = Signal(float, float, float, float)
    # Carries (cancel_flag, results, buf_lo, buf_hi) from the buffer-reload
    # worker thread back to the GUI thread (queued: emitted off-thread).
    _buffer_reloaded = Signal(object)
    # Emitted when the user presses Esc while in measurement mode.
    exit_measurement_rq = Signal()
    # Emitted when "Copy selected to new subplot" is chosen; carries list of wave objects.
    copy_selected_rq = Signal(list)

    def __init__(self, waves: list[AnalogWaveRow], parent=None, per_s: float = 1e-9):
        super().__init__(parent)
        self._buffer_reloaded.connect(self._on_buffer_reloaded)
        self.analog_waves = waves
        self.per_s = per_s
        self.setMinimumHeight(180)
        self.setMouseTracking(True)
        self.setFocusPolicy(Qt.StrongFocus)
        self.setAcceptDrops(True)

        self._bufs: list[tuple[np.ndarray, np.ndarray]] = []
        self._ready = False

        self.buf_x_lo:  float = 0.0
        self.buf_x_hi:  float = 0.0
        self.data_x_lo: float = 0.0
        self.data_x_hi: float = 0.0
        self.view_x_lo: float = 0.0
        self.view_x_hi: float = 0.0
        self.view_y_lo: float = 0.0
        self.view_y_hi: float = 0.0

        self._pan_last_x: float | None = None
        self._pan_last_y: float | None = None
        self.current_action_key: str | None = None
        self._zoom_start_px: QPoint | None = None
        self._zoom_end_px:   QPoint | None = None

        self._loading          = False
        self._closing          = False
        self._cancel_flag: list[bool] | None   = None
        self._bg_thread:   threading.Thread | None = None
        self._refit_y_pending: bool = False
        # Visible span the current buffers were decimated for (0: not yet);
        # a 2x zoom away from it reloads them (_check_buffer_edge).
        self._buf_span: float = 0.0
        # Rendered waveform layer, reused while nothing it depends on changes
        # (cursor moves only repaint the cursor): (key, QImage).
        self._wave_layer: tuple | None = None

        self._initial_view_span: float = 0.0
        self._initial_x_lo:      float = 0.0
        self._initial_x_hi:      float = 0.0
        self._initial_y_lo:      float = 0.0
        self._initial_y_hi:      float = 1.0
        self._last_click_x:      float | None = None
        self._view_history:      list[tuple[float, float, float, float]] = []

        # x-sync guard: set_x_range sets this True to suppress re-emission
        self._syncing: bool = False

        # markers: list of x-axis time values (seconds)
        self._markers: list[float] = []
        # y-value of the closest wave at each marker's click point (None when synced)
        self._marker_y_vals: list[float | None] = []
        self._pending_marker_y:   float | None = None
        self._pending_marker_idx: int   | None = None

        # shared cursor line position (None = not visible)
        self._cursor_time_s: float | None = None

        # label panel width (px) — user-draggable, capped at 25% in resizeEvent
        self._label_panel_w: int = LABEL_PANEL_WIDTH
        self._label_resize_active: bool = False

        # measurement mode state
        self._in_measurement_mode: bool = False
        self._meas_p1: tuple[float, float] | None = None
        self._meas_p2: tuple[float, float] | None = None
        self._meas_dragging: bool = False

        # wave drag-reorder state
        self._drag_wave_src: int | None = None
        self._drag_wave_dst: int | None = None

        # label highlight state (shared SelectionModel -- SimLib/lib/wave_selection.py)
        self._selection = SelectionModel()
        self._label_press_idx: int | None = None

        # undo/redo for delete/reorder only -- this widget is view-only, so
        # there's no wave-value editing to protect, just accidental deletes
        # and reorders of what's currently plotted.
        self._undo_stack = UndoStack(self._snapshot, self._restore_snapshot)

        self._print_mode: bool = False

        self._label_v_scroll_px: int = 0
        self._label_v_sb = QScrollBar(Qt.Vertical, self)
        self._label_v_sb.hide()
        self._label_v_sb.setStyleSheet("""
            QScrollBar:vertical { background: #0d1117; width: 10px; margin: 0; }
            QScrollBar::handle:vertical { background: #344454; min-height: 20px;
                                          border-radius: 3px; }
            QScrollBar::handle:vertical:hover { background: #4a6578; }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }
        """)
        self._label_v_sb.valueChanged.connect(self._on_label_v_scroll)

        # Per-widget shortcuts so Ctrl+F/B/0 target the focused subplot
        # without conflicting with the hint-only menu actions in the viewer.
        for _key, _slot in (("Ctrl+F", self._zoom_to_initial),
                             ("Ctrl+B", self._zoom_back),
                             ("Ctrl+0", self.pan_to_start),
                             ("Ctrl+G", self._goto_dialog),
                             ("Ctrl+N", self._zoom_normalize),
                             ("Ctrl+Up", self.move_selection_up),
                             ("Ctrl+Down", self.move_selection_down),
                             ("Ctrl+Z", self.undo),
                             ("Ctrl+Y", self.redo)):
            _sc = QShortcut(QKeySequence(_key), self)
            _sc.setContext(Qt.WidgetShortcut)
            _sc.activated.connect(_slot)

        _REFINER.register(self)
        self._load_buffers()

    # ------------------------------------------------------------------
    # data

    @staticmethod
    def _y_fit_from_bufs(bufs) -> tuple[float, float] | None:
        """Auto-fit (y_lo, y_hi) spanning every valid buffer's data, padded
        by Y_PAD_FRAC. Returns None if no buffer has data."""
        valid = [(x, y) for x, y in bufs if len(x) > 0]
        if not valid:
            return None
        y_min = min(float(y.min()) for _, y in valid)
        y_max = max(float(y.max()) for _, y in valid)
        if y_max == y_min:
            # Flat/zero signal — ensure non-zero span so ypx() never divides by zero.
            y_pad = max(abs(y_min) * 0.1, 1e-9)
        else:
            y_pad = (y_max - y_min) * Y_PAD_FRAC
        return y_min - y_pad, y_max + y_pad

    # ------------------------------------------------------------------
    # decimated buffers (lib/wave_decimate.py; plan vectorized-marinating-snail.md)
    #
    # A pipeline with window(t_lo, t_hi, buckets) (SpiceRawPipeline) gets a
    # buffer of one visible span on each side of the view, decimated to
    # BUCKETS buckets per visible span, so the visible part is drawn with at
    # most 2*BUCKETS points.  Other pipelines (AnalogDataPipeline) keep the
    # older index-based generate_buffer path.

    def _windowed(self) -> bool:
        return bool(self.analog_waves) and all(
            hasattr(w.pipeline, 'window') for w in self.analog_waves)

    def _buffer_window(self) -> tuple[float, float]:
        span = self.view_x_hi - self.view_x_lo
        return self.view_x_lo - span, self.view_x_hi + span

    @staticmethod
    def _fetch(waves, lo: float, hi: float) -> list[tuple[np.ndarray, np.ndarray]]:
        out = []
        for w in waves:
            x, y = w.pipeline.window(lo, hi, 3 * BUCKETS) if w.valid else ([], [])
            out.append((x, y) if len(x) else (np.array([]), np.array([])))
        return out

    def _set_buf_extent(self, lo: float, hi: float, span: float):
        self.buf_x_lo = max(lo, self.data_x_lo)
        self.buf_x_hi = min(hi, self.data_x_hi)
        self._buf_span = span

    def _refetch_around_view(self):
        """Synchronously re-decimate every buffer around the current view."""
        if not self._windowed():
            return
        lo, hi = self._buffer_window()
        self._bufs = self._fetch(self.analog_waves, lo, hi)
        self._set_buf_extent(lo, hi, self.view_x_hi - self.view_x_lo)

    def buffer_for(self, wave) -> tuple[np.ndarray, np.ndarray]:
        """A buffer for a wave added to this subplot, matching the others."""
        if hasattr(wave.pipeline, 'window') and self._buf_span > 0:
            lo, hi = self._buffer_window()
            return self._fetch([wave], lo, hi)[0]
        x, y, ok = wave.pipeline.generate_buffer(0, VISIBLE_PERIODS * PTS_PER_PERIOD)
        return (x, y) if ok else (np.array([]), np.array([]))

    def _value_at(self, idx: int, t: float) -> float:
        """Value of wave idx at time t: full data when the pipeline has it,
        else interpolated on its buffer."""
        wave = self.analog_waves[idx]
        if hasattr(wave.pipeline, 'value_at') and wave.valid:
            return wave.pipeline.value_at(t)
        # whole sampled array (AnalogDataPipeline): the sample in force at t,
        # exact for a stepped bus (no median decimation, no interpolation)
        data = getattr(wave.pipeline, 'data', None) if wave.valid else None
        step = getattr(wave.pipeline, 'sample_step', None)
        if data is not None and len(data) and step:
            i = int(math.floor(t / step + 1e-6))
            return float(data[max(0, min(len(data) - 1, i))])
        x_buf, y_buf = self._bufs[idx]
        return _interp_y(x_buf, y_buf, t)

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
        # Full simulation extent — may reach beyond the initial buffer window.
        # _clamp_view uses these so the user can pan/jump all the way to t_end.
        self.data_x_lo = min(
            float(getattr(w.pipeline, 'data_t_lo', self.buf_x_lo))
            for w in self.analog_waves if w.valid
        )
        self.data_x_hi = max(
            float(getattr(w.pipeline, 'data_t_hi', self.buf_x_hi))
            for w in self.analog_waves if w.valid
        )
        total_span = self.data_x_hi - self.data_x_lo
        initial_span = min(total_span, 20.0 * self.per_s) if self.per_s > 0 else total_span
        self.view_x_lo = self.buf_x_lo
        self.view_x_hi = min(self.buf_x_lo + initial_span, self.data_x_hi)
        self.view_y_lo, self.view_y_hi = (_y_fit_full_data(self.analog_waves)
                                          or self._y_fit_from_bufs(self._bufs))
        self._initial_view_span = self.view_x_hi - self.view_x_lo
        self._initial_x_lo = self.view_x_lo
        self._initial_x_hi = self.view_x_hi
        self._initial_y_lo = self.view_y_lo
        self._initial_y_hi = self.view_y_hi
        self._refetch_around_view()

    def _on_label_v_scroll(self, value: int):
        self._label_v_scroll_px = value
        self.update()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        max_w = max(80, int(self.width() * 0.25))
        if self._label_panel_w > max_w:
            self._label_panel_w = max_w
            self.update()

    def _push_view(self):
        self._view_history.append(
            (self.view_x_lo, self.view_x_hi, self.view_y_lo, self.view_y_hi)
        )
        if len(self._view_history) > 50:
            self._view_history.pop(0)

    def _px_to_data_x(self, px: float) -> float:
        plot_w = self.width() - self._label_panel_w - RIGHT_MARGIN
        if plot_w <= 0:
            return self.view_x_lo
        frac = (px - self._label_panel_w) / plot_w
        return self.view_x_lo + frac * (self.view_x_hi - self.view_x_lo)

    def _px_to_data_y(self, py: float) -> float:
        plot_t = TOP_MARGIN
        plot_b = self.height() - BOTTOM_MARGIN
        plot_h = plot_b - plot_t
        if plot_h <= 0:
            return self.view_y_lo
        frac = (plot_b - py) / plot_h
        return self.view_y_lo + frac * (self.view_y_hi - self.view_y_lo)

    def _snap_y(self, x_data: float, y_data: float) -> tuple[float, float]:
        """Return (x_data, y) where y is the interpolated value of the wave
        whose value at x_data is closest to y_data."""
        best_y = y_data
        best_dist = float('inf')
        for idx, (buf_x, buf_y) in enumerate(self._bufs):
            if len(buf_x) < 2:
                continue
            y_interp = self._value_at(idx, x_data)
            dist = abs(y_interp - y_data)
            if dist < best_dist:
                best_dist = dist
                best_y = y_interp
        return x_data, best_y

    def stop_loading(self):
        """Cancel any in-flight buffer reload.
        Call before the widget (or its parent window) is destroyed."""
        self._closing = True   # block _on_buffer_ready from starting a new reload
        if self._cancel_flag is not None:
            self._cancel_flag[0] = True
        self._loading     = False
        self._cancel_flag = None
        self._bg_thread   = None

    def _reload_bufs_only(self):
        """Refresh buffer data from updated wave.pipeline objects without resetting view state.

        Call after replacing wave.pipeline references in-place (e.g. when a new
        .raw file arrives from a re-run).  Preserves zoom, pan, highlights, copy
        subplots, and everything else the user has set up -- except the Y range
        is re-fit from the fresh data if it's still at its untouched initial
        auto-fit (i.e. the user hasn't manually Y-zoomed this subplot), since a
        re-run's data can have a very different amplitude than whatever a
        previous run happened to have (e.g. a differently-scaled signal, or a
        subplot that was near-flat at t=0 of an earlier run) -- otherwise the
        stale range from before would silently clip the new waveforms and its
        tick labels would all round to the same near-zero value.
        """
        n_visible = VISIBLE_PERIODS * PTS_PER_PERIOD
        bufs = []
        for wave in self.analog_waves:
            x, y, ok = wave.pipeline.generate_buffer(0, n_visible)
            bufs.append((x, y) if ok else (np.array([]), np.array([])))
        self._bufs = bufs
        # Update data and buffer extents so edge-trigger / clamping stay correct.
        valid_waves = [w for w in self.analog_waves if getattr(w, 'valid', False)]
        if valid_waves:
            self.data_x_lo = min(
                float(getattr(w.pipeline, 'data_t_lo', self.buf_x_lo)) for w in valid_waves
            )
            self.data_x_hi = max(
                float(getattr(w.pipeline, 'data_t_hi', self.buf_x_hi)) for w in valid_waves
            )
        for x, _ in bufs:
            if len(x) > 0:
                self.buf_x_lo = float(x[0])
                self.buf_x_hi = float(x[-1])
                break

        at_initial_y = (self.view_y_lo == self._initial_y_lo
                         and self.view_y_hi == self._initial_y_hi)
        if at_initial_y:
            fit = self._y_fit_from_bufs(bufs)
            if fit is not None:
                self.view_y_lo, self.view_y_hi = fit
                self._initial_y_lo, self._initial_y_hi = fit

        self._refetch_around_view()
        self._clamp_view()
        self._check_buffer_edge()
        self.update()

    def set_measurement_mode(self, enabled: bool):
        self._in_measurement_mode = enabled
        if enabled:
            self._pan_last_x = None
            self._pan_last_y = None
            self._zoom_start_px = None
            self._zoom_end_px   = None
            self.setCursor(Qt.CrossCursor)
        else:
            self._meas_p1 = None
            self._meas_p2 = None
            self._meas_dragging = False
            self.unsetCursor()
        self.update()

    def _check_buffer_edge(self):
        if not self._ready or self._loading:
            return
        buf_span = self.buf_x_hi - self.buf_x_lo
        if buf_span <= 0:
            return
        # Only reload if there is actually data outside the current buffer on that side.
        # Without the data-boundary guard, near_left is always True when view_x_lo ==
        # buf_x_lo == data_x_lo (t=0), which spawns a worker for every subplot on every
        # _enforce_x_sync call and causes a thread storm that starves the main thread.
        near_right = (self.view_x_hi > self.buf_x_lo + (1.0 - EDGE_TRIGGER) * buf_span
                      and self.buf_x_hi < self.data_x_hi - 0.001 * buf_span)
        # (the buffer lacks data, wherever the view ends: a view past the end of the run is usual;
        # 0.001: generate_buffer's last points can be 2 of its 4000 short)
        # Reload only when the buffer itself sits past the data start; if
        # buf_x_lo == data_x_lo the buffer already covers t=0 and there is
        # nothing to reload.  Using view_x_lo > data_x_lo was too strict —
        # it prevented the reload when pan_to_start jumped the view to t=0
        # while the buffer had been shifted right by a previous pan.
        near_left  = (self.view_x_lo < self.buf_x_lo + EDGE_TRIGGER * buf_span
                      and self.buf_x_lo > self.data_x_lo)
        # Decimated buffers are made for one visible span: zooming 2x in
        # (real samples wanted again) or out (too many points) reloads them.
        view_span = self.view_x_hi - self.view_x_lo
        rezoom = (self._buf_span > 0 and self._windowed()
                  and (view_span > 2.0 * self._buf_span
                       or view_span < 0.5 * self._buf_span))
        if near_right or near_left or rezoom:
            self._trigger_buffer_reload()

    def _trigger_buffer_reload(self):
        sample_step  = self.analog_waves[0].pipeline.sample_step
        view_center  = (self.view_x_lo + self.view_x_hi) / 2.0
        view_span    = max(self.view_x_hi - self.view_x_lo, sample_step)
        n_visible    = max(1, int(view_span / sample_step))
        start_t      = view_center - view_span * BUFFER_MULTIPLIER / 2.0
        start_sample = max(0, int(start_t / sample_step))
        # Decimated buffers are placed by time (np.searchsorted), not by the
        # mean step, which misplaces them with ngspice's adaptive steps.
        windowed = self._windowed()
        win_lo, win_hi = self._buffer_window()
        if windowed:
            self._buf_span = self.view_x_hi - self.view_x_lo

        self._loading = True
        # Cancel any previous reload so its result is silently dropped.
        if self._cancel_flag is not None:
            self._cancel_flag[0] = True
        cancel = [False]
        self._cancel_flag = cancel

        waves = self.analog_waves
        sp    = self   # local ref captured by closure

        def _run():
            if windowed:
                results = sp._fetch(waves, win_lo, win_hi)
                if cancel[0]:
                    return
                try:
                    sp._buffer_reloaded.emit((cancel, results, win_lo, win_hi))
                except RuntimeError:
                    pass
                return
            results = []
            buf_lo = buf_hi = 0.0
            for wave in waves:
                if cancel[0]:
                    return
                x, y, ok = wave.pipeline.generate_buffer(start_sample, n_visible)
                if ok:
                    results.append((x, y))
                    if buf_lo == buf_hi == 0.0:
                        buf_lo, buf_hi = float(x[0]), float(x[-1])
                else:
                    results.append(None)
            if cancel[0]:
                return
            # A signal, not QTimer.singleShot: a timer created in this plain
            # Python thread has no event loop to fire in, so the result was
            # silently dropped and _loading stayed True for good -- the view
            # was stuck on the first BUFFER_MULTIPLIER*n_visible samples
            # (about 3.2 ns of a 0.1 ps-step run), however far you panned.
            try:
                sp._buffer_reloaded.emit((cancel, results, buf_lo, buf_hi))
            except RuntimeError:
                pass  # widget deleted before delivery

        self._bg_thread = threading.Thread(target=_run, daemon=True)
        self._bg_thread.start()

    def _on_buffer_reloaded(self, payload):
        cancel, results, buf_lo, buf_hi = payload
        if cancel[0]:
            return          # superseded by a newer reload, which will clear _loading
        if not any(r is not None for r in results):
            self._loading = False
            return
        self._on_buffer_ready(results, buf_lo, buf_hi)

    def _on_buffer_ready(self, results, buf_lo: float, buf_hi: float):
        if self._closing:
            return
        self._bufs    = [r if r is not None else (np.array([]), np.array([]))
                         for r in results]
        self._ready   = True
        if self._windowed():
            self.buf_x_lo = max(buf_lo, self.data_x_lo)
            self.buf_x_hi = min(buf_hi, self.data_x_hi)
        else:
            self.buf_x_lo = buf_lo
            self.buf_x_hi = buf_hi
        self._loading = False
        self._clamp_view()
        if self._refit_y_pending:
            self._fit_y_to_x_range(self.view_x_lo, self.view_x_hi)
            self._refit_y_pending = False
        self._check_buffer_edge()
        self.update()

    # ------------------------------------------------------------------
    # x-sync interface

    def _emit_x_range(self):
        if not self._syncing:
            self.x_range_changed.emit(self.view_x_lo, self.view_x_hi)

    def set_x_range(self, lo: float, hi: float):
        """Programmatically set the x view range (called by WaveformViewer for sync)."""
        self._syncing = True
        self.view_x_lo = lo
        self.view_x_hi = hi
        # Do NOT clamp here: if the target is beyond the current buffer (e.g. after
        # Ctrl+G jumps to a new time), _clamp_view would snap the view back and leave
        # this subplot desynchronised.  _check_buffer_edge triggers a reload at the
        # new position, and _on_buffer_ready clamps once the data has arrived.
        self._check_buffer_edge()
        self.update()
        self._syncing = False

    # ------------------------------------------------------------------
    # marker interface

    def set_markers(self, markers: list[float]):
        new_len = len(markers)
        # Grow or shrink parallel y-val list to match.
        while len(self._marker_y_vals) < new_len:
            self._marker_y_vals.append(None)
        del self._marker_y_vals[new_len:]
        # Apply the y-val captured at the most recent local click.
        if (self._pending_marker_y is not None
                and self._pending_marker_idx is not None
                and 0 <= self._pending_marker_idx < new_len):
            self._marker_y_vals[self._pending_marker_idx] = self._pending_marker_y
        self._pending_marker_y   = None
        self._pending_marker_idx = None
        self._markers = list(markers)
        self.update()

    def delete_last_marker(self):
        if self._markers:
            self._markers.pop()
            if self._marker_y_vals:
                self._marker_y_vals.pop()
            self.update()

    # ------------------------------------------------------------------
    # wave management

    def delete_wave(self, index: int):
        if 0 <= index < len(self.analog_waves):
            self._push_undo()
            self._delete_wave_no_undo(index)

    def _delete_wave_no_undo(self, index: int):
        label = self.analog_waves[index].label_text
        self.analog_waves.pop(index)
        if index < len(self._bufs):
            self._bufs.pop(index)
        self._selection.remap_on_delete(index)
        self.wave_deleted.emit(label)
        self.update()

    def delete_selected(self):
        """Delete every currently highlighted (multi-selected) wave. Pushes
        exactly one undo entry for the whole selection, not one per wave --
        delete_wave() pushes its own, so the loop here uses the no-undo
        primitive directly."""
        sel = sorted(self._selection.selected, reverse=True)
        if not sel:
            return
        self._push_undo()
        for idx in sel:
            self._delete_wave_no_undo(idx)

    def move_selection_up(self):
        """Keyboard-driven reorder (Ctrl+Up), alongside the existing
        drag-to-reorder -- both coexist as alternative interaction modes."""
        indices = sorted(self._selection.selected)
        if not indices or indices[0] == 0:
            return
        self._push_undo()
        bufs_in_sync = len(self._bufs) == len(self.analog_waves)
        move_block_up(self.analog_waves, indices)
        if bufs_in_sync:
            move_block_up(self._bufs, indices)
        self._selection.shift_indices(-1)
        self.update()

    def move_selection_down(self):
        """Keyboard-driven reorder (Ctrl+Down); see move_selection_up."""
        indices = sorted(self._selection.selected)
        if not indices or indices[-1] >= len(self.analog_waves) - 1:
            return
        self._push_undo()
        bufs_in_sync = len(self._bufs) == len(self.analog_waves)
        move_block_down(self.analog_waves, indices)
        if bufs_in_sync:
            move_block_down(self._bufs, indices)
        self._selection.shift_indices(1)
        self.update()

    # ------------------------------------------------------------------ undo/redo

    def _snapshot(self):
        """Shallow copies only: delete/move never mutate a wave or its data
        buffer in place, they only add/remove/reorder list entries -- so
        there's no need for wave_undo.py-style deepcopy here (which exists
        because the *editors* genuinely mutate segment values in place).
        A deepcopy would also be needlessly expensive: self._bufs holds
        full numpy sample arrays, potentially large."""
        return (list(self.analog_waves), list(self._bufs))

    def _restore_snapshot(self, snap):
        old_labels = [w.label_text for w in self.analog_waves]
        waves, bufs = snap
        self.analog_waves = list(waves)
        self._bufs = list(bufs)
        # Selection here is index-based (unlike the digital canvases' object-
        # identity selection), so stale indices from before a restore could
        # silently point at the *wrong* wave rather than just being harmlessly
        # orphaned -- must clear rather than try to remap.
        self._selection.clear()
        new_labels = set(w.label_text for w in self.analog_waves)
        for label in old_labels:
            if label not in new_labels:
                self.wave_deleted.emit(label)
        old_label_set = set(old_labels)
        for w in self.analog_waves:
            if w.label_text not in old_label_set:
                self.wave_restored.emit(w.label_text)
        self.update()

    def _push_undo(self):
        self._undo_stack.push()

    def undo(self):
        self._undo_stack.undo()

    def redo(self):
        self._undo_stack.redo()

    def _toggle_highlight(self, idx: int, shift: bool, ctrl: bool = False):
        self._selection.toggle(idx, shift, ctrl)

    # ------------------------------------------------------------------
    # interaction

    def wheelEvent(self, event: QWheelEvent):
        # Scrolling abandons any pending label-click state.  Without this,
        # a double-click expand (which can lose the mouseRelease) leaves
        # _label_press_idx set; the next Ctrl+move then starts a blocking QDrag.
        self._label_press_idx = None
        self._drag_wave_src   = None
        self._drag_wave_dst   = None
        mods = event.modifiers()

        # Ctrl+Alt+scroll: pure y-zoom, no x change.
        # On Linux with Alt held, many WMs redirect vertical scroll to
        # angleDelta().x() with inverted sign — check both axes.
        if (mods & Qt.ControlModifier) and (mods & Qt.AltModifier):
            event.accept()
            plot_b = self.height() - BOTTOM_MARGIN
            plot_h = plot_b - TOP_MARGIN
            if plot_h <= 0:
                return
            dy = event.angleDelta().y()
            dx = event.angleDelta().x()
            delta = dy if dy != 0 else -dx   # -dx: horizontal has inverted convention
            factor = 0.8 if delta > 0 else 1.25
            self._push_view()
            cursor_py  = float(event.position().y())
            frac_y     = max(0.0, min(1.0, (plot_b - cursor_py) / plot_h))
            v_cursor   = self.view_y_lo + frac_y * (self.view_y_hi - self.view_y_lo)
            new_y_h    = (self.view_y_hi - self.view_y_lo) * factor
            self.view_y_lo = v_cursor - frac_y * new_y_h
            self.view_y_hi = v_cursor + (1.0 - frac_y) * new_y_h
            self.update()
            return

        if not (mods & Qt.ControlModifier):
            # Wheel in the label panel without Ctrl → scroll the label list vertically.
            if (float(event.position().x()) < self._label_panel_w
                    and self._label_v_sb.isVisible()):
                dy = event.angleDelta().y()
                notches = dy // 120 if abs(dy) >= 120 else (1 if dy > 0 else -1)
                self._label_v_sb.setValue(self._label_v_scroll_px - notches * 16)
                event.accept()
                return
            event.ignore()
            return
        event.accept()

        shift  = bool(mods & Qt.ShiftModifier)
        lp     = self._label_panel_w
        plot_w = self.width() - lp - RIGHT_MARGIN
        plot_b = self.height() - BOTTOM_MARGIN
        plot_h = plot_b - TOP_MARGIN
        if plot_w <= 0 or plot_h <= 0:
            return

        factor = 0.8 if event.angleDelta().y() > 0 else 1.25

        self._push_view()
        cursor_px  = float(event.position().x())
        frac_x     = max(0.0, min(1.0, (cursor_px - lp) / plot_w))
        t_cursor   = self.view_x_lo + frac_x * (self.view_x_hi - self.view_x_lo)
        new_x_w    = (self.view_x_hi - self.view_x_lo) * factor
        self.view_x_lo = t_cursor - frac_x * new_x_w
        self.view_x_hi = self.view_x_lo + new_x_w
        self._clamp_view()
        self._check_buffer_edge()

        if shift:
            cursor_py  = float(event.position().y())
            frac_y     = max(0.0, min(1.0, (plot_b - cursor_py) / plot_h))
            v_cursor   = self.view_y_lo + frac_y * (self.view_y_hi - self.view_y_lo)
            new_y_h    = (self.view_y_hi - self.view_y_lo) * factor
            self.view_y_lo = v_cursor - frac_y * new_y_h
            self.view_y_hi = v_cursor + (1.0 - frac_y) * new_y_h

        self.update()
        self._emit_x_range()

    def mousePressEvent(self, event: QMouseEvent):
        px = float(event.position().x())
        if event.button() == Qt.LeftButton and abs(px - self._label_panel_w) <= 6:
            self._label_resize_active = True
            self.setCursor(Qt.SizeHorCursor)
            event.accept()
            return
        # Measurement mode: left-drag draws measurement line instead of panning
        if self._in_measurement_mode and event.button() == Qt.LeftButton:
            if px >= self._label_panel_w:
                py = float(event.position().y())
                self._meas_p1 = (self._px_to_data_x(px), self._px_to_data_y(py))
                self._meas_p2 = None
                self._meas_dragging = True
                self.setFocus(Qt.MouseFocusReason)
            event.accept()
            return
        if event.button() == Qt.LeftButton:
            self.setFocus(Qt.MouseFocusReason)
            click_x = self._px_to_data_x(px)
            self._last_click_x = click_x

            if self.current_action_key == 'm':
                # drop a marker at this x position
                py = float(event.position().y())
                _, y_snapped = self._snap_y(click_x, self._px_to_data_y(py))
                self._pending_marker_y   = y_snapped
                self._pending_marker_idx = len(self._markers)  # index before append
                self._markers.append(click_x)
                self.marker_dropped.emit(click_x)
                self.current_action_key = None
                self.unsetCursor()
                self.update()
            elif self.current_action_key == 'z':
                self._zoom_start_px = event.position().toPoint()
                self._zoom_end_px   = event.position().toPoint()
            else:
                py = float(event.position().y())
                if px < self._label_panel_w - 6:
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
                self._pan_last_x = float(event.position().x())
                self._pan_last_y = float(event.position().y())
                self.setCursor(Qt.ClosedHandCursor)

    def mouseMoveEvent(self, event: QMouseEvent):
        px = float(event.position().x())

        # Label panel resize drag — highest priority, bypass everything else
        if self._label_resize_active:
            new_w = max(80, min(int(px), int(self.width() * 0.25)))
            if new_w != self._label_panel_w:
                self._label_panel_w = new_w
                self.label_width_changed.emit(new_w)
            if self._cursor_time_s is not None:
                self._cursor_time_s = None
                self.cursor_moved.emit(None)
            self.update()
            return

        # Ctrl+drag on a label → cross-subplot copy (starts QDrag, blocks until drop)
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

        # Measurement drag — update p2, emit live readout
        if self._in_measurement_mode and self._meas_dragging:
            py = float(event.position().y())
            self._meas_p2 = (self._px_to_data_x(px), self._px_to_data_y(py))
            if self._meas_p1 is not None:
                self.measurement_updated.emit(
                    self._meas_p1[0], self._meas_p1[1],
                    self._meas_p2[0], self._meas_p2[1],
                )
            self.update()
            return

        # Cursor feedback near the resize divider
        if self._pan_last_x is None and self._zoom_start_px is None and self.current_action_key is None:
            if abs(px - self._label_panel_w) <= 6:
                self.setCursor(Qt.SizeHorCursor)
            elif self.cursor().shape() == Qt.SizeHorCursor:
                self.unsetCursor()

        # Update shared cursor line and broadcast position to sibling subplots.
        new_t = self._px_to_data_x(px) if px > self._label_panel_w else None
        self._cursor_time_s = new_t
        self.cursor_moved.emit(new_t)

        if self._zoom_start_px is not None:
            self._zoom_end_px = event.position().toPoint()
            self.update()
            return
        if self._pan_last_x is not None:
            dx = float(event.position().x()) - self._pan_last_x
            dy = float(event.position().y()) - self._pan_last_y
            self._pan_last_x = float(event.position().x())
            self._pan_last_y = float(event.position().y())

            plot_w = self.width() - self._label_panel_w - RIGHT_MARGIN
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
            self._emit_x_range()
        else:
            self.update()

    def leaveEvent(self, event):
        if self._cursor_time_s is not None:
            self._cursor_time_s = None
            self.cursor_moved.emit(None)
            self.update()
        super().leaveEvent(event)

    def set_cursor_time(self, t_s):
        """Called by WaveformViewer to sync cursor from a sibling subplot."""
        self._cursor_time_s = t_s
        self.update()

    def set_label_width(self, w: int):
        """Called by WaveformViewer to sync label panel width from a sibling subplot."""
        self._label_panel_w = max(80, min(w, max(80, int(self.width() * 0.25))))
        self.update()

    def content_label_width(self) -> int:
        """Natural label-column width needed to fit this subplot's longest
        signal name and widest Y-axis tick label (drawn just left of the
        plot area) without the two overlapping. Unclamped -- the caller
        applies the 25%-of-window cap via set_label_width()."""
        name_font = QFont()
        name_font.setPointSize(10)
        name_fm = QFontMetrics(name_font)
        max_name_w = max(
            (name_fm.horizontalAdvance(w.label_text) for w in self.analog_waves),
            default=0,
        ) + 8

        tick_font = QFont()
        tick_font.setPointSize(9)
        tick_fm = QFontMetrics(tick_font)
        y_ticks = _nice_ticks(self.view_y_lo, self.view_y_hi)
        max_tick_w = max(
            (tick_fm.horizontalAdvance(_fmt_y(v, y_ticks)) for v in y_ticks),
            default=0,
        )
        return max_name_w + max_tick_w + 16

    def mouseReleaseEvent(self, event: QMouseEvent):
        if event.button() == Qt.LeftButton and self._label_resize_active:
            self._label_resize_active = False
            self.unsetCursor()
            event.accept()
            return
        if event.button() == Qt.LeftButton and self._in_measurement_mode and self._meas_dragging:
            self._meas_dragging = False
            px = float(event.position().x())
            py = float(event.position().y())
            self._meas_p2 = (self._px_to_data_x(px), self._px_to_data_y(py))
            if self._meas_p1 is not None:
                self.measurement_updated.emit(
                    self._meas_p1[0], self._meas_p1[1],
                    self._meas_p2[0], self._meas_p2[1],
                )
            self.update()
            event.accept()
            return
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
                self._selection.remap_on_move(src, dst)
            else:
                self._toggle_highlight(src, bool(event.modifiers() & Qt.ShiftModifier))
            self.update()
            event.accept()
            return
        if event.button() == Qt.LeftButton:
            if self._zoom_start_px is not None:
                self._apply_zoom_rect()
                self._zoom_start_px = None
                self._zoom_end_px   = None
                self.unsetCursor()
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
                if self.current_action_key != 'm':
                    self.unsetCursor()

    def mouseDoubleClickEvent(self, event):
        # The second press of a double-click sets _label_press_idx, but the
        # subsequent release may not arrive (layout changes after expand).  Clear
        # it here so the stale index cannot trigger a cross-drag via Ctrl+scroll.
        self._label_press_idx = None
        if float(event.position().x()) < self._label_panel_w:
            if bool(event.modifiers() & Qt.ShiftModifier):
                self.hide_self_requested.emit()
            else:
                self.expand_requested.emit(self)
        super().mouseDoubleClickEvent(event)

    def keyPressEvent(self, event):
        key = event.key()
        if key == Qt.Key_Z:
            self.current_action_key = 'z'
            self.setCursor(Qt.CrossCursor)
            event.accept()
            return
        if key == Qt.Key_M and not (event.modifiers() & Qt.ShiftModifier):
            self.current_action_key = 'm'
            self.setCursor(Qt.CrossCursor)
            event.accept()
            return
        if key == Qt.Key_Delete and self._selection.selected:
            self.delete_selected()
            event.accept()
            return
        if key == Qt.Key_Escape:
            if self._in_measurement_mode:
                self.exit_measurement_rq.emit()
            else:
                self.current_action_key = None
                self._drag_wave_src = None
                self._drag_wave_dst = None
                self.unsetCursor()
                self.update()
            event.accept()
            return
        super().keyPressEvent(event)

    # ------------------------------------------------------------------
    # cross-subplot copy drag (Ctrl+drag on wave label)

    def _start_cross_drag(self, wave_idx: int):
        import analog_subplot as _mod
        wave = self.analog_waves[wave_idx]
        _mod._cross_drag_wave = wave
        self._label_press_idx = None   # prevent spurious highlight toggle on release
        self.unsetCursor()

        # Build a small pixmap showing the wave label for visual feedback.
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
        _mod._cross_drag_wave = None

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
        # Don't duplicate onto the source subplot
        if any(wave is w for w in self.analog_waves):
            event.ignore()
            return
        self.analog_waves.append(copy.copy(wave))
        self._load_buffers()
        self.update()
        event.acceptProposedAction()

    # ------------------------------------------------------------------

    def keyReleaseEvent(self, event):
        if event.key() == Qt.Key_Z and self.current_action_key == 'z':
            self.current_action_key = None
            if self._zoom_start_px is None:
                self._zoom_end_px = None
                self.unsetCursor()
                self.update()
            event.accept()
            return
        super().keyReleaseEvent(event)

    def contextMenuEvent(self, event):
        pos = event.pos()
        menu = QMenu(self)
        menu.setStyleSheet("""
            QMenu            { background: #2d3748; color: #e2e8f0;
                               border: 1px solid #4a5568; }
            QMenu::item:selected { background: #4a5568; color: #ffffff; }
            QMenu::separator { height: 1px; background: #4a5568; margin: 2px 0; }
        """)

        if pos.x() < self._label_panel_w:
            # Label panel: list every wave so the user can delete any one of them.
            for i, wave in enumerate(self.analog_waves):
                act = menu.addAction(f'Delete signal: {wave.label_text}')
                act.triggered.connect(
                    lambda checked=False, _i=i: self.delete_wave(_i)
                )
            if self.analog_waves:
                menu.addSeparator()
            # Copy selected to a new subplot (non-destructive)
            sel = sorted(i for i in self._selection.selected if i < len(self.analog_waves))
            if sel:
                copy_act = menu.addAction(
                    f'Copy {len(sel)} selected signal{"s" if len(sel) != 1 else ""} to new subplot'
                )
                selected_waves = [copy.copy(self.analog_waves[i]) for i in sel]
                copy_act.triggered.connect(
                    lambda checked=False, _w=selected_waves: self.copy_selected_rq.emit(_w)
                )
                del_sel_act = menu.addAction(
                    f'Delete {len(sel)} selected signal{"s" if len(sel) != 1 else ""}'
                )
                del_sel_act.triggered.connect(self.delete_selected)
                move_up_act = menu.addAction('Move Up\tCtrl+Up')
                move_up_act.triggered.connect(self.move_selection_up)
                move_down_act = menu.addAction('Move Down\tCtrl+Down')
                move_down_act.triggered.connect(self.move_selection_down)
                menu.addSeparator()
            undo_act = menu.addAction('Undo\tCtrl+Z')
            undo_act.setEnabled(self._undo_stack.can_undo)
            undo_act.triggered.connect(self.undo)
            redo_act = menu.addAction('Redo\tCtrl+Y')
            redo_act.setEnabled(self._undo_stack.can_redo)
            redo_act.triggered.connect(self.redo)
            menu.addSeparator()
            del_graph = menu.addAction('Delete this graph')
            del_graph.triggered.connect(self.delete_self_rq.emit)
        else:
            # Plot area
            if self._markers:
                del_mk = menu.addAction('Delete last marker')
                del_mk.triggered.connect(self.delete_last_marker)
                menu.addSeparator()
            del_graph = menu.addAction('Delete this graph')
            del_graph.triggered.connect(self.delete_self_rq.emit)

        if not menu.isEmpty():
            menu.exec(event.globalPos())

    def _label_index_at(self, py: int) -> int | None:
        """Return the wave index whose label row the y-pixel falls in."""
        y_start = TOP_MARGIN + 14 - self._label_v_scroll_px
        idx = (py - y_start) // 16
        if 0 <= idx < len(self.analog_waves):
            return int(idx)
        return None

    def _apply_zoom_rect(self):
        p1, p2 = self._zoom_start_px, self._zoom_end_px
        plot_l = self._label_panel_w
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
        self._emit_x_range()

    def _fit_y_to_x_range(self, x_lo: float, x_hi: float):
        """Refit view_y_lo/hi to tightly contain all buffer data in [x_lo, x_hi].

        Falls back to the full buffer extent when no data falls in the window
        (e.g. the buffer hasn't been reloaded to cover the new x position yet).
        """
        y_min = float('inf')
        y_max = float('-inf')
        for buf_x, buf_y in self._bufs:
            if len(buf_x) < 2:
                continue
            mask = (buf_x >= x_lo) & (buf_x <= x_hi)
            subset = buf_y[mask] if mask.any() else buf_y
            if len(subset) == 0:
                continue
            y_min = min(y_min, float(subset.min()))
            y_max = max(y_max, float(subset.max()))
        if y_min == float('inf'):
            return
        if y_max == y_min:
            pad = max(abs(y_min) * 0.1, 1e-9)
        else:
            pad = (y_max - y_min) * Y_PAD_FRAC
        self.view_y_lo = y_min - pad
        self.view_y_hi = y_max + pad

    def _zoom_to_initial(self):
        """Restore initial x span centred on current position; refit y to visible data.
        If the span would extend past a data boundary, shift (don't shrink) to fit."""
        if self._initial_view_span <= 0:
            return
        self._push_view()
        center = (self.view_x_lo + self.view_x_hi) / 2.0
        half   = self._initial_view_span / 2.0
        lo, hi = center - half, center + half
        if lo < self.data_x_lo:
            lo, hi = self.data_x_lo, self.data_x_lo + self._initial_view_span
        if hi > self.data_x_hi:
            hi, lo = self.data_x_hi, self.data_x_hi - self._initial_view_span
        if lo < self.data_x_lo:
            lo = self.data_x_lo
        self.view_x_lo = lo
        self.view_x_hi = hi
        self._fit_y_to_x_range(lo, hi)
        self._refit_y_pending = True
        self._check_buffer_edge()
        self.update()
        self._emit_x_range()

    def _zoom_normalize(self):
        """Zoom to 2 periods centred on the current view; shift if needed to stay within data."""
        if self.per_s <= 0:
            return
        span = 2.0 * self.per_s
        data_span = self.data_x_hi - self.data_x_lo
        if span > data_span:
            span = data_span
        center = (self.view_x_lo + self.view_x_hi) / 2.0
        lo = center - span / 2.0
        hi = center + span / 2.0
        if lo < self.data_x_lo:
            lo, hi = self.data_x_lo, self.data_x_lo + span
        if hi > self.data_x_hi:
            hi = self.data_x_hi
            lo = max(self.data_x_lo, self.data_x_hi - span)
        self._push_view()
        self.view_x_lo = lo
        self.view_x_hi = hi
        self._fit_y_to_x_range(lo, hi)
        self._refit_y_pending = True
        self._check_buffer_edge()
        self.update()
        self._emit_x_range()

    def pan_to_start(self):
        """Go to the initial x window; refit y to the visible data."""
        self._push_view()
        self.view_x_lo = self._initial_x_lo
        self.view_x_hi = self._initial_x_hi
        self._fit_y_to_x_range(self._initial_x_lo, self._initial_x_hi)
        self._refit_y_pending = True
        self._check_buffer_edge()
        self.update()
        self._emit_x_range()

    def _goto_dialog(self):
        """Show an input dialog and pan so the entered time is centred in view."""
        from PySide6.QtWidgets import QInputDialog
        _, unit = _x_scale(self.view_x_hi - self.view_x_lo)
        dlg = QInputDialog(self)
        dlg.setWindowTitle('Go to time')
        dlg.setLabelText(f'Time ({unit}):')
        dlg.setStyleSheet("""
            QDialog   { background: #1e2733; }
            QLabel    { color: #e2e8f0; }
            QLineEdit { background: #2d3748; color: #e2e8f0;
                        border: 1px solid #4a5568; padding: 2px 4px; }
            QPushButton { background: #2d3748; color: #e2e8f0;
                          border: 1px solid #4a5568; padding: 4px 12px; }
            QPushButton:hover { background: #4a5568; }
        """)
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
        self._emit_x_range()

    def _zoom_back(self):
        if not self._view_history:
            return
        x_lo, x_hi, y_lo, y_hi = self._view_history.pop()
        self.view_x_lo, self.view_x_hi = x_lo, x_hi
        self.view_y_lo, self.view_y_hi = y_lo, y_hi
        self._clamp_view()
        self._check_buffer_edge()
        self.update()
        self._emit_x_range()

    def _clamp_view(self):
        """Clamp the view to the full simulation data range (not the buffer
        window) padded by ZOOM_OUT_MARGIN, so zooming out can go up to that
        much further beyond the data before snapping back. Clamping to the
        buffer would prevent panning/jumping past the loaded portion."""
        total_span = self.data_x_hi - self.data_x_lo
        pad = total_span * (ZOOM_OUT_MARGIN - 1.0) / 2.0
        lo, hi = self.data_x_lo - pad, self.data_x_hi + pad
        view_width = self.view_x_hi - self.view_x_lo
        if self.view_x_lo < lo:
            self.view_x_lo = lo
            self.view_x_hi = lo + view_width
        if self.view_x_hi > hi:
            self.view_x_hi = hi
            self.view_x_lo = hi - view_width
        if self.view_x_lo < lo:
            self.view_x_lo = lo

    # ------------------------------------------------------------------
    # drawing

    def _pal(self) -> dict:
        if self._print_mode:
            return {
                'bg':         QColor('#ffffff'),
                'grid':       QColor('#cccccc'),
                'frame':      QColor('#888888'),
                'text':       QColor('#000000'),
                'handle':     QColor('#aaaaaa'),
                'accent':     QColor('#b45309'),
                'span':       QColor('#1d4ed8'),
                'overlay_bg': QColor('#ffffff'),
                'info_bg':    QColor(220, 220, 220, 220),
                'meas':       QColor('#dc2626'),
                'sig':        PRINT_SIGNAL_COLORS,
            }
        return {
            'bg':         QColor('#11161c'),
            'grid':       QColor(45, 60, 72),
            'frame':      QColor('#344454'),
            'text':       QColor('#9fb3c8'),
            'handle':     QColor('#4a6578'),
            'accent':     QColor('#ffd166'),
            'span':       QColor('#74c0fc'),
            'overlay_bg': QColor('#11161c'),
            'info_bg':    QColor(0, 0, 0, 160),
            'meas':       QColor('#ef4444'),
            'sig':        SIGNAL_COLORS,
        }

    def _draw_waves(self, painter: QPainter, pal: dict, plot_l, plot_t, plot_w, plot_h,
                    x_lo: float, x_span: float, y_lo: float, y_span: float):
        """Draw every wave's visible part (at most 2*BUCKETS points of a
        decimated buffer).

        On screen the waves go into a layer image keyed by everything it
        depends on, reused while the key holds (cursor moves, hover).  A new
        layer is drawn with a THIN_PEN pen first (fast); _REFINER then draws the
        waves again with the WAVE_PEN pen on top of it, one wave per idle tick,
        visible subplots top to bottom.  Printing draws directly at full width.
        Plan: ~/.claude/plans/vectorized-marinating-snail.md (part 2).
        """
        sel = self._selection.selected
        key = (x_lo, x_span, y_lo, y_span, plot_l, plot_t, plot_w, plot_h,
               tuple((id(x), len(x), id(y)) for x, y in self._bufs),
               tuple(sorted(sel)), tuple(str(c) for c in pal['sig']),
               self._print_mode)
        direct = self._print_mode or not isinstance(painter.device(), (QWidget, QImage))
        layer = self._wave_layer
        if not direct and layer is not None and layer['key'] == key:
            painter.drawImage(QPointF(plot_l, plot_t), layer['img'])
            if layer['pending']:
                _REFINER.schedule()
            return
        if direct:
            target, ox, oy = painter, plot_l, plot_t
        else:
            dpr = painter.device().devicePixelRatioF()
            img = QImage(max(1, int(plot_w * dpr)), max(1, int(plot_h * dpr)),
                         QImage.Format_ARGB32_Premultiplied)
            img.setDevicePixelRatio(dpr)
            img.fill(Qt.transparent)
            target, ox, oy = QPainter(img), 0.0, 0.0
        x_hi = x_lo + x_span
        polys: dict[int, tuple[QPolygonF, QColor]] = {}
        for idx, (x_buf, y_buf) in enumerate(self._bufs):
            if len(x_buf) == 0:
                continue
            # visible slice, one sample beyond each edge
            i0 = max(int(np.searchsorted(x_buf, x_lo)) - 1, 0)
            i1 = min(int(np.searchsorted(x_buf, x_hi, side='right')) + 1, len(x_buf))
            if i1 - i0 < 1:
                continue
            x_px = ox + (x_buf[i0:i1] - x_lo) / x_span * plot_w
            y_px = oy + plot_h - (y_buf[i0:i1] - y_lo) / y_span * plot_h
            # Strip any remaining non-finite coords before Qt/Mesa sees them.
            mask = np.isfinite(x_px) & np.isfinite(y_px)
            if not mask.all():
                x_px = x_px[mask]
                y_px = y_px[mask]
            if len(x_px) == 0:
                continue
            poly = QPolygonF([QPointF(a, b) for a, b in zip(x_px.tolist(), y_px.tolist())])
            color = QColor(pal['sig'][idx % len(pal['sig'])])
            if idx in sel:
                lw = SELECTED_PEN
            else:
                lw = WAVE_PEN if direct else THIN_PEN
                polys[idx] = (poly, color)
            target.setPen(QPen(color, lw))
            target.drawPolyline(poly)
        if not direct:
            target.end()
            # pending pieces (wave index, first point, end), waves in label order;
            # neighbouring pieces share a point so the line has no gaps
            pending = [(i, k, min(k + REFINE_PIECE + 1, polys[i][0].size()))
                       for i in sorted(polys)
                       for k in range(0, max(polys[i][0].size() - 1, 1), REFINE_PIECE)]
            self._wave_layer = {'key': key, 'img': img, 'polys': polys,
                                'pending': pending}
            painter.drawImage(QPointF(plot_l, plot_t), img)
            if polys:
                _REFINER.schedule()

    def has_pending_refine(self) -> bool:
        layer = self._wave_layer
        return bool(layer and layer['pending'])

    def refine_one(self) -> bool:
        """Draw the next pending pieces of the current layer's waves with the
        full-width pen on top of their thin version, for about REFINE_BUDGET_S;
        True while more are pending.  A new
        view replaces the layer, so an old view's pending waves are dropped."""
        layer = self._wave_layer
        if not layer or not layer['pending']:
            return False
        p = QPainter(layer['img'])
        t_end = time.perf_counter() + REFINE_BUDGET_S
        while layer['pending']:
            idx, k0, k1 = layer['pending'].pop(0)
            poly, color = layer['polys'][idx]
            p.setPen(QPen(color, WAVE_PEN))
            p.drawPolyline(poly.mid(k0, k1 - k0))
            if time.perf_counter() >= t_end:
                break
        p.end()
        self.update()
        return bool(layer['pending'])

    def paintEvent(self, event):
        painter = QPainter(self)
        self._draw(painter)

    def _draw(self, painter: QPainter):
        w, h = self.width(), self.height()

        plot_l = self._label_panel_w
        plot_r = w - RIGHT_MARGIN
        plot_t = TOP_MARGIN
        plot_b = h - BOTTOM_MARGIN
        plot_w = plot_r - plot_l
        plot_h = plot_b - plot_t

        pal = self._pal()
        painter.fillRect(self.rect(), pal['bg'])

        if not self._ready or plot_w <= 0 or plot_h <= 0:
            painter.setPen(QPen(pal['text']))
            painter.drawText(self.rect(), Qt.AlignCenter, "No data")
            return

        x_lo = self.view_x_lo
        x_hi = self.view_x_hi
        y_lo = self.view_y_lo
        y_hi = self.view_y_hi

        # NaN/Inf guard: `!=` fails for NaN (NaN!=NaN is True, nan-nan=nan bypasses guard).
        # Use isfinite so any degenerate view bounds collapse to a safe fallback.
        _x_span = x_hi - x_lo
        if not (math.isfinite(_x_span) and _x_span > 0):
            _x_span = 1e-12

        def xpx(t: float) -> float:
            return plot_l + (t - x_lo) / _x_span * plot_w

        _y_span = y_hi - y_lo
        if not (math.isfinite(_y_span) and _y_span > 0):
            _y_span = 1e-9

        def ypx(v: float) -> float:
            return plot_b - (v - y_lo) / _y_span * plot_h

        # x ticks as (time in s, label); x_ticks_fn: another pane's (wave_view.py: the digital rows' axis)
        x_ticks = self.x_ticks_fn(x_lo, x_hi) if self.x_ticks_fn is not None else None
        if x_ticks is None:
            x_scale, x_unit = _x_scale(x_hi - x_lo)
            shown = _nice_ticks(x_lo * x_scale, x_hi * x_scale)
            x_ticks = [(td / x_scale, f"{td:.3g}" + (f" {x_unit}" if i == len(shown) - 1 else ""))
                       for i, td in enumerate(shown)]
        y_ticks         = _nice_ticks(y_lo, y_hi)

        # grid lines
        painter.setPen(QPen(pal['grid'], 1))
        for t_tick, _ in x_ticks:
            px = xpx(t_tick)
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
        for t_tick, label in x_ticks:
            px = xpx(t_tick)
            painter.drawLine(QPointF(px, plot_b), QPointF(px, plot_b + 4))
            lw = fm.horizontalAdvance(label)
            painter.drawText(QPointF(px - lw / 2, plot_b + 16), label)

        # y-axis tick labels
        y_tick_w = 0
        for v in y_ticks:
            py    = ypx(v)
            label = _fmt_y(v, y_ticks)
            y_tick_w = max(y_tick_w, fm.horizontalAdvance(label))
            lw    = fm.horizontalAdvance(label)
            painter.drawLine(QPointF(plot_l - 4, py), QPointF(plot_l, py))
            painter.drawText(QPointF(plot_l - lw - 8, py + fm.height() / 3), label)

        # signal names — elided (never scrolled) to always fit the label panel
        _norm_font = QFont()
        _norm_font.setPointSize(10)
        _bold_font = QFont()
        _bold_font.setPointSize(10)
        _bold_font.setBold(True)

        panel_inner_w = plot_l - 6   # reserve 6 px for resize-handle strip
        # names stop short of the y tick labels (drawn just left of plot_l)
        name_w = max(40, panel_inner_w - y_tick_w - 12)
        v_sb_w = 10

        # Vertical scrollbar — appears when more labels exist than fit vertically.
        total_lbl_h = len(self.analog_waves) * 16
        avail_lbl_h = max(1, plot_b - (plot_t + 14))
        if total_lbl_h > avail_lbl_h:
            max_v_scroll = total_lbl_h - avail_lbl_h
            self._label_v_sb.setRange(0, max_v_scroll)
            self._label_v_sb.setPageStep(avail_lbl_h)
            self._label_v_sb.setGeometry(panel_inner_w - v_sb_w, plot_t, v_sb_w, plot_b - plot_t)
            self._label_v_sb.show()
        else:
            if self._label_v_scroll_px != 0:
                self._label_v_scroll_px = 0
                self._label_v_sb.setValue(0)
            self._label_v_sb.hide()

        painter.save()
        painter.setClipRect(0, plot_t, panel_inner_w, plot_b - plot_t)
        y_lbl = plot_t + 14 - self._label_v_scroll_px
        for idx, wave in enumerate(self.analog_waves):
            row_top = plot_t + 14 + idx * 16 - self._label_v_scroll_px
            highlighted = idx in self._selection.selected
            if highlighted:
                # Selection must be obvious at a glance, not just bold text —
                # a filled + outlined row is what makes multi-select legible.
                painter.fillRect(QRectF(0, row_top, panel_inner_w, 16), QColor(255, 255, 255, 45))
                painter.setPen(QPen(QColor('#ffd166'), 1))
                painter.drawRect(QRectF(0.5, row_top + 0.5, panel_inner_w - 1, 15))
            if self._drag_wave_src is not None:
                if idx == self._drag_wave_src:
                    painter.fillRect(QRectF(0, row_top, panel_inner_w, 16), QColor(80, 30, 30, 200))
                elif idx == self._drag_wave_dst:
                    painter.fillRect(QRectF(0, row_top, panel_inner_w, 16), QColor(30, 80, 30, 200))
            color = pal['sig'][idx % len(pal['sig'])]
            active_font = _bold_font if highlighted else _norm_font
            painter.setFont(active_font)
            painter.setPen(QPen(QColor(color)))
            elided = elide_hierarchical_label(
                wave.label_text, name_w - 8, QFontMetrics(active_font)
            )
            painter.drawText(
                QRectF(4, y_lbl, name_w - 4, 16),
                Qt.AlignLeft | Qt.AlignVCenter,
                elided,
            )
            y_lbl += 16
        painter.restore()

        # resize handle — subtle vertical bar on the right edge of the label panel
        painter.setPen(QPen(pal['handle'], 2))
        painter.drawLine(QPointF(plot_l - 2, plot_t), QPointF(plot_l - 2, plot_b))

        # mode hints in label panel
        if self._in_measurement_mode:
            painter.setPen(QPen(pal['meas']))
            painter.setFont(tick_font)
            painter.drawText(QRectF(4, plot_b - 18, plot_l - 8, 16),
                             Qt.AlignLeft, "MEASURE")
        elif self.current_action_key == 'm':
            painter.setPen(QPen(pal['accent']))
            painter.setFont(tick_font)
            painter.drawText(QRectF(4, plot_b - 18, plot_l - 8, 16),
                             Qt.AlignLeft, "click to place marker")

        # waveform polylines — one per signal, drawn into a layer image that is
        # reused while nothing it depends on changes (cursor moves, hover).
        painter.setClipRect(plot_l, plot_t, plot_w, plot_h)
        self._draw_waves(painter, pal, plot_l, plot_t, plot_w, plot_h,
                         x_lo, _x_span, y_lo, _y_span)

        # Shared cursor line — ephemeral dotted line synced from mouse position
        if self._cursor_time_s is not None:
            cx = self._cursor_time_s
            if x_lo <= cx <= x_hi:
                painter.setPen(QPen(pal['accent'], 1, Qt.DotLine))
                painter.drawLine(QPointF(xpx(cx), plot_t), QPointF(xpx(cx), plot_b))

        # markers — vertical dashed lines with time labels and interpolated dots
        if self._markers:
            painter.setFont(tick_font)
            for m_idx, m_x in enumerate(self._markers):
                if m_x < x_lo or m_x > x_hi:
                    continue
                mx_px = xpx(m_x)
                marker_pen = QPen(pal['accent'], 1, Qt.DashLine)
                painter.setPen(marker_pen)
                painter.drawLine(QPointF(mx_px, plot_t), QPointF(mx_px, plot_b))
                # time label (and optional y-value) at top
                x_s, x_u = _x_scale(abs(m_x))
                lbl = f'{m_x * x_s:.2f} {x_u}'
                lw  = fm.horizontalAdvance(lbl)
                lh  = fm.height()
                y_val = (self._marker_y_vals[m_idx]
                         if m_idx < len(self._marker_y_vals) else None)
                if y_val is not None:
                    y_lbl = f'{y_val:.3g}'
                    y_lw  = fm.horizontalAdvance(y_lbl)
                    box_w = max(lw, y_lw) + 4
                    painter.fillRect(
                        QRectF(mx_px - box_w / 2 + 2, plot_t, box_w, 2 * lh + 1),
                        pal['overlay_bg'],
                    )
                    painter.setPen(QPen(pal['accent']))
                    painter.drawText(QPointF(mx_px - lw / 2, plot_t + lh - fm.descent()), lbl)
                    painter.drawText(QPointF(mx_px - y_lw / 2, plot_t + 2 * lh - fm.descent()), y_lbl)
                else:
                    painter.fillRect(
                        QRectF(mx_px - lw / 2 - 2, plot_t, lw + 4, lh + 1),
                        pal['overlay_bg'],
                    )
                    painter.setPen(QPen(pal['accent']))
                    painter.drawText(QPointF(mx_px - lw / 2, plot_t + lh - fm.descent()), lbl)
                # interpolated value dots per wave
                for idx, (wave, (x_buf, y_buf)) in enumerate(zip(self.analog_waves, self._bufs)):
                    if len(x_buf) == 0:
                        continue
                    color = pal['sig'][idx % len(pal['sig'])]
                    iv = self._value_at(idx, m_x)
                    dot_py = ypx(iv)
                    painter.setBrush(QColor(color))
                    painter.setPen(QPen(pal['overlay_bg'], 1))
                    painter.drawEllipse(QPointF(mx_px, dot_py), 4, 4)
                    painter.setBrush(Qt.NoBrush)

        # Cursor time readout — top right of plot area (live), then the value
        # at the cursor of each signal, color-matched: the selected signals,
        # or every signal when none is selected (at most 8 lines).
        if self._cursor_time_s is not None:
            t_s, t_u = _x_scale(abs(self._cursor_time_s))
            t_lbl = f'T: {self._cursor_time_s * t_s:.4g} {t_u}'

            shown = sorted(self._selection.selected) or list(range(len(self.analog_waves)))
            y_lines: list[tuple[str, object]] = []
            for idx in shown[:8]:
                if not (0 <= idx < len(self._bufs)) or len(self._bufs[idx][0]) == 0:
                    continue
                y_val = self._value_at(idx, self._cursor_time_s)
                base_name = _base_node_name(self.analog_waves[idx].label_text)
                y_lines.append((f'{base_name}: {_fmt_y(y_val)}',
                                pal['sig'][idx % len(pal['sig'])]))

            painter.setFont(tick_font)
            t_lh = fm.height()
            box_w = max([fm.horizontalAdvance(t_lbl)]
                        + [fm.horizontalAdvance(txt) for txt, _ in y_lines])
            box_h = t_lh * (1 + len(y_lines))
            painter.fillRect(
                QRectF(plot_r - 4 - box_w - 2, plot_t + 1, box_w + 4, box_h + 1),
                pal['overlay_bg'],
            )
            for k, (txt, col) in enumerate([(t_lbl, pal['accent'])] + y_lines):
                painter.setPen(QPen(QColor(col)))
                painter.drawText(QPointF(plot_r - 4 - fm.horizontalAdvance(txt),
                                         plot_t + (k + 1) * t_lh - fm.descent() + 1), txt)

        # Marker info — single line growing left→right at bottom of plot area
        if self._markers:
            painter.setFont(tick_font)
            lh = fm.height()
            m0_t = self._markers[0]
            m0_s, m0_u = _x_scale(abs(m0_t))
            m0_yv = self._marker_y_vals[0] if self._marker_y_vals else None
            m0_ys = f' [{m0_yv:.3g}]' if m0_yv is not None else ''
            parts = [f'M0: {m0_t * m0_s:.4g} {m0_u}{m0_ys}']
            for i in range(1, len(self._markers)):
                m_x = self._markers[i]
                m_s, m_u = _x_scale(abs(m_x))
                dm = m_x - m0_t
                dm_s, dm_u = _x_scale(abs(dm))
                mi_yv = self._marker_y_vals[i] if i < len(self._marker_y_vals) else None
                mi_ys = f' [{mi_yv:.3g}]' if mi_yv is not None else ''
                parts.append(f'M{i}: {m_x * m_s:.4g} {m_u}{mi_ys}')
                parts.append(f'M0→M{i}: {dm * dm_s:+.4g} {dm_u}')
            info_line = '   '.join(parts)
            info_lw = fm.horizontalAdvance(info_line)
            info_px = plot_l + 4
            info_py = plot_b - 4
            painter.fillRect(
                QRectF(info_px - 2, info_py - lh, info_lw + 4, lh + 2),
                pal['info_bg'],
            )
            painter.setPen(QPen(pal['accent']))
            painter.drawText(QPointF(info_px, info_py - fm.descent()), info_line)

        # M0→cursor bracket span (horizontal line with vertical end ticks + Δt label)
        if self._markers and self._cursor_time_s is not None:
            m0_t = self._markers[0]
            xa = xpx(m0_t)
            xb = xpx(self._cursor_time_s)
            if abs(xb - xa) > 2:
                y_span = plot_t + fm.height() * 2 + 4
                l, r = (xa, xb) if xa < xb else (xb, xa)
                dc = self._cursor_time_s - m0_t
                dc_s, dc_u = _x_scale(abs(dc))
                span_lbl = f'M0→C: {dc * dc_s:+.4g} {dc_u}'
                span_lw = fm.horizontalAdvance(span_lbl)
                cx = (l + r) / 2
                painter.setFont(tick_font)
                painter.setPen(QPen(pal['span'], 1))
                painter.drawLine(QPointF(l, y_span), QPointF(r, y_span))
                painter.drawLine(QPointF(l, y_span - 3), QPointF(l, y_span + 3))
                painter.drawLine(QPointF(r, y_span - 3), QPointF(r, y_span + 3))
                painter.fillRect(
                    QRectF(cx - span_lw / 2 - 2, y_span - fm.height() - 1,
                           span_lw + 4, fm.height() + 2),
                    pal['overlay_bg'],
                )
                painter.setPen(QPen(pal['span']))
                painter.drawText(
                    QPointF(cx - span_lw / 2, y_span - fm.descent() - 1), span_lbl
                )

        # measurement line — two dots connected by a line, snapped to waveform
        if self._in_measurement_mode and self._meas_p1 is not None:
            mx1, my1 = self._meas_p1
            mpx1, mpy1 = xpx(mx1), ypx(my1)
            meas_color = pal['meas']
            painter.setPen(QPen(meas_color, 1))
            painter.setBrush(QBrush(meas_color))
            painter.drawEllipse(QPointF(mpx1, mpy1), 4, 4)
            if self._meas_p2 is not None:
                mx2, my2 = self._meas_p2
                mpx2, mpy2 = xpx(mx2), ypx(my2)
                painter.drawLine(QPointF(mpx1, mpy1), QPointF(mpx2, mpy2))
                painter.drawEllipse(QPointF(mpx2, mpy2), 4, 4)
            painter.setBrush(Qt.NoBrush)

        painter.setClipping(False)


        # rubber-band zoom rectangle
        if self._zoom_start_px is not None and self._zoom_end_px is not None:
            x1 = min(self._zoom_start_px.x(), self._zoom_end_px.x())
            x2 = max(self._zoom_start_px.x(), self._zoom_end_px.x())
            y1 = min(self._zoom_start_px.y(), self._zoom_end_px.y())
            y2 = max(self._zoom_start_px.y(), self._zoom_end_px.y())
            painter.fillRect(x1, y1, x2 - x1, y2 - y1, QColor(100, 150, 255, 40))
            painter.setPen(QPen(QColor("#6495ed"), 1, Qt.DashLine))
            painter.drawRect(x1, y1, x2 - x1, y2 - y1)


def _base_node_name(label: str) -> str:
    """Strip a wave label down to its base node name for compact on-canvas
    display, handling both label styles this widget sees:
      - run_sim_ui.py's 'GROUP_LABEL: node' display label
        (_collect_groups_recursive) -> 'node'
      - a raw ngspice v(...)/i(...) signal, possibly hierarchical, as used
        when view_waveforms.py is launched standalone on a .raw file, e.g.
        'v(xdut.xjkmx.n1)' -> 'n1'
    """
    if ':' in label:
        label = label.rsplit(':', 1)[-1].strip()
    m = _re.match(r'^\w+\((.*)\)$', label)
    inner = m.group(1) if m else label
    return inner.rsplit('.', 1)[-1]


def _interp_y(x_buf: np.ndarray, y_buf: np.ndarray, x_target: float) -> float:
    idx = int(np.searchsorted(x_buf, x_target))
    if idx == 0:
        return float(y_buf[0])
    if idx >= len(x_buf):
        return float(y_buf[-1])
    x0, x1 = float(x_buf[idx - 1]), float(x_buf[idx])
    y0, y1 = float(y_buf[idx - 1]), float(y_buf[idx])
    if x1 == x0:
        return y0
    return y0 + (y1 - y0) * (x_target - x0) / (x1 - x0)


class _Refiner:
    """Draws thin waves again at full width, one wave per idle tick (a
    single-shot QTimer(0) chain, so mouse and key events run in between).
    Each tick picks the on-screen subplot with pending waves that is highest
    on the screen; off-screen subplots wait until they are painted."""

    def __init__(self):
        self._subplots: weakref.WeakSet = weakref.WeakSet()
        self._timer: QTimer | None = None

    def register(self, sp):
        self._subplots.add(sp)

    def schedule(self):
        if self._timer is None:
            self._timer = QTimer()
            self._timer.setSingleShot(True)
            self._timer.setInterval(0)
            self._timer.timeout.connect(self._tick)
        if not self._timer.isActive():
            self._timer.start()

    def _candidates(self):
        out = []
        for sp in list(self._subplots):
            try:
                if (sp.has_pending_refine() and sp.isVisible()
                        and not sp.visibleRegion().isEmpty()):
                    out.append(sp)
            except RuntimeError:      # C++ object already deleted
                continue
        return out

    def _tick(self):
        cands = self._candidates()
        if not cands:
            return
        top = min(cands, key=lambda sp: sp.mapToGlobal(QPoint(0, 0)).y())
        top.refine_one()
        if len(cands) > 1 or top.has_pending_refine():
            self._timer.start()


_REFINER = _Refiner()
