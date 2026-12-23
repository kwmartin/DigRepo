"""In-process single-signal PWL waveform editor ("Waveform Edit").

Consolidates the two previous PWL-editing UIs (PwlDialog's old "Launch
Graphical Editor" -> external wave_display.py subprocess, and the removed
"Edit Waves" menu item) into one in-process editor.

Editing model: this editor edits EXACTLY like the digital waveform editor
(~/.xschem/verilogParse/waveform_edit.py, class WaveformCanvas) — a single
row of `Segment`s (from lib.wave_data_model, the same Qt-independent engine
piece the digital editor's data model is built on) holding binary 0/1
values, gapless across [0, finish_pu] by construction (see
normalize_segments), in the SAME period-normalized time unit the digital
editor uses (1.0 == one clock period) rather than absolute ps -- ps only
enters at the PWL-points boundary (pwl_points_to_segments /
segments_to_pwl_points). The one deliberate divergence from the digital
editor is the snap grid: 0.05*PER here instead of the digital editor's
0.1*PER, since PWL edges often need finer-than-a-tenth-of-a-period
placement precision that a purely digital edge editor never needs. It is
NOT a continuous-voltage vertex editor: the PWL sources this editor targets
only ever take two values, 0V and VDD, so a digital segment list can always
be losslessly converted to a PWL point list (an instantaneous transition --
a duplicate-time point pair -- at each edge, since there's no finite rise/
fall time modeled anywhere in the editor) — and that conversion happens
ONCE, at Save, not as the live editing representation.

Interaction model (ported directly from WaveformCanvas, hex/bus/counting-
sequence dropped — meaningless for a 1-bit signal):
    Shift+click / hold A+click   -- insert an edge (splits a segment,
                                     flips the implied alternating value)
    Ctrl+click  / hold D+click   -- delete the nearest edge
    Hold T+click                 -- invert the whole signal
    Drag an edge                 -- move it (0.05*PER grid snap)
    Drag empty area              -- pan (clamped to [0, finish_pu])
    Ctrl+wheel                   -- zoom (out as far as the full span, all points)
    Ctrl+F                       -- fit to full span
    Ctrl+0                       -- reset to default (8*PER) view
    Ctrl+Z / Ctrl+Y              -- undo / redo
"""

from __future__ import annotations

import copy
import math

from PySide6.QtCore import QPointF, QRectF, Qt, Signal
from PySide6.QtGui import QColor, QFont, QKeySequence, QPainter, QPen, QShortcut
from PySide6.QtWidgets import (
    QDialog, QDialogButtonBox, QHBoxLayout, QLabel, QPushButton, QSpinBox,
    QVBoxLayout, QWidget,
)

from lib.wave_data_model import Segment, transitions_to_segments

# ══════════════════════════════════════════════════════════════════════════
# Value parsing / formatting -- PWL tokens are SPICE literal-expression
# strings (e.g. '0', "'VDD'"), and time tokens are seconds-valued strings.
# ══════════════════════════════════════════════════════════════════════════

_SPICE_UNITS: dict[str, float] = {
    'f': 1e-15, 'p': 1e-12, 'n': 1e-9, 'u': 1e-6,
    'µ': 1e-6, 'm': 1e-3, 'k': 1e3, 'meg': 1e6, 'g': 1e9, 't': 1e12,
}


def _spice_val_to_float(s: str) -> float:
    """Convert a SPICE value string to a float in SI units ('24p' -> 24e-12).

    Local copy of run_sim_ui.py's helper of the same name -- this module
    must not import from run_sim_ui.py (that would be a reverse
    dependency), so the small parser is duplicated here rather than shared.
    """
    s = s.strip().lower()
    try:
        return float(s)
    except ValueError:
        pass
    for suffix in ('meg', 'f', 'p', 'n', 'u', 'µ', 'm', 'k', 'g', 't'):
        if s.endswith(suffix):
            try:
                return float(s[:-len(suffix)]) * _SPICE_UNITS[suffix]
            except ValueError:
                break
    raise ValueError(f'Cannot parse SPICE value: {s!r}')


def _pwl_value_is_high(v_str: str) -> bool:
    """Classify a PWL voltage token as low (0V) or high (VDD) -- matches
    run_sim_ui.py's _pwl_spec_to_transitions convention exactly."""
    return str(v_str).strip() not in ('0', "'VSS'", 'VSS', '')


