from __future__ import annotations

import copy
import math
import os
import sys
from pathlib import Path

from PySide6.QtCore import QEvent, QPoint, QPointF, QRectF, Qt, Signal
from PySide6.QtGui import (
    QAction, QColor, QContextMenuEvent, QFont, QFontMetrics, QKeySequence, QMouseEvent,
    QPainter, QPen, QShortcut, QWheelEvent,
)
from PySide6.QtWidgets import (
    QApplication,
    QDialog,
    QDialogButtonBox,
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMenu,
    QMessageBox,
    QPushButton,
    QRadioButton,
    QScrollBar,
    QSpinBox,
    QStyle,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from help_viewer import MarkdownHelpWindow
from lib.glbls import *

# SimLib/lib is inserted as a bare directory (not as a `lib` package) so its
# modules resolve as top-level names -- see the matching comment in
# wave_view.py for why this can't collide with this file's own `lib` package
# (imported just above for lib.glbls).
_SIMLIB_LIB = '/home/martin/IC_Design/Testbenches/NgSpice/SimLib/lib'
_DIGREPO_LIB = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'simlib', 'lib')
if os.path.isdir(_DIGREPO_LIB):            # a DigRepo copy uses its own SimLib
    _SIMLIB_LIB = _DIGREPO_LIB
if _SIMLIB_LIB not in sys.path:
    sys.path.insert(0, _SIMLIB_LIB)

from wave_data_model import (
    Segment,
    snap01,
    build_constants_map,
    expr_to_abs_time,
    expr_to_period_units,
    fmt_tm_expr,
    alpha_name_from_index,
    counting_sequence_values,
    WaveRow,
    ClockWaveRow,
    DigitalWaveRow,
)
from wave_selection import SelectionModel
from wave_reorder import move_block_up, move_block_down
from wave_duplicate import duplicate_digital_row
from wave_undo import UndoStack
from wave_context_menu import show_label_menu

SAVE_LOCATION = "../Resources/SimSpcs"

LEFT = 0
RIGHT = 1
NO_HANDLE = -1


def _mask_to_nbits(value: int, nbits: int) -> int:
    if nbits <= 0:
        return value
    return int(value) & ((1 << nbits) - 1)


class LabelEdit(QLineEdit):
    focused = Signal(object)

    def __init__(self, wave: "WaveRow", canvas: "WaveformCanvas", parent=None):
        super().__init__(parent)
        self.wave = wave
        self.canvas = canvas
        self.setText(wave.label_text)
        # Left-aligned so the hierarchy reads naturally start-to-end and, if
        # the column is too narrow, the (less useful) tail gets clipped
        # rather than the head.
        self.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        self.textChanged.connect(self._on_text_changed)
        self._set_normal_style()

    def _on_text_changed(self, text: str):
        self.wave.label_text = text

    def mousePressEvent(self, event: QMouseEvent):
        # Shift/Ctrl+click multi-selects instead of focusing the field.
        # Qt's click-to-focus happens BEFORE a widget's own mousePressEvent
        # runs (it's handled at the platform/QApplication level, not
        # something an override here can pre-empt by skipping super()), so
        # focusInEvent has already fired and called select_wave() by the
        # time we get here -- see the QApplication.keyboardModifiers() guard
        # there, which is what actually prevents it from clobbering the
        # multi-select anchor this toggle is about to compute.
        if event.button() == Qt.LeftButton and (
            event.modifiers() & (Qt.ShiftModifier | Qt.ControlModifier)
        ):
            self.canvas.setFocus(Qt.MouseFocusReason)
            self.canvas.toggle_wave_highlight(
                self.wave,
                shift=bool(event.modifiers() & Qt.ShiftModifier),
                ctrl=bool(event.modifiers() & Qt.ControlModifier),
            )
            return
        super().mousePressEvent(event)

    def focusInEvent(self, event):
        # Skip the focus-driven single-select if this focus change was
        # caused by a Shift/Ctrl+click -- mousePressEvent (which Qt runs
        # AFTER delivering focus) handles multi-select in that case, and
        # calling select_wave() here first would clobber its anchor before
        # it gets a chance to run. QFocusEvent carries no modifier info of
        # its own, so the live keyboard state is the only way to tell.
        mods = QApplication.keyboardModifiers()
        if not (mods & (Qt.ShiftModifier | Qt.ControlModifier)):
            self.focused.emit(self.wave)
        super().focusInEvent(event)

    def contextMenuEvent(self, event: QContextMenuEvent):
        self.canvas.show_label_context_menu(self.wave, event.globalPos())

    def _set_normal_style(self):
        self.setStyleSheet(
            "QLineEdit {"
            " background:#11161c;"
            " color:#d7e3f4;"
            " border:none;"
            " padding:2px 8px 2px 8px;"
            " font-size:14px;"
            "}"
            "QLineEdit:focus {"
            " border:2px solid #ffd166;"
            "}"
        )

    def _set_selected_style(self):
        self.setStyleSheet(
            "QLineEdit {"
            " background:#2a2417;"
            " color:#fff0c2;"
            " border:2px solid #ffd166;"
            " padding:2px 8px 2px 8px;"
            " font-size:14px;"
            "}"
        )

    def set_selected(self, selected: bool):
        if selected:
            self._set_selected_style()
        else:
            self._set_normal_style()


