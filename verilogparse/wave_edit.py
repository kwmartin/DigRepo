from __future__ import annotations

import copy
import math
import re
import string
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

from PySide6.QtCore import QEvent, QPoint, QPointF, QRectF, QSettings, Qt, Signal
from PySide6.QtGui import QAction, QColor, QFont, QKeySequence, QMouseEvent, QPainter, QPen, QWheelEvent
from PySide6.QtWidgets import (
    QApplication,
    QDialog,
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QScrollBar,
    QStyle,
    QVBoxLayout,
    QWidget,
)

from help_viewer import MarkdownHelpWindow
from lib.glbls import *
import lib.glbls as _glbls
from lib.lambda_fncts import setTmplt
from lib.utils import sync_all_specs, _merge_time_spcs

SAVE_LOCATION = "../Resources/SimSpcs"

LEFT = 0
RIGHT = 1
NO_HANDLE = -1


@dataclass
class Segment:
    start: float
    end: float
    value: int


def alpha_name_from_index(idx: int) -> str:
    letters = string.ascii_uppercase
    result = ""
    while True:
        result = letters[idx % 26] + result
        idx = idx // 26 - 1
        if idx < 0:
            break
    return result


def _is_power_port(name: str) -> bool:
    """Return True for power-supply port names (VDD/VSS/VCC/GND variants)."""
    return name.lower()[:2] in ('vs', 'vd', 'vc', 'gn')


def snap01(t: float) -> float:
    return round(t * 10.0) / 10.0


def fmt_tm_expr(t: float, per_name: str = "PER") -> int | str:
    t = snap01(t)
    if abs(t) < 1e-12:
        return 0
    if abs(t - round(t)) < 1e-9:
        return f"{int(round(t))}*{per_name}"
    return f"{t:.1f}*{per_name}"


def bits_from_literal(s: str) -> int:
    """Number of bits implied by a Python integer literal string."""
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


def build_constants_map(constants_list) -> dict[str, float]:
    constants_map: dict[str, float] = {}
    if isinstance(constants_list, dict):
        for nm, val in constants_list.items():
            if isinstance(val, (int, float)):
                constants_map[str(nm)] = float(val)
        return constants_map
    for item in constants_list or []:
        if isinstance(item, (list, tuple)) and len(item) == 2:
            nm, val = item
            if isinstance(val, (int, float)):
                constants_map[str(nm)] = float(val)
    return constants_map


def expr_to_abs_time(value, constants: dict[str, float]) -> float:
    if isinstance(value, (int, float)):
        return float(value)

    s = str(value).strip()
    if s == "":
        raise ValueError("empty expression")

    if s in constants:
        return float(constants[s])

    if re.fullmatch(r"[+-]?\d+(\.\d+)?", s):
        return float(s)

    m = re.fullmatch(r"([+-]?\d+(\.\d+)?)\s*\*\s*([A-Za-z_]\w*)", s)
    if m:
        mult = float(m.group(1))
        name = m.group(3)
        if name not in constants:
            raise ValueError(f"unknown constant '{name}' in expression '{s}'")
        return mult * float(constants[name])

    raise ValueError(f"unsupported expression '{s}'")


def expr_to_period_units(value, constants: dict[str, float]) -> float:
    per_val = float(constants["PER"])
    abs_val = expr_to_abs_time(value, constants)
    return abs_val / per_val


def transitions_to_segments(
    transitions_pu: list[float], finish_tm: float, init_val: int = 0
) -> list["Segment"]:
    """Build Segment list from toggle-time list (period units)."""
    times = [0.0] + sorted(transitions_pu) + [finish_tm]
    segs, val = [], init_val
    for i in range(len(times) - 1):
        s, e = times[i], times[i + 1]
        if e > s:
            segs.append(Segment(s, e, val))
        val = 1 - val
    return segs


class LabelEdit(QLineEdit):
    focused = Signal(object)

    def __init__(self, wave: "WaveRow", parent=None):
        super().__init__(parent)
        self.wave = wave
        self.setText(wave.label_text)
        self.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        self.textChanged.connect(self._on_text_changed)
        self._set_normal_style()

    def _on_text_changed(self, text: str):
        self.wave.label_text = text

    def focusInEvent(self, event):
        self.focused.emit(self.wave)
        super().focusInEvent(event)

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
            " border:1px solid #00aaaa;"
            "}"
        )

    def _set_selected_style(self):
        self.setStyleSheet(
            "QLineEdit {"
            " background:#0d1e1e;"
            " color:#a0e8e8;"
            " border:1px solid #00aaaa;"
            " padding:2px 8px 2px 8px;"
            " font-size:14px;"
            "}"
        )

    def set_selected(self, selected: bool):
        if selected:
            self._set_selected_style()
        else:
            self._set_normal_style()


class WaveRow:
    def __init__(self, label_text: str):
        self.label_text = label_text


class ClockWaveRow(WaveRow):
    def __init__(self, label_text: str = "CLK"):
        super().__init__(label_text)
        self.start_high = False
        self.per_expr = "PER"
        self.delay_expr = 0
        self.period = 1.0
        self.delay = 0.0

    def value_for_time(self, t: float) -> int:
        init_val = 1 if self.start_high else 0

        if t < self.delay:
            return init_val

        local_t = t - self.delay
        if self.period <= 0:
            return init_val

        phase = local_t % self.period
        if phase < (0.5 * self.period):
            return init_val
        return 1 - init_val

    def toggle_start_value(self):
        self.start_high = not self.start_high


class DigitalWaveRow(WaveRow):
    def __init__(self, label_text: str, segments: list[Segment], editable: bool, nbits: int = 1):
        super().__init__(label_text)
        self.segments = segments
        self.editable = editable
        self.nbits = nbits

    def toggle_start_value(self):
        if self.nbits > 1:
            return
        for seg in self.segments:
            seg.value = 1 - seg.value