def pwl_points_extent_pu(points: list, period_ps: float) -> float:
    """Time of the last parseable point of a PWL points list, in periods."""
    last = 0.0
    for t_str, _v in points or []:
        try:
            last = max(last, _spice_val_to_float(str(t_str)) * 1e12 / period_ps)
        except ValueError:
            continue
    return last


def pwl_points_to_segments(points: list, finish_pu: float, period_ps: float) -> list[Segment]:
    """Convert a loaded PWL points list ([[t_str, v_str], ...]) to a
    gapless Segment list spanning [0, finish_pu] in period units (1.0 ==
    one period, period_ps long). Each point is classified as 0 or 1 per
    _pwl_value_is_high; consecutive points with the same classification
    collapse (only real transitions become segment edges), matching how a
    ramped PWL waveform reduces back to its digital origin.
    """
    finish_ps = finish_pu * period_ps
    transitions_ps: list[float] = []
    last_high: bool | None = None
    for t_str, v_str in points:
        try:
            t_ps = _spice_val_to_float(str(t_str)) * 1e12
        except ValueError:
            continue
        high = _pwl_value_is_high(v_str)
        if high != last_high:
            transitions_ps.append(max(0.0, min(finish_ps, t_ps)))
            last_high = high

    if not transitions_ps:
        return transitions_to_segments([], finish_pu, init_val=0)

    # The first transition just records the initial value at t=0 (or
    # wherever the first point sits); only transitions after it are real
    # toggles for transitions_to_segments(), which always starts at t=0
    # with init_val and toggles at each given time.
    init_val = 1 if _pwl_value_is_high(points[0][1]) else 0
    toggle_points_pu = [t_ps / period_ps for t_ps in transitions_ps[1:]]
    return transitions_to_segments(toggle_points_pu, finish_pu, init_val=init_val)


def segments_to_pwl_points(segments: list[Segment], vdd_token: str,
                            period_ps: float, tr_ps: float | None = None) -> list[list[str]]:
    """Convert a Segment list (values 0/1, gapless over [0, finish_pu] in
    period units) to PWL points. Each transition is instantaneous (unless
    tr_ps gives it a finite edge): a
    duplicate-time point pair ((t, v_before), (t, v_after)) -- ngspice's PWL
    source treats two points at the same time as a vertical jump, so there's
    no need to fabricate a finite rise/fall time the editor never actually
    modeled. period_ps converts the period-unit segments to ps, since PWL
    points are inherently absolute-time.
    """
    if not segments:
        return [['0.0000e+00', '0']]

    def _v(val: int) -> str:
        return '0' if val == 0 else vdd_token

    segs_ps = [Segment(s.start * period_ps, s.end * period_ps, s.value) for s in segments]

    points: list[tuple[float, str]] = [(0.0, _v(segs_ps[0].value))]
    for i in range(1, len(segs_ps)):
        prev, cur = segs_ps[i - 1], segs_ps[i]
        if cur.value == prev.value:
            continue
        t_s = cur.start * 1e-12
        points.append((t_s, _v(prev.value)))
        # tr_ps: a finite edge instead of the vertical jump -- long Coverage
        # runs (hundreds of periods) of behavioural drivers failed to converge
        # on a vertical step ("timestep too small" at an edge).
        points.append((t_s + (tr_ps or 0.0) * 1e-12, _v(cur.value)))

    t_end_s = segs_ps[-1].end * 1e-12
    if t_end_s > points[-1][0]:
        points.append((t_end_s, _v(segs_ps[-1].value)))

    # Enough digits that a 1 ps edge stays distinct from its start out to
    # microseconds (".4e" collapses them beyond ~0.1 us).
    fmt = '{:.7e}' if tr_ps else '{:.4e}'
    return [[fmt.format(t), v] for t, v in points]


# ══════════════════════════════════════════════════════════════════════════
# Canvas
# ══════════════════════════════════════════════════════════════════════════

_LEFT_MARGIN   = 60
_RIGHT_MARGIN  = 20
_TOP_MARGIN    = 15
_BOTTOM_MARGIN = 30
_MIN_GAP_PU    = 0.05   # minimum segment width, in periods
_SNAP_STEP_PU  = 0.05   # edge-placement grid, in periods -- finer than the
                         # digital editor's 0.1*PER (see module docstring)
_EDGE_HIT_PX   = 7