class WaveformCanvas(QWidget):
    selection_changed = Signal()
    waves_changed = Signal()
    undo_changed = Signal()

    def __init__(self):
        super().__init__()
        self.setMouseTracking(True)
        self.setFocusPolicy(Qt.StrongFocus)

        self.label_panel_width = 150
        self.right_margin = 20
        self.top_margin = 20
        self.bottom_margin = 40
        self.track_height = 60
        self.track_gap = 20
        self.axis_gap = 20

        self.startTm = 0.0
        self.finishTm = 32.0
        self.left_time = 0.0
        self.major_grid_px = 80.0
        self.minor_divisions = 4
        self.min_segment_time = 0.1
        self._initial_range_applied = False

        self.base_yaml_path: Path | None = None
        self.save_dir: Path | None = None
        self.base_data: dict = {}
        self.constants_list: list = [["PER", 1000]]
        self.constants_map: dict[str, float] = {"PER": 1000.0}
        self.finish_time_expr = "32*PER"
        self.clock_specs: list[dict] = []
        self._preserved_nonclock_waves: list[DigitalWaveRow] = []
        # Per-signal remembered pattern (segments, period_length, delay_periods)
        # from the last "Set Repeating Pattern" invocation, keyed by label_text.
        self._last_period_patterns: dict[str, tuple] = {}

        common_wave_color = QColor("#7ee787")
        self.wave_pen = QPen(common_wave_color, 2.0)
        self.frame_pen = QPen(QColor("#cbd5e1"), 1.5)
        self.major_grid_pen = QPen(QColor(70, 95, 112), 1)
        self.minor_grid_pen = QPen(QColor(45, 60, 72), 1)
        self.text_pen = QPen(QColor("#9fb3c8"))
        self.tick_pen = QPen(QColor("#9fb3c8"), 1)
        self.axis_text_pen = QPen(QColor("#d7e3f4"))
        self.selected_outline_pen = QPen(QColor("#ffd166"), 2.0)
        self.handle_overlay_brush = QColor(126, 231, 135, 50)

        self.waves: list[WaveRow] = []
        self._selection = SelectionModel()
        self._undo_stack = UndoStack(self._snapshot, self._restore_snapshot)
        self.current_action_key: str | None = None
        self.next_added_signal_index = 0

        self.label_edits: dict[WaveRow, LabelEdit] = {}
        self.selected_handle = (NO_HANDLE, -1)
        self.dragging_wave: DigitalWaveRow | None = None
        self.panning = False
        self.last_mouse_pos = QPoint()
        self.press_pos: QPoint | None = None
        self.press_wave: WaveRow | None = None
        self.press_moved = False
        self.click_drag_threshold = 6

        self.hbar = QScrollBar(Qt.Horizontal, self)
        self.vbar = QScrollBar(Qt.Vertical, self)
        self.hbar.valueChanged.connect(self._on_hscroll)
        self.vbar.valueChanged.connect(self._on_vscroll)

        self.overlay = QWidget(self)
        self.overlay.setAttribute(Qt.WA_StyledBackground, True)
        self.overlay.setStyleSheet("background:#11161c; border-right:1px solid #344454;")
        self.overlay.show()

        # Label column auto-widens to fit the widest current label, capped
        # at 25% of the window width; beyond that, label_hbar pans the
        # (widened) label widgets left/right within the fixed-size overlay,
        # which clips anything outside its own bounds automatically.
        self._label_full_width: int = 150
        self._label_scroll_px: int = 0
        self.label_hbar = QScrollBar(Qt.Horizontal, self.overlay)
        self.label_hbar.hide()
        self.label_hbar.setStyleSheet("""
            QScrollBar:horizontal { background: #0d1117; height: 10px; margin: 0; }
            QScrollBar::handle:horizontal { background: #344454; min-width: 20px;
                                            border-radius: 3px; }
            QScrollBar::handle:horizontal:hover { background: #4a6578; }
            QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal { width: 0; }
        """)
        self.label_hbar.valueChanged.connect(self._on_label_hscroll)

        self.load_default_state()
        self.update_scrollbars()
        self.refresh_label_layout()

    def load_default_state(self):
        self.constants_list = [["PER", 1000]]
        self.constants_map = {"PER": 1000.0}
        self.finish_time_expr = "32*PER"
        self.finishTm = expr_to_period_units(self.finish_time_expr, self.constants_map)
        self.clock_specs = [{"clkNm": "CLK", "initVal": 0, "per": "PER", "delay": 0}]
        self._preserved_nonclock_waves = [
            DigitalWaveRow("INIT", [Segment(0.0, 1.1, 1), Segment(1.1, self.finishTm, 0)], editable=True),
            DigitalWaveRow("CNT", [Segment(0.0, 1.2, 0), Segment(1.2, 18.1, 1), Segment(18.1, self.finishTm, 0)], editable=True),
            DigitalWaveRow("A", [Segment(0.0, self.finishTm, 0)], editable=True),
        ]
        self.rebuild_waves_from_specs()

    def _preserve_nonclock_waves(self):
        # nbits/fmt must be carried over explicitly -- DigitalWaveRow defaults
        # to nbits=1/fmt="hex", so omitting them here silently resets every
        # preserved wave back to 1-bit on the next snapshot. Pre-existing gap
        # that stayed invisible until Generate Counting Sequence became the
        # first thing in this file to ever produce nbits>1.
        self._preserved_nonclock_waves = []
        for wave in self.waves:
            if isinstance(wave, DigitalWaveRow):
                dw = DigitalWaveRow(
                    wave.label_text,
                    [Segment(seg.start, seg.end, seg.value) for seg in wave.segments],
                    editable=wave.editable,
                    nbits=wave.nbits,
                )
                dw.fmt = wave.fmt
                self._preserved_nonclock_waves.append(dw)

    def reconstruct_digital_waves_from_timespcs(self, dct: dict) -> list[DigitalWaveRow]:
        timespcs = dct.get("TimeSpcs", [])
        if not isinstance(timespcs, list) or not timespcs:
            return []

        transitions_by_signal: dict[str, list[tuple[float, int]]] = {}
        signal_order: list[str] = []

        clock_names = {str(clk.get("clkNm")) for clk in self.clock_specs if isinstance(clk, dict)}

        for entry in timespcs:
            if not isinstance(entry, dict):
                continue

            tm_expr = entry.get("tm", 0)
            tm = expr_to_period_units(tm_expr, self.constants_map)

            vls = entry.get("vls", [])
            if not isinstance(vls, list):
                continue

            for item in vls:
                if isinstance(item, (list, tuple)) and len(item) == 2:
                    sig_name = str(item[0])
                    sig_val = int(item[1])

                    if sig_name in clock_names:
                        continue

                    if sig_name not in transitions_by_signal:
                        transitions_by_signal[sig_name] = []
                        signal_order.append(sig_name)

                    transitions_by_signal[sig_name].append((tm, sig_val))

        waves: list[DigitalWaveRow] = []

        for sig_name in signal_order:
            items = transitions_by_signal[sig_name]
            items.sort(key=lambda x: x[0])

            deduped: list[tuple[float, int]] = []
            for tm, val in items:
                tm = snap01(tm)
                if deduped and abs(deduped[-1][0] - tm) < 1e-9:
                    deduped[-1] = (tm, val)
                else:
                    deduped.append((tm, val))

            if not deduped:
                continue

            if deduped[0][0] > 0.0:
                deduped.insert(0, (0.0, deduped[0][1]))
            elif deduped[0][0] < 0.0:
                deduped[0] = (0.0, deduped[0][1])

            segments: list[Segment] = []
            for i, (tm, val) in enumerate(deduped):
                start = tm
                end = deduped[i + 1][0] if i + 1 < len(deduped) else self.finishTm
                if end <= start:
                    continue
                segments.append(Segment(start, end, int(val)))

            if not segments:
                continue

            wave = DigitalWaveRow(sig_name, segments, editable=True)
            self.normalize_segments(wave)
            waves.append(wave)

        return waves

    def rebuild_waves_from_specs(self):
        self.waves = []

        for clk in self.clock_specs:
            clk_name = str(clk.get("clkNm", "CLK"))
            init_val = int(clk.get("initVal", 0))
            per_expr = clk.get("per", "PER")
            delay_expr = clk.get("delay", 0)

            period = expr_to_period_units(per_expr, self.constants_map)
            delay = expr_to_period_units(delay_expr, self.constants_map)

            cw = ClockWaveRow(clk_name)
            cw.start_high = bool(init_val)
            cw.per_expr = per_expr
            cw.delay_expr = delay_expr
            cw.period = period
            cw.delay = delay
            self.waves.append(cw)

        if not self._preserved_nonclock_waves:
            self._preserved_nonclock_waves = [
                DigitalWaveRow("INIT", [Segment(0.0, 1.1, 1), Segment(1.1, self.finishTm, 0)], editable=True)
            ]

        for wave in self._preserved_nonclock_waves:
            if wave.segments:
                wave.segments[0].start = 0.0
                wave.segments[-1].end = self.finishTm
                self.normalize_segments(wave)
            self.waves.append(wave)

        self._advance_added_name_counter()
        self._rebuild_label_widgets()

    def _advance_added_name_counter(self):
        used = {w.label_text for w in self.waves}
        idx = 0
        while alpha_name_from_index(idx) in used:
            idx += 1
        self.next_added_signal_index = idx

    def _rebuild_label_widgets(self):
        for edit in self.label_edits.values():
            edit.deleteLater()
        self.label_edits.clear()
        self._selection.clear()

    def showEvent(self, event):
        super().showEvent(event)
        if not self._initial_range_applied and self.width() > 50:
            self.show_range(0.0, min(10.0, self.finishTm))
            self._initial_range_applied = True

    def waveform_left_x(self) -> int:
        return self.label_panel_width

    def waveform_right_x(self) -> int:
        return self.width() - self.vbar.width() - self.right_margin

    def waveform_width(self) -> float:
        return max(1.0, self.waveform_right_x() - self.waveform_left_x())

    def content_height(self) -> int:
        if not self.waves:
            return self.top_margin + self.bottom_margin
        last_y = self.row_y(len(self.waves) - 1)
        return int(last_y + self.track_height + self.axis_gap + 30 + self.bottom_margin)

    def row_y(self, index: int) -> int:
        return self.top_margin + index * (self.track_height + self.track_gap)

    def visible_time_span(self) -> float:
        return self.waveform_width() / self.major_grid_px

    def clamp_left_time(self):
        visible = self.visible_time_span()
        max_left = max(self.startTm, self.finishTm - visible)
        self.left_time = max(self.startTm, min(max_left, self.left_time))

    def time_to_x(self, t: float) -> float:
        return self.waveform_left_x() + (t - self.left_time) * self.major_grid_px

    def x_to_time(self, x: float) -> float:
        return self.left_time + (x - self.waveform_left_x()) / self.major_grid_px

    def y_offset(self) -> int:
        return self.vbar.value()

    def viewport_row_y(self, index: int) -> int:
        return self.row_y(index) - self.y_offset()

    def axis_y(self) -> int:
        if not self.waves:
            return self.top_margin + self.axis_gap - self.y_offset()
        return self.row_y(len(self.waves) - 1) + self.track_height + self.axis_gap - self.y_offset()

    def next_default_signal_name(self) -> str:
        while True:
            name = alpha_name_from_index(self.next_added_signal_index)
            self.next_added_signal_index += 1
            if all(w.label_text != name for w in self.waves):
                return name

    def create_default_added_wave(self) -> DigitalWaveRow:
        label = self.next_default_signal_name()
        segments = [
            Segment(0.0, 1.0, 0),
            Segment(1.0, self.finishTm, 1),
        ]
        return DigitalWaveRow(label, segments, editable=True)

    def add_wave(self):
        self._push_undo()
        wave = self.create_default_added_wave()
        self.waves.append(wave)
        self.update_scrollbars()
        self.refresh_label_layout()
        self.update()
        self.waves_changed.emit()

    def delete_selected_wave(self):
        """Delete every currently selected wave (bulk-capable: pulled forward
        from the Tier 3 bulk-delete unification, since Tier 2's multi-select
        for this file made a single-item-only delete immediately
        inconsistent with the rest of the UI)."""
        if not self._selection.selected:
            return
        self._push_undo()
        for wave in list(self._selection.selected):
            edit = self.label_edits.pop(wave, None)
            if edit is not None:
                edit.deleteLater()
            if wave in self.waves:
                self.waves.remove(wave)
            if isinstance(wave, ClockWaveRow):
                # Otherwise the next rebuild_waves_from_specs() call (undo,
                # redo, duplicate, move) silently resurrects this clock --
                # self.waves is no longer the source of truth once specs
                # exist, clock_specs is.
                self.clock_specs = [
                    spec for spec in self.clock_specs
                    if str(spec.get("clkNm", "")) != wave.label_text
                ]
        self._selection.clear()

        self.update_scrollbars()
        self.refresh_label_layout()
        self.update()
        self.selection_changed.emit()
        self.waves_changed.emit()

    def duplicate_selected_wave(self):
        """Duplicate the selected editable wave, inserted right after the
        original. Ported from Swift's reference implementation; like there,
        operates on a single target even if multiple waves are selected
        (picks whichever one iterates first)."""
        original = next(iter(self._selection.selected), None)
        if not isinstance(original, DigitalWaveRow):
            return
        self._push_undo()
        new_wave = duplicate_digital_row(original)
        if original in self.waves:
            self.waves.insert(self.waves.index(original) + 1, new_wave)
        else:
            self.waves.append(new_wave)
        self.update_scrollbars()
        self.refresh_label_layout()
        self.select_wave(new_wave)
        self.update()
        self.waves_changed.emit()

    def set_repeating_pattern(self, parent: QWidget | None = None) -> bool:
        """Open the periodic-pattern editor and repeat the result to finishTm.
        Ported from Swift/TwosCmplt's tools/waveform_edit.py.

        Returns True if a pattern was applied, False otherwise.
        """
        target = next(iter(self._selection.selected), None)
        if not isinstance(target, DigitalWaveRow) or not target.editable:
            QMessageBox.information(
                parent or self.window(),
                "No editable wave selected",
                "Select an editable input waveform before setting a repeating pattern.",
            )
            return False

        nbits = target.nbits
        # Preserve the current initial value from the waveform editor so the
        # repeating pattern (and any delay segment) starts from the same level.
        current_init = _mask_to_nbits(
            target.segments[0].value if target.segments else 0, nbits
        )
        # Initialize the periodic editor with the first 8 clock periods of the
        # waveform editor's current waveform, so the dialog matches what the user
        # already sees. Fall back to the stored pattern only if extraction fails.
        period_count = PeriodicPatternDialog.DEFAULT_PERIOD_COUNT
        period_length = float(period_count)
        initial_segments: list[Segment] = []
        for seg in target.segments:
            if seg.end <= 0:
                continue
            if seg.start >= period_length:
                break
            start = max(0.0, seg.start)
            end = min(period_length, seg.end)
            initial_segments.append(Segment(start, end, _mask_to_nbits(seg.value, nbits)))
        if initial_segments:
            initial_segments[0] = Segment(0.0, initial_segments[0].end, initial_segments[0].value)
            initial_segments[-1] = Segment(initial_segments[-1].start, period_length, initial_segments[-1].value)
            last_pattern: tuple[list[Segment], float] | None = (initial_segments, period_length)
        else:
            # _last_period_patterns stores a 3-tuple (segments, length, delay_periods);
            # PeriodicPatternDialog only needs the segments and length.
            stored_pattern = self._last_period_patterns.get(target.label_text)
            last_pattern = stored_pattern[:2] if stored_pattern is not None else None
        dlg = PeriodicPatternDialog(
            target.label_text,
            nbits,
            self.finishTm,
            parent=parent or self.window(),
            last_pattern=last_pattern,
            initial_value=current_init,
        )
        if dlg.exec() != QDialog.Accepted:
            return False

        pattern = dlg.get_pattern()
        if pattern is None:
            return False

        period_segments, period_length, delay_periods, nbits = pattern
        if period_length <= 0:
            return False

        self._last_period_patterns[target.label_text] = (period_segments, period_length, delay_periods)

        self._push_undo()
        repeated: list[Segment] = []
        # Use the waveform editor's original initial value (passed in as current_init)
        # so the repeated pattern starts at the same level the signal already had.
        init_val = _mask_to_nbits(current_init, nbits)
        delay_end = delay_periods * period_length

        if delay_end > 0:
            end = min(delay_end, self.finishTm)
            if end > 0:
                repeated.append(Segment(0.0, end, init_val))

        k = 0
        while delay_end + k * period_length < self.finishTm:
            offset = delay_end + k * period_length
            for s in period_segments:
                start = offset + s.start
                val = _mask_to_nbits(s.value, nbits)
                end = offset + s.end
                if start >= self.finishTm:
                    break
                end = min(end, self.finishTm)
                if end > start:
                    repeated.append(Segment(start, end, val))
            k += 1

        target.segments = repeated
        target.nbits = nbits
        self.normalize_segments(target)
        self.update()
        self.refresh_label_layout()
        self.waves_changed.emit()
        return True

    def generate_counting_sequence(self, parent: QWidget | None = None) -> bool:
        """Open the counting-sequence generator and apply it to the selected
        wave. Ported from Swift/TwosCmplt's tools/waveform_edit.py.

        Returns True if a sequence was applied, False otherwise.

        Unlike the Swift reference, there is no self._signal_nbits override
        table here (that's bookkeeping fed by Swift's wave_display.py node
        selector, which this file has no equivalent of), and no other path
        in this file ever widens a wave past nbits=1 either -- so the
        dialog's own "Bits" spinner is the sole source of the width, read
        back here (not target.nbits, which is only ever 1 going in).
        """
        target = next(iter(self._selection.selected), None)
        if not isinstance(target, DigitalWaveRow) or not target.editable:
            QMessageBox.information(
                parent or self.window(),
                "No editable wave selected",
                "Select an editable input waveform before generating a counting sequence.",
            )
            return False

        dlg = GenerateCountingSequenceDialog(
            target.label_text,
            target.nbits,
            self.finishTm,
            self.constants_map,
            parent=parent or self.window(),
        )
        if dlg.exec() != QDialog.Accepted:
            return False

        result = dlg.get_sequence()
        if result is None:
            return False
        sequence, merge = result
        if not sequence:
            return False

        nbits = dlg.nbits
        # Push BEFORE mutating anything, including nbits itself: this file's
        # waves default to nbits=1 with the Bits spinner as the only way to
        # widen one, so unlike Swift's reference (where the equivalent
        # reassignment is normally a no-op -- nbits there almost always
        # already matches the external signal_nbits table) this can be a
        # real, observable change. Pushing after would snapshot the OLD
        # segments paired with the NEW nbits -- an inconsistent state that
        # undo would then restore.
        self._push_undo()
        target.nbits = nbits

        if merge:
            # Build existing transitions and merge with generated ones
            existing: dict[float, int] = {seg.start: seg.value for seg in target.segments}
            for tm, val in sequence:
                existing[tm] = _mask_to_nbits(val, nbits)
            times = sorted(existing.keys())
            new_segments: list[Segment] = []
            for i, tm in enumerate(times):
                start = tm
                end = times[i + 1] if i + 1 < len(times) else self.finishTm
                if end <= start:
                    continue
                new_segments.append(Segment(start, end, _mask_to_nbits(existing[tm], nbits)))
            target.segments = new_segments
        else:
            # Replace with the generated sequence
            target.segments = []
            for i, (tm, val) in enumerate(sequence):
                end = sequence[i + 1][0] if i + 1 < len(sequence) else self.finishTm
                if end <= tm:
                    continue
                target.segments.append(Segment(tm, end, _mask_to_nbits(val, nbits)))

        self.normalize_segments(target)
        self.update()
        self.refresh_label_layout()
        self.waves_changed.emit()
        return True

    def _selected_indices(self) -> list:
        return sorted(i for i, w in enumerate(self.waves) if w in self._selection.selected)

    def move_selection_up(self):
        indices = self._selected_indices()
        if not indices or indices[0] == 0:
            return
        self._push_undo()
        move_block_up(self.waves, indices)
        self.refresh_label_layout()
        self.update()
        self.waves_changed.emit()

    def move_selection_down(self):
        indices = self._selected_indices()
        if not indices or indices[-1] >= len(self.waves) - 1:
            return
        self._push_undo()
        move_block_down(self.waves, indices)
        self.refresh_label_layout()
        self.update()
        self.waves_changed.emit()

    def show_label_context_menu(self, wave: WaveRow, global_pos):
        sel = [w for w in self.waves if w in self._selection.selected]
        show_label_menu(
            self, wave, global_pos, selected=sel,
            delete_single_fn=self._delete_single_wave,
            delete_bulk_fn=self.delete_selected_wave,
            duplicate_fn=self._duplicate_single_wave if isinstance(wave, DigitalWaveRow) else None,
            move_up_fn=self.move_selection_up, move_down_fn=self.move_selection_down,
        )

    def _delete_single_wave(self, wave: WaveRow):
        self._selection.select_only(wave)
        self.delete_selected_wave()

    def _duplicate_single_wave(self, wave: WaveRow):
        self._selection.select_only(wave)
        self.duplicate_selected_wave()

    def zoom_full(self):
        self.show_range(0.0, min(10.0, self.finishTm))

    def show_range(self, t0: float, t1: float):
        visible_time = max(0.1, t1 - t0)
        self.major_grid_px = self.waveform_width() / visible_time
        self.left_time = t0
        self.clamp_left_time()
        self.update_scrollbars()
        self.refresh_label_layout()
        self.update()

    def select_wave(self, wave: WaveRow | None):
        """Unconditionally select exactly `wave` (or clear if None) -- used
        for plot-area clicks and keyboard-focus navigation, where re-landing
        on the same wave must not toggle it off (unlike toggle_wave_highlight,
        used for Shift/Ctrl+click multi-select in the label panel)."""
        if wave is None:
            self._selection.clear()
        else:
            self._selection.select_only(wave)
        for w, edit in self.label_edits.items():
            edit.set_selected(w in self._selection.selected)
        self.selection_changed.emit()
        self.update()

    def clear_selection(self):
        self.select_wave(None)

    def toggle_wave_highlight(self, wave: WaveRow, shift: bool, ctrl: bool = False):
        """Shift/Ctrl+click multi-select from the label panel (see LabelEdit)."""
        self._selection.toggle(wave, shift, ctrl, ordered_items=self.waves)
        for w, edit in self.label_edits.items():
            edit.set_selected(w in self._selection.selected)
        self.selection_changed.emit()
        self.update()

    def ensure_label(self, wave: WaveRow):
        if wave not in self.label_edits:
            edit = LabelEdit(wave, self, self.overlay)
            edit.focused.connect(self.select_wave)
            if isinstance(wave, ClockWaveRow):
                edit.setReadOnly(True)
            self.label_edits[wave] = edit
            edit.show()
        return self.label_edits[wave]

    def _measure_max_label_width(self) -> int:
        font = QFont()
        font.setPixelSize(14)
        fm = QFontMetrics(font)
        if not self.waves:
            return 100
        return max(fm.horizontalAdvance(w.label_text) for w in self.waves)

    def _update_label_panel_width(self):
        max_text_w = self._measure_max_label_width()
        needed = max_text_w + 40
        max_allowed = max(150, int(0.25 * self.width()))
        self._label_full_width = max(150, needed)
        if needed <= max_allowed:
            self.label_panel_width = max(150, needed)
            self._label_scroll_px = 0
            self.label_hbar.blockSignals(True)
            self.label_hbar.setValue(0)
            self.label_hbar.blockSignals(False)
            self.label_hbar.hide()
        else:
            self.label_panel_width = max_allowed
            overhang = needed - max_allowed
            if self._label_scroll_px > overhang:
                self._label_scroll_px = overhang
            self.label_hbar.blockSignals(True)
            self.label_hbar.setRange(0, overhang)
            self.label_hbar.setPageStep(max(1, max_allowed // 4))
            self.label_hbar.setValue(self._label_scroll_px)
            self.label_hbar.blockSignals(False)
            self.label_hbar.show()

    def _on_label_hscroll(self, value: int):
        self._label_scroll_px = value
        self.refresh_label_layout()

    def _position_scrollbars(self):
        sbw = self.style().pixelMetric(QStyle.PixelMetric.PM_ScrollBarExtent)
        self.vbar.setGeometry(self.width() - sbw, 0, sbw, self.height() - sbw)
        # Confined to the plot region (right of the label column): this bar
        # only pans the time axis, so it must not extend under the labels.
        self.hbar.setGeometry(
            self.label_panel_width, self.height() - sbw,
            max(0, self.width() - sbw - self.label_panel_width), sbw,
        )

    def refresh_label_layout(self):
        self._update_label_panel_width()

        hbh = self.hbar.height()
        overlay_h = max(0, self.height() - hbh)
        self.overlay.setGeometry(0, 0, self.label_panel_width, overlay_h)

        if not self.label_hbar.isHidden():
            y = max(0, overlay_h - 10 - 2)
            self.label_hbar.setGeometry(8, y, self.label_panel_width - 16, 10)
            # LabelEdits are created lazily (ensure_label), after label_hbar --
            # Qt stacks later-created siblings on top by default, which would
            # otherwise hide this scrollbar behind the label widgets.
            self.label_hbar.raise_()

        lbl_w = max(self._label_full_width - 16, self.label_panel_width - 16)
        lbl_x = 8 - self._label_scroll_px
        for i, wave in enumerate(self.waves):
            edit = self.ensure_label(wave)
            y = self.viewport_row_y(i)
            edit.setGeometry(lbl_x, y, lbl_w, self.track_height)
            edit.set_selected(wave in self._selection.selected)

        self._position_scrollbars()

    def resizeEvent(self, event):
        self._position_scrollbars()

        if self._initial_range_applied:
            visible = max(0.1, self.visible_time_span())
            old_left = self.left_time
            self.major_grid_px = self.waveform_width() / visible
            self.left_time = old_left
            self.clamp_left_time()

        self.update_scrollbars()
        self.refresh_label_layout()
        super().resizeEvent(event)

    def update_scrollbars(self):
        visible = self.visible_time_span()
        max_left = max(self.startTm, self.finishTm - visible)
        self.clamp_left_time()

        self.hbar.blockSignals(True)
        self.hbar.setRange(0, 100000)
        if max_left <= self.startTm + 1e-12:
            self.hbar.setValue(0)
            self.hbar.setPageStep(100000)
        else:
            frac = (self.left_time - self.startTm) / (max_left - self.startTm)
            self.hbar.setPageStep(max(1, int(100000 * visible / max(visible, self.finishTm - self.startTm))))
            self.hbar.setValue(int(round(frac * 100000)))
        self.hbar.blockSignals(False)

        viewport_h = max(1, self.height() - self.hbar.height())
        content_h = self.content_height()

        self.vbar.blockSignals(True)
        self.vbar.setRange(0, max(0, content_h - viewport_h))
        self.vbar.setPageStep(viewport_h)
        self.vbar.blockSignals(False)

    def _on_hscroll(self, value: int):
        visible = self.visible_time_span()
        max_left = max(self.startTm, self.finishTm - visible)
        if max_left <= self.startTm + 1e-12:
            self.left_time = self.startTm
        else:
            frac = value / 100000.0
            self.left_time = self.startTm + frac * (max_left - self.startTm)
        self.refresh_label_layout()
        self.update()

    def _on_vscroll(self, _value: int):
        self.refresh_label_layout()
        self.update()

    def snap_time_01(self, t: float) -> float:
        return snap01(t)

    def wave_rect(self, index: int) -> QRectF:
        return QRectF(
            self.waveform_left_x(),
            self.viewport_row_y(index),
            self.waveform_width(),
            self.track_height,
        )

    def handle_at(self, wave: DigitalWaveRow, x: float, y: float) -> tuple[int, int]:
        if not wave.editable:
            return NO_HANDLE, -1
        row_index = self.waves.index(wave)
        rect = self.wave_rect(row_index)
        if not rect.adjusted(-8, 0, 8, 0).contains(QPointF(x, y)):
            return NO_HANDLE, -1

        for i, s in enumerate(wave.segments):
            x1 = self.time_to_x(s.start)
            x2 = self.time_to_x(s.end)
            if i > 0 and abs(x - x1) <= 7:
                return LEFT, i
            if i < len(wave.segments) - 1 and abs(x - x2) <= 7:
                return RIGHT, i
        return NO_HANDLE, -1

    def edge_index_at(self, wave: DigitalWaveRow, x: float, y: float) -> int:
        row_index = self.waves.index(wave)
        rect = self.wave_rect(row_index)
        if not rect.adjusted(-8, 0, 8, 0).contains(QPointF(x, y)):
            return -1

        for i in range(1, len(wave.segments)):
            edge_t = wave.segments[i].start
            xv = self.time_to_x(edge_t)
            if abs(x - xv) <= 6:
                return i
        return -1

    def wave_at(self, pos: QPoint) -> WaveRow | None:
        x = pos.x()
        y = pos.y()
        if x < self.waveform_left_x():
            return None
        for i, wave in enumerate(self.waves):
            if self.wave_rect(i).contains(QPointF(x, y)):
                return wave
        return None

    def click_hits_label_editor(self, pos: QPoint) -> bool:
        child = self.childAt(pos)
        return isinstance(child, QLineEdit)

    def normalize_segments(self, wave: DigitalWaveRow):
        if not wave.segments:
            return

        wave.segments.sort(key=lambda s: (s.start, s.end))
        wave.segments[0].start = self.startTm

        for i, seg in enumerate(wave.segments):
            seg.start = snap01(seg.start)
            seg.end = snap01(seg.end)

            if i == 0:
                seg.start = self.startTm
            else:
                seg.start = wave.segments[i - 1].end

            if seg.end < seg.start + self.min_segment_time:
                seg.end = snap01(seg.start + self.min_segment_time)

        for i in range(len(wave.segments) - 1):
            wave.segments[i + 1].start = wave.segments[i].end

        wave.segments[-1].end = self.finishTm

    def insert_edge(self, wave: DigitalWaveRow, t: float):
        if not wave.editable:
            return

        t = self.snap_time_01(t)
        t = max(self.startTm, min(self.finishTm, t))
        if t <= self.startTm or t >= self.finishTm:
            return

        for i in range(1, len(wave.segments)):
            if abs(wave.segments[i].start - t) < 1e-9:
                return

        for i, seg in enumerate(wave.segments):
            if seg.start < t < seg.end:
                self._push_undo()
                old_end = seg.end
                old_value = seg.value
                seg.end = t
                # 1-bit: implied alternation, matches a real digital toggle
                # signal -- everything after this point flips. Multi-bit has
                # no such implied semantics (there's no "the opposite value"
                # of e.g. 5), so just increment the one new segment and leave
                # everything after it as the user already set it.
                if wave.nbits == 1:
                    new_value = 1 - old_value
                    wave.segments.insert(i + 1, Segment(t, old_end, new_value))
                    for j in range(i + 2, len(wave.segments)):
                        wave.segments[j].value = 1 - wave.segments[j - 1].value
                else:
                    new_value = old_value + 1
                    wave.segments.insert(i + 1, Segment(t, old_end, new_value))
                self.normalize_segments(wave)
                self.update()
                return

    def delete_edge(self, wave: DigitalWaveRow, edge_index: int):
        if not wave.editable:
            return
        if edge_index <= 0 or edge_index >= len(wave.segments):
            return

        self._push_undo()
        left = wave.segments[edge_index - 1]
        current = wave.segments[edge_index]
        left.end = current.end
        del wave.segments[edge_index]

        # See insert_edge: the cascade-flip only makes sense as "implied
        # alternation" for a 1-bit toggle signal. Multi-bit segments after
        # the deleted edge keep whatever values they already had.
        if wave.nbits == 1:
            for j in range(edge_index, len(wave.segments)):
                wave.segments[j].value = 1 - wave.segments[j - 1].value

        self.normalize_segments(wave)
        self.update()

    def _open_value_dialog(self, wave: DigitalWaveRow, seg_index: int):
        """v+click a segment: set its value (and optionally widen nbits) via
        ValueEditDialog. Ported from Swift/TwosCmplt's tools/waveform_edit.py."""
        self.current_action_key = None
        dlg = ValueEditDialog(
            wave.label_text,
            wave.segments[seg_index].value,
            wave.nbits,
            self.window(),
        )
        if dlg.exec() == QDialog.Accepted and dlg.result_value is not None:
            self._push_undo()
            nbits = max(1, dlg.result_nbits)
            wave.nbits = nbits
            wave.segments[seg_index].value = _mask_to_nbits(dlg.result_value, nbits)
            self.clear_selection()
            self.normalize_segments(wave)
            self.update()

    def move_edge_in_wave(self, wave: DigitalWaveRow, index: int, handle: int, new_t: float):
        new_t = self.snap_time_01(new_t)
        new_t = max(self.startTm, min(self.finishTm, new_t))

        if handle == LEFT and index > 0:
            left = wave.segments[index - 1]
            cur = wave.segments[index]
            lo = left.start + self.min_segment_time
            hi = cur.end - self.min_segment_time
            new_t = max(lo, min(hi, new_t))
            left.end = new_t
            cur.start = new_t

        elif handle == RIGHT and index < len(wave.segments) - 1:
            cur = wave.segments[index]
            right = wave.segments[index + 1]
            lo = cur.start + self.min_segment_time
            hi = right.end - self.min_segment_time
            new_t = max(lo, min(hi, new_t))
            cur.end = new_t
            right.start = new_t

        self.normalize_segments(wave)
        self.update()

    def mousePressEvent(self, event: QMouseEvent):
        self.setFocus(Qt.MouseFocusReason)
        pos = event.position().toPoint()
        self.last_mouse_pos = pos
        self.press_pos = pos
        self.press_wave = self.wave_at(pos)
        self.press_moved = False

        wave = self.press_wave

        if wave is not None:
            self.select_wave(wave)

            if isinstance(wave, DigitalWaveRow):
                clicked_t = self.x_to_time(pos.x())

                key_add_mode = self.current_action_key == "a"
                key_del_mode = self.current_action_key == "d"
                mod_add_mode = bool(event.modifiers() & Qt.ShiftModifier)
                mod_del_mode = bool(event.modifiers() & Qt.ControlModifier)

                add_mode = key_add_mode or mod_add_mode
                del_mode = key_del_mode or mod_del_mode

                if add_mode:
                    self.insert_edge(wave, clicked_t)
                    self.press_wave = None
                    return

                if del_mode:
                    edge_index = self.edge_index_at(wave, pos.x(), pos.y())
                    if edge_index != -1:
                        self.delete_edge(wave, edge_index)
                    self.press_wave = None
                    return

                if self.current_action_key == "v":
                    for idx, seg in enumerate(wave.segments):
                        if seg.start <= clicked_t <= seg.end:
                            self._open_value_dialog(wave, idx)
                            break
                    self.press_wave = None
                    return

                handle, index = self.handle_at(wave, pos.x(), pos.y())
                if handle != NO_HANDLE:
                    self._push_undo()
                    self.dragging_wave = wave
                    self.selected_handle = (handle, index)
                    self.setCursor(Qt.SplitHCursor)
                    self.press_wave = None
                    return

            if event.button() == Qt.LeftButton:
                self.panning = True
                self.setCursor(Qt.ClosedHandCursor)
                return

        if pos.x() < self.waveform_left_x():
            if not self.click_hits_label_editor(pos):
                self.clear_selection()
            self.press_wave = None
            return

        if event.button() == Qt.LeftButton:
            self.clear_selection()
            self.panning = True
            self.setCursor(Qt.ClosedHandCursor)
            return

        self.clear_selection()
        self.press_wave = None

    def mouseMoveEvent(self, event: QMouseEvent):
        pos = event.position().toPoint()

        if self.press_pos is not None:
            if (pos - self.press_pos).manhattanLength() > self.click_drag_threshold:
                self.press_moved = True

        if self.dragging_wave is not None:
            handle, index = self.selected_handle
            t = self.x_to_time(pos.x())
            self.move_edge_in_wave(self.dragging_wave, index, handle, t)
            return

        if self.panning:
            dx = pos.x() - self.last_mouse_pos.x()
            if abs(dx) > 0:
                self.left_time -= dx / self.major_grid_px
                self.clamp_left_time()
                self.update_scrollbars()
                self.refresh_label_layout()
                self.update()
            self.last_mouse_pos = pos
            return

        wave = self.wave_at(pos)
        if isinstance(wave, DigitalWaveRow):
            handle, _ = self.handle_at(wave, pos.x(), pos.y())
            self.setCursor(Qt.SplitHCursor if handle != NO_HANDLE else Qt.ArrowCursor)
        else:
            self.setCursor(Qt.ArrowCursor)

    def mouseReleaseEvent(self, event: QMouseEvent):
        released_wave = self.wave_at(event.position().toPoint())

        did_click_wave = (
            event.button() == Qt.LeftButton
            and self.press_wave is not None
            and released_wave is self.press_wave
            and not self.press_moved
            and self.dragging_wave is None
            and self.current_action_key == "t"
        )

        self.dragging_wave = None
        self.selected_handle = (NO_HANDLE, -1)

        if self.panning:
            self.panning = False
            self.unsetCursor()
        else:
            self.setCursor(Qt.ArrowCursor)

        if did_click_wave:
            self._push_undo()
            self.press_wave.toggle_start_value()
            self.update()
            self.waves_changed.emit()

        self.press_pos = None
        self.press_wave = None
        self.press_moved = False

    def wheelEvent(self, event: QWheelEvent):
        if event.modifiers() & Qt.ControlModifier:
            event.accept()

            vp_x = float(event.position().x())
            if vp_x < self.waveform_left_x():
                vp_x = float(self.waveform_left_x())

            anchor_t = self.x_to_time(vp_x)
            angle = event.angleDelta().y()
            if angle == 0:
                return

            factor = 1.15 if angle > 0 else (1.0 / 1.15)
            old_major = self.major_grid_px
            proposed_major = max(20.0, min(800.0, old_major * factor))
            min_major = self.waveform_width() / max(0.1, (self.finishTm - self.startTm))
            new_major = max(min_major, proposed_major)

            if abs(new_major - old_major) < 0.01:
                return

            wave_x = vp_x - self.waveform_left_x()
            self.major_grid_px = new_major
            self.left_time = anchor_t - wave_x / self.major_grid_px
            self.clamp_left_time()
            self.update_scrollbars()
            self.refresh_label_layout()
            self.update()
            return

        delta = event.angleDelta().y()
        if delta != 0:
            self.vbar.setValue(self.vbar.value() - delta)

    def keyPressEvent(self, event):
        if event.key() == Qt.Key_A and not (event.modifiers() & Qt.ControlModifier):
            self.current_action_key = "a"
            event.accept()
            return
        if event.key() == Qt.Key_D and not (event.modifiers() & Qt.ControlModifier):
            self.current_action_key = "d"
            event.accept()
            return
        if event.key() == Qt.Key_V and not (event.modifiers() & Qt.ControlModifier):
            self.current_action_key = "v"
            event.accept()
            return
        if event.key() == Qt.Key_T:
            self.current_action_key = "t"
            event.accept()
            return
        if event.key() == Qt.Key_Escape:
            self.clear_selection()
            event.accept()
            return
        if event.modifiers() & Qt.ControlModifier:
            if event.key() == Qt.Key_Up:
                self.move_selection_up()
                event.accept()
                return
            if event.key() == Qt.Key_Down:
                self.move_selection_down()
                event.accept()
                return
            if event.key() == Qt.Key_D and (event.modifiers() & Qt.ShiftModifier):
                self.duplicate_selected_wave()
                event.accept()
                return
            if event.key() == Qt.Key_Z:
                self.undo()
                event.accept()
                return
            if event.key() == Qt.Key_Y:
                self.redo()
                event.accept()
                return
        super().keyPressEvent(event)

    def keyReleaseEvent(self, event):
        if event.key() == Qt.Key_A and self.current_action_key == "a":
            self.current_action_key = None
            event.accept()
            return
        if event.key() == Qt.Key_D and self.current_action_key == "d":
            self.current_action_key = None
            event.accept()
            return
        if event.key() == Qt.Key_V and self.current_action_key == "v":
            self.current_action_key = None
            event.accept()
            return
        if event.key() == Qt.Key_T and self.current_action_key == "t":
            self.current_action_key = None
            event.accept()
            return
        super().keyReleaseEvent(event)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.fillRect(self.rect(), QColor("#11161c"))

        waveform_rect = QRectF(
            self.waveform_left_x(),
            0,
            self.waveform_width(),
            self.height() - self.hbar.height(),
        )
        painter.fillRect(waveform_rect, QColor("#11161c"))

        self.draw_grid(painter)
        self.draw_waves(painter)
        self.draw_axis(painter)

    def draw_grid(self, painter: QPainter):
        y_top = 0
        y_bottom = self.height() - self.hbar.height()

        t_left = self.left_time
        t_right = min(self.finishTm, self.left_time + self.visible_time_span())

        major_left = int(math.floor(t_left))
        major_right = int(math.ceil(t_right))

        for major_t in range(major_left, major_right + 1):
            x = self.time_to_x(float(major_t))
            painter.setPen(self.major_grid_pen)
            painter.drawLine(QPointF(x, y_top), QPointF(x, y_bottom))

            if major_t < major_right:
                step = 1.0 / self.minor_divisions
                painter.setPen(self.minor_grid_pen)
                for k in range(1, self.minor_divisions):
                    tm = major_t + k * step
                    if tm < self.startTm or tm > self.finishTm:
                        continue
                    mx = self.time_to_x(tm)
                    painter.drawLine(QPointF(mx, y_top), QPointF(mx, y_bottom))

    def _fmt_bus_value(self, val: int, wave: DigitalWaveRow) -> str:
        fmt = wave.fmt
        if fmt == "dec":
            return str(val)
        if fmt == "sdec":
            if val >= (1 << (wave.nbits - 1)):
                val -= (1 << wave.nbits)
            return str(val)
        if fmt == "bin":
            return f"0b{val:0{wave.nbits}b}"
        return hex(val)

    def _draw_bus_segments(self, painter: QPainter, wave: DigitalWaveRow,
                           rect: QRectF, y_high: float, y_low: float):
        SLANT = 5
        BUS_TEXT_PT = 10
        font = painter.font()
        font.setPointSize(BUS_TEXT_PT)
        painter.setFont(font)
        fm = painter.fontMetrics()

        for idx, s in enumerate(wave.segments):
            t1 = max(s.start, self.startTm)
            t2 = min(s.end, self.finishTm)
            if t2 <= t1:
                continue
            x1 = self.time_to_x(t1)
            x2 = self.time_to_x(t2)
            painter.drawLine(QPointF(x1, y_high), QPointF(x2, y_high))
            painter.drawLine(QPointF(x1, y_low),  QPointF(x2, y_low))

            vis_x1 = max(x1, float(self.waveform_left_x()))
            vis_x2 = min(x2, float(self.waveform_right_x()))
            seg_px = vis_x2 - vis_x1
            text = self._fmt_bus_value(s.value, wave)
            tw = fm.horizontalAdvance(text)
            if seg_px >= tw + 6:
                display = text
            elif seg_px >= fm.horizontalAdvance("...") + 4:
                display = "..."
            elif seg_px >= fm.horizontalAdvance("..") + 4:
                display = ".."
            elif seg_px >= fm.horizontalAdvance(".") + 4:
                display = "."
            else:
                display = ""

            if display:
                tx = (vis_x1 + vis_x2) / 2.0 - fm.horizontalAdvance(display) / 2.0
                ty = y_low - 3
                painter.save()
                painter.setPen(self.text_pen)
                painter.setFont(font)
                painter.drawText(QPointF(tx, ty), display)
                painter.restore()

        for i in range(1, len(wave.segments)):
            edge_t = wave.segments[i].start
            if edge_t < self.startTm or edge_t > self.finishTm:
                continue
            xv = self.time_to_x(edge_t)
            painter.drawLine(QPointF(xv - SLANT, y_high), QPointF(xv + SLANT, y_low))
            painter.drawLine(QPointF(xv - SLANT, y_low),  QPointF(xv + SLANT, y_high))

    def contextMenuEvent(self, event: QContextMenuEvent):
        """Plot-area right-click: Generate Counting Sequence, Set Repeating
        Pattern, and (for buses) a Format submenu. Distinct from
        LabelEdit.contextMenuEvent, which handles the label panel and
        forwards to show_label_context_menu."""
        pos = event.pos()
        if pos.x() < self.waveform_left_x():
            return
        wave = self.wave_at(pos)
        if not isinstance(wave, DigitalWaveRow) or not wave.editable:
            return

        self.select_wave(wave)

        menu = QMenu(self)
        count_act = menu.addAction("Generate Counting Sequence…")
        count_act.setData("count")
        repeat_act = menu.addAction("Set Repeating Pattern…")
        repeat_act.setData("repeat")

        if wave.nbits > 1:
            menu.addSeparator()
            fmt_menu = menu.addMenu("Format")
            formats = [("Hex",            "hex"),
                       ("Decimal",        "dec"),
                       ("Signed Decimal", "sdec"),
                       ("Binary",         "bin")]
            for label, fmt in formats:
                act = fmt_menu.addAction(label)
                act.setCheckable(True)
                act.setChecked(wave.fmt == fmt)
                act.setData(fmt)

        chosen = menu.exec(event.globalPos())
        if chosen is None:
            return
        data = chosen.data()
        if data == "count":
            self.generate_counting_sequence()
        elif data == "repeat":
            self.set_repeating_pattern()
        elif data in ("hex", "dec", "sdec", "bin"):
            wave.fmt = data
            self.update()

    def draw_waves(self, painter: QPainter):
        for i, wave in enumerate(self.waves):
            rect = self.wave_rect(i)

            painter.save()
            painter.setPen(self.frame_pen)
            painter.setBrush(Qt.NoBrush)
            painter.drawRect(rect)
            painter.restore()

            y_high = rect.top() + 15.0
            y_low = rect.top() + 45.0

            painter.save()
            painter.setPen(self.frame_pen)
            painter.setBrush(Qt.NoBrush)
            painter.drawLine(QPointF(rect.left(), y_high), QPointF(rect.right(), y_high))
            painter.drawLine(QPointF(rect.left(), y_low), QPointF(rect.right(), y_low))
            painter.restore()

            if wave in self._selection.selected:
                painter.save()
                painter.setPen(self.selected_outline_pen)
                painter.setBrush(Qt.NoBrush)
                painter.drawRect(rect.adjusted(1, 1, -1, -1))
                painter.restore()

            painter.setPen(self.text_pen)
            font = painter.font()
            font.setPointSize(10)
            painter.setFont(font)
            painter.drawText(QPointF(self.waveform_left_x() - 24, y_high + 5), "1")
            painter.drawText(QPointF(self.waveform_left_x() - 24, y_low + 5), "0")

            painter.setPen(self.wave_pen)

            if isinstance(wave, ClockWaveRow):
                # Enumerate exact transition times (delay + n*half_period, n an
                # integer) instead of stepping a running `t` by a fixed `dt` --
                # the old sampling approach quantized every edge to the nearest
                # dt (up to ~0.05 period units late) and accumulated further
                # floating-point drift from repeated `t = t + dt` over many
                # periods, both making transitions land visibly later than the
                # true edge time (worse in later periods).
                prev_t = self.startTm
                prev_y = y_high if wave.value_for_time(prev_t) else y_low
                half = wave.period / 2.0 if wave.period > 0 else 0.0

                if half > 0:
                    n = max(1, math.ceil((self.startTm - wave.delay) / half))
                    while True:
                        t_tr = wave.delay + n * half
                        if t_tr > self.finishTm + 1e-9:
                            break
                        if t_tr >= self.startTm - 1e-9:
                            cur_y = y_high if wave.value_for_time(t_tr) else y_low
                            px = self.time_to_x(prev_t)
                            x = self.time_to_x(t_tr)
                            painter.drawLine(QPointF(px, prev_y), QPointF(x, prev_y))
                            if cur_y != prev_y:
                                painter.drawLine(QPointF(x, prev_y), QPointF(x, cur_y))
                            prev_t = t_tr
                            prev_y = cur_y
                        n += 1

                x_end = self.time_to_x(self.finishTm)
                painter.drawLine(QPointF(self.time_to_x(prev_t), prev_y), QPointF(x_end, prev_y))

            elif isinstance(wave, DigitalWaveRow):
                if wave.nbits > 1:
                    self._draw_bus_segments(painter, wave, rect, y_high, y_low)
                else:
                    for idx, s in enumerate(wave.segments):
                        t1 = max(s.start, self.startTm)
                        t2 = min(s.end, self.finishTm)
                        if t2 <= t1:
                            continue

                        x1 = self.time_to_x(t1)
                        x2 = self.time_to_x(t2)
                        y = y_high if s.value else y_low
                        painter.drawLine(QPointF(x1, y), QPointF(x2, y))

                        if idx > 0 and self.startTm <= s.start <= self.finishTm:
                            prev = wave.segments[idx - 1]
                            py = y_high if prev.value else y_low
                            xv = self.time_to_x(s.start)
                            painter.drawLine(QPointF(xv, py), QPointF(xv, y))

                        if wave.editable and idx < len(wave.segments) - 1 and self.startTm <= s.end <= self.finishTm:
                            xv = self.time_to_x(s.end)
                            painter.save()
                            painter.setPen(Qt.NoPen)
                            painter.setBrush(self.handle_overlay_brush)
                            painter.drawRect(QRectF(xv - 3, rect.top(), 6, self.track_height))
                            painter.restore()

    def draw_axis(self, painter: QPainter):
        axis_y = self.axis_y()
        painter.setPen(self.frame_pen)
        painter.drawLine(
            QPointF(self.waveform_left_x(), axis_y),
            QPointF(self.waveform_right_x(), axis_y),
        )

        t_left = self.left_time
        t_right = min(self.finishTm, self.left_time + self.visible_time_span())
        major_left = int(math.floor(t_left))
        major_right = int(math.ceil(t_right))

        font = painter.font()
        font.setPointSize(10)
        painter.setFont(font)

        for t in range(major_left, major_right + 1):
            if t < self.startTm or t > self.finishTm:
                continue
            x = self.time_to_x(float(t))
            painter.setPen(self.tick_pen)
            painter.drawLine(QPointF(x, axis_y), QPointF(x, axis_y + 6))

            painter.setPen(self.axis_text_pen)
            painter.drawText(QPointF(x + 3, axis_y + 18), f"{t}")

    def sync_clock_specs_from_waves(self):
        updated_specs: list[dict] = []

        clocks_by_name: dict[str, ClockWaveRow] = {}
        for wave in self.waves:
            if isinstance(wave, ClockWaveRow):
                clocks_by_name[wave.label_text] = wave

        for spec in self.clock_specs:
            nm = str(spec.get("clkNm", ""))
            if nm in clocks_by_name:
                new_spec = dict(spec)
                new_spec["initVal"] = 1 if clocks_by_name[nm].start_high else 0
                updated_specs.append(new_spec)
            else:
                updated_specs.append(dict(spec))

        self.clock_specs = updated_specs

    # ------------------------------------------------------------------ undo/redo

    def _snapshot(self) -> dict:
        self.sync_clock_specs_from_waves()
        self._preserve_nonclock_waves()
        return {
            "waves": copy.deepcopy(self._preserved_nonclock_waves),
            "clock_specs": copy.deepcopy(self.clock_specs),
        }

    def _restore_snapshot(self, snap: dict):
        self._preserved_nonclock_waves = snap["waves"]
        self.clock_specs = snap["clock_specs"]
        self.rebuild_waves_from_specs()
        self.update_scrollbars()
        self.refresh_label_layout()
        self.update()
        self.waves_changed.emit()

    def _push_undo(self):
        self._undo_stack.push()
        self.undo_changed.emit()

    def undo(self):
        if self._undo_stack.undo():
            self.undo_changed.emit()

    def redo(self):
        if self._undo_stack.redo():
            self.undo_changed.emit()

    def build_tm_spcs(self) -> list[tuple[float, tuple[str, int]]]:
        tm_spcs: list[tuple[float, tuple[str, int]]] = []

        def merge_wave_list(wave_list: list[tuple[float, tuple[str, int]]]):
            nonlocal tm_spcs
            merged: list[tuple[float, tuple[str, int]]] = []
            i = 0
            j = 0

            while i < len(tm_spcs) and j < len(wave_list):
                if tm_spcs[i][0] <= wave_list[j][0]:
                    merged.append(tm_spcs[i])
                    i += 1
                else:
                    merged.append(wave_list[j])
                    j += 1

            if i < len(tm_spcs):
                merged.extend(tm_spcs[i:])
            if j < len(wave_list):
                merged.extend(wave_list[j:])

            tm_spcs = merged

        for wave in self.waves:
            if not isinstance(wave, DigitalWaveRow):
                continue
            if not wave.segments:
                continue

            self.normalize_segments(wave)

            wave_list: list[tuple[float, tuple[str, int]]] = []
            first_seg = wave.segments[0]
            wave_list.append((snap01(0.0), (wave.label_text, int(first_seg.value))))

            for i in range(1, len(wave.segments)):
                prev_seg = wave.segments[i - 1]
                seg = wave.segments[i]
                trans_time = snap01(prev_seg.end)
                wave_list.append((trans_time, (wave.label_text, int(seg.value))))

            merge_wave_list(wave_list)

        return tm_spcs

    def build_yaml_dict(self) -> dict:
        self.sync_clock_specs_from_waves()
        tm_spcs = self.build_tm_spcs()

        grouped: dict[float, list[list]] = {}
        for t, (label, value) in tm_spcs:
            t = snap01(t)
            grouped.setdefault(t, []).append([label, value])

        ordered_times = sorted(grouped.keys())
        time_spcs = []
        for t in ordered_times:
            time_spcs.append(
                {
                    "tm": fmt_tm_expr(t, "PER"),
                    "vls": grouped[t],
                }
            )

        data = {
            "Constants": self.constants_list,
            "FinishTime": self.finish_time_expr,
            "TimeSpcs": time_spcs,
        }

        if self.clock_specs:
            data["Clock"] = self.clock_specs

        return data

    def load_base_yaml(self, yml_path: Path):
        dct = rd_yml(str(yml_path))
        if dct is None:
            dct = {}
        if not isinstance(dct, dict):
            raise ValueError(f"{yml_path} does not contain a YAML mapping at top level")

        constants_list = dct.get("Constants", [])
        constants_map = build_constants_map(constants_list)
        if "PER" not in constants_map:
            raise ValueError("Base YAML Constants must define PER")

        finish_expr = dct.get("FinishTime", "32*PER")
        finish_tm = expr_to_period_units(finish_expr, constants_map)

        clock_specs = dct.get("Clock", [])
        if clock_specs is None:
            clock_specs = []
        if not isinstance(clock_specs, list):
            raise ValueError("Clock must be a list if present")

        names = set()
        for clk in clock_specs:
            if not isinstance(clk, dict):
                raise ValueError("Each Clock entry must be a mapping")
            clk_name = str(clk.get("clkNm", ""))
            if not clk_name:
                raise ValueError("Each Clock entry must have clkNm")
            if clk_name in names:
                raise ValueError(f"Duplicate clock name '{clk_name}'")
            names.add(clk_name)

            _ = expr_to_period_units(clk.get("per", "PER"), constants_map)
            _ = expr_to_period_units(clk.get("delay", 0), constants_map)

        self.base_yaml_path = yml_path
        self.save_dir = yml_path.parent
        self.base_data = dct
        self.constants_list = constants_list
        self.constants_map = constants_map
        self.finish_time_expr = finish_expr
        self.finishTm = finish_tm
        self.clock_specs = clock_specs

        reconstructed = self.reconstruct_digital_waves_from_timespcs(dct)
        if reconstructed:
            self._preserved_nonclock_waves = reconstructed
        else:
            self._preserve_nonclock_waves()
            for wave in self._preserved_nonclock_waves:
                if wave.segments:
                    wave.segments[-1].end = self.finishTm
                    self.normalize_segments(wave)

        self.rebuild_waves_from_specs()
        self.left_time = 0.0
        self.clamp_left_time()
        self.update_scrollbars()
        self.refresh_label_layout()
        self.update()

    def load_base_yaml_for_output(self, output_base_name: str):
        base_dir = Path(sys.argv[0]).resolve().parent
        here_path = base_dir / f"{output_base_name}.yml"
        if here_path.exists():
            self.load_base_yaml(here_path)
            return str(here_path)

        save_dir = (base_dir / SAVE_LOCATION).resolve()
        save_dir.mkdir(parents=True, exist_ok=True)
        save_path = save_dir / f"{output_base_name}.yml"

        print(here_path, here_path.exists())
        print(save_path, save_path.exists())

        if save_path.exists():
            self.load_base_yaml(save_path)
            return str(save_path)

        return None


class ValueEditDialog(QDialog):
    """Dialog to set the value of a multi-bit segment (or promote a 1-bit
    signal). Ported verbatim from Swift/TwosCmplt's tools/waveform_edit.py."""

    def __init__(self, signal_name: str, current_value: int, nbits: int, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Set Segment Value")
        self.setModal(True)
        self.result_value: int | None = None
        self.result_nbits: int | None = None

        self.setStyleSheet(
            "QDialog { background:#11161c; }"
            "QLabel  { color:#d7e3f4; }"
            "QLineEdit { background:#1b2430; color:#d7e3f4;"
            "            border:1px solid #344454; padding:4px; }"
            "QPushButton { background:#1b2430; color:#d7e3f4;"
            "              border:1px solid #344454; padding:4px 14px; }"
            "QPushButton:hover { background:#2a3a50; }"
        )

        layout = QVBoxLayout(self)
        layout.setSpacing(8)

        lbl = QLabel(
            f"Signal: <b>{signal_name}</b>  —  current: {hex(current_value)}  "
            f"({nbits} bit{'s' if nbits != 1 else ''})"
        )
        lbl.setStyleSheet("color:#d7e3f4;")
        layout.addWidget(lbl)

        hint = QLabel("Enter value: decimal, 0b…, 0x…, or 0o…")
        hint.setStyleSheet("color:#7a95b0; font-size:11px;")
        layout.addWidget(hint)

        self._edit = QLineEdit()
        self._edit.installEventFilter(self)
        self._edit.setFocus()
        layout.addWidget(self._edit)

        self._err_lbl = QLabel("")
        self._err_lbl.setStyleSheet("color:#ff6b6b; font-size:11px;")
        layout.addWidget(self._err_lbl)

        btn_row = QHBoxLayout()
        enter_btn = QPushButton("Enter")
        cancel_btn = QPushButton("Cancel")
        enter_btn.setDefault(True)
        btn_row.addWidget(enter_btn)
        btn_row.addWidget(cancel_btn)
        layout.addLayout(btn_row)

        enter_btn.clicked.connect(self._accept)
        cancel_btn.clicked.connect(self.reject)
        self._edit.returnPressed.connect(self._accept)

    def eventFilter(self, obj, event):
        if (
            obj is self._edit
            and event.type() == QEvent.Type.KeyPress
            and event.key() == Qt.Key_V
            and not (event.modifiers() & Qt.ControlModifier)
        ):
            return True
        return super().eventFilter(obj, event)

    def _accept(self):
        text = self._edit.text().strip()
        try:
            value = int(text, 0)
            if value < 0:
                raise ValueError("value must be non-negative")
            nbits = self._bits_from_literal(text)
            self.result_value = value
            self.result_nbits = nbits
            self.accept()
        except ValueError as exc:
            self._err_lbl.setText(str(exc))

    @staticmethod
    def _bits_from_literal(s: str) -> int:
        s = s.strip()
        lo = s.lower()
        if lo.startswith("0b"):
            digits = lo[2:]
            return max(1, len(digits)) if digits else 1
        if lo.startswith("0x"):
            digits = lo[2:]
            return max(1, len(digits) * 4) if digits else 4
        if lo.startswith("0o"):
            digits = lo[2:]
            return max(1, len(digits) * 3) if digits else 3
        val = int(s, 0)
        return max(1, val.bit_length())


class PeriodicPatternDialog(QDialog):
    """Dialog to edit one period of a waveform and return the repeating unit.

    Ported from Swift/TwosCmplt's tools/waveform_edit.py, adapted the same
    way as GenerateCountingSequenceDialog was: nbits comes straight from the
    target wave (no self._signal_nbits table here). Includes the
    _default_period_segments fix already applied to the Swift reference
    (commit d99ff00) -- 1 - init_val only makes sense as a binary flip; a
    multi-bit init_val used it to compute a negative, nonsensical value.
    """

    DEFAULT_PERIOD_COUNT = 8

    def __init__(
        self,
        signal_name: str,
        nbits: int,
        finish_tm: float,
        parent: QWidget | None = None,
        last_pattern: tuple[list[Segment], float] | None = None,
        initial_value: int = 0,
    ):
        super().__init__(parent)
        self.setWindowTitle(f"Periodic Pattern — {signal_name}")
        self.resize(960, 420)

        self.signal_name = signal_name
        self.nbits = nbits
        self.sim_finish_tm = finish_tm
        self.period_count = self.DEFAULT_PERIOD_COUNT
        self._last_pattern = last_pattern
        self._initial_value = _mask_to_nbits(initial_value, nbits)

        self._build_ui()
        self._reset_canvas_to_period(self.period_count)

        self.canvas.setFocus(Qt.OtherFocusReason)

    def _build_ui(self):
        self.setStyleSheet(
            "QDialog { background:#11161c; }"
            "QLabel  { color:#d7e3f4; }"
            "QSpinBox { background:#1b2430; color:#d7e3f4;"
            "           border:1px solid #344454; padding:4px; }"
            "QPushButton { background:#1b2430; color:#d7e3f4;"
            "              border:1px solid #344454; padding:4px 14px; }"
            "QPushButton:hover { background:#2a3a50; }"
        )

        close_shortcut = QShortcut(QKeySequence("Ctrl+W"), self)
        close_shortcut.activated.connect(self.reject)

        layout = QVBoxLayout(self)
        layout.setSpacing(8)
        layout.setContentsMargins(8, 8, 8, 8)

        top = QHBoxLayout()
        top.addWidget(QLabel(f"Signal: <b>{self.signal_name}</b>"))
        top.addStretch()

        top.addWidget(QLabel("CLK periods per input period:"))
        self._spin = QSpinBox()
        self._spin.setRange(1, 256)
        self._spin.setValue(self.period_count)
        self._spin.valueChanged.connect(self._on_period_count_changed)
        top.addWidget(self._spin)

        top.addWidget(QLabel("Pattern delay (CLK periods):"))
        self._delay_spin = QSpinBox()
        self._delay_spin.setRange(0, 256)
        self._delay_spin.setValue(0)
        self._delay_spin.setToolTip(
            "Keep the initial value for this many clock periods before the first repeating period."
        )
        top.addWidget(self._delay_spin)
        layout.addLayout(top)

        info = QLabel(
            "Edit one period below. The pattern will repeat to fill the simulation finish time.\n"
            "If Pattern delay is non-zero, the initial value is held for that many clock periods first."
        )
        info.setWordWrap(True)
        info.setStyleSheet("color:#7a95b0; font-size:11px;")
        layout.addWidget(info)

        shortcuts = QLabel(
            "<b>Shortcuts:</b> a+click = add edge; "
            "Ctrl+click edge / d+click edge = delete edge; "
            "v+click segment = set value; t+click = invert; "
            "Ctrl+wheel = zoom; drag = pan; Ctrl+F = full; Esc = cancel"
        )
        shortcuts.setWordWrap(True)
        shortcuts.setStyleSheet("color:#9fb3c8; font-size:11px;")
        layout.addWidget(shortcuts)

        self.canvas = WaveformCanvas()
        self.canvas.setMinimumHeight(220)
        layout.addWidget(self.canvas, stretch=1)

        self._btn_box = QDialogButtonBox(
            QDialogButtonBox.Ok | QDialogButtonBox.Cancel
        )
        self._btn_box.accepted.connect(self.accept)
        self._btn_box.rejected.connect(self.reject)
        layout.addWidget(self._btn_box)

    def _default_period_segments(self, period_count: int) -> list[Segment]:
        # Start from the waveform editor's current initial value so the repeating
        # pattern matches the signal's existing starting level. 1 - init_val
        # only makes sense as a binary flip -- mirrors insert_edge's existing
        # nbits==1-vs-else convention: flip for 1-bit, masked increment
        # otherwise, so it can't overflow past the signal width either.
        init_val = self._initial_value
        if self.nbits == 1:
            second_val = 1 - init_val
        else:
            second_val = _mask_to_nbits(init_val + 1, self.nbits)
        return [
            Segment(0.0, 1.0, init_val),
            Segment(1.0, float(period_count), second_val),
        ]

    def _scale_segments_to_length(
        self, segments: list[Segment], old_length: float, new_length: float
    ) -> list[Segment]:
        if old_length <= 0 or new_length <= 0 or not segments:
            return self._default_period_segments(int(new_length))
        scale = new_length / old_length
        scaled = [Segment(s.start * scale, s.end * scale, s.value) for s in segments]
        if scaled[0].start > 0:
            scaled.insert(0, Segment(0.0, scaled[0].start, scaled[0].value))
        scaled[-1] = Segment(scaled[-1].start, new_length, scaled[-1].value)
        return scaled

    def _reset_canvas_to_period(self, period_count: int):
        self.period_count = period_count
        period_length = float(period_count)

        if self._last_pattern is not None:
            last_segments, last_length = self._last_pattern
            if last_length == period_length:
                initial_segments = [Segment(s.start, s.end, s.value) for s in last_segments]
            else:
                initial_segments = self._scale_segments_to_length(last_segments, last_length, period_length)
        else:
            initial_segments = self._default_period_segments(period_count)

        self.canvas.constants_list = [["PER", 1.0]]
        self.canvas.constants_map = {"PER": 1.0}
        self.canvas.finish_time_expr = f"{period_count}*PER"
        self.canvas.finishTm = period_length
        self.canvas.startTm = 0.0
        self.canvas.clock_specs = [
            {"clkNm": "CLK", "initVal": 0, "per": "PER", "delay": 0}
        ]
        self.canvas._preserved_nonclock_waves = [
            DigitalWaveRow(
                self.signal_name,
                initial_segments,
                editable=True,
                nbits=self.nbits,
            )
        ]
        self.canvas._initial_range_applied = False
        self.canvas.rebuild_waves_from_specs()
        self.canvas.left_time = 0.0
        self.canvas.clamp_left_time()
        self.canvas.update_scrollbars()
        self.canvas.refresh_label_layout()
        self.canvas.show_range(0.0, min(10.0, period_length))
        self.canvas.update()

    def _on_period_count_changed(self, value: int):
        new_length = float(value)
        old_length = self.canvas.finishTm

        self.canvas.finishTm = new_length
        self.canvas.finish_time_expr = f"{value}*PER"

        for wave in self.canvas.waves:
            if not isinstance(wave, DigitalWaveRow) or not wave.editable:
                continue
            kept: list[Segment] = []
            for s in wave.segments:
                if s.start >= new_length:
                    continue
                end = min(s.end, new_length)
                if end > s.start:
                    kept.append(Segment(s.start, end, s.value))
            if not kept:
                kept = self._default_period_segments(value)
            wave.segments = kept
            self.canvas.normalize_segments(wave)

        self.canvas.update_scrollbars()
        self.canvas.refresh_label_layout()
        self.canvas.show_range(0.0, min(10.0, new_length))
        self.canvas.update()

    def get_pattern(self) -> tuple[list[Segment], float, int, int] | None:
        """Return (one-period segments, period length, delay_periods, nbits)
        or None if no editable wave.

        nbits is read back from the embedded canvas's wave here rather than
        assumed fixed at self.nbits (a deviation from the Swift reference,
        which doesn't need this): v+click on a segment (ValueEditDialog) can
        widen the wave's nbits interactively while this dialog is open, and
        the caller needs the *actual* final width, not the one this dialog
        was opened with, or it would re-mask an already-correct wide value
        back down to the original (narrower) width.
        """
        for wave in self.canvas.waves:
            if isinstance(wave, DigitalWaveRow) and wave.editable:
                self.canvas.normalize_segments(wave)
                return (
                    [Segment(s.start, s.end, s.value) for s in wave.segments],
                    self.canvas.finishTm,
                    self._delay_spin.value(),
                    wave.nbits,
                )
        return None


class GenerateCountingSequenceDialog(QDialog):
    """Dialog to generate a counting sequence for one input signal.

    Ported from Swift/TwosCmplt's tools/waveform_edit.py, the only file
    that had this feature -- its core generation logic was already
    extracted to wave_data_model.counting_sequence_values() in an earlier
    pass. One real deviation from the reference: Swift's version receives
    `nbits` as a fixed, externally-supplied value (self._signal_nbits,
    populated from the bus width declared in the loaded testbench spec --
    this file has no equivalent source). Every wave here defaults to
    nbits=1 with no other way to widen it, so a literal port would only
    ever be able to generate 1-bit sequences, defeating the point. Added
    an editable "Bits" spinner instead, live-updating the Start/Final/
    Value-increment ranges -- the caller reads back whatever `self.nbits`
    ends up as and assigns it to the target wave.
    """

    def __init__(
        self,
        signal_name: str,
        nbits: int,
        finish_tm: float,
        constants_map: dict[str, float],
        parent: QWidget | None = None,
    ):
        super().__init__(parent)
        self.setWindowTitle(f"Generate Counting Sequence — {signal_name}")
        self.resize(420, 260)

        self.signal_name = signal_name
        self.nbits = max(1, nbits)
        self.finish_tm = finish_tm
        self.constants_map = constants_map

        self._build_ui()

    def _build_ui(self):
        self.setStyleSheet(
            "QDialog { background:#11161c; }"
            "QLabel  { color:#d7e3f4; }"
            "QSpinBox { background:#1b2430; color:#d7e3f4;"
            "           border:1px solid #344454; padding:4px; }"
            "QLineEdit { background:#1b2430; color:#d7e3f4;"
            "            border:1px solid #344454; padding:4px; }"
            "QPushButton { background:#1b2430; color:#d7e3f4;"
            "              border:1px solid #344454; padding:4px 14px; }"
            "QPushButton:hover { background:#2a3a50; }"
        )

        layout = QVBoxLayout(self)
        layout.setSpacing(8)
        layout.setContentsMargins(8, 8, 8, 8)

        form = QHBoxLayout()
        self._signal_label = QLabel(
            f"Signal: <b>{self.signal_name}</b> ({self.nbits} bit{'s' if self.nbits != 1 else ''})"
        )
        form.addWidget(self._signal_label)
        form.addStretch()
        form.addWidget(QLabel("Bits:"))
        self._nbits_spin = QSpinBox()
        self._nbits_spin.setRange(1, 32)
        self._nbits_spin.setValue(self.nbits)
        self._nbits_spin.valueChanged.connect(self._on_nbits_changed)
        form.addWidget(self._nbits_spin)
        layout.addLayout(form)

        grid = QHBoxLayout()
        grid.addWidget(QLabel("Start:"))
        self._start_spin = QSpinBox()
        self._start_spin.setRange(0, (1 << self.nbits) - 1)
        self._start_spin.setValue(0)
        grid.addWidget(self._start_spin)

        grid.addWidget(QLabel("Final:"))
        self._final_spin = QSpinBox()
        self._final_spin.setRange(1, (1 << self.nbits))
        self._final_spin.setValue(16 if self.nbits == 1 else (1 << self.nbits))
        grid.addWidget(self._final_spin)
        layout.addLayout(grid)

        grid2 = QHBoxLayout()
        grid2.addWidget(QLabel("Time increment:"))
        self._time_edit = QLineEdit("1*PER")
        grid2.addWidget(self._time_edit)

        grid2.addWidget(QLabel("Value increment:"))
        self._var_incr_spin = QSpinBox()
        self._var_incr_spin.setRange(-(1 << self.nbits), (1 << self.nbits))
        self._var_incr_spin.setValue(1)
        grid2.addWidget(self._var_incr_spin)
        layout.addLayout(grid2)

        self._replace_rb = QRadioButton("Replace existing signal entries")
        self._replace_rb.setChecked(True)
        self._replace_rb.setStyleSheet("color:#d7e3f4;")
        self._merge_rb = QRadioButton("Merge with existing entries (per-signal)")
        self._merge_rb.setStyleSheet("color:#d7e3f4;")
        layout.addWidget(self._replace_rb)
        layout.addWidget(self._merge_rb)

        info = QLabel(
            "Values are masked to the signal width. The sequence repeats at the end if "
            "Final exceeds the maximum representable value."
        )
        info.setWordWrap(True)
        info.setStyleSheet("color:#7a95b0; font-size:11px;")
        layout.addWidget(info)

        btn_box = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        btn_box.accepted.connect(self.accept)
        btn_box.rejected.connect(self.reject)
        layout.addWidget(btn_box)

    def _on_nbits_changed(self, value: int):
        self.nbits = value
        self._signal_label.setText(
            f"Signal: <b>{self.signal_name}</b> ({self.nbits} bit{'s' if self.nbits != 1 else ''})"
        )
        self._start_spin.setRange(0, (1 << self.nbits) - 1)
        self._final_spin.setRange(1, (1 << self.nbits))
        self._var_incr_spin.setRange(-(1 << self.nbits), (1 << self.nbits))

    def get_sequence(self) -> tuple[list[tuple[float, int]], bool] | None:
        """Return (list of (time, value), is_merge) or None if invalid."""
        start = self._start_spin.value()
        final = self._final_spin.value()
        var_incr = self._var_incr_spin.value()
        time_str = self._time_edit.text().strip() or "1*PER"
        try:
            time_incr_f = expr_to_abs_time(time_str, self.constants_map)
        except ValueError:
            QMessageBox.warning(self, "Invalid time increment",
                                f"Could not parse '{time_str}'.")
            return None
        if time_incr_f <= 0:
            QMessageBox.warning(self, "Invalid time increment",
                                "Time increment must be positive.")
            return None
        if final <= start and var_incr > 0:
            QMessageBox.warning(self, "Invalid range",
                                "Final must be greater than Start when increment is positive.")
            return None

        sequence = counting_sequence_values(start, final, var_incr, time_incr_f, self.nbits)
        return sequence, self._merge_rb.isChecked()


class MainWindow(QMainWindow):
    def __init__(self, output_base_name: str | None = None):
        super().__init__()
        self.output_base_name = output_base_name or "waveforms"
        self.setWindowTitle("PySide6 Waveform Edge Editor Example")
        self.resize(1280, 560)

        self.editor = WaveformCanvas()
        self._build_menu()

        central = QWidget()
        outer = QVBoxLayout(central)
        outer.setContentsMargins(8, 8, 8, 8)
        outer.setSpacing(6)

        help_label = QLabel(
            "Ctrl+wheel zooms horizontally around the cursor. "
            "Ctrl+F shows 0..10. "
            "Hold T then click any waveform to invert its start value. "
            "Click empty background or press Esc to deselect. "
            "Drag waveform background to pan. "
            "Drag waveform edges to edit. "
            "Existing non-clock signals are reconstructed from TimeSpcs."
            "For non-clock waveforms, hold A then click (or Shift+click) to add a change edge. Hold D then click (or Ctrl+click) on a change edge to remove it."
            "<Ctl>A to add new waveform. Click on existing waveform and <Ctl>D to delete waveform."
            "Clocks are defined in yaml file in same directory as application, and specified at start up."
        )
        help_label.setWordWrap(True)
        help_label.setStyleSheet(
            "color:#d7e3f4; background:#1b2430; padding:8px; border:1px solid #344454;"
        )
        font = QFont()
        font.setPointSize(10)
        help_label.setFont(font)

        outer.addWidget(help_label)
        outer.addWidget(self.editor, 1)
        self.setCentralWidget(central)

        self.editor.selection_changed.connect(self._update_delete_enabled)
        self._update_delete_enabled()

        self.editor.undo_changed.connect(self._update_undo_enabled)
        self._update_undo_enabled()

        try:
            self.editor.load_base_yaml_for_output(self.output_base_name)
        except Exception as exc:
            QMessageBox.warning(self, "Base YAML load failed", str(exc))

    def save_yaml(self):
        data = self.editor.build_yaml_dict()

        base_dir = Path(sys.argv[0]).resolve().parent
        out_dir = (base_dir / "../Resources/SimSpcs").resolve()
        out_dir.mkdir(parents=True, exist_ok=True)

        out_file = out_dir / f"{self.output_base_name}.yml"
        wrt_yml(str(out_file), data)
        self.statusBar().showMessage(f"Saved {out_file}", 5000)

    def save_yaml_as(self):
        base_dir = Path(sys.argv[0]).resolve().parent
        out_dir = (base_dir / "../Resources/SimSpcs").resolve()
        out_dir.mkdir(parents=True, exist_ok=True)

        flnm, _ = QFileDialog.getSaveFileName(
            self,
            "Save As",
            str(out_dir / f"{self.output_base_name}.yml"),
            "YAML Files (*.yml *.yaml)",
        )
        if not flnm:
            return

        out_file = Path(flnm)
        if out_file.suffix.lower() not in ('.yml', '.yaml'):
            out_file = out_file.with_suffix(out_file.suffix + '.yml')

        data = self.editor.build_yaml_dict()
        wrt_yml(str(out_file), data)
        self.statusBar().showMessage(f"Saved {out_file}", 5000)

    def open_base_yaml(self):
        base_dir = Path(sys.argv[0]).resolve().parent
        start_dir = base_dir
        flnm, _ = QFileDialog.getOpenFileName(
            self,
            "Open",
            str(start_dir),
            "YAML Files (*.yml *.yaml)",
        )
        if not flnm:
            return

        try:
            self.editor.load_base_yaml(Path(flnm))
            self.statusBar().showMessage(f"Loaded base YAML {flnm}", 5000)
        except Exception as exc:
            QMessageBox.critical(self, "Load failed", str(exc))

    def show_help(self):
        base_dir = Path(sys.argv[0]).resolve().parent
        doc_path = base_dir / "wv_edit.md"

        if not hasattr(self, "_help_windows"):
            self._help_windows = []

        help_win = MarkdownHelpWindow(doc_path, self)
        help_win.show()
        help_win.raise_()
        help_win.activateWindow()
        self._help_windows.append(help_win)

    def show_about(self):
        QMessageBox.about(
            self,
            "About Waveform Input-Signal Editor",
            (
                "Waveform Input-Signal Editor\n\n"
                "A Qt-based tool for specifying input signals for digital\n"
                "testbenches and exporting them as YAML for automated\n"
                "testbench generation.\n\n"
                "See Help → Help for full documentation."
            ),
        )

    def _build_menu(self):
        file_menu = self.menuBar().addMenu("File")

        self.open_base_action = QAction("Open", self)
        self.open_base_action.setShortcut(QKeySequence("Ctrl+O"))
        self.open_base_action.triggered.connect(self.open_base_yaml)
        file_menu.addAction(self.open_base_action)

        self.save_action = QAction("Save", self)
        self.save_action.setShortcut(QKeySequence("Ctrl+S"))
        self.save_action.triggered.connect(self.save_yaml)
        file_menu.addAction(self.save_action)

        self.save_as_action = QAction("Save As", self)
        self.save_as_action.setShortcut(QKeySequence("Ctrl+Shift+S"))
        self.save_as_action.triggered.connect(self.save_yaml_as)
        file_menu.addAction(self.save_as_action)

        self.close_action = QAction("Close", self)
        self.close_action.setShortcut(QKeySequence("Ctrl+Q"))
        self.close_action.triggered.connect(self.close)
        file_menu.addAction(self.close_action)

        edit_menu = self.menuBar().addMenu("Edit")

        self.undo_action = QAction("Undo", self)
        self.undo_action.setShortcut(QKeySequence("Ctrl+Z"))
        self.undo_action.triggered.connect(self.editor.undo)
        edit_menu.addAction(self.undo_action)

        self.redo_action = QAction("Redo", self)
        self.redo_action.setShortcut(QKeySequence("Ctrl+Y"))
        self.redo_action.triggered.connect(self.editor.redo)
        edit_menu.addAction(self.redo_action)

        waves_menu = self.menuBar().addMenu("Waves")

        self.add_action = QAction("Add", self)
        self.add_action.setShortcut(QKeySequence("Ctrl+A"))
        self.add_action.triggered.connect(self.editor.add_wave)
        waves_menu.addAction(self.add_action)

        self.delete_action = QAction("Delete", self)
        self.delete_action.setShortcut(QKeySequence("Ctrl+D"))
        self.delete_action.triggered.connect(self.editor.delete_selected_wave)
        waves_menu.addAction(self.delete_action)

        self.duplicate_action = QAction("Duplicate", self)
        self.duplicate_action.setShortcut(QKeySequence("Ctrl+Shift+D"))
        self.duplicate_action.triggered.connect(self.editor.duplicate_selected_wave)
        waves_menu.addAction(self.duplicate_action)

        self.count_action = QAction("Generate Counting Sequence…", self)
        self.count_action.triggered.connect(self.editor.generate_counting_sequence)
        waves_menu.addAction(self.count_action)

        self.repeat_action = QAction("Set Repeating Pattern…", self)
        self.repeat_action.triggered.connect(self.editor.set_repeating_pattern)
        waves_menu.addAction(self.repeat_action)

        move_up_action = QAction("Move Up", self)
        move_up_action.setShortcut(QKeySequence("Ctrl+Up"))
        move_up_action.triggered.connect(self.editor.move_selection_up)
        waves_menu.addAction(move_up_action)

        move_down_action = QAction("Move Down", self)
        move_down_action.setShortcut(QKeySequence("Ctrl+Down"))
        move_down_action.triggered.connect(self.editor.move_selection_down)
        waves_menu.addAction(move_down_action)

        zoom_menu = self.menuBar().addMenu("Zoom")

        self.full_action = QAction("Full", self)
        self.full_action.setShortcut(QKeySequence("Ctrl+F"))
        self.full_action.triggered.connect(self.editor.zoom_full)
        zoom_menu.addAction(self.full_action)

        help_menu = self.menuBar().addMenu("Help")

        self.help_action = QAction("Help", self)
        self.help_action.triggered.connect(self.show_help)
        help_menu.addAction(self.help_action)

        self.about_action = QAction("About", self)
        self.about_action.triggered.connect(self.show_about)
        help_menu.addAction(self.about_action)

    def _update_delete_enabled(self):
        self.delete_action.setEnabled(bool(self.editor._selection.selected))

    def _update_undo_enabled(self):
        self.undo_action.setEnabled(self.editor._undo_stack.can_undo)
        self.redo_action.setEnabled(self.editor._undo_stack.can_redo)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    arg = sys.argv[1] if len(sys.argv) > 1 else "waveforms"
    output_base_name = str(Path(arg).with_suffix('')) if arg.endswith('.yml') else arg
    w = MainWindow(output_base_name=output_base_name)
    w.show()
    sys.exit(app.exec())