class _GoToDialog(QDialog):
    """Ask the user for a period number and center the display there."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Go To Period")
        self.setFixedSize(290, 110)
        vbox = QVBoxLayout(self)
        vbox.addWidget(QLabel("Center waveform display at period:"))
        self._le = QLineEdit()
        self._le.setPlaceholderText("e.g. 10")
        self._le.returnPressed.connect(self.accept)
        vbox.addWidget(self._le)
        btn_row = QHBoxLayout()
        ok_btn = QPushButton("Accept")
        ok_btn.clicked.connect(self.accept)
        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(self.reject)
        btn_row.addWidget(ok_btn)
        btn_row.addWidget(cancel_btn)
        vbox.addLayout(btn_row)

    def period(self):
        try:
            return float(self._le.text())
        except ValueError:
            return None


class ValueEditDialog(QDialog):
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

        lbl = QLabel(f"Signal: <b>{signal_name}</b>  —  current: {hex(current_value)}  ({nbits} bit{'s' if nbits != 1 else ''})")
        lbl.setStyleSheet("color:#d7e3f4;")
        layout.addWidget(lbl)

        hint = QLabel("Enter value: decimal, 0b…, 0x…, or 0o…")
        hint.setStyleSheet("color:#7a95b0; font-size:11px;")
        layout.addWidget(hint)

        self._edit = QLineEdit()
        self._edit.installEventFilter(self)  # blocks 'v' key-repeats (see eventFilter)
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
        if (obj is self._edit
                and event.type() == QEvent.Type.KeyPress
                and event.key() == Qt.Key_V
                and not (event.modifiers() & Qt.ControlModifier)):
            return True  # eat bare 'v' key-repeats from the canvas hold gesture
        return super().eventFilter(obj, event)

    def _accept(self):
        text = self._edit.text().strip()
        try:
            value = int(text, 0)
            if value < 0:
                raise ValueError("value must be non-negative")
            nbits = bits_from_literal(text)
            self.result_value = value
            self.result_nbits = nbits
            self.accept()
        except ValueError as exc:
            self._err_lbl.setText(str(exc))


def _add_section_spacing(path: str):
    """Insert a blank line before each top-level YAML key (cosmetic only)."""
    import re
    top_key = re.compile(r'^[A-Za-z]')
    with open(path, 'r') as f:
        lines = f.readlines()
    out = []
    for i, line in enumerate(lines):
        if i > 0 and top_key.match(line):
            out.append('\n')
        out.append(line)
    with open(path, 'w') as f:
        f.writelines(out)


def _build_specs_from_unl(unl_mod: dict) -> dict:
    """Convert a .unl module dict into a first-cut specs dict.

    Clock detection rules (case-insensitive):
      - Any port name starting with 'cl'  → clock, initVal = clck_start
      - A port named exactly 'cp'         → clock, initVal = clck_start
      - A port named exactly 'cn', but only when 'cp' is also present
                                          → clock, initVal = 1 - clck_start
    VDD/VCC ports get value 1 at t=0; all other non-clock inputs get 0.
    Output ports are listed in SaveNds.
    Period and clock initial value come from glbls.period / glbls.clck_start.
    """
    period     = _glbls.period
    clck_start = _glbls.clck_start

    in_ports  = [{'name': p.get('port') or p.get('name'), 'nbits': p.get('nbits', 1)}
                 for p in unl_mod.get('inPrts', [])
                 if p.get('port') or p.get('name')]
    out_ports = [{'name': p.get('port') or p.get('name'), 'nbits': p.get('nbits', 1)}
                 for p in unl_mod.get('outPrts', [])
                 if p.get('port') or p.get('name')]

    has_cp = any(p['name'].upper() == 'CP' for p in in_ports)

    def _is_clock(p):
        upper = p['name'].upper()
        return (p['name'].lower().startswith('cl')
                or upper == 'CP'
                or (upper == 'CN' and has_cp))

    def _clk_init(p):
        return (1 - clck_start) if p['name'].upper() == 'CN' else clck_start

    clk_ports = [p for p in in_ports if _is_clock(p)]
    other_ins = [p for p in in_ports if not _is_clock(p)]

    specs: dict = {}
    specs['Constants']  = [['PER', period]]
    specs['FinishTime'] = setTmplt('${finish}*PER', {'finish': 32})

    if clk_ports:
        specs['Clock'] = [
            {'clkNm': p['name'], 'initVal': _clk_init(p), 'per': 'PER', 'delay': 0}
            for p in clk_ports
        ]

    def _t0_val(nm):
        upper = nm.upper()
        if upper.startswith('VDD') or upper in ('VCC',):
            return 1
        return 0

    t0_vals = [[p['name'], _t0_val(p['name'])] for p in other_ins]
    specs['TimeSpcs'] = [{'tm': 0, 'vls': t0_vals}]

    if out_ports:
        specs['SaveNds'] = [p['name'] for p in out_ports]

    return specs


class WaveformCanvas(QWidget):
    selection_changed = Signal()
    waves_changed = Signal()
    undo_changed = Signal()
    cursor_moved = Signal(object)

    def __init__(self):
        super().__init__()
        self.setMouseTracking(True)
        self.setFocusPolicy(Qt.StrongFocus)

        self.label_panel_width = 150
        self.right_margin = 20
        self.top_margin = 20
        self.bottom_margin = 40
        self.track_height = 27
        self.track_gap = 4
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
        self._name: str = "Top"
        self.constants_list: list = [["PER", 1000]]
        self.constants_map: dict[str, float] = {"PER": 1000.0}
        self.finish_time_expr = "32*PER"
        self.clock_specs: list[dict] = []
        self._preserved_nonclock_waves: list[DigitalWaveRow] = []
        self._output_waves: list[DigitalWaveRow] = []
        self._output_signals: dict = {}
        self._save_nds: list[dict] = []
        self._extra_timespcs: list[dict] = []   # non-displayed entries (e.g. VDD/VSS)

        common_wave_color = QColor("#7ee787")
        self.wave_pen = QPen(common_wave_color, 2.0)
        self.output_wave_pen = QPen(QColor("#ff9966"), 2.0)
        self.frame_pen = QPen(QColor("#5ab0d8"), 1.0)
        self.major_grid_pen = QPen(QColor(70, 95, 112), 1)
        self.minor_grid_pen = QPen(QColor(45, 60, 72), 1)
        self.text_pen = QPen(QColor("#9fb3c8"))
        self.tick_pen = QPen(QColor("#9fb3c8"), 1)
        self.axis_text_pen = QPen(QColor("#d7e3f4"))
        self.selected_outline_pen = QPen(QColor("#00aaaa"), 1.5)
        self.zero_line_pen = QPen(QColor("#888888"), 1.0)
        self.one_line_pen  = QPen(QColor("#007777"), 1.0)
        self.row_sep_pen   = QPen(QColor("#4a7090"), 1)
        self.cursor_pen = QPen(QColor("#ffd166"), 1, Qt.DashLine)
        self.handle_overlay_brush = QColor(126, 231, 135, 50)

        self.waves: list[WaveRow] = []
        self.selected_wave: WaveRow | None = None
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

        self._undo_stack: list = []
        self._redo_stack: list = []
        self._cursor_t: float | None = None

        self.hbar = QScrollBar(Qt.Horizontal, self)
        self.vbar = QScrollBar(Qt.Vertical, self)
        self.hbar.valueChanged.connect(self._on_hscroll)
        self.vbar.valueChanged.connect(self._on_vscroll)

        self.overlay = QWidget(self)
        self.overlay.setAttribute(Qt.WA_StyledBackground, True)
        self.overlay.setStyleSheet("background:#11161c; border-right:1px solid #344454;")
        self.overlay.show()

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
        self._preserved_nonclock_waves = [
            DigitalWaveRow(
                wave.label_text,
                [Segment(seg.start, seg.end, seg.value) for seg in wave.segments],
                editable=wave.editable,
                nbits=wave.nbits,
            )
            for wave in self.waves
            if isinstance(wave, DigitalWaveRow) and wave.editable
        ]

    def reconstruct_digital_waves_from_timespcs(self, dct: dict) -> list[DigitalWaveRow]:
        timespcs = dct.get("TimeSpcs", [])
        if not isinstance(timespcs, list) or not timespcs:
            return []

        # Load signals_meta first: used both to filter visible signals and to set nbits.
        # When Signals/Inputs is non-empty, only signals listed there are shown
        # (power ports like VDD/VSS are excluded from Signals by gen_verilog_tb.py).
        signals_meta = dct.get("Signals", dct.get("Inputs", {}))
        if not isinstance(signals_meta, dict):
            signals_meta = {}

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
                    try:
                        sig_val = int(str(item[1]), 0)   # handles 0x... hex strings
                    except (ValueError, TypeError):
                        continue

                    if sig_name in clock_names:
                        continue

                    if _is_power_port(sig_name):
                        continue

                    # When signals_meta is non-empty, skip signals not listed there
                    if signals_meta and sig_name not in signals_meta:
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

        for wave in waves:
            if wave.label_text in signals_meta:
                wave.nbits = max(1, int(signals_meta[wave.label_text]))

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

        for wave in self._output_waves:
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
        self.selected_wave = None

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
        self._undo_stack.append(self._snapshot())
        if len(self._undo_stack) > 100:
            self._undo_stack.pop(0)
        self._redo_stack.clear()
        self.undo_changed.emit()

    def undo(self):
        if not self._undo_stack:
            return
        self._redo_stack.append(self._snapshot())
        snap = self._undo_stack.pop()
        self._restore_snapshot(snap)
        self.undo_changed.emit()

    def redo(self):
        if not self._redo_stack:
            return
        self._undo_stack.append(self._snapshot())
        snap = self._redo_stack.pop()
        self._restore_snapshot(snap)
        self.undo_changed.emit()

    # ------------------------------------------------------------------ wave ops

    def _move_selected_wave(self, direction: int):
        if not isinstance(self.selected_wave, DigitalWaveRow):
            return
        nonclock = [w for w in self.waves if isinstance(w, DigitalWaveRow) and w.editable]
        if self.selected_wave not in nonclock:
            return
        idx = nonclock.index(self.selected_wave)
        new_idx = idx + direction
        if new_idx < 0 or new_idx >= len(nonclock):
            return
        wave_to_reselect = self.selected_wave
        self._push_undo()
        nonclock[idx], nonclock[new_idx] = nonclock[new_idx], nonclock[idx]
        self._preserved_nonclock_waves = nonclock
        self.rebuild_waves_from_specs()
        self.update_scrollbars()
        self.refresh_label_layout()
        self.select_wave(wave_to_reselect)
        self.update()

    def duplicate_selected_wave(self):
        if not isinstance(self.selected_wave, DigitalWaveRow):
            return
        original = self.selected_wave
        self._push_undo()
        new_wave = DigitalWaveRow(
            original.label_text + "_copy",
            [Segment(s.start, s.end, s.value) for s in original.segments],
            editable=True,
            nbits=original.nbits,
        )
        nonclock = [w for w in self.waves if isinstance(w, DigitalWaveRow) and w.editable]
        if original in nonclock:
            nonclock.insert(nonclock.index(original) + 1, new_wave)
        else:
            nonclock.append(new_wave)
        self._preserved_nonclock_waves = nonclock
        self.rebuild_waves_from_specs()
        self.update_scrollbars()
        self.refresh_label_layout()
        self.select_wave(new_wave)
        self.update()
        self.waves_changed.emit()

    def _open_value_dialog(self, wave: DigitalWaveRow, seg_index: int):
        self.current_action_key = None  # release v-mode before the modal loop starts
        dlg = ValueEditDialog(
            wave.label_text,
            wave.segments[seg_index].value,
            wave.nbits,
            self.window(),
        )
        if dlg.exec() == QDialog.Accepted and dlg.result_value is not None:
            self._push_undo()
            wave.segments[seg_index].value = dlg.result_value
            wave.nbits = dlg.result_nbits
            self.clear_selection()
            self.update()
            self.waves_changed.emit()

    def _validate_waves(self) -> list[str]:
        errors: list[str] = []
        seen: set[str] = set()
        for wave in self.waves:
            if isinstance(wave, DigitalWaveRow) and not wave.editable:
                continue
            name = wave.label_text.strip()
            if not name:
                errors.append("A signal has an empty name.")
            elif name in seen:
                errors.append(f"Duplicate signal name: '{name}'.")
            seen.add(name)
            if isinstance(wave, DigitalWaveRow) and not wave.segments:
                errors.append(f"Signal '{name}' has no segments.")
        return errors

    # ------------------------------------------------------------------ cursor

    def draw_cursor(self, painter: QPainter):
        if self._cursor_t is None:
            return
        x = self.time_to_x(self._cursor_t)
        if x < self.waveform_left_x() or x > self.waveform_right_x():
            return
        painter.save()
        painter.setPen(self.cursor_pen)
        painter.drawLine(QPointF(x, 0), QPointF(x, self.height() - self.hbar.height()))
        painter.restore()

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
        if self.selected_wave is None:
            return
        self._push_undo()
        wave = self.selected_wave
        self.selected_wave = None

        edit = self.label_edits.pop(wave, None)
        if edit is not None:
            edit.deleteLater()

        if wave in self.waves:
            self.waves.remove(wave)

        self.update_scrollbars()
        self.refresh_label_layout()
        self.update()
        self.selection_changed.emit()
        self.waves_changed.emit()

    def zoom_full(self):
        self.show_range(0.0, min(10.0, self.finishTm))

    def pan_to_start(self):
        self.left_time = 0.0
        self.clamp_left_time()
        self.update_scrollbars()
        self.refresh_label_layout()
        self.update()

    def show_range(self, t0: float, t1: float):
        visible_time = max(0.1, t1 - t0)
        self.major_grid_px = self.waveform_width() / visible_time
        self.left_time = t0
        self.clamp_left_time()
        self.update_scrollbars()
        self.refresh_label_layout()
        self.update()

    def select_wave(self, wave: WaveRow | None):
        self.selected_wave = wave
        for w, edit in self.label_edits.items():
            edit.set_selected(w is wave)
        self.selection_changed.emit()
        self.update()

    def clear_selection(self):
        self.select_wave(None)

    def ensure_label(self, wave: WaveRow):
        if wave not in self.label_edits:
            edit = LabelEdit(wave, self.overlay)
            edit.focused.connect(self.select_wave)
            if isinstance(wave, ClockWaveRow) or (isinstance(wave, DigitalWaveRow) and not wave.editable):
                edit.setReadOnly(True)
            self.label_edits[wave] = edit
            edit.show()
        return self.label_edits[wave]

    def refresh_label_layout(self):
        hbh = self.hbar.height()
        overlay_h = max(0, self.height() - hbh)
        self.overlay.setGeometry(0, 0, self.label_panel_width, overlay_h)

        for i, wave in enumerate(self.waves):
            edit = self.ensure_label(wave)
            y = self.viewport_row_y(i)
            edit.setGeometry(8, y, self.label_panel_width - 16, self.track_height)
            edit.set_selected(self.selected_wave is wave)

    def resizeEvent(self, event):
        sbw = self.style().pixelMetric(QStyle.PixelMetric.PM_ScrollBarExtent)
        self.vbar.setGeometry(self.width() - sbw, 0, sbw, self.height() - sbw)
        self.hbar.setGeometry(0, self.height() - sbw, self.width() - sbw, sbw)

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

        for j in range(edge_index, len(wave.segments)):
            wave.segments[j].value = 1 - wave.segments[j - 1].value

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
                mod_add_mode = bool(event.modifiers() & Qt.AltModifier)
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

                if self.current_action_key == "t":
                    return  # toggle fires in mouseReleaseEvent; don't start panning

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

        raw_t = self.x_to_time(pos.x()) if pos.x() >= self.waveform_left_x() else None
        new_t = self.snap_time_01(raw_t) if (self.dragging_wave is not None and raw_t is not None) else raw_t
        if new_t != self._cursor_t:
            self._cursor_t = new_t
            self.cursor_moved.emit(new_t)
            self.update()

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
            dy = pos.y() - self.last_mouse_pos.y()
            if abs(dx) > 0:
                self.left_time -= dx / self.major_grid_px
                self.clamp_left_time()
                self.update_scrollbars()
                self.refresh_label_layout()
                self.update()
            if abs(dy) > 0:
                self.vbar.setValue(self.vbar.value() - dy)
            self.last_mouse_pos = pos
            return

        wave = self.wave_at(pos)
        if isinstance(wave, DigitalWaveRow):
            handle, _ = self.handle_at(wave, pos.x(), pos.y())
            self.setCursor(Qt.SplitHCursor if handle != NO_HANDLE else Qt.ArrowCursor)
        else:
            self.setCursor(Qt.ArrowCursor)

    def leaveEvent(self, event):
        if self._cursor_t is not None:
            self._cursor_t = None
            self.cursor_moved.emit(None)
            self.update()
        super().leaveEvent(event)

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
            step = self.track_height + self.track_gap
            self.vbar.setValue(self.vbar.value() - (step if delta > 0 else -step))
            event.accept()

    def keyPressEvent(self, event):
        ctrl = bool(event.modifiers() & Qt.ControlModifier)
        if event.key() == Qt.Key_Z and ctrl:
            self.undo()
            event.accept()
            return
        if event.key() == Qt.Key_Y and ctrl:
            self.redo()
            event.accept()
            return
        if event.key() == Qt.Key_Up and ctrl:
            self._move_selected_wave(-1)
            event.accept()
            return
        if event.key() == Qt.Key_Down and ctrl:
            self._move_selected_wave(1)
            event.accept()
            return
        if event.key() == Qt.Key_A and not ctrl:
            self.current_action_key = "a"
            event.accept()
            return
        if event.key() == Qt.Key_D and not ctrl:
            self.current_action_key = "d"
            event.accept()
            return
        if event.key() == Qt.Key_T:
            self.current_action_key = "t"
            event.accept()
            return
        if event.key() == Qt.Key_V and not ctrl:
            self.current_action_key = "v"
            event.accept()
            return
        if event.key() == Qt.Key_Escape:
            self.clear_selection()
            event.accept()
            return
        super().keyPressEvent(event)

    def keyReleaseEvent(self, event):
        # X11 generates synthetic KeyRelease+KeyPress pairs during key-repeat.
        # Ignore releases that are part of auto-repeat so held action keys
        # stay active until the key is physically released.
        if event.isAutoRepeat():
            event.accept()
            return
        if event.key() == Qt.Key_A and self.current_action_key == "a":
            self.current_action_key = None
            event.accept()
            return
        if event.key() == Qt.Key_D and self.current_action_key == "d":
            self.current_action_key = None
            event.accept()
            return
        if event.key() == Qt.Key_T and self.current_action_key == "t":
            self.current_action_key = None
            event.accept()
            return
        if event.key() == Qt.Key_V and self.current_action_key == "v":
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
        self.draw_cursor(painter)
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

    def draw_waves(self, painter: QPainter):
        n = len(self.waves)
        for i, wave in enumerate(self.waves):
            rect = self.wave_rect(i)

            # Left and right borders; bottom only on last row.
            painter.save()
            painter.setPen(self.frame_pen)
            painter.setBrush(Qt.NoBrush)
            painter.drawLine(rect.topLeft(),    rect.bottomLeft())
            painter.drawLine(rect.topRight(),   rect.bottomRight())
            if i == n - 1:
                painter.drawLine(rect.bottomLeft(), rect.bottomRight())
            painter.restore()

            y_high = rect.top() + self.track_height * 0.25
            y_low  = rect.top() + self.track_height * 0.75

            painter.save()
            painter.setPen(self.row_sep_pen)
            sep_y = rect.bottom() + self.track_gap * 0.5
            painter.drawLine(QPointF(rect.left(), sep_y), QPointF(rect.right(), sep_y))
            painter.setPen(self.zero_line_pen)
            painter.drawLine(QPointF(rect.left(), y_low),  QPointF(rect.right(), y_low))
            painter.setPen(self.one_line_pen)
            painter.drawLine(QPointF(rect.left(), y_high), QPointF(rect.right(), y_high))
            painter.restore()

            if self.selected_wave is wave:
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
            painter.drawText(QPointF(self.waveform_left_x() - 24, y_low  + 5), "0")

            if isinstance(wave, DigitalWaveRow) and not wave.editable:
                painter.setPen(self.output_wave_pen)
            else:
                painter.setPen(self.wave_pen)

            if isinstance(wave, ClockWaveRow):
                period = wave.period
                delay  = wave.delay
                # Analytically enumerate transition times: delay + n*period/2 for n=1,2,...
                trans_times: list[float] = []
                if period > 0:
                    half = period / 2.0
                    n = max(1, math.ceil((self.startTm - delay) / half))
                    while True:
                        t_tr = delay + n * half
                        if t_tr > self.finishTm + 1e-9:
                            break
                        if t_tr >= self.startTm - 1e-9:
                            trans_times.append(t_tr)
                        n += 1
                prev_x = self.time_to_x(self.startTm)
                prev_y = y_high if wave.value_for_time(self.startTm) else y_low
                for t_tr in trans_times:
                    x_tr = self.time_to_x(t_tr)
                    painter.drawLine(QPointF(prev_x, prev_y), QPointF(x_tr, prev_y))
                    next_y = y_low if prev_y == y_high else y_high
                    painter.drawLine(QPointF(x_tr, prev_y), QPointF(x_tr, next_y))
                    prev_x = x_tr
                    prev_y = next_y
                painter.drawLine(QPointF(prev_x, prev_y),
                                 QPointF(self.time_to_x(self.finishTm), prev_y))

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

    def _draw_bus_segments(self, painter: QPainter, wave: DigitalWaveRow,
                           rect: QRectF, y_high: float, y_low: float):
        SLANT = 5  # px for the X crossing at transitions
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

            # top and bottom bus lines
            painter.drawLine(QPointF(x1, y_high), QPointF(x2, y_high))
            painter.drawLine(QPointF(x1, y_low),  QPointF(x2, y_low))

            # value label: centre on the *visible* portion of the segment
            vis_x1 = max(x1, float(self.waveform_left_x()))
            vis_x2 = min(x2, float(self.waveform_right_x()))
            seg_px = vis_x2 - vis_x1
            text = hex(s.value)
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

        # X crossings at transition edges
        for i in range(1, len(wave.segments)):
            edge_t = wave.segments[i].start
            if edge_t < self.startTm or edge_t > self.finishTm:
                continue
            xv = self.time_to_x(edge_t)
            painter.drawLine(QPointF(xv - SLANT, y_high), QPointF(xv + SLANT, y_low))
            painter.drawLine(QPointF(xv - SLANT, y_low),  QPointF(xv + SLANT, y_high))

        # handle overlays (same as single-bit)
        if wave.editable:
            for i in range(len(wave.segments) - 1):
                edge_t = wave.segments[i].end
                if self.startTm <= edge_t <= self.finishTm:
                    xv = self.time_to_x(edge_t)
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

    def _make_print_pixmap(self):
        from PySide6.QtGui import QPixmap as _QPixmap
        orig = {k: getattr(self, k) for k in (
            'wave_pen', 'output_wave_pen', 'frame_pen',
            'major_grid_pen', 'minor_grid_pen',
            'text_pen', 'tick_pen', 'axis_text_pen',
            'selected_outline_pen', 'zero_line_pen', 'one_line_pen',
            'handle_overlay_brush',
        )}
        self.wave_pen           = QPen(QColor("#000080"), 2.0)
        self.output_wave_pen    = QPen(QColor("#000080"), 2.0)
        self.frame_pen          = QPen(QColor("#1e4d7a"), 1.0)
        self.major_grid_pen     = QPen(QColor("#94a3b8"), 1)
        self.minor_grid_pen     = QPen(QColor("#cbd5e1"), 1)
        self.text_pen           = QPen(QColor("#1e293b"))
        self.tick_pen           = QPen(QColor("#1e293b"), 1)
        self.axis_text_pen      = QPen(QColor("#0f172a"))
        self.selected_outline_pen = QPen(QColor("#0e7490"), 1.5)
        self.zero_line_pen      = QPen(QColor("#64748b"), 1.0)
        self.one_line_pen       = QPen(QColor("#0f766e"), 1.0)
        self.handle_overlay_brush = QColor(22, 101, 52, 50)
        try:
            pix = _QPixmap(self.size())
            pix.fill(Qt.white)
            p = QPainter(pix)
            p.setRenderHint(QPainter.RenderHint.Antialiasing)
            self.draw_grid(p)
            self.draw_waves(p)
            self.draw_axis(p)
            # Draw signal name labels (they are overlay QLineEdit widgets, not painted by canvas)
            font = p.font()
            font.setPointSize(11)
            p.setFont(font)
            p.setPen(self.text_pen)
            for i, wave in enumerate(self.waves):
                vy = self.viewport_row_y(i)
                label_rect = QRectF(4, vy, self.label_panel_width - 8, self.track_height)
                p.drawText(label_rect, Qt.AlignRight | Qt.AlignVCenter, wave.label_text)
            # Divider line between label panel and waveform area
            p.setPen(self.frame_pen)
            p.drawLine(
                QPointF(self.waveform_left_x(), 0),
                QPointF(self.waveform_left_x(), self.height() - self.hbar.height()),
            )
            p.end()
        finally:
            for k, v in orig.items():
                setattr(self, k, v)
        return pix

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
            if not wave.editable:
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

    def _collect_extra_timespcs(self, dct: dict) -> list[dict]:
        """Return TimeSpcs sub-entries for signals not shown as wave rows (e.g. VDD/VSS)."""
        signals_meta = dct.get("Signals", dct.get("Inputs", {}))
        if not signals_meta:
            return []
        clock_names = {str(c.get("clkNm")) for c in self.clock_specs if isinstance(c, dict)}
        displayed = {k for k in signals_meta.keys() if not _is_power_port(k)} | clock_names
        extra = []
        for entry in dct.get("TimeSpcs", []):
            if not isinstance(entry, dict):
                continue
            hidden_vls = [
                item for item in entry.get("vls", [])
                if isinstance(item, (list, tuple)) and len(item) == 2
                and str(item[0]) not in displayed
            ]
            if hidden_vls:
                extra.append({"tm": entry.get("tm", 0), "vls": hidden_vls})
        return extra

    def build_yaml_dict(self) -> dict:
        self.sync_clock_specs_from_waves()
        tm_spcs = self.build_tm_spcs()

        nbits_by_label = {w.label_text: w.nbits
                          for w in self.waves if isinstance(w, DigitalWaveRow)}

        grouped: dict[float, list[list]] = {}
        for t, (label, value) in tm_spcs:
            t = snap01(t)
            stored = hex(value) if nbits_by_label.get(label, 1) > 1 else value
            grouped.setdefault(t, []).append(flow_list([label, stored]))

        # Merge back non-displayed entries (e.g. VDD/VSS power ports)
        for entry in self._extra_timespcs:
            tm_f = snap01(expr_to_period_units(entry.get("tm", 0), self.constants_map))
            bucket = grouped.setdefault(tm_f, [])
            for item in entry.get("vls", []):
                if isinstance(item, (list, tuple)) and len(item) == 2:
                    bucket.insert(0, flow_list(list(item)))

        ordered_times = sorted(grouped.keys())
        time_spcs = []
        for t in ordered_times:
            time_spcs.append(
                {
                    "tm": fmt_tm_expr(t, "PER"),
                    "vls": grouped[t],
                }
            )

        signals = {}
        for w in self.waves:
            if isinstance(w, ClockWaveRow):
                signals[w.label_text] = 1
            elif isinstance(w, DigitalWaveRow) and w.editable:
                signals[w.label_text] = w.nbits

        data = {"Name": self._name, "Constants": self.constants_list, "FinishTime": self.finish_time_expr}
        if signals:
            data["Inputs"] = signals
        if self._output_signals:
            data["Outputs"] = self._output_signals
        if self._save_nds:
            data["SaveNds"] = self._save_nds
        if self.clock_specs:
            data["Clock"] = self.clock_specs
        data["TimeSpcs"] = time_spcs

        return data

    def load_base_yaml(self, yml_path: Path):
        dct = rd_yml(str(yml_path))
        if dct is None:
            dct = {}
        if not isinstance(dct, dict):
            raise ValueError(f"{yml_path} does not contain a YAML mapping at top level")

        constants_raw = dct.get("Constants", [])
        if isinstance(constants_raw, dict):
            constants_list = [[k, v] for k, v in constants_raw.items()]
        else:
            constants_list = list(constants_raw or [])
        constants_map = build_constants_map(constants_list)
        if "PER" not in constants_map:
            default_per = int(_glbls.period)
            constants_list.insert(0, ["PER", default_per])
            constants_map["PER"] = float(default_per)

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
        self._name = str(dct.get("Name", "Top"))
        self.constants_list = constants_list
        self.constants_map = constants_map
        self.finish_time_expr = finish_expr
        self.finishTm = finish_tm
        self.clock_specs = clock_specs
        self._output_signals = dct.get("Outputs") or {}
        self._save_nds = dct.get("SaveNds") or []
        self._extra_timespcs = self._collect_extra_timespcs(dct)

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

        # print(here_path, here_path.exists())
        # print(save_path, save_path.exists())

        if save_path.exists():
            self.load_base_yaml(save_path)
            return str(save_path)

        return None

    def load_output_waves(self, path: str):
        data = rd_yml(path) or {}
        per = self.constants_map.get("PER", 1.0)
        waves: list[DigitalWaveRow] = []
        for entry in data.get("waves", []):
            name    = str(entry.get("name", ""))
            nbits   = int(entry.get("nbits", 1))
            changes = entry.get("changes", [])
            if not changes or not name:
                continue
            segments: list[Segment] = []
            for i, pair in enumerate(changes):
                t_per = pair[0] / per
                if i + 1 < len(changes):
                    t_next = changes[i + 1][0] / per
                else:
                    t_next = self.finishTm
                segments.append(Segment(t_per, t_next, int(pair[1])))
            if segments:
                waves.append(DigitalWaveRow(name, segments, editable=False, nbits=nbits))
        self._output_waves = waves
        self.rebuild_waves_from_specs()
        self.update_scrollbars()
        self.refresh_label_layout()
        self.update()


class MainWindow(QMainWindow):
    def __init__(self, output_base_name: str | None = None, output_waves_path: str | None = None):
        super().__init__()
        self.setAttribute(Qt.WA_DeleteOnClose)
        self.output_base_name = output_base_name or "waveforms"
        self._output_waves_path = output_waves_path
        self.setWindowTitle("Testbench Signal Editor")
        self.resize(1280, 960)
        _s = QSettings('verilogParse', 'wave_edit')
        geom = _s.value('geometry')
        if geom:
            self.restoreGeometry(geom)

        self.editor = WaveformCanvas()

        self._build_menu()

        central = QWidget()
        outer = QVBoxLayout(central)
        outer.setContentsMargins(8, 8, 8, 8)
        outer.setSpacing(6)

        help_label = QLabel(
            "Edit — Add edge: A+click or Alt+click  |  Delete edge: D+click or Ctrl+click  |  Invert: T+click  |  Set value: V+click  |  Add signal: Ctrl+A  |  Delete signal: Ctrl+D\n"
            "Zoom — Ctrl+wheel: horizontal  |  Ctrl+F: full view  |  Ctrl+0: pan to start"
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
        self.editor.undo_changed.connect(self._update_undo_enabled)
        self.editor.cursor_moved.connect(self._on_cursor_moved)
        self.statusBar()
        self._update_delete_enabled()
        self._update_undo_enabled()

        self._load_or_generate_initial_specs()

        if self._output_waves_path and Path(self._output_waves_path).exists():
            self.editor.load_output_waves(self._output_waves_path)

        # 9.4: this standalone editor is now a launcher for the unified editor in
        # TwosCmplt/tools/wave_display.py.  If a spec was successfully loaded or
        # generated, hand off to it and close the legacy window.
        if self.editor.base_yaml_path:
            self._launch_unified_editor()

    def _launch_unified_editor(self):
        """Open wave_display.py --edit for the current module and close this window."""
        twoscmplt_root = Path(_glbls.twos_cmplt_dir).parent.parent
        wave_display = twoscmplt_root / "tools" / "wave_display.py"
        if not wave_display.exists():
            QMessageBox.warning(
                self,
                "Unified editor not found",
                f"Could not find {wave_display}; staying in legacy editor.",
            )
            return

        config_path = twoscmplt_root / "Config.yaml"
        cmd = [
            _glbls.vpython,
            str(wave_display),
            "--config", str(config_path),
            "--edit",
            self.output_base_name,
        ]
        if self.editor.base_yaml_path:
            cmd += ["--spec", str(self.editor.base_yaml_path)]

        subprocess.Popen(cmd)
        self.close()

    def _merge_and_write_yaml(self, data: dict, out_file: Path, force: bool = False) -> None:
        """Write data to out_file, merging TimeSpcs with any existing file.

        Skips files that lack generated:true unless force is True, so manual
        edits made outside the editor are not accidentally overwritten.
        """
        existing = rd_yml(str(out_file)) or {}
        if out_file.exists() and not existing.get('generated', False) and not force:
            msg = f"skipped {out_file} — file lacks generated:true marker (manual edits preserved)"
            print(f'[wave_edit] {msg}')
            self.statusBar().showMessage(msg, 6000)
            return
        if existing and 'TimeSpcs' in data:
            data['TimeSpcs'] = _merge_time_spcs(
                data['TimeSpcs'], existing.get('TimeSpcs')
            )
        data['generated'] = True
        wrt_yml(str(out_file), data)
        _add_section_spacing(str(out_file))

    def save_yaml(self):
        errors = self.editor._validate_waves()
        if errors:
            reply = QMessageBox.question(
                self, "Validation warnings",
                "Warnings:\n" + "\n".join(errors) + "\n\nSave anyway?",
                QMessageBox.Yes | QMessageBox.No,
            )
            if reply != QMessageBox.Yes:
                return
        data = self.editor.build_yaml_dict()

        out_dir = Path(_glbls.specs_dir)
        out_dir.mkdir(parents=True, exist_ok=True)

        out_file = out_dir / f"{self.output_base_name}.yml"
        self._merge_and_write_yaml(data, out_file)
        sync_all_specs(data, self.output_base_name, skip_path=str(out_file))
        self.statusBar().showMessage(f"Saved {out_file}", 5000)

    def save_yaml_as(self):
        out_dir = Path(_glbls.specs_dir)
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
            out_file = out_file.with_suffix('.yml')

        errors = self.editor._validate_waves()
        if errors:
            reply = QMessageBox.question(
                self, "Validation warnings",
                "Warnings:\n" + "\n".join(errors) + "\n\nSave anyway?",
                QMessageBox.Yes | QMessageBox.No,
            )
            if reply != QMessageBox.Yes:
                return
        data = self.editor.build_yaml_dict()
        self._merge_and_write_yaml(data, out_file)
        sync_all_specs(data, self.output_base_name, skip_path=str(out_file))
        self.statusBar().showMessage(f"Saved {out_file}", 5000)

    def print_to_pdf(self):
        from PySide6.QtGui import QPdfWriter, QPageLayout, QPageSize
        from PySide6.QtCore import QMarginsF
        out_dir = Path(_glbls.specs_dir)
        out_dir.mkdir(parents=True, exist_ok=True)
        path, _ = QFileDialog.getSaveFileName(
            self, "Save as PDF",
            str(out_dir / f"{self.output_base_name}.pdf"),
            "PDF Files (*.pdf)",
        )
        if not path:
            return
        if not path.lower().endswith('.pdf'):
            path += '.pdf'
        pixmap = self.editor._make_print_pixmap()
        writer = QPdfWriter(path)
        layout = QPageLayout(
            QPageSize(QPageSize.PageSizeId.Letter),
            QPageLayout.Orientation.Landscape,
            QMarginsF(10, 10, 10, 10),
            QPageLayout.Unit.Millimeter,
        )
        writer.setPageLayout(layout)
        writer.setResolution(150)
        p = QPainter(writer)
        pr = p.viewport()
        scaled = pixmap.scaled(int(pr.width() * 0.9), int(pr.height() * 0.9), Qt.KeepAspectRatio, Qt.SmoothTransformation)
        p.drawPixmap((pr.width() - scaled.width()) // 2, (pr.height() - scaled.height()) // 2, scaled)
        p.end()
        self.statusBar().showMessage(f"Saved PDF {path}", 5000)

    def print_waveform(self):
        from PySide6.QtPrintSupport import QPrinter, QPrintDialog
        from PySide6.QtGui import QPageLayout
        pixmap = self.editor._make_print_pixmap()
        printer = QPrinter(QPrinter.PrinterMode.HighResolution)
        printer.setPageOrientation(QPageLayout.Orientation.Landscape)
        if QPrintDialog(printer, self).exec() != QDialog.Accepted:
            return
        p = QPainter(printer)
        pr = p.viewport()
        scaled = pixmap.scaled(int(pr.width() * 0.9), int(pr.height() * 0.9), Qt.KeepAspectRatio, Qt.SmoothTransformation)
        p.drawPixmap((pr.width() - scaled.width()) // 2, (pr.height() - scaled.height()) // 2, scaled)
        p.end()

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
        doc_path = base_dir / "wave_edit.md"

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

    def generate_specs(self):
        """Generate a first-cut specs YAML from the module's .mod (or .unl) file."""
        base = self.output_base_name
        mod_path = Path(_glbls.mod_modules) / f"{base}.mod"
        unl_path = Path(_glbls.libDrctry) / f"{base}.unl"
        specs_dir = Path(_glbls.specs_dir)

        # ── 1. Require the .mod file ──────────────────────────────────────────
        if not mod_path.exists():
            QMessageBox.warning(
                self, "Generate Specs",
                f"Module file not found:\n{mod_path}\n\n"
                "Run the parse pipeline for this module first.",
            )
            return

        # ── 2. Try to generate .unl via parse_mod.py if it is missing ────────
        if not unl_path.exists():
            try:
                result = subprocess.run(
                    [_glbls.vpython, str(Path(sys.argv[0]).resolve().parent / "parse_mod.py"),
                     str(mod_path)],
                    capture_output=True, text=True, timeout=30,
                )
                if result.returncode != 0:
                    # non-fatal — we fall back to .mod
                    pass
            except Exception:
                pass

        # ── 3. Get port lists (prefer separated .unl, fall back to .mod) ──────
        in_ports: list[dict] = []   # each: {'name': str, 'nbits': int}
        out_ports: list[dict] = []

        if unl_path.exists():
            try:
                unl_data = rd_yml(str(unl_path))
                if isinstance(unl_data, dict):
                    # parse_mod.py writes {ModuleName: {inPrts:..., outPrts:...}}
                    # some older files are flat {inPrts:...}
                    unl_mod = (unl_data.get(base)
                               if base in unl_data
                               else unl_data)
                    if isinstance(unl_mod, dict) and 'inPrts' in unl_mod:
                        for p in unl_mod.get('inPrts', []):
                            nm = p.get('port') or p.get('name')
                            if nm:
                                in_ports.append({'name': nm, 'nbits': p.get('nbits', 1)})
                        for p in unl_mod.get('outPrts', []):
                            nm = p.get('port') or p.get('name')
                            if nm:
                                out_ports.append({'name': nm, 'nbits': p.get('nbits', 1)})
            except Exception:
                pass  # fall through to .mod

        if not in_ports and not out_ports:
            mod = rd_yml(str(mod_path))
            if not isinstance(mod, dict):
                QMessageBox.critical(self, "Generate Specs",
                                     f"Could not read module file:\n{mod_path}")
                return
            for p in mod.get('io_ports', []):
                nm = p.get('name')
                if not nm:
                    continue
                direct = p.get('direct', '')
                # if a width expression is present the port is multi-bit → nbits=0 (skip)
                nbits = 0 if 'width' in p else 1
                entry = {'name': nm, 'nbits': nbits}
                if direct in ('Input:', 'Input'):
                    in_ports.append(entry)
                elif direct in ('Output:', 'Output'):
                    out_ports.append(entry)

        if not in_ports and not out_ports:
            QMessageBox.warning(self, "Generate Specs",
                                "No port information found in the module file.")
            return

        # ── 4. Classify ports ─────────────────────────────────────────────────
        CLK_NAMES   = {'CLK', 'CK', 'CLOCK'}
        RESET_NAMES = {'INIT', 'RST', 'RESET', 'NRST'}
        POWER_NAMES = {'VDD', 'VSS', 'VDDA', 'VSSA', 'VCC', 'GND'}

        clk_port = next(
            (p for p in in_ports if p['name'].upper() in CLK_NAMES), None
        )
        clk_name = clk_port['name'] if clk_port else None

        # ── 5. Build specs dict ───────────────────────────────────────────────
        specs: dict = {}
        specs['Constants'] = [['PER', 1000]]
        specs['FinishTime'] = '32*PER'

        # Inputs section: CLK first, then other in_ports
        inputs_meta: dict = {}
        if clk_name:
            inputs_meta[clk_name] = 1
        for p in in_ports:
            nm = p['name']
            if nm.upper() in CLK_NAMES:
                continue
            inputs_meta[nm] = p['nbits'] if p['nbits'] > 0 else 1
        if inputs_meta:
            specs['Inputs'] = inputs_meta

        # Outputs section
        outputs_meta: dict = {}
        for p in out_ports:
            outputs_meta[p['name']] = p['nbits'] if p['nbits'] > 0 else 1
        if outputs_meta:
            specs['Outputs'] = outputs_meta

        if clk_name:
            specs['Clock'] = [{'clkNm': clk_name, 'initVal': 0, 'per': 'PER', 'delay': 0}]

        t0_vals = []
        reset_signals = []

        for p in in_ports:
            nm = p['name']
            upper = nm.upper()
            if upper in CLK_NAMES:
                continue
            if p['nbits'] != 1:
                continue  # skip multi-bit ports

            if upper.startswith('VDD') or upper in ('VCC',):
                t0_vals.append(flow_list([nm, 1]))
            elif upper.startswith('VSS') or upper in ('GND', 'VSSA'):
                t0_vals.append(flow_list([nm, 0]))
            elif upper in RESET_NAMES:
                t0_vals.append(flow_list([nm, 1]))
                reset_signals.append(nm)
            else:
                t0_vals.append(flow_list([nm, 0]))

        time_spcs = [{'tm': 0, 'vls': t0_vals}]

        if reset_signals:
            time_spcs.append({'tm': '0.1*PER', 'vls': [flow_list([nm, 0]) for nm in reset_signals]})

        specs['TimeSpcs'] = time_spcs
        specs['ResetRelease'] = '0.1*PER'

        # ── 6. Back up any existing specs file ────────────────────────────────
        out_file = specs_dir / f"{base}.yml"
        if out_file.exists():
            n = 1
            while True:
                backup = specs_dir / f"{base}.yml_bu{n}"
                if not backup.exists():
                    out_file.rename(backup)
                    break
                n += 1

        # ── 7. Write specs file ───────────────────────────────────────────────
        try:
            specs_dir.mkdir(parents=True, exist_ok=True)
            wrt_yml(str(out_file), specs)
        except Exception as exc:
            QMessageBox.critical(self, "Generate Specs",
                                 f"Failed to write specs file:\n{out_file}\n\n{exc}")
            return

        # ── 8. Load generated file into the editor ────────────────────────────
        try:
            self.editor.load_base_yaml(out_file)
        except Exception as exc:
            QMessageBox.warning(
                self, "Generate Specs",
                f"Specs file written to:\n{out_file}\n\n"
                f"But could not load into editor:\n{exc}",
            )
            return

        self.statusBar().showMessage(f"Generated specs: {out_file}", 6000)

    def _load_or_generate_initial_specs(self):
        """Startup loader: look for an existing specs file, then walk the pipeline
        chain (parse_verilog → parse_ast → parse_mod) as needed to build one."""

        base       = self.output_base_name
        script_dir = Path(sys.argv[0]).resolve().parent
        specs_path = Path(_glbls.specs_dir) / f"{base}.yml"

        # ── 1. Existing specs file → load and done ────────────────────────────
        if specs_path.exists():
            try:
                self.editor.load_base_yaml(specs_path)
            except Exception as exc:
                QMessageBox.warning(self, "Load failed", str(exc))
            return

        # ── Helper: run one pipeline stage ────────────────────────────────────
        def _run(cmd, label):
            try:
                r = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
                if r.returncode != 0:
                    QMessageBox.warning(self, "Pipeline",
                                        f"{label} failed:\n{r.stderr[:500]}")
                    return False
            except Exception as exc:
                QMessageBox.warning(self, "Pipeline", f"{label} error:\n{exc}")
                return False
            return True

        # ── 2. Ensure .unl exists, running pipeline stages as needed ──────────
        unl_path = Path(_glbls.libDrctry) / f"{base}.unl"

        if not unl_path.exists():
            mod_path = Path(_glbls.mod_modules) / f"{base}.mod"

            if not mod_path.exists():
                # pyverilog AST yml written by parse_verilog.py
                ast_yml = Path(_glbls.ast_modules) / f"{base}.yml"

                if not ast_yml.exists():
                    v_file = next(
                        (Path(d) / f"{base}.v" for d in _glbls.vrlg_drctrys
                         if (Path(d) / f"{base}.v").exists()),
                        None,
                    )
                    if v_file is None:
                        return  # nothing to work with — open blank
                    if not _run([_glbls.vpython,
                                 str(script_dir / "parse_verilog.py"), str(v_file)],
                                "parse_verilog"):
                        return
                    if not ast_yml.exists():
                        return

                if not _run([_glbls.vpython,
                             str(script_dir / "parse_ast.py"), str(ast_yml)],
                            "parse_ast"):
                    return
                if not mod_path.exists():
                    return

            if not _run([_glbls.vpython,
                         str(script_dir / "parse_mod.py"), str(mod_path)],
                        "parse_mod"):
                return
            if not unl_path.exists():
                return

        # ── 3. Read .unl and build specs ──────────────────────────────────────
        try:
            unl_data = rd_yml(str(unl_path))
        except Exception as exc:
            QMessageBox.warning(self, "Load failed",
                                f"Could not read {unl_path}:\n{exc}")
            return

        unl_mod = (unl_data.get(base)
                   if isinstance(unl_data, dict) and base in unl_data
                   else unl_data)
        if not isinstance(unl_mod, dict) or 'inPrts' not in unl_mod:
            QMessageBox.warning(self, "Pipeline",
                                f"No inPrts found in {unl_path}")
            return

        specs = _build_specs_from_unl(unl_mod)

        # ── 4. Write specs and load into editor ───────────────────────────────
        try:
            Path(_glbls.specs_dir).mkdir(parents=True, exist_ok=True)
            wrt_yml(str(specs_path), specs)
            _add_section_spacing(str(specs_path))
            self.editor.load_base_yaml(specs_path)
            self.statusBar().showMessage(
                setTmplt('Generated specs: $path', {'path': str(specs_path)}), 6000)
        except Exception as exc:
            QMessageBox.warning(self, "Generate failed", str(exc))

    def _build_menu(self):
        from PySide6.QtGui import QShortcut as _QShortcut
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

        file_menu.addSeparator()
        print_menu = file_menu.addMenu("Print")

        self.print_pdf_action = QAction("Print to PDF…\tCtrl+P", self)
        self.print_pdf_action.triggered.connect(self.print_to_pdf)
        print_menu.addAction(self.print_pdf_action)
        _QShortcut(QKeySequence("Ctrl+P"), self.editor,
                   context=Qt.WidgetShortcut).activated.connect(self.print_to_pdf)

        self.print_action = QAction("Print…", self)
        self.print_action.triggered.connect(self.print_waveform)
        print_menu.addAction(self.print_action)

        file_menu.addSeparator()
        self.close_action = QAction("Close", self)
        self.close_action.setShortcut(QKeySequence("Ctrl+W"))
        self.close_action.triggered.connect(self.close)
        file_menu.addAction(self.close_action)

        edit_menu = self.menuBar().addMenu("Edit")

        self.undo_action = QAction("Undo\tCtrl+Z", self)
        self.undo_action.triggered.connect(self.editor.undo)
        self.undo_action.setEnabled(False)
        edit_menu.addAction(self.undo_action)
        _QShortcut(QKeySequence("Ctrl+Z"), self.editor,
                   context=Qt.WidgetShortcut).activated.connect(self.editor.undo)

        self.redo_action = QAction("Redo\tCtrl+Y", self)
        self.redo_action.triggered.connect(self.editor.redo)
        self.redo_action.setEnabled(False)
        edit_menu.addAction(self.redo_action)
        _QShortcut(QKeySequence("Ctrl+Y"), self.editor,
                   context=Qt.WidgetShortcut).activated.connect(self.editor.redo)

        waves_menu = self.menuBar().addMenu("Waves")

        self.add_action = QAction("Add", self)
        self.add_action.setShortcut(QKeySequence("Ctrl+A"))
        self.add_action.triggered.connect(self.editor.add_wave)
        waves_menu.addAction(self.add_action)

        self.delete_action = QAction("Delete", self)
        self.delete_action.setShortcut(QKeySequence("Ctrl+D"))
        self.delete_action.triggered.connect(self.editor.delete_selected_wave)
        waves_menu.addAction(self.delete_action)

        self.duplicate_action = QAction("Duplicate\tCtrl+Shift+D", self)
        self.duplicate_action.triggered.connect(self.editor.duplicate_selected_wave)
        self.duplicate_action.setEnabled(False)
        waves_menu.addAction(self.duplicate_action)
        _QShortcut(QKeySequence("Ctrl+Shift+D"), self.editor,
                   context=Qt.WidgetShortcut).activated.connect(self.editor.duplicate_selected_wave)

        waves_menu.addSeparator()

        self.move_up_action = QAction("Move Up\tCtrl+↑", self)
        self.move_up_action.triggered.connect(lambda: self.editor._move_selected_wave(-1))
        self.move_up_action.setEnabled(False)
        waves_menu.addAction(self.move_up_action)

        self.move_down_action = QAction("Move Down\tCtrl+↓", self)
        self.move_down_action.triggered.connect(lambda: self.editor._move_selected_wave(1))
        self.move_down_action.setEnabled(False)
        waves_menu.addAction(self.move_down_action)

        waves_menu.addSeparator()

        self.goto_action = QAction("Go To…\tCtrl+G", self)
        self.goto_action.triggered.connect(self._goto)
        waves_menu.addAction(self.goto_action)
        _QShortcut(QKeySequence("Ctrl+G"), self.editor,
                   context=Qt.WidgetShortcut).activated.connect(self._goto)

        waves_menu.addSeparator()

        self.gen_specs_action = QAction("Generate\tCtrl+N", self)
        self.gen_specs_action.setShortcut(QKeySequence("Ctrl+N"))
        self.gen_specs_action.triggered.connect(self.generate_specs)
        waves_menu.addAction(self.gen_specs_action)

        zoom_menu = self.menuBar().addMenu("Zoom")

        self.full_action = QAction("Full\tCtrl+F", self)
        self.full_action.triggered.connect(self.editor.zoom_full)
        zoom_menu.addAction(self.full_action)
        _QShortcut(QKeySequence("Ctrl+F"), self.editor,
                   context=Qt.WidgetShortcut).activated.connect(self.editor.zoom_full)

        self.pan_start_action = QAction("Pan to Start\tCtrl+0 / Ctrl+B", self)
        self.pan_start_action.triggered.connect(self.editor.pan_to_start)
        zoom_menu.addAction(self.pan_start_action)
        _QShortcut(QKeySequence("Ctrl+0"), self.editor,
                   context=Qt.WidgetShortcut).activated.connect(self.editor.pan_to_start)
        _QShortcut(QKeySequence("Ctrl+B"), self.editor,
                   context=Qt.WidgetShortcut).activated.connect(self.editor.pan_to_start)

        help_menu = self.menuBar().addMenu("Help")

        self.help_action = QAction("Help\tF1", self)
        self.help_action.triggered.connect(self.show_help)
        help_menu.addAction(self.help_action)
        from PySide6.QtGui import QShortcut as _F1SC
        _F1SC(QKeySequence("F1"), self,
              context=Qt.WindowShortcut).activated.connect(self.show_help)

        self.about_action = QAction("About", self)
        self.about_action.triggered.connect(self.show_about)
        help_menu.addAction(self.about_action)

    def _goto(self):
        dlg = _GoToDialog(self)
        if dlg.exec():
            p = dlg.period()
            if p is not None:
                vis = self.editor.visible_time_span()
                self.editor.show_range(p - vis / 2, p + vis / 2)

    def _update_delete_enabled(self):
        enabled = self.editor.selected_wave is not None
        self.delete_action.setEnabled(enabled)
        is_digital = isinstance(self.editor.selected_wave, DigitalWaveRow)
        self.duplicate_action.setEnabled(is_digital)
        self.move_up_action.setEnabled(is_digital)
        self.move_down_action.setEnabled(is_digital)

    def _update_undo_enabled(self):
        self.undo_action.setEnabled(bool(self.editor._undo_stack))
        self.redo_action.setEnabled(bool(self.editor._redo_stack))

    def _on_cursor_moved(self, t):
        if t is None:
            self.statusBar().clearMessage()
        else:
            per = self.editor.constants_map.get("PER", 1.0)
            abs_t = t * per
            self.statusBar().showMessage(f"t = {t:.3f} PER  ({abs_t:.1f})")

    def closeEvent(self, event):
        QSettings('verilogParse', 'wave_edit').setValue('geometry', self.saveGeometry())
        super().closeEvent(event)


if __name__ == "__main__":
    import argparse as _ap
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(True)
    _p = _ap.ArgumentParser()
    _p.add_argument("module", nargs="?", default="waveforms",
                    help="Module base name or path to .yml specs file")
    _p.add_argument("output_waves_path", nargs="?", default=None)
    _p.add_argument("--specs-dir", default=None, dest="specs_dir",
                    help="Override glbls.specs_dir (used by --sandbox in gen_verilog_tb.py)")
    _args, _ = _p.parse_known_args()

    if _args.specs_dir:
        _glbls.specs_dir = _args.specs_dir

    output_base_name = Path(_args.module).stem
    w = MainWindow(output_base_name=output_base_name, output_waves_path=_args.output_waves_path)
    w.show()
    sys.exit(app.exec())