_FRAME_COLOR   = QColor('#cbd5e1')
_WAVE_COLOR    = QColor('#7ee787')
_TEXT_COLOR    = QColor('#9fb3c8')
_AXIS_TEXT     = QColor('#d7e3f4')
_GRID_COLOR    = QColor(70, 95, 112)
_GRID_MINOR_COLOR = QColor(45, 60, 72)
_HANDLE_BRUSH  = QColor(126, 231, 135, 50)

# Quarter-period minor gridlines, matching the digital editor's reference
# (~/.xschem/verilogParse/waveform_edit.py, WaveformCanvas.minor_divisions).
_MINOR_DIVISIONS = 4


def _snap_pu(t: float) -> float:
    """Snap a period-unit time to the editor's 0.05*PER grid."""
    return round(t / _SNAP_STEP_PU) * _SNAP_STEP_PU


def format_cursor_text(t_pu: float | None, period_ps: float) -> str:
    """Cursor-position readout: absolute ps, plus the canvas's native
    period-unit position."""
    if t_pu is None:
        return 'Cursor: —'
    t_ps = t_pu * period_ps
    return f'Cursor: {t_ps:.4g} ps   ({t_pu:.3f} × PER)'


# Dialog-wide dark theme, byte-identical to the digital editor's dialog
# stylesheet (~/.xschem/verilogParse/waveform_edit.py's ValueEditDialog /
# PeriodicPatternDialog._build_ui) -- without it, Qt falls back to the OS's
# light palette (white background, black text) for everything outside the
# canvas itself (which paints its own dark background directly), producing
# the mismatched light-chrome-around-dark-canvas look this was ported to fix.
_DIALOG_DARK_STYLE = (
    'QDialog { background:#11161c; }'
    'QLabel  { color:#d7e3f4; }'
    'QSpinBox { background:#1b2430; color:#d7e3f4;'
    '           border:1px solid #344454; padding:4px; }'
    'QPushButton { background:#1b2430; color:#d7e3f4;'
    '              border:1px solid #344454; padding:4px 14px; }'
    'QPushButton:hover { background:#2a3a50; }'
)
_SHORTCUTS_STYLE = 'color: palette(window-text); font-size:12px;'
_INFO_STYLE = 'color:#7a95b0; font-size:11px;'


def _apply_dark_dialog_style(dlg: QDialog):
    dlg.setStyleSheet(_DIALOG_DARK_STYLE)
    close_shortcut = QShortcut(QKeySequence('Ctrl+W'), dlg)
    close_shortcut.activated.connect(dlg.reject)


class PwlCanvas(QWidget):
    cursor_moved = Signal(object)   # float t_pu (periods), or None on leave

    def __init__(self, segments: list[Segment], finish_pu: float,
                 period_ps: float, parent=None):
        super().__init__(parent)
        self.setFocusPolicy(Qt.StrongFocus)
        self.setMinimumHeight(220)
        self.setMouseTracking(True)

        self.finish_pu = max(_MIN_GAP_PU, finish_pu)
        self.period_ps = period_ps
        self.segments: list[Segment] = segments or [Segment(0.0, self.finish_pu, 0)]
        self.normalize_segments()

        # Time-axis view state, clamped to [0, finish_pu] -- unlike a
        # simulation-length-independent zoom, the editing window has a
        # fixed real extent (matching WaveformCanvas.clamp_left_time /
        # its zoom-out floor), so panning/zooming can never wander into
        # undefined territory the way the earlier vertex-based canvas did.
        self._major_px = 1.0   # px per period; recomputed by reset_view()
        self._t_view_lo = 0.0
        self.reset_view()

        self._current_key: str | None = None   # 'a'/'d'/'t' while held
        self._dragging_idx: int | None = None   # index of segment being resized
        self._panning = False
        self._pan_last_x = 0
        self._hover_edge_idx: int | None = None

        from lib.wave_undo import UndoStack
        self._undo = UndoStack(self._snapshot, self._restore)

        for key, slot in (('Ctrl+F', self.zoom_full),
                           ('Ctrl+0', self.reset_view),
                           ('Ctrl+Z', self.undo),
                           ('Ctrl+Y', self.redo)):
            sc = QShortcut(QKeySequence(key), self)
            sc.setContext(Qt.WidgetShortcut)
            sc.activated.connect(slot)

    # ── undo/redo ────────────────────────────────────────────────────────

    def _snapshot(self):
        return copy.deepcopy(self.segments)

    def _restore(self, snap):
        self.segments = snap
        self.update()

    def _push_undo(self):
        self._undo.push()

    def undo(self):
        self._undo.undo()

    def redo(self):
        self._undo.redo()

    # ── segment editing (ported from WaveformCanvas, nbits==1 case) ────────

    def normalize_segments(self):
        segs = self.segments
        if not segs:
            segs.append(Segment(0.0, self.finish_pu, 0))
            return
        segs.sort(key=lambda s: (s.start, s.end))
        segs[0].start = 0.0
        for i, seg in enumerate(segs):
            seg.start = _snap_pu(seg.start) if i > 0 else 0.0
            seg.end = _snap_pu(seg.end)
            if i > 0:
                seg.start = segs[i - 1].end
            if seg.end < seg.start + _MIN_GAP_PU:
                seg.end = _snap_pu(seg.start + _MIN_GAP_PU)
        for i in range(len(segs) - 1):
            segs[i + 1].start = segs[i].end
        segs[-1].end = self.finish_pu

    def insert_edge(self, t_pu: float):
        t_pu = _snap_pu(t_pu)
        t_pu = max(0.0, min(self.finish_pu, t_pu))
        if t_pu <= 0.0 or t_pu >= self.finish_pu:
            return
        for seg in self.segments[1:]:
            if abs(seg.start - t_pu) < 1e-9:
                return
        for i, seg in enumerate(self.segments):
            if seg.start < t_pu < seg.end:
                self._push_undo()
                old_end, old_value = seg.end, seg.value
                seg.end = t_pu
                new_value = 1 - old_value
                self.segments.insert(i + 1, Segment(t_pu, old_end, new_value))
                for j in range(i + 2, len(self.segments)):
                    self.segments[j].value = 1 - self.segments[j - 1].value
                self.normalize_segments()
                self.update()
                return

    def edge_index_at(self, x: float) -> int:
        for i in range(1, len(self.segments)):
            xv = self._t_to_x(self.segments[i].start)
            if abs(x - xv) <= _EDGE_HIT_PX:
                return i
        return -1

    def delete_edge(self, idx: int):
        if idx <= 0 or idx >= len(self.segments):
            return
        self._push_undo()
        left, cur = self.segments[idx - 1], self.segments[idx]
        left.end = cur.end
        del self.segments[idx]
        for j in range(idx, len(self.segments)):
            self.segments[j].value = 1 - self.segments[j - 1].value
        self.normalize_segments()
        self.update()

    def move_edge(self, idx: int, new_t_pu: float):
        new_t_pu = _snap_pu(new_t_pu)
        new_t_pu = max(0.0, min(self.finish_pu, new_t_pu))
        left, right = self.segments[idx - 1], self.segments[idx]
        lo = left.start + _MIN_GAP_PU
        hi = right.end - _MIN_GAP_PU
        new_t_pu = max(lo, min(hi, new_t_pu))
        left.end = new_t_pu
        right.start = new_t_pu
        self.normalize_segments()
        self.update()

    def invert(self):
        self._push_undo()
        for seg in self.segments:
            seg.value = 1 - seg.value
        self.update()

    # ── axis math ────────────────────────────────────────────────────────

    def _plot_rect(self) -> QRectF:
        return QRectF(
            _LEFT_MARGIN, _TOP_MARGIN,
            max(1, self.width() - _LEFT_MARGIN - _RIGHT_MARGIN),
            max(1, self.height() - _TOP_MARGIN - _BOTTOM_MARGIN),
        )

    def _visible_span(self) -> float:
        return max(1e-6, self._plot_rect().width() / self._major_px)

    def _clamp_view(self):
        visible = self._visible_span()
        max_lo = max(0.0, self.finish_pu - visible)
        self._t_view_lo = max(0.0, min(max_lo, self._t_view_lo))

    def _t_to_x(self, t_pu: float) -> float:
        return self._plot_rect().left() + (t_pu - self._t_view_lo) * self._major_px

    def _x_to_t(self, x: float) -> float:
        return self._t_view_lo + (x - self._plot_rect().left()) / self._major_px

    def zoom_full(self):
        r = self._plot_rect()
        self._major_px = r.width() / self.finish_pu
        self._t_view_lo = 0.0
        self.update()

    def reset_view(self):
        # Default view is the full [0, finish_pu] span (finish_pu is
        # computed by the caller: 8 periods, or longer to hold every
        # existing point) -- equivalent to
        # zoom_full() here since there's no larger simulation extent
        # beyond finish_pu for this editor, unlike the multi-signal
        # digital editor where Ctrl+0 differs from Ctrl+F.
        self.zoom_full()

    # ── mouse / keyboard ─────────────────────────────────────────────────

    def mousePressEvent(self, event):
        self.setFocus(Qt.MouseFocusReason)
        pos = event.position()
        x = pos.x()
        t = self._x_to_t(x)

        add_mode = self._current_key == 'a' or bool(event.modifiers() & Qt.ShiftModifier)
        del_mode = self._current_key == 'd' or bool(event.modifiers() & Qt.ControlModifier)
        inv_mode = self._current_key == 't'

        if inv_mode:
            self.invert()
            return
        if add_mode:
            self.insert_edge(t)
            return
        if del_mode:
            idx = self.edge_index_at(x)
            if idx != -1:
                self.delete_edge(idx)
            return

        idx = self.edge_index_at(x)
        if idx != -1:
            self._push_undo()
            self._dragging_idx = idx
            self.setCursor(Qt.SplitHCursor)
            return

        if event.button() == Qt.LeftButton:
            self._panning = True
            self._pan_last_x = x
            self.setCursor(Qt.ClosedHandCursor)

    def mouseMoveEvent(self, event):
        x = event.position().x()
        t_hover = max(0.0, min(self.finish_pu, self._x_to_t(x)))

        if self._dragging_idx is not None:
            self.move_edge(self._dragging_idx, self._x_to_t(x))
            self.cursor_moved.emit(self.segments[self._dragging_idx].start)
            return

        if self._panning:
            dx = x - self._pan_last_x
            self._t_view_lo -= dx / self._major_px
            self._clamp_view()
            self._pan_last_x = x
            self.update()
            self.cursor_moved.emit(t_hover)
            return

        idx = self.edge_index_at(x)
        if idx != self._hover_edge_idx:
            self._hover_edge_idx = idx
            self.update()
        self.setCursor(Qt.SplitHCursor if idx != -1 else Qt.ArrowCursor)
        self.cursor_moved.emit(t_hover)

    def mouseReleaseEvent(self, event):
        self._dragging_idx = None
        self._panning = False
        self.unsetCursor()

    def leaveEvent(self, event):
        self.cursor_moved.emit(None)
        super().leaveEvent(event)

    def wheelEvent(self, event):
        if not (event.modifiers() & Qt.ControlModifier):
            return
        event.accept()
        x = event.position().x()
        anchor_t = self._x_to_t(x)
        angle = event.angleDelta().y()
        if angle == 0:
            return
        factor = 1.15 if angle > 0 else (1.0 / 1.15)   # wheel-up = zoom in
        r = self._plot_rect()
        old_major = self._major_px
        min_major = r.width() / self.finish_pu   # zoom out as far as the full span
        new_major = max(min_major, min(800.0, old_major * factor))
        if abs(new_major - old_major) < 1e-9:
            return
        frac_x = x - r.left()
        self._major_px = new_major
        self._t_view_lo = anchor_t - frac_x / self._major_px
        self._clamp_view()
        self.update()

    def keyPressEvent(self, event):
        if event.key() == Qt.Key_A and not (event.modifiers() & Qt.ControlModifier):
            self._current_key = 'a'; event.accept(); return
        if event.key() == Qt.Key_D and not (event.modifiers() & Qt.ControlModifier):
            self._current_key = 'd'; event.accept(); return
        if event.key() == Qt.Key_T:
            self._current_key = 't'; event.accept(); return
        super().keyPressEvent(event)

    def keyReleaseEvent(self, event):
        if event.key() == Qt.Key_A and self._current_key == 'a':
            self._current_key = None; event.accept(); return
        if event.key() == Qt.Key_D and self._current_key == 'd':
            self._current_key = None; event.accept(); return
        if event.key() == Qt.Key_T and self._current_key == 't':
            self._current_key = None; event.accept(); return
        super().keyReleaseEvent(event)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._clamp_view()

    # ── paint ────────────────────────────────────────────────────────────

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing, False)
        painter.fillRect(self.rect(), QColor('#0d1117'))

        r = self._plot_rect()
        painter.setFont(QFont('Sans', 9))

        # Grid (time axis only -- fixed two-rail signal, no voltage grid).
        # A major line at every period (this canvas's native unit) plus
        # quarter-period minor lines, identical to the digital editor's
        # period-normalized grid (~/.xschem/verilogParse/waveform_edit.py,
        # draw_grid) since both now share the same 1.0-unit-per-period
        # coordinate system.
        grid_pen = QPen(_GRID_COLOR); grid_pen.setWidth(1)
        minor_pen = QPen(_GRID_MINOR_COLOR); minor_pen.setWidth(1)
        t_lo = self._t_view_lo
        t_hi = self._t_view_lo + self._visible_span()
        k_lo = int(math.floor(t_lo))
        k_hi = int(math.ceil(t_hi))
        for k in range(k_lo, k_hi + 1):
            t = float(k)
            if 0 <= t <= self.finish_pu:
                x = self._t_to_x(t)
                painter.setPen(grid_pen)
                painter.drawLine(QPointF(x, r.top()), QPointF(x, r.bottom()))
            if k < k_hi:
                for m in range(1, _MINOR_DIVISIONS):
                    tm = t + m / _MINOR_DIVISIONS
                    if tm < 0 or tm > self.finish_pu:
                        continue
                    xm = self._t_to_x(tm)
                    painter.setPen(minor_pen)
                    painter.drawLine(QPointF(xm, r.top()), QPointF(xm, r.bottom()))

        # Frame + rail lines, matching WaveformCanvas.draw_waves layout.
        y_high = r.top() + 0.25 * r.height()
        y_low  = r.top() + 0.75 * r.height()
        frame_pen = QPen(_FRAME_COLOR); frame_pen.setWidthF(1.5)
        painter.setPen(frame_pen)
        painter.drawRect(r)
        painter.drawLine(QPointF(r.left(), y_high), QPointF(r.right(), y_high))
        painter.drawLine(QPointF(r.left(), y_low), QPointF(r.right(), y_low))

        painter.setPen(QPen(_TEXT_COLOR))
        painter.drawText(QPointF(4, y_high + 5), self._vdd_label if hasattr(self, '_vdd_label') else 'VDD')
        painter.drawText(QPointF(4, y_low + 5), '0V')

        # Segments: flat line at the rail, vertical connector at each edge,
        # persistent (not hover-only) edge-affordance overlay bar.
        wave_pen = QPen(_WAVE_COLOR); wave_pen.setWidthF(2.0)
        for idx, seg in enumerate(self.segments):
            t1, t2 = max(seg.start, 0.0), min(seg.end, self.finish_pu)
            if t2 <= t1:
                continue
            x1, x2 = self._t_to_x(t1), self._t_to_x(t2)
            y = y_high if seg.value else y_low
            painter.setPen(wave_pen)
            painter.drawLine(QPointF(x1, y), QPointF(x2, y))

            if idx > 0:
                prev = self.segments[idx - 1]
                py = y_high if prev.value else y_low
                xv = self._t_to_x(seg.start)
                painter.drawLine(QPointF(xv, py), QPointF(xv, y))

            if idx < len(self.segments) - 1:
                xv = self._t_to_x(seg.end)
                painter.setPen(Qt.NoPen)
                painter.setBrush(_HANDLE_BRUSH)
                painter.drawRect(QRectF(xv - 3, r.top(), 6, r.height()))

        # Time-axis tick labels: bare period counts, matching
        # WaveformCanvas.draw_axis (no unit suffix -- the axis IS periods).
        painter.setPen(QPen(_AXIS_TEXT))
        for k in range(k_lo, k_hi + 1):
            if k < 0 or k > self.finish_pu:
                continue
            x = self._t_to_x(float(k))
            painter.drawText(QPointF(x - 6, r.bottom() + 18), f'{k}')


# ══════════════════════════════════════════════════════════════════════════
# Set Repeating Pattern dialog
# ══════════════════════════════════════════════════════════════════════════

class PeriodicPatternDialog(QDialog):
    """Edit one period (of a user-chosen length, in ps) as a segment list
    and tile it across the parent editor's finish time.

    Direct analogue of WaveformCanvas._scale_segments_to_length combined
    with PeriodicPatternDialog's period-count/delay controls, applied to
    this editor's single-row Segment model instead of digital's multi-row
    one. The sub-canvas here always spans exactly one instance of the
    pattern (finish_pu == 1.0); pattern_period_ps is a *different* period
    than the parent editor's master-clock PER, so tiled_segments() converts
    through ps to combine the two before handing segments back to the
    parent canvas's own (master-PER) period-unit coordinate system.
    """

    def __init__(self, signal_name: str, finish_pu_master: float,
                 master_period_ps: float, parent=None):
        super().__init__(parent)
        self.setWindowTitle(f'Set Repeating Pattern — {signal_name}')
        self.resize(760, 340)
        _apply_dark_dialog_style(self)

        self._finish_pu_master = finish_pu_master
        self._master_period_ps = master_period_ps
        finish_ps_master = finish_pu_master * master_period_ps

        layout = QVBoxLayout(self)
        top = QHBoxLayout()
        top.addWidget(QLabel('Period length (ps):'))
        self._period_spin = QSpinBox()
        self._period_spin.setRange(1, 1_000_000)
        self._period_spin.setValue(max(1, int(round(finish_ps_master / 8))))
        self._period_spin.valueChanged.connect(self._on_period_changed)
        top.addWidget(self._period_spin)
        top.addWidget(QLabel('Repeat count:'))
        self._count_spin = QSpinBox()
        self._count_spin.setRange(1, 10_000)
        self._count_spin.setValue(8)
        top.addWidget(self._count_spin)
        top.addStretch()
        layout.addLayout(top)

        info = QLabel(
            'Edit one period below; it will be tiled from t=0 across the finish '
            'time when you click OK.'
        )
        info.setWordWrap(True)
        info.setStyleSheet(_INFO_STYLE)
        layout.addWidget(info)

        shortcuts = QLabel(
            'Shift/A+click: add &nbsp; Ctrl/D+click: delete &nbsp; '
            'T+click: invert &nbsp; Drag: move/pan &nbsp; Ctrl+wheel: zoom'
        )
        shortcuts.setTextFormat(Qt.RichText)
        shortcuts.setWordWrap(True)
        shortcuts.setStyleSheet(_SHORTCUTS_STYLE)
        layout.addWidget(shortcuts)

        self._cursor_lbl = QLabel(format_cursor_text(None, float(self._period_spin.value())))
        self._cursor_lbl.setStyleSheet(_SHORTCUTS_STYLE)
        layout.addWidget(self._cursor_lbl)

        self.canvas = PwlCanvas(
            [Segment(0.0, 1.0, 0)],
            finish_pu=1.0,
            period_ps=float(self._period_spin.value()),
        )
        self.canvas.cursor_moved.connect(self._on_cursor_moved)
        layout.addWidget(self.canvas, stretch=1)

        btns = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        btns.accepted.connect(self.accept)
        btns.rejected.connect(self.reject)
        layout.addWidget(btns)

        self.canvas.setFocus(Qt.OtherFocusReason)

    def _on_period_changed(self, value: int):
        # Segments are stored as fractions of the pattern period (0..1), so
        # changing the period length in ps just rescales what "1.0" means in
        # absolute time -- the edited shape itself doesn't need resetting or
        # rescaling, matching WaveformCanvas._scale_segments_to_length's
        # intent of preserving the pattern shape across a length change.
        self.canvas.period_ps = float(value)
        self.canvas.update()

    def _on_cursor_moved(self, t_pu):
        self._cursor_lbl.setText(format_cursor_text(t_pu, float(self._period_spin.value())))

    def tiled_segments(self) -> list[Segment]:
        pattern_period_ps = float(self._period_spin.value())
        count = self._count_spin.value()
        finish_ps_master = self._finish_pu_master * self._master_period_ps

        one_period_ps = sorted(
            (Segment(s.start * pattern_period_ps, s.end * pattern_period_ps, s.value)
             for s in self.canvas.segments),
            key=lambda s: s.start,
        )
        out_ps: list[Segment] = []
        for k in range(count):
            offset = k * pattern_period_ps
            if offset >= finish_ps_master:
                break
            for seg in one_period_ps:
                s, e = offset + seg.start, offset + seg.end
                if s >= finish_ps_master:
                    break
                out_ps.append(Segment(s, min(e, finish_ps_master), seg.value))
        if not out_ps:
            out_ps = [Segment(0.0, finish_ps_master, 0)]
        if out_ps[-1].end < finish_ps_master:
            out_ps.append(Segment(out_ps[-1].end, finish_ps_master, out_ps[-1].value))

        # Back to the parent canvas's period-unit coordinate system.
        return [
            Segment(s.start / self._master_period_ps, s.end / self._master_period_ps, s.value)
            for s in out_ps
        ]


# ══════════════════════════════════════════════════════════════════════════
# Window shell
# ══════════════════════════════════════════════════════════════════════════

class PwlEditorDialog(QDialog):
    """The 'Waveform Edit' window. Call exec_result() to run modally and
    get back a PWL spec dict ({'type': 'PWL', 'points': [...]}) or None if
    cancelled. Editing happens on a binary Segment list exactly like the
    digital editor; conversion to PWL points happens only in _on_save."""

    def __init__(self, port: str, spec: dict, tstop_str: str, vdd_v: str,
                 per_s: float | None = None, parent=None):
        super().__init__(parent)
        self.setWindowTitle('Waveform Edit')
        self.resize(820, 380)
        _apply_dark_dialog_style(self)

        self._vdd_token = vdd_v

        try:
            tstop_ps = _spice_val_to_float(tstop_str) * 1e12
        except ValueError:
            tstop_ps = 24.0
        finish_ps_fallback = max(1.0, round(tstop_ps))

        # Default span is 8 periods -- matching this codebase's existing
        # multi-period-default convention (lib/analog_subplot.py's
        # VISIBLE_PERIODS=8). Everything in this editor works in period
        # units (see module docstring); when PER truly is unknown, a
        # synthetic period is derived from tstop so the editing window's
        # absolute span still matches the old ps-only fallback exactly.
        if per_s and per_s > 0:
            self._period_ps = per_s * 1e12
        else:
            self._period_ps = finish_ps_fallback / 8.0
        raw_points = spec.get('points', []) if isinstance(spec, dict) else []
        # At least 8 periods, and always long enough to hold every existing
        # point plus one period after the last -- a 130-period Coverage
        # sequence used to be cut off at 8 periods, out of reach of zoom.
        self.finish_pu = max(8.0, math.ceil(pwl_points_extent_pu(raw_points, self._period_ps)) + 1.0)

        segments = (pwl_points_to_segments(raw_points, self.finish_pu, self._period_ps)
                    if raw_points else None)

        layout = QVBoxLayout(self)
        top = QHBoxLayout()
        top.addWidget(QLabel(f'Signal: <b>{port}</b>'))
        top.addStretch()
        layout.addLayout(top)

        shortcuts = QLabel(
            'Shift/A+click: add &nbsp; Ctrl/D+click: delete &nbsp; '
            'T+click: invert &nbsp; Drag: move/pan &nbsp; '
            'Ctrl+wheel: zoom &nbsp; Ctrl+F: fit &nbsp; Ctrl+0: reset &nbsp; '
            'Ctrl+Z/Y: undo/redo'
        )
        shortcuts.setTextFormat(Qt.RichText)
        shortcuts.setWordWrap(True)
        shortcuts.setStyleSheet(_SHORTCUTS_STYLE)
        layout.addWidget(shortcuts)

        self._cursor_lbl = QLabel(format_cursor_text(None, self._period_ps))
        self._cursor_lbl.setStyleSheet(_SHORTCUTS_STYLE)
        layout.addWidget(self._cursor_lbl)

        self.canvas = PwlCanvas(segments, finish_pu=self.finish_pu, period_ps=self._period_ps)
        self.canvas._vdd_label = vdd_v.strip("'")
        self.canvas.cursor_moved.connect(self._on_cursor_moved)
        layout.addWidget(self.canvas, stretch=1)

        btn_row = QHBoxLayout()
        pattern_btn = QPushButton('Set Repeating Pattern…')
        pattern_btn.clicked.connect(self._open_pattern_dialog)
        btn_row.addWidget(pattern_btn)
        btn_row.addStretch()
        save_btn = QPushButton('Save'); save_btn.setDefault(True)
        cancel_btn = QPushButton('Cancel')
        save_btn.clicked.connect(self._on_save)
        cancel_btn.clicked.connect(self.reject)
        btn_row.addWidget(save_btn)
        btn_row.addWidget(cancel_btn)
        layout.addLayout(btn_row)

        self._result_points: list | None = None
        self.canvas.setFocus(Qt.OtherFocusReason)

    def _on_cursor_moved(self, t_pu):
        self._cursor_lbl.setText(format_cursor_text(t_pu, self._period_ps))

    def _open_pattern_dialog(self):
        dlg = PeriodicPatternDialog(self.windowTitle(), self.finish_pu, self._period_ps, parent=self)
        if dlg.exec():
            self.canvas._push_undo()
            self.canvas.segments = dlg.tiled_segments()
            self.canvas.normalize_segments()
            self.canvas.update()

    def _on_save(self):
        self._result_points = segments_to_pwl_points(
            self.canvas.segments, self._vdd_token, self._period_ps,
        )
        self.accept()

    def exec_result(self) -> dict | None:
        if self.exec() and self._result_points is not None:
            return {'type': 'PWL', 'points': self._result_points}
        return None
