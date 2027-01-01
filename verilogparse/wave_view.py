from __future__ import annotations

import math
import os
import re
import signal
import subprocess
import sys
from pathlib import Path
import yaml

from PySide6.QtCore import (
    QEvent, QPoint, QPointF, QRect, QRectF, QSettings, Qt, QTimer, Signal,
)
from PySide6.QtGui import (
    QImage,
    QAction, QColor, QContextMenuEvent, QFont, QFontMetrics, QKeyEvent, QKeySequence,
    QMouseEvent, QPageLayout, QPainter, QPen, QShortcut, QWheelEvent,
)
from PySide6.QtWidgets import (
    QApplication,
    QFileDialog,
    QLabel,
    QMainWindow,
    QMenu,
    QMessageBox,
    QScrollArea,
    QScrollBar,
    QSizePolicy,
    QSplitter,
    QStyle,
    QVBoxLayout,
    QWidget,
)

from help_viewer import MarkdownHelpWindow
from lib.glbls import *
import lib.glbls as _glbls

# SimLib/lib is inserted as a bare directory (not as a `lib` package) so its
# modules resolve as top-level names (analog_subplot, analog_graph, ...),
# exactly like this file's own local modules -- this must NOT collide with
# verilogParse's own `lib` package (imported just above for lib.glbls),
# which is why SimLib's *root* is never added, only SimLib/lib itself, and
# neither analog_subplot.py nor analog_graph.py there import anything as
# `lib.xxx` internally (verified: they only import each other bare).
_SIMLIB_LIB = '/home/martin/IC_Design/Testbenches/NgSpice/SimLib/lib'
_DIGREPO_LIB = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'simlib', 'lib')
if os.path.isdir(_DIGREPO_LIB):            # a DigRepo copy uses its own SimLib
    _SIMLIB_LIB = _DIGREPO_LIB
if _SIMLIB_LIB not in sys.path:
    sys.path.insert(0, _SIMLIB_LIB)

from analog_graph import AnalogDataPipeline, AnalogWaveRow
import numpy as _np


# a bus row's right-click curve choices: (menu text, signed, sampled just before the active clock edge)
ANALOG_CURVE_CHOICES = (
    ("Show as analog curve (signed)", True, True),
    ("Show as analog curve (unsigned)", False, True),
    ("Show as analog curve, every change (signed)", True, False),
)


_NETLIST_CHECKS: dict = {}     # (top schematic, netlist hash) -> state of _netlist_changed


def _netlist_changed(net: dict) -> bool:
    """Whether the schematics of a catalog's netlist fingerprint (vcd_to_dat_files.netlist_fingerprint)
    now netlist differently. Cheap while no schematic's time changed; when one did, the bench is
    netlisted again into a temporary directory in a background thread (~0.1 s) and its hash compared:
    a drawing-only edit keeps it (designer 2026-12-14). False while that netlisting runs, or when it
    fails (then retried only after the next edit)."""
    import threading
    st = _NETLIST_CHECKS.setdefault((net['top'], net['hash']), {
        'known': dict(net.get('schematics') or {}), 'busy': False, 'changed': False})
    if st['changed'] or st['busy']:
        return st['changed']
    def mtime(p):
        try:
            return Path(p).stat().st_mtime_ns
        except OSError:
            return 0
    times = {p: mtime(p) for p in st['known']}
    if times == st['known']:
        return False
    def work():
        from vcd_to_dat_files import netlist_fingerprint
        try:
            fp = netlist_fingerprint(net['top'])
        except Exception as exc:
            fp = None
            print(f'[wave_view] netlisting {net["top"]} failed: {exc}', flush=True)
        if fp is None:
            st['known'] = times
        else:
            st['changed'] = fp[0] != net['hash']
            st['known'] = fp[1]
        st['busy'] = False
    st['busy'] = True
    threading.Thread(target=work, daemon=True).start()
    return False


def stale_data_reason(data_dir: str, loaded_mtime_ns: int | None = None) -> str | None:
    """Why the waveforms in <data_dir> may not be the latest run's, or None (designer 2026-12-11: the
    viewer, opened while iVerilog was still writing, drew the previous PER = 2500 ps run's samples
    on the new PER = 1000 ps axis, and its FFT was wrong). Checks the stamp vcd_to_dat_files.convert_all
    wrote into catalog.json (the VCD's size and time; the specs' values, by hash, so a layout-only
    re-save is ignored; the netlist's fingerprint, by _netlist_changed) against the files now, and,
    given loaded_mtime_ns, whether catalog.json was rebuilt after this window loaded its data.
    Reads only the start of catalog.json (the stamp is its first key; the file can be 170 MB)."""
    import json
    cat = Path(data_dir) / 'catalog.json'
    try:
        head = cat.open(encoding='utf-8').read(65536)
        cat_ns = cat.stat().st_mtime_ns
    except OSError:
        return None                               # no catalog (a .dat set made otherwise): nothing to compare
    i = head.find('"stamp"')
    if i < 0:
        return None
    try:
        stamp = json.JSONDecoder().raw_decode(head, head.index('{', i))[0]
    except (ValueError, IndexError):
        return None
    if loaded_mtime_ns is not None and cat_ns != loaded_mtime_ns:
        import time
        hms = lambda ns: time.strftime('%H:%M:%S', time.localtime(ns / 1e9))
        return (f'This window shows the simulation run whose waveforms were converted at {hms(loaded_mtime_ns)}. '
                f'A newer run of the same bench replaced them at {hms(cat_ns)} ({cat}), so what you see here '
                'is the earlier run. To see the new run, close this window and press Display in the Sim UI '
                '(normally the Sim UI closes this window itself when a new run finishes).')
    vcd_path, vcd_size, vcd_ns = stamp.get('vcd', [None, None, None])[:3]
    specs = list(stamp.get('specs') or [])
    specs_path, specs_ns, specs_hash = (specs + [None, None, None])[:3]
    def now(path):
        try:
            st = Path(path).stat()
            return st.st_size, st.st_mtime_ns
        except (OSError, TypeError):
            return None, None
    size, ns = now(vcd_path)
    if vcd_path and (size, ns) != (vcd_size, vcd_ns):
        return (f'These waveforms are from an older run: {vcd_path} has changed since they were converted '
                '(the simulation is still running, or a newer run is not converted yet). Times, PER and FFT '
                'may be wrong: rerun or reopen the viewer when the run has finished.')
    _, sns = now(specs_path)
    if specs_path and sns != specs_ns:
        # version-1 catalogs have no values hash: any re-save counts. Otherwise only changed values
        # do (designer 2026-12-14: a layout-only re-save of TST_INCA.yml raised this warning).
        from vcd_to_dat_files import specs_values_hash
        if specs_hash is None or specs_values_hash(specs_path) != specs_hash:
            return (f'The stimulus values in {specs_path} have changed since these waveforms were converted '
                    '(e.g. a new PER): times, PER and FFT may be wrong until the bench is rerun and the '
                    'viewer reopened.')
    net = stamp.get('netlist')
    if net and _netlist_changed(net):
        return (f'The netlist of {net["top"]} has changed since these waveforms were simulated (a schematic '
                'was edited in a way that changes connectivity or devices, not only its drawing): rerun '
                'the bench to see the new circuit.')
    return None


def tie_padding_bits(label_text: str) -> int:
    """How many top bits of a bench bus are tie-low padding: the leading `Z` entries (the net of the
    bench's TI_LO TILO_Z, SimLib tools/struct_schematic.py) of the concatenation that drives it, read
    from the bench's xschem netlist <sim_dir>/<parent>.v, e.g. `{ Z,Z,Z,Z,X3R[19],...} , DATA_2[23:0]`
    -> 4. A zero-padded signed bus is then signed from the bit below the padding (designer 2026-12-01:
    DATA_2 = 4*Z,XR[19:0] drew XR unsigned). 0 when the netlist or the line is not found."""
    import re
    parts = label_text.split('.')
    if len(parts) < 2:
        return 0
    parent, bus = parts[-2], re.sub(r'\[.*$', '', parts[-1])
    for f in (Path(_glbls.sim_dir) / f'{parent}.v', Path(_glbls.sim_dir) / f'TB_{parent}.v'):
        try:
            text = f.read_text()
        except OSError:
            continue
        m = re.search(r'\{([^{}]*)\}\s*,\s*' + re.escape(bus) + r'\s*\[\d+:\d+\]', text)
        if m:
            bits = [b.strip() for b in m.group(1).split(',')]
            n = 0
            while n < len(bits) and bits[n] == 'Z':
                n += 1
            return n
    return 0


class _BusSamplesPipeline(AnalogDataPipeline):
    """A bus's value as an analog curve, from the digital row in memory (right-click
    "Show as analog curve"; designer 2026-11-20). sampling (dat_files.yml, from
    vcd_to_dat_files.clock_sample_times): the value just before each active clock edge;
    None: every change, glitches included. Same drawing as the AnalogBuses files."""
    def __init__(self, segments, nbits: int, per_s: float, finish_pu: float, signed: bool,
                 sampling: dict | None, points_per_period: int = 20):
        from vcd_to_dat_files import curve_samples, sample_bus
        self.sample_step = per_s / points_per_period
        values_s = [(seg.start * per_s, seg.value) for seg in segments]
        finish_s = finish_pu * per_s
        if sampling:
            times = sampling['times_s']
            vals = sample_bus(values_s, times)
        else:
            times, vals = [t for t, _ in values_s], [v for _, v in values_s]
        self.data = _np.array(curve_samples(vals, times, nbits, self.sample_step, finish_s,
                                            signed), dtype=float)
        self.valid = len(self.data) > 0
from analog_subplot import (
    AnalogSubplotWidget,
    LABEL_PANEL_WIDTH as _ASP_LABEL_W,
    RIGHT_MARGIN     as _ASP_RIGHT_M,
    TOP_MARGIN       as _ASP_TOP_M,
    BOTTOM_MARGIN    as _ASP_BOT_M,
)
from load_waveforms import load_dat_files
from wave_selection import SelectionModel
from wave_reorder import move_block_up, move_block_down
from wave_context_menu import show_label_menu
from wave_undo import UndoStack
from label_elide import elide_hierarchical_label

SAVE_LOCATION = "../Resources/SimSpcs"

LEFT = 0
RIGHT = 1

# How far past the full (startTm..finishTm) span Ctrl+wheel zoom-out may go
# before hitting the limit -- 1.0 would mean "can't zoom out past exactly
# fitting the whole timeline"; 32.0 allows the visible span to reach 32x that.
ZOOM_OUT_MARGIN = 32.0


# Shared digital-waveform data model (SimLib/lib/wave_data_model.py) -- see
# that module's docstring for why this is a shared, cross-project module.
from wave_data_model import (
    Segment,
    snap01,
    build_constants_map,
    expr_to_abs_time,
    expr_to_period_units,
    transitions_to_segments,
    values_to_segments,
    is_unknown,
    is_highz,
    fmt_4state,
    WaveRow,
    ClockWaveRow,
    DigitalWaveRow,
    GroupWaveRow,
    group_from_flat,
)


# ---------------------------------------------------------------------------
# Bits rows: a bus's bits as temporary single-bit rows under it (designer, 2026-11-24)
# ---------------------------------------------------------------------------

class _BitRow(DigitalWaveRow):
    """One bit of a bus, shown under it by Bits-Ascending / Bits-Descending. View-only:
    never selected, moved, hidden or deleted; closed by Esc or a click on another row."""
    def __init__(self, label_text: str, segments, parent_wave):
        super().__init__(label_text, segments, nbits=1)
        self.bit_parent = parent_wave


def bus_bit_range(wave) -> tuple[int, int]:
    """Declared (msb, lsb) of a bus (from the VCD), else (nbits-1, 0)."""
    r = getattr(wave, 'bit_range', None)
    return (int(r[0]), int(r[1])) if r else (wave.nbits - 1, 0)


def bit_segments(segments, pos: int, nbits: int) -> list:
    """Bit `pos` (0 = LSB) of every bus segment: 0 / 1, or 'x' / 'z'; equal neighbours merged."""
    out = []
    for s in segments:
        v = s.value
        if isinstance(v, int):
            b = (v >> pos) & 1
        else:                                   # a bit string, MSB first (X/Z present)
            bits = str(v).rjust(nbits, '0')
            ch = bits[-1 - pos] if pos < len(bits) else '0'
            b = int(ch) if ch in '01' else ch
        if out and out[-1].value == b and abs(out[-1].end - s.start) < 1e-12:
            out[-1].end = s.end
        else:
            out.append(Segment(s.start, s.end, b))
    return out


# ---------------------------------------------------------------------------
# Row label widget (read-only, clickable for selection)
# ---------------------------------------------------------------------------

class AxisCaption(QLabel):
    """The time axis's unit, under the names left of the axis; a click toggles periods / time."""

    def __init__(self, canvas):
        super().__init__(canvas)
        self.canvas = canvas
        self.setStyleSheet("color: #d7e3f4; background: #11161c; padding: 0px 6px;")
        self.setToolTip("Click or press U: time axis in clock periods / real time")
        self.setCursor(Qt.PointingHandCursor)

    def mousePressEvent(self, event: QMouseEvent):
        if event.button() == Qt.LeftButton:
            self.canvas.toggle_axis_units()
            return
        super().mousePressEvent(event)


class RowLabel(QLabel):
    def mouseDoubleClickEvent(self, event):
        # double-click a name: the digital pane fills the window / back
        self.canvas.expand_requested.emit()
        event.accept()

    def __init__(self, wave: WaveRow, canvas: "WaveformCanvas", parent=None):
        super().__init__(wave.label_text, parent)
        self.wave = wave
        self.canvas = canvas
        # Left-aligned so the hierarchy reads naturally start-to-end. The
        # displayed text itself is elided (see label_elide.py) to fit the
        # column whenever it's too narrow for the full label, keeping the
        # node name intact and shortening only the circuit-name prefix.
        self.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        self.setToolTip(wave.label_text)   # full name on hover even when elided
        self._highlighted  = False
        self._drop_target  = False
        self._apply_style(highlighted=False)

    def _apply_style(self, highlighted: bool, drop_target: bool = False):
        self._highlighted = highlighted
        self._drop_target = drop_target
        border = '#74c0fc' if drop_target else ('#ffd166' if highlighted else 'transparent')
        width  = 2 if drop_target else 1
        self.setStyleSheet(
            "QLabel {"
            f" background:{'#3a3320' if highlighted else '#11161c'};"
            f" border:{width}px solid {border};"
            " color:#d7e3f4;"
            " padding:1px 7px;"
            " font-size:14px;"
            f" font-weight:{'bold' if highlighted or isinstance(self.wave, GroupWaveRow) else 'normal'};"
            "}"
        )

    def mousePressEvent(self, event: QMouseEvent):
        if event.button() == Qt.LeftButton:
            self.canvas.setFocus(Qt.MouseFocusReason)
            # a 2-d bus group: a click on its arrow (the first ~24 px) opens / closes it
            if isinstance(self.wave, _BitRow):          # view-only: no select, no drag
                return
            self.canvas.click_on_row(self.wave)
            if isinstance(self.wave, GroupWaveRow) and event.position().x() < 24:
                self.canvas.toggle_group(self.wave)
                return
            # Arm a possible drag-to-reorder (mirrors AnalogSubplotWidget's
            # label-panel drag: the actual click-vs-drag decision is made in
            # mouseReleaseEvent -- if the mouse never moved to a different
            # row, src == dst there and it resolves as a plain selection
            # toggle instead).
            if len(self.canvas.waves) > 1 and self.wave in self.canvas.waves:
                idx = self.canvas.waves.index(self.wave)
                self.canvas._drag_wave_src = idx
                self.canvas._drag_wave_dst = idx
            return
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event: QMouseEvent):
        if self.canvas._drag_wave_src is not None:
            canvas_y = self.mapTo(self.canvas, event.position().toPoint()).y()
            idx = self.canvas.label_row_index_at(canvas_y)
            if idx is not None:
                self.canvas._drag_wave_dst = idx
            elif canvas_y < self.canvas.top_margin:
                self.canvas._drag_wave_dst = 0
            elif self.canvas.waves:
                self.canvas._drag_wave_dst = len(self.canvas.waves) - 1
            self.setCursor(Qt.SizeVerCursor)
            self.canvas._set_drop_target(
                self.canvas.waves[self.canvas._drag_wave_dst]
                if self.canvas._drag_wave_dst is not None else None
            )
            return
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event: QMouseEvent):
        if event.button() == Qt.LeftButton and self.canvas._drag_wave_src is not None:
            src = self.canvas._drag_wave_src
            dst = self.canvas._drag_wave_dst if self.canvas._drag_wave_dst is not None else src
            self.canvas._drag_wave_src = None
            self.canvas._drag_wave_dst = None
            self.canvas._set_drop_target(None)
            self.unsetCursor()
            if src != dst:
                self.canvas._push_undo()
                wave = self.canvas.waves.pop(src)
                self.canvas.waves.insert(dst, wave)
                # Selection here is by WaveRow object identity (see
                # SelectionModel's docstring), so moving an already-selected
                # wave around the list doesn't invalidate `_selected` --
                # unlike SimLib's index-based analog subplot, no remap call
                # is needed.
                self.canvas.refresh_label_layout()
                self.canvas.update()
            else:
                self.canvas.toggle_wave_highlight(
                    self.wave,
                    shift=bool(event.modifiers() & Qt.ShiftModifier),
                    ctrl=bool(event.modifiers() & Qt.ControlModifier),
                )
            return
        super().mouseReleaseEvent(event)

    def contextMenuEvent(self, event: QContextMenuEvent):
        self.canvas.show_label_context_menu(self.wave, event.globalPos())


# ---------------------------------------------------------------------------
# Digital waveform canvas (view-only)
# ---------------------------------------------------------------------------

class WaveformCanvas(QWidget):
    cursor_moved = Signal(object)   # emits float (seconds) or None
    measurement_updated = Signal(str)        # ready-to-display readout text
    measurement_mode_changed = Signal(bool)
    label_width_changed = Signal(int)   # emitted when the user drags the label divider
    # The visible time window or the plot's left/right edge changed (any pan,
    # zoom, resize or label-width change; detected at paint time so no code
    # path is missed). MainWindow moves the analog subplots to match.
    view_changed = Signal()
    # Double-click (names or plot): the digital pane fills the window, or
    # gives the space back (designer, 2026-11-20).
    expand_requested = Signal()
    # a bus row's right-click "Show as analog curve": (wave, signed) -> MainWindow adds a subplot
    analog_requested = Signal(object, bool, bool)   # wave, signed, sampled before the clock edge
    # a bus row's right-click "FFT...": wave -> MainWindow asks for the offset and plots (wave_fft.py)
    fft_requested = Signal(object)

    def mouseDoubleClickEvent(self, event):
        if getattr(self, '_marker_armed', False) or getattr(self, '_measurement_mode', False):
            super().mouseDoubleClickEvent(event)
            return
        self.expand_requested.emit()
        event.accept()

    def __init__(self):
        super().__init__()
        self._view_key: tuple | None = None
        self.setMouseTracking(True)
        self.setFocusPolicy(Qt.StrongFocus)

        self.label_panel_width = 150
        self._label_resize_active: bool = False
        self.right_margin = 20
        self.top_margin = 20
        self.bottom_margin = 40
        self.track_height = 48
        self.track_gap = 6
        # Fixed-height band at the bottom of the viewport reserved for the
        # time axis, which is pinned there (not part of the scrollable wave
        # content) so it's always visible regardless of vertical scroll.
        self.axis_band_height = 34

        self.startTm = 0.0
        self.finishTm = 32.0
        self.left_time = 0.0
        self.major_grid_px = 80.0
        self.minor_divisions = 4
        self.min_segment_time = 0.1
        self._exact_times = False   # True for simulation results (load_from_dat_rows)
        self._initial_range_applied = False

        # view-history stack (left_time, major_grid_px), for Zoom Back
        self._view_history: list[tuple[float, float]] = []
        self._print_mode: bool = False

        self.base_yaml_path: Path | None = None
        self.save_dir: Path | None = None
        self.base_data: dict = {}

        self.constants_list: list = [["PER", 1000]]
        self.constants_map: dict[str, float] = {"PER": 1000.0}
        self.finish_time_expr = "32*PER"
        self.clock_specs: list[dict] = []
        self._preserved_nonclock_waves: list[DigitalWaveRow] = []

        # period_s > 0 when loaded from dat files; used to convert PU → seconds
        self._period_s: float = 0.0
        self._cursor_t: float | None = None   # current cursor time in period units
        # time axis: False = clock periods, True = real time (ns, us, ...); U, a click on the
        # axis or Waves > Toggle Axis toggles it (designer, 2026-11-20); remembered between runs
        try:
            self._axis_time = QSettings('verilogParse', 'wave_view').value('axis_time', False, type=bool)
        except Exception:
            self._axis_time = False

        common_wave_color = QColor("#7ee787")
        self.wave_pen = QPen(common_wave_color, 2.0)
        self.frame_pen = QPen(QColor("#5ab0d8"), 1.0)
        self.major_grid_pen = QPen(QColor(70, 95, 112), 1)
        self.minor_grid_pen = QPen(QColor(45, 60, 72), 1)
        self.text_pen = QPen(QColor("#9fb3c8"))
        self.tick_pen = QPen(QColor("#9fb3c8"), 1)
        self.axis_text_pen = QPen(QColor("#d7e3f4"))
        self.zero_line_pen = QPen(QColor("#888888"), 1.0)
        self.one_line_pen  = QPen(QColor("#007777"), 1.0)
        self.cursor_pen = QPen(QColor("#ffd166"), 1, Qt.DashLine)
        self.marker_pen  = QPen(QColor("#ffd166"), 2, Qt.SolidLine)
        self.measure_pen = QPen(QColor("#ef4444"), 2, Qt.SolidLine)
        # X (unknown) and Z (high impedance) from a Verilog dump (designer, 2026-11-14):
        # X a red band between the 0 and 1 levels, Z a yellow line at mid level.
        self.x_pen = QPen(QColor("#ef4444"), 2.0)
        self.x_brush = QColor(239, 68, 68, 70)
        self.z_pen = QPen(QColor("#facc15"), 2.0)

        # row selection: click/Shift+click/Ctrl+click on a label (see RowLabel)
        self._selection = SelectionModel()

        # label drag-to-reorder state (see RowLabel.mouse*Event), mirroring
        # AnalogSubplotWidget's _drag_wave_src/_drag_wave_dst
        self._drag_wave_src: int | None = None
        self._drag_wave_dst: int | None = None
        self._drop_target_wave: WaveRow | None = None

        # undo/redo for delete/reorder only -- this canvas is view-only, so
        # there's no wave-value editing to protect, just accidental deletes
        # and reorders of what's currently on screen.
        self._undo_stack = UndoStack(self._snapshot, self._restore_snapshot)

        # marker mode: bare "M" arms; the next click drops a marker
        self._marker_armed: bool = False
        self._markers: list[float] = []                # times, period units (PU)
        self._marker_row_vals: list[str | None] = []   # "label=value" at click, parallel to _markers
        self._marker_drag: int | None = None           # index of the marker being dragged (designer 2026-12-13)

        # measurement mode: Shift+M toggles; left-drag draws a ruler between two times
        self._measurement_mode: bool = False
        self._meas_t1: float | None = None
        self._meas_t2: float | None = None
        self._meas_dragging: bool = False

        self.waves: list[WaveRow] = []

        self.label_widgets: dict[WaveRow, RowLabel] = {}
        self.panning = False
        self.last_mouse_pos = QPoint()

        self.hbar = QScrollBar(Qt.Horizontal, self)
        self.vbar = QScrollBar(Qt.Vertical, self)
        self.hbar.valueChanged.connect(self._on_hscroll)
        self.vbar.valueChanged.connect(self._on_vscroll)

        self.overlay = QWidget(self)
        self.overlay.setAttribute(Qt.WA_StyledBackground, True)
        self.overlay.setStyleSheet("background:#11161c; border-right:1px solid #344454;")
        self.overlay.show()
        self.axis_caption = AxisCaption(self)
        self.axis_caption.show()

        # Names are shown in full; a scroll bar above them, always visible, pans the name
        # column sideways (designer, 2026-11-19 -- names used to be shortened with "...").
        # base_names: show each name's last part only (C[15], not TB_X.X.C[15]); B toggles.
        self._label_full_width: int = 150
        self.base_names = False
        # Bits rows (Bits-Ascending / Bits-Descending): the bus they belong to, and the rows
        self._bits_parent = None
        self._bit_rows: list = []
        self._click_start = None
        self.label_hbar = QScrollBar(Qt.Horizontal, self)
        self.label_hbar.valueChanged.connect(lambda _v: self.refresh_label_layout())
        self.label_hbar.raise_()
        self.label_hbar.show()

        self.load_default_state()
        self.update_scrollbars()
        self.refresh_label_layout()

    # ------------------------------------------------------------------
    # Loading

    def load_default_state(self):
        self.constants_list = [["PER", 1000]]
        self.constants_map = {"PER": 1000.0}
        self._exact_times = False     # stimulus, not results
        self.finish_time_expr = "32*PER"
        self.finishTm = expr_to_period_units(self.finish_time_expr, self.constants_map)
        self.clock_specs = [{"clkNm": "CLK", "initVal": 0, "per": "PER", "delay": 0}]
        self._preserved_nonclock_waves = [
            DigitalWaveRow("INIT", [Segment(0.0, 1.1, 1), Segment(1.1, self.finishTm, 0)]),
            DigitalWaveRow("CNT",  [Segment(0.0, 1.2, 0), Segment(1.2, 18.1, 1), Segment(18.1, self.finishTm, 0)]),
            DigitalWaveRow("A",    [Segment(0.0, self.finishTm, 0)]),
        ]
        self._period_s = 0.0
        self.rebuild_waves_from_specs()

    def load_from_dat_rows(
        self, digital_rows: list[dict], period_s: float, finish_s: float
    ) -> None:
        n_periods = finish_s / period_s
        # simulation results: exact change times (designer, 2026-11-20 -- see _exact_times)
        self._exact_times = True
        self.constants_list = [["PER", 1000]]
        self.constants_map = {"PER": 1000.0}
        self.finishTm = n_periods
        self.finish_time_expr = f"{int(round(n_periods))}*PER"
        self.clock_specs = []
        self._preserved_nonclock_waves = []
        self._bits_parent, self._bit_rows = None, []
        # Alphabetical (designer, 2026-11-19): by hierarchy level first -- the bench's own signals,
        # then each instance's together -- then by name with numbers in numeric order (S6_, S9_,
        # S10_), so a newly ticked lower-level node doesn't land among the top-level ones.
        def _natural(t):
            return [int(p) if p.isdigit() else p.lower() for p in re.split(r'(\d+)', t)]
        def _order(row):
            scope, _, leaf = row['label'].rpartition('.')
            return (scope.count('.'), _natural(scope), _natural(leaf))
        for row in sorted(digital_rows, key=_order):
            nbits = int(row.get('nbits', 1))
            if 'values_s' in row:       # a bus, or a scalar holding X/Z (vcd_to_dat_files)
                values_pu = [(t / period_s, v) for t, v in row.get('values_s', [])]
                segs = values_to_segments(values_pu, n_periods)
                if row.get('dims'):     # a 2-d bus: a group row, its elements in a drop-down
                    group = group_from_flat(row['label'], segs, row['dims'], nbits)
                    for e in group.elements:            # each word's bits: the inner range
                        e.bit_range = row['dims'][1]
                    if row.get('shown'):    # only C[3], C[0] ticked: open, others hidden
                        want = {f"{row['label']}[{k}]" for k in row['shown']}
                        group.expanded = True
                        group.hidden = {e for e in group.elements if e.label_text not in want}
                    self._preserved_nonclock_waves.append(group)
                    continue
                bus = DigitalWaveRow(row['label'], segs, nbits=nbits)
                bus.bit_range = row.get('range')
                self._preserved_nonclock_waves.append(bus)
            else:
                transitions_pu = [t / period_s for t in row['transitions_s']]
                segs = transitions_to_segments(transitions_pu, n_periods, row.get('init', 0))
                self._preserved_nonclock_waves.append(DigitalWaveRow(row['label'], segs))
        self._period_s = period_s
        self.rebuild_waves_from_specs()

    def _preserve_nonclock_waves(self):
        self._preserved_nonclock_waves = [
            DigitalWaveRow(
                wave.label_text,
                [Segment(seg.start, seg.end, seg.value) for seg in wave.segments],
                nbits=wave.nbits,
                fmt=wave.fmt,
            )
            for wave in self.waves
            if isinstance(wave, DigitalWaveRow) and not isinstance(wave, _BitRow)
        ]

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
            wave = DigitalWaveRow(sig_name, segments)
            self.normalize_segments(wave)
            waves.append(wave)

        signals_meta = dct.get("Inputs", dct.get("Signals", {}))
        if isinstance(signals_meta, dict):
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
                DigitalWaveRow("INIT", [Segment(0.0, 1.1, 1), Segment(1.1, self.finishTm, 0)])
            ]

        for wave in self._preserved_nonclock_waves:
            if isinstance(wave, GroupWaveRow):
                self.waves.append(wave)
                for el in wave.elements:
                    if el.segments:
                        el.segments[0].start = 0.0
                        el.segments[-1].end = self.finishTm
                        if not self._exact_times:
                            self.normalize_segments(el)
                self.waves.extend(wave.shown_elements())
                continue
            if wave.segments:
                wave.segments[0].start = 0.0
                wave.segments[-1].end = self.finishTm
                # Simulation results are drawn at their exact times. normalize_segments is for
                # edited stimulus: it rounds times to 0.1 period and stretches any segment shorter
                # than min_segment_time, pushing every later change back -- 19 changes of the
                # multiplier output O within 0.33 periods (TST_COEFF_MLTPLY, 8.06-8.39) were
                # drawn spread over 8-10.3, hiding its steady values (designer, 2026-11-20).
                if not self._exact_times:
                    self.normalize_segments(wave)
            self.waves.append(wave)

        self._rebuild_label_widgets()

    def _rebuild_label_widgets(self):
        for lbl in self.label_widgets.values():
            lbl.hide()              # at once: deleteLater waits for the event loop
            lbl.deleteLater()
        self.label_widgets.clear()

    def load_base_yaml(self, yml_path: Path):
        self._exact_times = False     # a stimulus spec, edited: normalize as before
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
        self._period_s = 0.0   # no absolute time reference from spec YAML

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

    def load_sim_yaml(self, yml_path: Path) -> None:
        """Load waveData output from wave_display.py (waveData: [{signal, nbits, changes}])."""
        dct = rd_yml(str(yml_path))
        if not dct or not isinstance(dct, dict):
            return
        sim_entries = next((v for v in dct.values() if isinstance(v, list)), None)
        if not sim_entries:
            return

        waves: list[DigitalWaveRow] = []
        max_tm: float = 0.0
        for entry in sim_entries:
            if not isinstance(entry, dict):
                continue
            sig_name  = str(entry.get("signal", ""))
            nbits     = max(1, int(entry.get("nbits", 1)))
            raw_chngs = entry.get("changes", [])
            if not sig_name or not raw_chngs:
                continue
            tvs = sorted((float(c[0]), int(c[1])) for c in raw_chngs if len(c) >= 2)
            if not tvs:
                continue
            max_tm = max(max_tm, tvs[-1][0])
            segments: list[Segment] = []
            for i, (t, v) in enumerate(tvs):
                end = tvs[i + 1][0] if i + 1 < len(tvs) else max_tm
                segments.append(Segment(t, end, v))
            waves.append(DigitalWaveRow(sig_name, segments, nbits=nbits))

        if not waves:
            return

        finish = max_tm * 1.1 if max_tm > 0 else 100.0
        for wave in waves:
            if wave.segments:
                wave.segments[-1].end = finish

        self.constants_map = {}
        self.clock_specs = []
        self.finishTm = finish
        self._preserved_nonclock_waves = waves
        self.waves = list(waves)
        self._rebuild_label_widgets()
        self.left_time = 0.0
        self.clamp_left_time()
        self.update_scrollbars()
        self.refresh_label_layout()
        self.update()

    def load_base_yaml_for_name(self, base_name: str) -> str | None:
        base_dir = Path(sys.argv[0]).resolve().parent
        here_path = base_dir / f"{base_name}.yml"
        if here_path.exists():
            self.load_base_yaml(here_path)
            return str(here_path)

        save_dir = (base_dir / SAVE_LOCATION).resolve()
        save_dir.mkdir(parents=True, exist_ok=True)
        save_path = save_dir / f"{base_name}.yml"
        if save_path.exists():
            self.load_base_yaml(save_path)
            return str(save_path)

        return None

    # ------------------------------------------------------------------
    # Geometry helpers

    def showEvent(self, event):
        super().showEvent(event)
        if not self._initial_range_applied and self.width() > 50:
            # Auto-size the label column to fit the widest label (e.g. long
            # hierarchical instance paths like TB_TST_FADDR_3X2.xxx) instead
            # of always starting at the fixed 150px default and truncating --
            # capped at the same max width manual resize already respects
            # (set_label_width -> resizeEvent's 25%-of-window cap).
            self.refresh_label_layout()   # populates self._label_full_width
            self.set_label_width(self._label_full_width)
            self.show_range(0.0, min(10.0, self.finishTm))
            self._initial_range_applied = True

    def waveform_left_x(self) -> int:
        return self.label_panel_width

    def waveform_right_x(self) -> int:
        return self.width() - self.vbar.width() - self.right_margin

    def waveform_width(self) -> float:
        return max(1.0, self.waveform_right_x() - self.waveform_left_x())

    def content_height(self) -> int:
        # Axis is pinned outside the scrollable area (see axis_band_height),
        # so this only needs to cover the wave rows themselves.
        if not self.waves:
            return self.top_margin + self.bottom_margin
        last_y = self.row_y(len(self.waves) - 1)
        return int(last_y + self.track_height + self.bottom_margin)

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
        """Fixed viewport-relative position -- the axis is pinned to the
        bottom of the visible viewport, independent of vertical scroll."""
        return self.height() - self.hbar.height() - self.axis_band_height + 4

    def wave_rect(self, index: int) -> QRectF:
        return QRectF(
            self.waveform_left_x(),
            self.viewport_row_y(index),
            self.waveform_width(),
            self.track_height,
        )

    def wave_at(self, pos: QPoint) -> WaveRow | None:
        x, y = pos.x(), pos.y()
        if x < self.waveform_left_x():
            return None
        for i, wave in enumerate(self.waves):
            if self.wave_rect(i).contains(QPointF(x, y)):
                return wave
        return None

    def label_row_index_at(self, y: int) -> int | None:
        """Inverse of viewport_row_y(): which row index (if any) sits at
        canvas-relative y. Used by RowLabel's drag-to-reorder to find the
        drop target -- unlike wave_at(), this ignores x, since it's only
        ever called with a y already known to come from the label panel."""
        for i in range(len(self.waves)):
            top = self.viewport_row_y(i)
            if top <= y < top + self.track_height:
                return i
        return None

    def _set_drop_target(self, wave: "WaveRow | None"):
        """Highlight the RowLabel currently under a label drag-to-reorder,
        clearing any previous drop-target highlight."""
        if wave is self._drop_target_wave:
            return
        prev = self._drop_target_wave
        self._drop_target_wave = wave
        if prev is not None:
            lbl = self.label_widgets.get(prev)
            if lbl is not None:
                lbl._apply_style(prev in self._selection.selected, drop_target=False)
        if wave is not None:
            lbl = self.label_widgets.get(wave)
            if lbl is not None:
                lbl._apply_style(wave in self._selection.selected, drop_target=True)

    # ------------------------------------------------------------------
    # View control

    def zoom_full(self):
        self._push_view()
        self.show_range(0.0, min(10.0, self.finishTm))

    def pan_to_start(self):
        self._push_view()
        self.left_time = 0.0
        self.clamp_left_time()
        self.update_scrollbars()
        self.refresh_label_layout()
        self.update()

    def _push_view(self):
        self._view_history.append((self.left_time, self.major_grid_px))
        if len(self._view_history) > 50:
            self._view_history.pop(0)

    def zoom_back(self):
        if not self._view_history:
            return
        self.left_time, self.major_grid_px = self._view_history.pop()
        self.clamp_left_time()
        self.update_scrollbars()
        self.refresh_label_layout()
        self.update()

    def goto_dialog(self):
        """Show an input dialog and pan so the entered time is centred in view."""
        from PySide6.QtWidgets import QInputDialog

        label = ('Time (periods, or e.g. "5ns"):' if self._period_s > 0
                 else 'Time (periods):')
        dlg = QInputDialog(self)
        dlg.setWindowTitle('Go to time')
        dlg.setLabelText(label)
        ok   = dlg.exec()
        text = dlg.textValue()
        if not ok or not text.strip():
            return
        t_pu = self._parse_time_to_pu(text.strip())
        if t_pu is None:
            return
        self._push_view()
        half = self.visible_time_span() / 2.0
        self.left_time = t_pu - half
        self.clamp_left_time()
        self.update_scrollbars()
        self.refresh_label_layout()
        self.update()

    _TIME_RE = re.compile(
        r'^\s*([-+]?\d*\.?\d+(?:[eE][-+]?\d+)?)\s*([a-zµ]*)\s*$', re.IGNORECASE
    )
    _TIME_SCALES = {'ps': 1e-12, 'ns': 1e-9, 'us': 1e-6, 'µs': 1e-6, 'ms': 1e-3, 's': 1.0}

    def _parse_time_to_pu(self, text: str) -> float | None:
        """Parse '5.3 ns' or a bare number (periods, matching the axis's own
        units) into a period-units time value."""
        m = self._TIME_RE.match(text)
        if not m:
            return None
        val  = float(m.group(1))
        unit = m.group(2).lower()
        if not unit:
            return val
        scale = self._TIME_SCALES.get(unit)
        if scale is None or self._period_s <= 0:
            return None
        return (val * scale) / self._period_s

    def show_range(self, t0: float, t1: float):
        visible_time = max(0.1, t1 - t0)
        self.major_grid_px = self.waveform_width() / visible_time
        self.left_time = t0
        self.clamp_left_time()
        self.update_scrollbars()
        self.refresh_label_layout()
        self.update()

    # ------------------------------------------------------------------
    # Label widgets

    def ensure_label(self, wave: WaveRow) -> RowLabel:
        if wave not in self.label_widgets:
            lbl = RowLabel(wave, self, self.overlay)
            self.label_widgets[wave] = lbl
            lbl.show()
        return self.label_widgets[wave]

    # ------------------------------------------------------------------
    # Row selection / deletion

    def toggle_wave_highlight(self, wave: WaveRow, shift: bool, ctrl: bool = False):
        self._selection.toggle(wave, shift, ctrl, ordered_items=self.waves)
        for w, lbl in self.label_widgets.items():
            lbl._apply_style(w in self._selection.selected)
        self.update()       # redraw the waveforms now: a selected row's trace is highlighted

    def delete_wave(self, wave: WaveRow):
        self._push_undo()
        self._delete_wave_no_undo(wave)

    def _delete_wave_no_undo(self, wave: WaveRow):
        if isinstance(wave, GroupWaveRow):          # its elements go with it
            for el in wave.elements:
                if el in self.waves:
                    self.waves.remove(el)
                self._selection.discard(el)
                lbl = self.label_widgets.pop(el, None)
                if lbl is not None:
                    lbl.deleteLater()
        grp = getattr(wave, 'group', None)
        if grp is not None and wave in grp.elements:  # an element deleted for good
            grp.elements.remove(wave)
            grp.hidden.discard(wave)
        if wave in self.waves:
            self.waves.remove(wave)
        self._selection.discard(wave)
        lbl = self.label_widgets.pop(wave, None)
        if lbl is not None:
            lbl.deleteLater()
        self.refresh_label_layout()
        self.update_scrollbars()
        self.update()

    def delete_selected(self):
        """Bulk delete pushes exactly one undo entry for the whole
        selection, not one per wave -- delete_wave() pushes its own, so
        the loop body here goes straight to the no-undo primitive."""
        selected = list(self._selection.selected)
        if not selected:
            return
        self._push_undo()
        for wave in selected:
            self._delete_wave_no_undo(wave)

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

    def move_selection_down(self):
        indices = self._selected_indices()
        if not indices or indices[-1] >= len(self.waves) - 1:
            return
        self._push_undo()
        move_block_down(self.waves, indices)
        self.refresh_label_layout()
        self.update()

    # ------------------------------------------------------------------ undo/redo

    def _groups(self) -> list:
        return [w for w in self._preserved_nonclock_waves if isinstance(w, GroupWaveRow)]

    def _snapshot(self):
        # rows shown, and each 2-d group's open/closed state, hidden and remaining elements
        return (list(self.waves),
                {g: (g.expanded, set(g.hidden), list(g.elements)) for g in self._groups()})

    def _restore_snapshot(self, snap):
        waves, groups = snap if isinstance(snap, tuple) else (snap, {})
        for g, (expanded, hidden, elements) in groups.items():
            g.expanded, g.hidden, g.elements = expanded, set(hidden), list(elements)
        self.waves = list(waves)
        self._selection.clear()
        self._rebuild_label_widgets()
        self.update_scrollbars()
        self.refresh_label_layout()
        self.update()

    def _push_undo(self):
        self.close_bits()            # the Bits rows are a temporary view, never in an undo step
        self._undo_stack.push()

    # ------------------------------------------------------------------ Bits rows
    def bits_related(self, wave) -> bool:
        """A click on these keeps the Bits rows open: the bus itself and its bit rows."""
        return wave is not None and (wave is self._bits_parent or wave in self._bit_rows)

    def open_bits(self, wave, ascending: bool) -> None:
        """Bits-Ascending (LSB on top) / Bits-Descending (MSB on top): one row per bit of
        `wave` under it, labelled with the base name and the bit number (O[0])."""
        self.close_bits()
        if wave not in self.waves or wave.nbits < 2:
            return
        msb, lsb = bus_bit_range(wave)
        step = 1 if msb >= lsb else -1
        numbers = list(range(lsb, msb + step, step))          # LSB first
        if not ascending:
            numbers.reverse()
        base = wave.label_text.rsplit('.', 1)[-1]
        rows = [_BitRow(f'{base}[{k}]', bit_segments(wave.segments, abs(k - lsb), wave.nbits), wave)
                for k in numbers]
        i = self.waves.index(wave) + 1
        self.waves[i:i] = rows
        self._bits_parent, self._bit_rows = wave, rows
        self.update_scrollbars()
        self.refresh_label_layout()
        self.update()

    def close_bits(self) -> None:
        if not self._bit_rows:
            return
        rows, self._bit_rows, self._bits_parent = self._bit_rows, [], None
        self.waves = [w for w in self.waves if w not in rows]
        for w in rows:
            lbl = self.label_widgets.pop(w, None)
            if lbl is not None:
                lbl.hide()
                lbl.deleteLater()
        self.update_scrollbars()
        self.refresh_label_layout()
        self.update()

    def click_on_row(self, wave) -> None:
        """A plain click on a row (name or waveform): another row closes the Bits rows."""
        if self._bit_rows and wave is not None and not self.bits_related(wave):
            self.close_bits()

    def undo(self):
        self._undo_stack.undo()

    def redo(self):
        self._undo_stack.redo()

    # ------------------------------------------------------------------ 2-d bus groups
    # A group row stays in self.waves; its elements are in self.waves only while it is open
    # and they are not hidden (designer, 2026-11-19: open, select some, hide them, Show all,
    # select others, hide them, ...). Every change is one undo step.

    def _relayout_after_group_change(self):
        self._selection.clear()
        for w, lbl in self.label_widgets.items():
            lbl._apply_style(False)
        self.update_scrollbars()
        self.refresh_label_layout()
        self.update()

    def _place_group(self, group: GroupWaveRow):
        """Put the group's shown elements right after its row (and nothing else of it)."""
        self.waves = [w for w in self.waves if getattr(w, 'group', None) is not group]
        if group in self.waves:
            i = self.waves.index(group) + 1
            self.waves[i:i] = group.shown_elements()

    def toggle_group(self, group: GroupWaveRow):
        self._push_undo()
        group.expanded = not group.expanded
        self._place_group(group)
        self._relayout_after_group_change()

    def show_all_in_group(self, group: GroupWaveRow):
        self._push_undo()
        group.expanded = True
        group.hidden.clear()
        self._place_group(group)
        self._relayout_after_group_change()

    def show_all_hidden(self):
        groups = [g for g in self._groups() if g in self.waves and g.hidden]
        if not groups:
            return
        self._push_undo()
        for g in groups:
            g.hidden.clear()
            self._place_group(g)
        self._relayout_after_group_change()

    def hide_selected(self):
        """Hide the selected elements of 2-d groups (other rows are not hidden: Delete them)."""
        els = [w for w in self._selection.selected if getattr(w, 'group', None) is not None]
        if not els:
            return
        self._push_undo()
        for el in els:
            el.group.hidden.add(el)
            if el in self.waves:
                self.waves.remove(el)
        self._relayout_after_group_change()

    def show_label_context_menu(self, wave: WaveRow, global_pos):
        sel = [w for w in self.waves if w in self._selection.selected]
        extra = []
        sel_els = [w for w in sel if getattr(w, 'group', None) is not None]
        if getattr(wave, 'group', None) is not None:
            n = len(sel_els) if wave in sel_els else 1
            if wave not in sel_els:
                extra.append((f'Hide {wave.label_text}\tH',
                              lambda w=wave: (self._selection.select_only(w), self.hide_selected())))
            else:
                extra.append((f'Hide {n} selected\tH', self.hide_selected))
            extra.append((f'Show all of {wave.group.label_text}',
                          lambda g=wave.group: self.show_all_in_group(g)))
        if isinstance(wave, GroupWaveRow):
            extra.append(('Collapse' if wave.expanded else 'Expand',
                          lambda g=wave: self.toggle_group(g)))
            extra.append((f'Show all of {wave.label_text}', lambda g=wave: self.show_all_in_group(g)))
        if any(g.hidden for g in self._groups() if g in self.waves):
            extra.append(('Show all hidden', self.show_all_hidden))
        if isinstance(wave, DigitalWaveRow) and wave.nbits > 1:
            extra.append(('Bits-Ascending', lambda w=wave: self.open_bits(w, True)))
            extra.append(('Bits-Descending', lambda w=wave: self.open_bits(w, False)))
            for text, signed, sampled in ANALOG_CURVE_CHOICES:
                extra.append((text, lambda w=wave, a=signed, b=sampled:
                              self.analog_requested.emit(w, a, b)))
            extra.append(('FFT…', lambda w=wave: self.fft_requested.emit(w)))
        extra.append(('Full Names\tB' if self.base_names else 'Base Names\tB',
                      self.toggle_base_names))
        show_label_menu(
            self, wave, global_pos, selected=sel,
            delete_single_fn=self.delete_wave, delete_bulk_fn=self.delete_selected,
            move_up_fn=self.move_selection_up, move_down_fn=self.move_selection_down,
            extra_actions=extra,
        )

    def refresh_label_layout(self):
        hbh = self.hbar.height()
        overlay_h = max(0, self.height() - hbh)
        self.overlay.setGeometry(0, 0, self.label_panel_width, overlay_h)
        self.axis_caption.setGeometry(1, self.axis_y() + 4, max(0, self.label_panel_width - 2),
                                      self.axis_band_height - 10)
        self.axis_caption.raise_()

        fm = QFontMetrics(QFont())
        f14 = QFont()
        f14.setPixelSize(14)            # RowLabel's style sheet: font-size 14px
        fm14 = QFontMetrics(f14)
        f14.setBold(True)
        fmb = QFontMetrics(f14)

        def full_w(w):          # a 2-d group's label: arrow + bold text; its elements: indented
            if isinstance(w, GroupWaveRow):
                return fmb.horizontalAdvance('\u25be ' + self.label_display(w))
            if getattr(w, 'group', None) is not None:
                return fm14.horizontalAdvance(self.label_display(w)) + 16
            return fm14.horizontalAdvance(self.label_display(w))
        self._label_full_width = max((full_w(w) for w in self.waves), default=0) + 40

        panel_inner_w = self.label_panel_width - 16
        # the scroll bar above the names: its range is how much the longest name overflows
        overflow = max(0, self._label_full_width - 24 - panel_inner_w)
        self.label_hbar.blockSignals(True)
        self.label_hbar.setRange(0, overflow)
        self.label_hbar.setPageStep(max(1, panel_inner_w))
        self.label_hbar.setSingleStep(20)
        self.label_hbar.blockSignals(False)
        offset = self.label_hbar.value()
        lbl_x = 8 - offset
        shown = set(self.waves)
        for w, lbl in self.label_widgets.items():     # closed / hidden 2-d elements
            if w not in shown:
                lbl.hide()
        for i, wave in enumerate(self.waves):
            lbl = self.ensure_label(wave)
            lbl.show()
            # measure with the label's own (style-sheet, 14 px; bold for a group) font: the
            # default font is smaller, so text "fitting" by it was cut off at its end (the index
            # of C[15], the end of a node name; 2026-11-19)
            lbl.ensurePolished()
            fm_l = QFontMetrics(lbl.font())
            prefix = ('\u25be ' if wave.expanded else '\u25b8 ') if isinstance(wave, GroupWaveRow) else ''
            indent = 16 if (getattr(wave, 'group', None) is not None
                            or isinstance(wave, _BitRow)) else 0   # a 2-d element or a bit
            lbl.setContentsMargins(indent, 0, 0, 0)
            pw = fm_l.horizontalAdvance(prefix) + indent
            text = prefix + self.label_display(wave)
            lbl.setText(text)
            y = self.viewport_row_y(i)
            lbl.setGeometry(lbl_x, y, max(panel_inner_w + offset, fm_l.horizontalAdvance(text) + indent + 24),
                            self.track_height)
        self.label_hbar.raise_()

    def label_display(self, wave: WaveRow) -> str:
        """The name shown for a row: in full, or its last part when Base Names is on.
        The test bench and top-level names (TB_X.X.) are never shown: they add nothing
        (designer, 2026-11-24): TB_X.X.CGEN2.CLK is shown as CGEN2.CLK, TB_X.X.O as O."""
        if self.base_names:
            return wave.label_text.rsplit('.', 1)[-1]
        parts = wave.label_text.split('.')
        if len(parts) >= 3 and parts[0] == 'TB_' + parts[1]:
            return '.'.join(parts[2:])
        return wave.label_text

    def toggle_base_names(self):
        """B / right-click Base Names: show only each name's last part, or full names again."""
        self.base_names = not self.base_names
        self.label_hbar.setValue(0)
        self.refresh_label_layout()
        self.update()

    def set_label_width(self, w: int):
        """External setter, mirroring AnalogSubplotWidget.set_label_width --
        lets MainWindow sync this canvas's label width from another pane."""
        self.label_panel_width = max(80, min(w, max(80, int(self.width() * 0.25))))
        self._position_scrollbars()
        self.refresh_label_layout()
        self.update_scrollbars()
        self.update()

    # ------------------------------------------------------------------
    # Resize / scroll

    def _position_scrollbars(self):
        sbw = self.style().pixelMetric(QStyle.PixelMetric.PM_ScrollBarExtent)
        self.vbar.setGeometry(self.width() - sbw, 0, sbw, self.height() - sbw)
        # Confined to the plot region (right of the label column): this bar
        # only pans the time axis, so it must not extend under the labels --
        # doing so implied it scrolled the whole window, labels included.
        self.hbar.setGeometry(
            self.label_panel_width, self.height() - sbw,
            max(0, self.width() - sbw - self.label_panel_width), sbw,
        )
        # the name column's own scroll bar: above the names, in the top margin
        self.label_hbar.setGeometry(0, 0, self.label_panel_width, min(sbw, self.top_margin))
        self.label_hbar.raise_()

    def resizeEvent(self, event):
        max_label_w = max(80, int(self.width() * 0.25))
        if self.label_panel_width > max_label_w:
            self.label_panel_width = max_label_w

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

        # Reserve the pinned axis band -- it's not part of the scrollable area.
        viewport_h = max(1, self.height() - self.hbar.height() - self.axis_band_height)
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

    # ------------------------------------------------------------------
    # Segment helpers (needed for loading)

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

    # ------------------------------------------------------------------
    # Mouse / keyboard

    def mousePressEvent(self, event: QMouseEvent):
        self.setFocus(Qt.MouseFocusReason)
        pos = event.position().toPoint()
        self.last_mouse_pos = pos

        if event.button() == Qt.LeftButton and abs(pos.x() - self.label_panel_width) <= 6:
            self._label_resize_active = True
            self.setCursor(Qt.SizeHorCursor)
            return

        if event.button() == Qt.LeftButton and self._in_axis_band(pos):
            self.toggle_axis_units()
            return

        if (self._measurement_mode and event.button() == Qt.LeftButton
                and pos.x() >= self.waveform_left_x()):
            self._meas_t1 = self.x_to_time(pos.x())
            self._meas_t2 = None
            self._meas_dragging = True
            self.update()
            return

        if (self._marker_armed and event.button() == Qt.LeftButton
                and pos.x() >= self.waveform_left_x()):
            t = self.x_to_time(pos.x())
            wave = self.wave_at(pos)
            row_val = None
            if wave is not None:
                v = self._value_at_time(wave, t)
                if v is not None:
                    row_val = f"{wave.label_text}={v}"
            self._markers.append(t)
            self._marker_row_vals.append(row_val)
            self._marker_armed = False
            self.unsetCursor()
            self.update()
            return

        if event.button() == Qt.LeftButton and pos.x() >= self.waveform_left_x():
            k = self._marker_near(pos.x())
            if k is not None:                        # on a marker line: drag it, don't pan
                self._marker_drag = k
                self.setCursor(Qt.SizeHorCursor)
                return
            self.panning = True
            self._click_start = (pos, self.wave_at(pos))
            self.setCursor(Qt.ClosedHandCursor)

    def mouseMoveEvent(self, event: QMouseEvent):
        pos = event.position().toPoint()

        if self._label_resize_active:
            new_w = max(80, min(pos.x(), int(self.width() * 0.25)))
            if new_w != self.label_panel_width:
                self.label_panel_width = new_w
                self.label_width_changed.emit(new_w)
                self._position_scrollbars()
                self.refresh_label_layout()
                self.update_scrollbars()
            self.update()
            return

        if self._marker_drag is not None:
            self._move_marker(self._marker_drag, pos)
            return

        if (not self.panning and not self._measurement_mode and not self._marker_armed
                and not self._meas_dragging):
            if abs(pos.x() - self.label_panel_width) <= 6 or (
                    pos.x() >= self.waveform_left_x() and self._marker_near(pos.x()) is not None):
                self.setCursor(Qt.SizeHorCursor)
            elif self.cursor().shape() == Qt.SizeHorCursor:
                self.unsetCursor()

        if self._measurement_mode and self._meas_dragging:
            self._meas_t2 = self.x_to_time(pos.x())
            self._emit_measurement_readout()
            self.update()
            return

        if pos.x() >= self.waveform_left_x():
            self._cursor_t = self.x_to_time(pos.x())
            t_s = self._cursor_t * self._period_s if self._period_s > 0 else None
            self.cursor_moved.emit(t_s)
        else:
            if self._cursor_t is not None:
                self._cursor_t = None
                self.cursor_moved.emit(None)

        if self.panning:
            dx = pos.x() - self.last_mouse_pos.x()
            dy = pos.y() - self.last_mouse_pos.y()
            if abs(dx) > 0:
                self.left_time -= dx / self.major_grid_px
                self.clamp_left_time()
                self.update_scrollbars()
                self.refresh_label_layout()
            if abs(dy) > 0:
                self.vbar.setValue(self.vbar.value() - dy)
            self.last_mouse_pos = pos

        self.update()

    def mouseReleaseEvent(self, event: QMouseEvent):
        if event.button() == Qt.LeftButton and self._label_resize_active:
            self._label_resize_active = False
            self.unsetCursor()
            return
        if event.button() == Qt.LeftButton and self._marker_drag is not None:
            self._move_marker(self._marker_drag, event.position().toPoint())
            self._marker_drag = None
            self.unsetCursor()
            return
        if self._measurement_mode and self._meas_dragging:
            self._meas_dragging = False
            pos = event.position().toPoint()
            self._meas_t2 = self.x_to_time(pos.x())
            self._emit_measurement_readout()
            self.update()
            return
        if self.panning:
            self.panning = False
            self.unsetCursor()
            start, self._click_start = self._click_start, None
            if start is not None and (event.position().toPoint() - start[0]).manhattanLength() < 5:
                self.click_on_row(start[1])          # a click, not a pan

    def keyPressEvent(self, event: QKeyEvent):
        key = event.key()
        mods = event.modifiers()
        if key == Qt.Key_M and mods == Qt.NoModifier:
            self.arm_marker()
            event.accept()
            return
        if key == Qt.Key_Delete and self._selection.selected:
            self.delete_selected()
            event.accept()
            return
        if key == Qt.Key_U and mods == Qt.NoModifier:
            self.toggle_axis_units()
            event.accept()
            return
        if key == Qt.Key_B and mods == Qt.NoModifier:
            self.toggle_base_names()
            event.accept()
            return
        if key == Qt.Key_H and mods == Qt.NoModifier and self._selection.selected:
            self.hide_selected()
            event.accept()
            return
        if mods & Qt.ControlModifier:
            if key == Qt.Key_Up:
                self.move_selection_up()
                event.accept()
                return
            if key == Qt.Key_Down:
                self.move_selection_down()
                event.accept()
                return
            if key == Qt.Key_Z:
                self.undo()
                event.accept()
                return
            if key == Qt.Key_Y:
                self.redo()
                event.accept()
                return
        if key == Qt.Key_Escape:
            # one Esc per step: measure mode, then an armed marker, then the Bits rows
            if self._measurement_mode:
                self.set_measurement_mode(False)
            elif self._marker_armed:
                self._marker_armed = False
                self.unsetCursor()
                self.update()
            elif self._bit_rows:
                self.close_bits()
            event.accept()
            return
        super().keyPressEvent(event)

    # ------------------------------------------------------------------
    # Markers / measurement mode

    def arm_marker(self):
        self._marker_armed = True
        self.setCursor(Qt.CrossCursor)

    def _marker_near(self, x: float, tol_px: float = 5.0) -> int | None:
        """Index of the marker whose line is within tol_px of x (the nearest), or None."""
        best, best_d = None, tol_px
        for i, t in enumerate(self._markers):
            d = abs(self.time_to_x(t) - x)
            if d <= best_d:
                best, best_d = i, d
        return best

    def _move_marker(self, k: int, pos) -> None:
        """Put marker k at the time under pos (kept inside the waveform area); its "row=value"
        label is taken again from the row under pos, as when a marker is dropped."""
        x = min(max(pos.x(), self.waveform_left_x()), self.waveform_right_x())
        t = self.x_to_time(x)
        self._markers[k] = t
        wave = self.wave_at(pos)
        v = self._value_at_time(wave, t) if wave is not None else None
        if k < len(self._marker_row_vals):
            self._marker_row_vals[k] = f"{wave.label_text}={v}" if v is not None else None
        self.update()

    def delete_last_marker(self):
        if self._markers:
            self._markers.pop()
        if self._marker_row_vals:
            self._marker_row_vals.pop()
        self.update()

    def set_measurement_mode(self, enabled: bool):
        self._measurement_mode = enabled
        self._meas_t1 = None
        self._meas_t2 = None
        self._meas_dragging = False
        if enabled:
            self.setCursor(Qt.CrossCursor)
        else:
            self.unsetCursor()
        self.measurement_mode_changed.emit(enabled)
        self.update()

    def toggle_measurement_mode(self):
        self.set_measurement_mode(not self._measurement_mode)

    def _value_at_time(self, wave: WaveRow, t: float) -> str | None:
        if isinstance(wave, ClockWaveRow):
            return str(wave.value_for_time(t))
        if isinstance(wave, DigitalWaveRow):
            for s in wave.segments:
                if s.start <= t < s.end:
                    if wave.nbits > 1:
                        return self._fmt_bus_value(s.value, wave)
                    return str(s.value).upper()     # 0/1, or X/Z
        return None

    def _fmt_time(self, t_pu: float) -> str:
        """Format a period-units time as a human string (real units if _period_s is known)."""
        if self._period_s > 0:
            t_s = t_pu * self._period_s
            a = abs(t_s)
            if a >= 1.0:
                scale, unit = 1.0, 's'
            elif a >= 1e-3:
                scale, unit = 1e3, 'ms'
            elif a >= 1e-6:
                scale, unit = 1e6, 'us'
            elif a >= 1e-9:
                scale, unit = 1e9, 'ns'
            else:
                scale, unit = 1e12, 'ps'
            return f"{t_s * scale:.4g} {unit}"
        return f"{t_pu:.4g} PER"

    def _fmt_freq(self, freq_hz: float) -> str:
        a = abs(freq_hz)
        if a >= 1e9:
            return f"{freq_hz / 1e9:.4g} GHz"
        if a >= 1e6:
            return f"{freq_hz / 1e6:.4g} MHz"
        if a >= 1e3:
            return f"{freq_hz / 1e3:.4g} kHz"
        return f"{freq_hz:.4g} Hz"

    def _fmt_measurement(self, t1_pu: float, t2_pu: float) -> str:
        dt_pu = t2_pu - t1_pu
        parts = [f"T1: {self._fmt_time(t1_pu)}", f"T2: {self._fmt_time(t2_pu)}",
                 f"ΔT: {self._fmt_time(dt_pu)}"]
        if dt_pu == 0:
            parts.append("FREQ: ∞")
        elif self._period_s > 0:
            parts.append(f"FREQ: {self._fmt_freq(1.0 / abs(dt_pu * self._period_s))}")
        else:
            parts.append(f"FREQ: {1.0 / abs(dt_pu):.4g} /PER")
        return "  ".join(parts)

    def _emit_measurement_readout(self):
        if self._meas_t1 is None or self._meas_t2 is None:
            return
        self.measurement_updated.emit(self._fmt_measurement(self._meas_t1, self._meas_t2))

    def contextMenuEvent(self, event: QContextMenuEvent):
        pos = event.pos()
        if pos.x() < self.waveform_left_x():
            return
        wave = self.wave_at(pos)
        if not isinstance(wave, DigitalWaveRow) or wave.nbits <= 1:
            return

        menu = QMenu(self)
        formats = [("Hex",            "hex"),
                   ("Decimal",        "dec"),
                   ("Signed Decimal", "sdec"),
                   ("Binary",         "bin")]
        for label, fmt in formats:
            act = menu.addAction(label)
            act.setCheckable(True)
            act.setChecked(wave.fmt == fmt)
            act.setData(fmt)
        menu.addSeparator()
        menu.addAction("Bits-Ascending").setData(("bits", True))
        menu.addAction("Bits-Descending").setData(("bits", False))
        menu.addSeparator()
        for text, signed, sampled in ANALOG_CURVE_CHOICES:
            menu.addAction(text).setData(("analog", signed, sampled))
        menu.addSeparator()
        menu.addAction("FFT…").setData(("fft",))

        chosen = menu.exec(event.globalPos())
        if chosen is None:
            return
        if isinstance(chosen.data(), tuple) and chosen.data()[0] == "bits":
            self.open_bits(wave, chosen.data()[1])
            return
        if isinstance(chosen.data(), tuple) and chosen.data()[0] == "fft":
            self.fft_requested.emit(wave)
            return
        if isinstance(chosen.data(), tuple):
            self.analog_requested.emit(wave, chosen.data()[1], chosen.data()[2])
            return
        wave.fmt = chosen.data()
        self.update()

    def _fmt_bus_value(self, val: int | str, wave: DigitalWaveRow) -> str:
        fmt = wave.fmt
        if isinstance(val, str):                # X/Z bits (vcd_to_dat_files)
            return fmt_4state(val, fmt)
        if fmt == "dec":
            return str(val)
        if fmt == "sdec":
            if val >= (1 << (wave.nbits - 1)):
                val -= (1 << wave.nbits)
            return str(val)
        if fmt == "bin":
            return f"0b{val:0{wave.nbits}b}"
        return hex(val)  # default: hex

    def leaveEvent(self, event):
        if self._cursor_t is not None:
            self._cursor_t = None
            self.cursor_moved.emit(None)
            self.update()
        super().leaveEvent(event)

    def set_cursor_from_time_s(self, t_s):
        if t_s is None or self._period_s <= 0:
            if self._cursor_t is not None:
                self._cursor_t = None
                self.update()
            return
        self._cursor_t = t_s / self._period_s
        self.update()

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
            proposed_major = max(20.0, min(12800.0, old_major * factor))
            min_major = (self.waveform_width()
                         / max(0.1, (self.finishTm - self.startTm) * ZOOM_OUT_MARGIN))
            new_major = max(min_major, proposed_major)
            if abs(new_major - old_major) < 0.01:
                return
            self._push_view()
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

    # ------------------------------------------------------------------
    # Drawing

    def _enter_print_mode(self):
        """Swap to print-friendly (light background) pens for one render pass."""
        self._print_mode = True
        self._saved_pens = (
            self.wave_pen, self.frame_pen, self.major_grid_pen, self.minor_grid_pen,
            self.text_pen, self.tick_pen, self.axis_text_pen, self.zero_line_pen,
            self.one_line_pen, self.cursor_pen, self.marker_pen, self.measure_pen,
        )
        self.wave_pen        = QPen(QColor('#22863a'), 2.0)
        self.frame_pen       = QPen(QColor('#888888'), 1.0)
        self.major_grid_pen  = QPen(QColor('#cccccc'), 1)
        self.minor_grid_pen  = QPen(QColor('#e5e5e5'), 1)
        self.text_pen        = QPen(QColor('#000000'))
        self.tick_pen        = QPen(QColor('#000000'), 1)
        self.axis_text_pen   = QPen(QColor('#000000'))
        self.zero_line_pen   = QPen(QColor('#888888'), 1.0)
        self.one_line_pen    = QPen(QColor('#006d77'), 1.0)
        self.cursor_pen      = QPen(QColor('#b45309'), 1, Qt.DashLine)
        self.marker_pen      = QPen(QColor('#b45309'), 2, Qt.SolidLine)
        self.measure_pen     = QPen(QColor('#dc2626'), 2, Qt.SolidLine)
        # The name column is made of widgets: black on white too; the scroll bars are left out
        self._saved_styles = [(w, w.styleSheet())
                              for w in (self.overlay, self.axis_caption, *self.label_widgets.values())]
        for w, style in self._saved_styles:
            w.setStyleSheet(style.replace('#11161c', '#ffffff').replace('#d7e3f4', '#000000').replace('#3a3320', '#fff3cd'))
        self._saved_bars = [b for b in (self.hbar, self.vbar, self.label_hbar) if not b.isHidden()]
        for b in self._saved_bars:
            b.hide()

    def _exit_print_mode(self):
        (self.wave_pen, self.frame_pen, self.major_grid_pen, self.minor_grid_pen,
         self.text_pen, self.tick_pen, self.axis_text_pen, self.zero_line_pen,
         self.one_line_pen, self.cursor_pen, self.marker_pen, self.measure_pen,
         ) = self._saved_pens
        for w, style in self._saved_styles:
            w.setStyleSheet(style)
        for b in self._saved_bars:
            b.show()
        self._print_mode = False

    def paintEvent(self, event):
        key = (self.left_time, self.major_grid_px, self.label_panel_width, self.width())
        if key != self._view_key:
            self._view_key = key
            self.view_changed.emit()
        painter = QPainter(self)
        bg = QColor("#ffffff") if self._print_mode else QColor("#11161c")
        painter.fillRect(self.rect(), bg)

        viewport_h = self.height() - self.hbar.height()
        content_h  = max(0, viewport_h - self.axis_band_height)

        waveform_rect = QRectF(
            self.waveform_left_x(),
            0,
            self.waveform_width(),
            viewport_h,
        )
        painter.fillRect(waveform_rect, bg)

        # Grid/waves are clipped above the pinned axis band so scrolled-down
        # content never bleeds into (or hides behind) the always-visible axis.
        painter.save()
        painter.setClipRect(0, 0, self.width(), content_h)
        self.draw_grid(painter)
        self.draw_waves(painter)
        painter.restore()

        # Pinned axis band -- drawn last (on an opaque fill) so it's always
        # visible at a fixed viewport position regardless of vertical scroll.
        painter.fillRect(QRectF(0, content_h, float(self.width()), float(self.axis_band_height)), bg)
        self.draw_axis(painter)

        self.draw_cursor(painter)
        self.draw_markers(painter)
        self.draw_measurement(painter)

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
        base_pen = self.wave_pen
        # a selected row (designer, 2026-11-19): its waveform in the label highlight colour,
        # 3 px instead of 2, on the selected label's faint amber background
        sel_pen = QPen(QColor("#ffd166"), 3.0)
        try:
            for i, wave in enumerate(self.waves):
                selected = wave in self._selection.selected
                self.wave_pen = sel_pen if selected else base_pen
                if selected:
                    painter.fillRect(self.wave_rect(i), QColor(58, 51, 32, 160))
                self._draw_wave_row(painter, i, wave, n)
        finally:
            self.wave_pen = base_pen

    def _draw_wave_row(self, painter: QPainter, i: int, wave, n: int):
        if True:
            rect = self.wave_rect(i)

            # Draw top, left, right borders; bottom only on the last row so
            # adjacent rows share a single separator line.
            painter.save()
            painter.setPen(self.frame_pen)
            painter.setBrush(Qt.NoBrush)
            painter.drawLine(rect.topLeft(),    rect.topRight())
            painter.drawLine(rect.topLeft(),    rect.bottomLeft())
            painter.drawLine(rect.topRight(),   rect.bottomRight())
            if i == n - 1:
                painter.drawLine(rect.bottomLeft(), rect.bottomRight())
            painter.restore()

            if isinstance(wave, GroupWaveRow):     # collapsed or open: one bold line, no values
                painter.save()
                painter.setPen(QPen(QColor("#7ee787"), 4.0))
                y_mid = rect.center().y()
                painter.drawLine(QPointF(self.time_to_x(max(self.startTm, self.left_time)), y_mid),
                                 QPointF(min(rect.right(), self.time_to_x(self.finishTm)), y_mid))
                painter.restore()
                return

            y_high = rect.top() + self.track_height * 0.25
            y_low  = rect.top() + self.track_height * 0.75

            painter.save()
            painter.setPen(self.zero_line_pen)
            painter.drawLine(QPointF(rect.left(), y_low),  QPointF(rect.right(), y_low))
            painter.setPen(self.one_line_pen)
            painter.drawLine(QPointF(rect.left(), y_high), QPointF(rect.right(), y_high))
            painter.restore()

            painter.setPen(self.text_pen)
            font = painter.font()
            font.setPointSize(10)
            painter.setFont(font)
            painter.drawText(QPointF(self.waveform_left_x() - 24, y_high + 5), "1")
            painter.drawText(QPointF(self.waveform_left_x() - 24, y_low  + 5), "0")

            painter.setPen(self.wave_pen)

            if isinstance(wave, ClockWaveRow):
                period = wave.period
                delay  = wave.delay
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
                    self._draw_bit_segments(painter, wave, y_high, y_low)

    def _draw_bit_segments(self, painter: QPainter, wave: DigitalWaveRow,
                           y_high: float, y_low: float):
        """One-bit wave: 0/1 at the low/high levels, X a red band between them, Z a
        yellow line at mid level. Edges join the 0/1/Z levels; an X band needs none."""
        y_mid = (y_high + y_low) / 2.0

        def level(v):
            if v == 'z':
                return y_mid
            if isinstance(v, str):
                return None                     # X: a band, no single level
            return y_high if v else y_low

        for idx, s in enumerate(wave.segments):
            t1 = max(s.start, self.startTm)
            t2 = min(s.end,   self.finishTm)
            if t2 <= t1:
                continue
            x1 = self.time_to_x(t1)
            x2 = self.time_to_x(t2)
            y = level(s.value)
            if y is None:
                painter.save()
                painter.fillRect(QRectF(x1, y_high, x2 - x1, y_low - y_high), self.x_brush)
                painter.setPen(self.x_pen)
                painter.drawLine(QPointF(x1, y_high), QPointF(x2, y_high))
                painter.drawLine(QPointF(x1, y_low),  QPointF(x2, y_low))
                painter.restore()
            else:
                painter.save()
                if s.value == 'z':
                    painter.setPen(self.z_pen)
                painter.drawLine(QPointF(x1, y), QPointF(x2, y))
                painter.restore()
            if idx > 0 and self.startTm <= s.start <= self.finishTm:
                py = level(wave.segments[idx - 1].value)
                if py is not None and y is not None:
                    xv = self.time_to_x(s.start)
                    painter.drawLine(QPointF(xv, py), QPointF(xv, y))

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

            # X/Z (designer, 2026-11-14): any X bit -> red band; every bit Z -> yellow
            # mid line; some bits Z -> yellow lines. The text shows x/z digits.
            painter.save()
            if is_unknown(s.value):
                painter.fillRect(QRectF(x1, y_high, x2 - x1, y_low - y_high), self.x_brush)
                painter.setPen(self.x_pen)
            elif isinstance(s.value, str):
                painter.setPen(self.z_pen)
            if is_highz(s.value):
                y_mid = (y_high + y_low) / 2.0
                painter.drawLine(QPointF(x1, y_mid), QPointF(x2, y_mid))
            else:
                painter.drawLine(QPointF(x1, y_high), QPointF(x2, y_high))
                painter.drawLine(QPointF(x1, y_low),  QPointF(x2, y_low))
            painter.restore()

            vis_x1 = max(x1, float(self.waveform_left_x()))
            vis_x2 = min(x2, float(self.waveform_right_x()))
            seg_px = vis_x2 - vis_x1
            text = self._fmt_bus_value(s.value, wave)
            tw = fm.horizontalAdvance(text)
            # A value too long for its segment shows up to three round white dots, centred
            # in the row, large enough to see (designer, 2026-11-24: the small grey "..."
            # was barely visible). Zoom in to read the value.
            if seg_px >= tw + 6:
                painter.save()
                painter.setPen(self.text_pen)
                painter.setFont(font)
                painter.drawText(QPointF((vis_x1 + vis_x2) / 2.0 - tw / 2.0, y_low - 3), text)
                painter.restore()
            else:
                r, pitch = 3.0, 9.0
                n_dots = min(3, int((seg_px - 4) // pitch))
                if n_dots > 0:
                    cx0 = (vis_x1 + vis_x2) / 2.0 - (n_dots - 1) * pitch / 2.0
                    cy = (y_high + y_low) / 2.0
                    painter.save()
                    painter.setRenderHint(QPainter.Antialiasing, True)
                    painter.setPen(Qt.NoPen)
                    painter.setBrush(QColor("#000000" if self._print_mode else "#ffffff"))
                    for k in range(n_dots):
                        painter.drawEllipse(QPointF(cx0 + k * pitch, cy), r, r)
                    painter.restore()

        for i in range(1, len(wave.segments)):
            edge_t = wave.segments[i].start
            if edge_t < self.startTm or edge_t > self.finishTm:
                continue
            xv = self.time_to_x(edge_t)
            painter.drawLine(QPointF(xv - SLANT, y_high), QPointF(xv + SLANT, y_low))
            painter.drawLine(QPointF(xv - SLANT, y_low),  QPointF(xv + SLANT, y_high))

    def _in_axis_band(self, pos: QPoint) -> bool:
        """True if pos is on the pinned time axis (between the waves and the scroll bar)."""
        return self.axis_y() - 4 <= pos.y() < self.height() - self.hbar.height()

    def toggle_axis_units(self, save: bool = True):
        """Time axis in clock periods <-> real time. Real time needs the clock period
        (dat files); without it the axis stays in periods."""
        if self._period_s <= 0:
            return
        self._axis_time = not self._axis_time
        if save:
            try:
                QSettings('verilogParse', 'wave_view').setValue('axis_time', self._axis_time)
            except Exception:
                pass
        self.update()
        self.view_changed.emit()            # the analog curves' axes follow

    _TIME_UNITS = ((1.0, 's'), (1e-3, 'ms'), (1e-6, 'us'), (1e-9, 'ns'), (1e-12, 'ps'), (1e-15, 'fs'))

    @classmethod
    def _time_unit(cls, step_s: float) -> tuple[float, str]:
        """The largest unit in which step_s is at least 1 (2e-9 -> ns)."""
        for scale, unit in cls._TIME_UNITS:
            if step_s >= scale * 0.999:
                return scale, unit
        return cls._TIME_UNITS[-1]

    def _set_axis_caption(self, caption: str):
        """The axis's unit, shown under the names left of the axis (AxisCaption)."""
        if self.axis_caption.text() != caption:
            self.axis_caption.setText(caption)

    def axis_ticks(self, t_left: float, t_right: float) -> tuple[list[tuple[float, str]], str]:
        """([(time in periods, label)], unit) of the time axis between t_left and t_right (periods): the
        labelled ticks. The digital rows and the analog curves both draw these, so they always agree.
        Periods: every 1, 2, 4, 8, ... whole periods; real time: steps of 1, 2 or 5 x 10^k s. In both the
        labels are at least one label width apart."""
        font = self.font()
        font.setPointSize(10)
        fm = QFontMetrics(font)
        lo, hi = max(t_left, self.startTm), min(t_right, self.finishTm)
        if self._axis_time and self._period_s > 0:
            per = self._period_s
            need_s = max((fm.horizontalAdvance('8888.8') + 12) * per / self.major_grid_px, 1e-30)
            base = 10.0 ** math.floor(math.log10(need_s))
            step = next(float(f'{base * m:.1e}') for m in (1, 2, 5, 10) if base * m >= need_s * 0.999)
            scale, unit = self._time_unit(step)
            ks = range(math.ceil(lo * per / step - 1e-9), math.floor(hi * per / step + 1e-9) + 1)
            return [(k * step / per, f'{round(k * step / scale, 6):g}') for k in ks], unit
        widest = str(max(abs(math.floor(t_left)), abs(math.ceil(t_right))))
        stride = 1
        while stride * self.major_grid_px < fm.horizontalAdvance(widest) + 10:
            stride *= 2
        ks = range(math.ceil(lo / stride - 1e-9), math.floor(hi / stride + 1e-9) + 1)
        return [(float(k * stride), str(k * stride)) for k in ks], 'PER'

    def _draw_axis_labels(self, painter: QPainter, axis_y: int, t_left: float, t_right: float) -> str:
        ticks, unit = self.axis_ticks(t_left, t_right)
        for t, label in ticks:
            x = self.time_to_x(t)
            painter.setPen(self.tick_pen)
            painter.drawLine(QPointF(x, axis_y), QPointF(x, axis_y + 6))
            painter.setPen(self.axis_text_pen)
            painter.drawText(QPointF(x + 3, axis_y + 18), label)
        return unit

    def _per_text(self) -> str:
        """The clock period in words: 'PER = 2 ns'."""
        scale, unit = self._time_unit(self._period_s)
        return f'PER = {round(self._period_s / scale, 6):g} {unit}'

    def draw_axis(self, painter: QPainter):
        axis_y = self.axis_y()
        painter.setPen(self.frame_pen)
        painter.drawLine(
            QPointF(self.waveform_left_x(), axis_y),
            QPointF(self.waveform_right_x(), axis_y),
        )

        t_left = self.left_time
        t_right = min(self.finishTm, self.left_time + self.visible_time_span())
        major_left  = int(math.floor(t_left))
        major_right = int(math.ceil(t_right))

        font = painter.font()
        font.setPointSize(10)
        painter.setFont(font)

        unit = self._draw_axis_labels(painter, axis_y, t_left, t_right)
        if self._axis_time and self._period_s > 0:
            self._set_axis_caption(f'time ({unit})   (U: periods)')
            return
        self._set_axis_caption(f'periods ({self._per_text()})   (U: time)'
                               if self._period_s > 0 else 'periods')
        painter.setPen(self.tick_pen)               # a tick at every period, labelled or not
        for t in range(major_left, major_right + 1):
            if self.startTm <= t <= self.finishTm:
                x = self.time_to_x(float(t))
                painter.drawLine(QPointF(x, axis_y), QPointF(x, axis_y + 6))

    def draw_cursor(self, painter: QPainter):
        if self._cursor_t is None:
            return
        x = self.time_to_x(self._cursor_t)
        if x < self.waveform_left_x() or x > self.waveform_right_x():
            return
        y_top    = float(self.top_margin - self.y_offset())
        y_bottom = float(self.height() - self.hbar.height())
        painter.save()
        painter.setPen(self.cursor_pen)
        painter.drawLine(QPointF(x, y_top), QPointF(x, y_bottom))
        painter.restore()
        self._draw_cursor_readout(painter)

    def _draw_cursor_readout(self, painter: QPainter):
        """Cursor time readout -- top-right of the plot area (live), mirroring
        AnalogSubplotWidget's. Pinned to the viewport top (not the scrollable
        row content) so it stays visible regardless of vertical scroll. When
        exactly one wave is selected, its value at the cursor time is shown
        on a second line."""
        if self._cursor_t is None:
            return
        t_lbl = f'T: {self._fmt_time(self._cursor_t)}'

        v_lbl: str | None = None
        if len(self._selection.selected) == 1:
            wave = next(iter(self._selection.selected))
            val = self._value_at_time(wave, self._cursor_t)
            if val is not None:
                v_lbl = f'{wave.label_text}: {val}'

        painter.save()
        font = QFont()
        font.setPointSize(9)
        painter.setFont(font)
        fm = QFontMetrics(font)
        t_lw  = fm.horizontalAdvance(t_lbl)
        t_lh  = fm.height()
        v_lw  = fm.horizontalAdvance(v_lbl) if v_lbl is not None else 0
        box_w = max(t_lw, v_lw)
        box_h = t_lh * (2 if v_lbl is not None else 1)
        plot_r = self.waveform_right_x()
        plot_t = 4.0
        painter.fillRect(
            QRectF(plot_r - 4 - box_w - 2, plot_t, box_w + 4, box_h + 2),
            QColor(17, 22, 28, 220),
        )
        painter.setPen(self.cursor_pen)
        painter.drawText(QPointF(plot_r - 4 - t_lw, plot_t + t_lh - fm.descent()), t_lbl)
        if v_lbl is not None:
            painter.setPen(self.wave_pen)
            painter.drawText(
                QPointF(plot_r - 4 - v_lw, plot_t + 2 * t_lh - fm.descent()), v_lbl
            )
        painter.restore()

    def draw_markers(self, painter: QPainter):
        if not self._markers:
            return
        y_top    = float(self.top_margin - self.y_offset())
        y_bottom = float(self.height() - self.hbar.height())
        font = painter.font()
        font.setPointSize(10)
        painter.setFont(font)
        fm = painter.fontMetrics()
        lh = fm.height()

        for idx, t in enumerate(self._markers):
            x = self.time_to_x(t)
            if x < self.waveform_left_x() or x > self.waveform_right_x():
                continue
            painter.save()
            painter.setPen(self.marker_pen)
            painter.drawLine(QPointF(x, y_top), QPointF(x, y_bottom))

            label = f"M{idx}: {self._fmt_time(t)}"
            row_val = self._marker_row_vals[idx] if idx < len(self._marker_row_vals) else None
            if row_val is not None:
                label += f"  [{row_val}]"
            lw = fm.horizontalAdvance(label)
            label_y = y_top + lh * (idx + 1)
            painter.fillRect(QRectF(x + 3, label_y - lh, lw + 6, lh + 2), QColor(17, 22, 28, 220))
            painter.drawText(QPointF(x + 6, label_y - fm.descent()), label)
            painter.restore()

        m0 = self._markers[0]
        parts = [f"M0: {self._fmt_time(m0)}"]
        for i in range(1, len(self._markers)):
            mi = self._markers[i]
            parts.append(f"M{i}: {self._fmt_time(mi)}")
            parts.append(f"M0→M{i}: {self._fmt_time(mi - m0)}")
        info_line = "   ".join(parts)
        lw = fm.horizontalAdvance(info_line)
        info_x = self.waveform_left_x() + 4
        info_y = y_bottom - 4
        painter.save()
        painter.fillRect(QRectF(info_x - 2, info_y - lh, lw + 4, lh + 2), QColor(17, 22, 28, 220))
        painter.setPen(self.marker_pen)
        painter.drawText(QPointF(info_x, info_y - fm.descent()), info_line)
        painter.restore()

    def draw_measurement(self, painter: QPainter):
        if self._meas_t1 is None:
            return
        y_top    = float(self.top_margin - self.y_offset())
        y_bottom = float(self.height() - self.hbar.height())
        bracket_y = y_top + 14

        x1 = self.time_to_x(self._meas_t1)
        painter.save()
        painter.setPen(self.measure_pen)
        if self.waveform_left_x() <= x1 <= self.waveform_right_x():
            painter.drawLine(QPointF(x1, y_top), QPointF(x1, y_bottom))

        if self._meas_t2 is None:
            painter.restore()
            return

        x2 = self.time_to_x(self._meas_t2)
        if self.waveform_left_x() <= x2 <= self.waveform_right_x():
            painter.drawLine(QPointF(x2, y_top), QPointF(x2, y_bottom))

        xl, xr = (x1, x2) if x1 <= x2 else (x2, x1)
        xl = max(xl, float(self.waveform_left_x()))
        xr = min(xr, float(self.waveform_right_x()))
        if xr > xl:
            painter.drawLine(QPointF(xl, bracket_y), QPointF(xr, bracket_y))
            painter.drawLine(QPointF(xl, bracket_y - 5), QPointF(xl, bracket_y + 5))
            painter.drawLine(QPointF(xr, bracket_y - 5), QPointF(xr, bracket_y + 5))

        font = painter.font()
        font.setPointSize(10)
        painter.setFont(font)
        fm = painter.fontMetrics()
        label = self._fmt_measurement(self._meas_t1, self._meas_t2)
        lw = fm.horizontalAdvance(label)
        lx = (xl + xr) / 2.0 - lw / 2.0 if xr > xl else xl
        ly = bracket_y + fm.height() + 2
        painter.fillRect(QRectF(lx - 3, ly - fm.height(), lw + 6, fm.height() + 2), QColor(17, 22, 28, 220))
        painter.drawText(QPointF(lx, ly - fm.descent()), label)
        painter.restore()


# ---------------------------------------------------------------------------
# Analog subplot with cursor overlay
# ---------------------------------------------------------------------------

class ViewAnalogSubplotWidget(AnalogSubplotWidget):

    cursor_moved    = Signal(object)   # emits float (seconds) or None
    expand_requested = Signal(object)  # emits self
    hide_self_requested = Signal()     # Shift+double-click in label panel

    geometry_changed = Signal()        # resized: its plot edges moved

    def __init__(self, waves: list[AnalogWaveRow], parent=None, per_s: float = 0.0):
        super().__init__(waves, parent, per_s=per_s)
        self._cursor_time_s: float | None = None

    def set_plot_left(self, px: int):
        """Put the plot's left edge at px (no 25 % cap), so it lines up with
        the digital rows' plot edge above it."""
        px = max(40, int(px))
        if px != self._label_panel_w:
            self._label_panel_w = px
            self.update()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.geometry_changed.emit()

    def set_cursor_time(self, t_s):
        self._cursor_time_s = t_s
        self.update()

    def mouseMoveEvent(self, event):
        super().mouseMoveEvent(event)
        px = float(event.position().x())
        if px >= self._label_panel_w:
            t_s = self._px_to_data_x(px)
            self._cursor_time_s = t_s
            self.cursor_moved.emit(t_s)
        else:
            if self._cursor_time_s is not None:
                self._cursor_time_s = None
                self.cursor_moved.emit(None)
        self.update()

    def wheelEvent(self, event: QWheelEvent):
        mods = event.modifiers()
        if (mods & Qt.ControlModifier) and (mods & Qt.AltModifier):
            event.accept()
            angle = event.angleDelta().y()
            if angle == 0:
                angle = event.angleDelta().x()
            if angle == 0:
                return
            factor = 0.8 if angle > 0 else 1.25
            plot_b = self.height() - _ASP_BOT_M
            plot_h = plot_b - _ASP_TOP_M
            if plot_h <= 0:
                return
            self._push_view()
            cursor_py = float(event.position().y())
            frac_y = max(0.0, min(1.0, (plot_b - cursor_py) / plot_h))
            v_cursor = self.view_y_lo + frac_y * (self.view_y_hi - self.view_y_lo)
            new_y_h = (self.view_y_hi - self.view_y_lo) * factor
            self.view_y_lo = v_cursor - frac_y * new_y_h
            self.view_y_hi = v_cursor + (1.0 - frac_y) * new_y_h
            self.update()
            return
        super().wheelEvent(event)

    def mouseDoubleClickEvent(self, event):
        # The second press of a double-click sets _label_press_idx, but the
        # subsequent release may not arrive (layout changes after expand/hide).
        # Clear it here so a stale index can't trigger a cross-drag later.
        self._label_press_idx = None
        in_label = float(event.position().x()) < self._label_panel_w
        if in_label and bool(event.modifiers() & Qt.ShiftModifier):
            self.hide_self_requested.emit()
        elif self.current_action_key is None and not self._in_measurement_mode:
            # double-click anywhere: this subplot fills the window / back
            self.expand_requested.emit(self)
            event.accept()
            return
        super().mouseDoubleClickEvent(event)

    def leaveEvent(self, event):
        if self._cursor_time_s is not None:
            self._cursor_time_s = None
            self.cursor_moved.emit(None)
            self.update()
        super().leaveEvent(event)

    def paintEvent(self, event):
        super().paintEvent(event)
        if self._cursor_time_s is None:
            return
        x_lo = self.view_x_lo
        x_hi = self.view_x_hi
        if x_hi <= x_lo:
            return
        plot_l = self._label_panel_w
        plot_r = self.width() - _ASP_RIGHT_M
        plot_t = _ASP_TOP_M
        plot_b = self.height() - _ASP_BOT_M
        plot_w = plot_r - plot_l
        px = plot_l + (self._cursor_time_s - x_lo) / (x_hi - x_lo) * plot_w
        if plot_l <= px <= plot_r:
            painter = QPainter(self)
            painter.setPen(QPen(QColor("#ffd166"), 1, Qt.DashLine))
            painter.drawLine(QPointF(px, float(plot_t)), QPointF(px, float(plot_b)))
            painter.end()


# ---------------------------------------------------------------------------
# Main window
# ---------------------------------------------------------------------------

_MIN_W, _MIN_H = 640, 480        # smallest window size ever used (designer 2026-12-05)
_DEFAULT_W, _DEFAULT_H = 1280, 960


def _geom_log(settings: QSettings, event: str, detail: str) -> None:
    """Append one line to wave_view_geometry.log, beside the QSettings file.

    Added 2026-12-05 after the window reopened at 200 x 100 px with no record of
    which step shrank it: every restore, screen clamp and save is logged with the
    time, host and the screen Qt reported, so the next time is traceable."""
    import datetime
    import socket
    try:
        log = Path(settings.fileName()).parent / 'wave_view_geometry.log'
        log.parent.mkdir(parents=True, exist_ok=True)
        stamp = datetime.datetime.now().isoformat(timespec='seconds')
        with log.open('a') as fh:
            fh.write(f'{stamp} {socket.gethostname()} pid={os.getpid()} {event}: {detail}\n')
    except Exception:
        pass


def _rect_str(r) -> str:
    return f'x={r.x()} y={r.y()} w={r.width()} h={r.height()}'


class MainWindow(QMainWindow):
    def __init__(self, base_name: str | None = None, sim_path: Path | None = None,
                 focus_title: str = "NgSpice Sim UI", source=None):
        """source: a VCD opened on its own (vcd_open.VcdSource, command wv): its signals can be added from a
        list, File -> Open opens another file, and nothing of the Sim UI or its folders is used."""
        super().__init__()
        self.base_name = base_name or "waveforms"
        self._source = source
        self.setWindowTitle(source.title if source else "Waveform Viewer")
        self._focus_title = focus_title

        self._settings = QSettings('verilogParse', 'wave_view')
        geom = self._settings.value('main/geometry')
        if geom:
            self.restoreGeometry(geom)
            _geom_log(self._settings, 'restore', _rect_str(self.geometry()))
            if self.width() < _MIN_W or self.height() < _MIN_H:
                _geom_log(self._settings, 'restore-too-small',
                          f'{self.width()} x {self.height()} < {_MIN_W} x {_MIN_H}; '
                          f'using {_DEFAULT_W} x {_DEFAULT_H}')
                self.resize(_DEFAULT_W, _DEFAULT_H)
        else:
            self.resize(_DEFAULT_W, _DEFAULT_H)
            _geom_log(self._settings, 'default', f'{_DEFAULT_W} x {_DEFAULT_H} (no saved geometry)')

        # Screen-clamping (see showEvent below) must happen after the window
        # is actually shown, not here.
        self._screen_clamped = False

        self.viewer = WaveformCanvas()

        # (container, header_label_or_None, subplot) triples, top-to-bottom order.
        # self.analog_subplots (below) is a read-only view derived from this.
        self._analog_rows: list[tuple[QWidget, QLabel | None, ViewAnalogSubplotWidget]] = []
        self._hidden_subplot_labels: set[str] = set()
        self._per_subplot_height = 250

        # subplot drag-to-reorder state
        self._subplot_drag_src:    int | None = None
        self._subplot_drag_dst:    int | None = None
        self._subplot_drag_active: bool = False
        self._subplot_drag_lbl:    QLabel | None = None

        self._expanded_subplot: ViewAnalogSubplotWidget | None = None
        self._full_pane = None          # the pane filling the window (viewer or a subplot)
        self._analog_scroll = None
        self._saved_splitter_sizes: list[int] = []

        self._analog_per_s: float = 0.0
        self._x_syncing = False
        analog_groups: list = []
        digital_rows: list = []
        try:
            dat_yml = Path(_glbls.data_dir) / 'dat_files.yml'
            period_s, finish_s, digital_rows, analog_groups = load_dat_files(
                str(dat_yml), _glbls.data_dir
            )
            self.viewer.load_from_dat_rows(digital_rows, period_s, finish_s)
            self._analog_per_s = period_s
        except Exception:
            pass
        # The specs' AnalogBuses graphs are not opened at startup: they took most of the
        # window and hid the digital rows (designer, 2026-11-24). Waves -> Show Analog
        # Graphs opens them when wanted.
        self._spec_analog_groups = analog_groups

        self._build_menu()
        self._setup_stale_check()

        central = QWidget()
        outer = QVBoxLayout(central)
        outer.setContentsMargins(8, 8, 8, 8)
        outer.setSpacing(6)

        # Help summary: text in wave_view_help.yml; hidden until Help -> Summary or F2
        # (designer, 2026-11-24: it took a sixth of the window on every run).
        with open(Path(__file__).resolve().parent / 'wave_view_help.yml') as fh:
            _keys = yaml.safe_load(fh)
        _help = _keys['summary']
        if source is not None:               # opened on its own: no Sim UI to focus, no specs file
            _help = _keys['standalone'] + [[head, text.replace(_keys['sim_ui_only'], '')] for head, text in _help
                                           if head not in _keys['not_standalone']]
        help_label = QLabel("\n".join(f"{head} — {text}" for head, text in _help))
        help_label.setVisible(False)
        self._help_label = help_label
        help_label.setWordWrap(True)
        help_label.setStyleSheet(
            "color:#d7e3f4; background:#1b2430; padding:8px; border:1px solid #344454;"
        )
        font = QFont()
        font.setPointSize(10)
        help_label.setFont(font)

        # Pane divider: an 8 px light-grey bar under a 4 px near-black gap (12 px to grab), so it stands
        # apart from the scrollbar above it (designer 2026-11-30: the 5 px #344454 bar was almost invisible).
        # (Qt adds the 4 px border to the handle width: setHandleWidth(8) -> 4 px gap + 8 px bar, measured offscreen)
        self._splitter_handle_px = 8
        self._splitter_handle_style = (
            "QSplitter::handle:vertical { background: #8a9bb0; border-top: 4px solid #11161c;"
            " height: 8px; }"
            "QSplitter::handle:vertical:hover { background: #c4d2e2; }"
        )

        self._per_subplot_height = 300 if len(analog_groups) == 1 else 250

        top_splitter = QSplitter(Qt.Vertical)
        top_splitter.setChildrenCollapsible(False)
        top_splitter.setStyleSheet(self._splitter_handle_style)
        top_splitter.setHandleWidth(self._splitter_handle_px)
        top_splitter.addWidget(self.viewer)
        self._top_splitter = top_splitter

        self.analog_splitter: QSplitter | None = None
        top_splitter.setSizes([500])

        outer.addWidget(help_label)
        outer.addWidget(top_splitter, 1)
        self.setCentralWidget(central)

        self.analog_subplot = self.analog_subplots[0] if self.analog_subplots else None

        self.viewer.cursor_moved.connect(self._on_digital_cursor_moved)
        self.viewer.view_changed.connect(self._sync_analog_from_digital)
        self.viewer.expand_requested.connect(lambda: self._on_expand_requested(self.viewer))
        self.viewer.analog_requested.connect(self._on_analog_requested)
        self.viewer.fft_requested.connect(self._on_fft_requested)
        self.viewer.measurement_updated.connect(self._on_digital_measurement_updated)
        self.viewer.measurement_mode_changed.connect(self._on_digital_measurement_mode_changed)
        # Analog subplot signals (cursor/expand/hide/copy) are wired inside
        # _add_analog_subplot() itself, at construction time.

        if sim_path is not None:
            try:
                self.viewer.load_sim_yaml(sim_path)
            except Exception as exc:
                QMessageBox.warning(self, "Simulation YAML load failed", str(exc))
        elif source is not None:
            self.statusBar().showMessage(source.note)
            if not digital_rows:          # no signals of the bench itself: choose some
                self.viewer.waves, self.viewer._preserved_nonclock_waves = [], []
                self.viewer._rebuild_label_widgets()
                QTimer.singleShot(0, self._on_add_signals)
        else:
            try:
                self.viewer.load_base_yaml_for_name(self.base_name)
            except Exception as exc:
                QMessageBox.warning(self, "YAML load failed", str(exc))

    @property
    def analog_subplots(self) -> list[ViewAnalogSubplotWidget]:
        return [sp for _, _, sp in self._analog_rows]

    def _sampling(self) -> dict | None:
        """dat_files.yml's sampling: when vcd_to_dat_files samples bus curves (the active
        clock edge - 0.05*PER), or None (no clock in the specs)."""
        try:
            import yaml
            with open(Path(_glbls.data_dir) / 'dat_files.yml') as fh:
                sampling = (yaml.safe_load(fh) or {}).get('sampling')
            if sampling:       # YAML reads a number without a decimal point, 9e-10, as text
                sampling['times_s'] = [float(t) for t in sampling['times_s']]
            return sampling
        except Exception:
            return None

    def _ensure_analog_pane(self) -> None:
        """Create the analog pane (under the digital rows) the first time a subplot is needed:
        at startup for specs AnalogBuses, or later from a bus row's "Show as analog curve"."""
        if self.analog_splitter is not None:
            return
        self.analog_splitter = QSplitter(Qt.Vertical)
        self.analog_splitter.setChildrenCollapsible(False)
        self.analog_splitter.setStyleSheet(self._splitter_handle_style)
        self.analog_splitter.setHandleWidth(self._splitter_handle_px)

        analog_wrapper = QWidget()
        analog_wrapper.setStyleSheet("background: #11161c;")
        _wl = QVBoxLayout(analog_wrapper)
        _wl.setContentsMargins(0, 0, 0, 0)
        _wl.setSpacing(0)
        _wl.addWidget(self.analog_splitter, 1)   # the subplots take the pane's spare height,
        _wl.addStretch(0)                         # not the spacer (designer 2026-11-30)
        self._analog_wrapper_layout = _wl

        analog_scroll = QScrollArea()
        analog_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        analog_scroll.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        analog_scroll.setWidgetResizable(True)
        analog_scroll.setWidget(analog_wrapper)
        analog_scroll.setStyleSheet("QScrollArea { border: none; }")
        self._top_splitter.addWidget(analog_scroll)
        self._analog_scroll = analog_scroll

    def _fit_analog_height(self, n: int) -> None:
        """n subplots get at least _per_subplot_height each (the analog pane scrolls below that) and share
        any spare height of the analog pane, so dragging the divider up enlarges the analog plots only
        (designer 2026-11-30; was a fixed n * _per_subplot_height with a spacer under it)."""
        self.analog_splitter.setMinimumHeight(max(1, n) * self._per_subplot_height)
        self.analog_splitter.setMaximumHeight(16777215)

    def _show_spec_analog_graphs(self) -> None:
        """Waves -> Show Analog Graphs: open the specs' AnalogBuses graphs (once)."""
        groups, self._spec_analog_groups = self._spec_analog_groups, []
        self._show_analog_action.setEnabled(False)
        if not groups:
            return
        first = self.analog_splitter is None
        self._ensure_analog_pane()
        for i, group in enumerate(groups):
            label = ", ".join(w.label_text for w in group)[:40] or f"Analog {i + 1}"
            self._add_analog_subplot(group, label=label)
        n = len(self._analog_rows)
        self.analog_splitter.setSizes([self._per_subplot_height] * n)
        self._fit_analog_height(n)
        if first:
            self._top_splitter.setSizes([500, n * self._per_subplot_height])
        self.analog_subplot = self.analog_subplots[0]
        self._sync_analog_from_digital()

    def _on_analog_requested(self, wave, signed: bool, sampled: bool = True) -> None:
        """A bus row's right-click "Show as analog curve": its value as a curve in a new subplot."""
        per_s = getattr(self.viewer, '_period_s', 0.0) or self._analog_per_s
        if not per_s:
            self.statusBar().showMessage("No simulation loaded: nothing to draw", 5000)
            return
        self._analog_per_s = self._analog_per_s or per_s
        kind = 'signed' if signed else 'unsigned'
        sampling = self._sampling() if sampled else None
        if sampling:
            kind += f", before {sampling['clock']} {sampling['edge']}"
        elif sampled:
            kind += ", every change: no clock in the specs"
        else:
            kind += ", every change"
        # The designer just asked for this curve: the label column shows only the parent
        # circuit and the node (TST_COEFF_MLTPLY.O), no title line (designer, 2026-11-24).
        name = '.'.join(wave.label_text.split('.')[-2:])
        nbits = wave.nbits
        if signed:
            pad = tie_padding_bits(wave.label_text)
            if 0 < pad < nbits:
                nbits -= pad
                self.statusBar().showMessage(
                    f"{name}: top {pad} bits are tie-low padding (Z): sign bit is bit {nbits - 1}", 8000)
        pipeline = _BusSamplesPipeline(wave.segments, nbits, per_s, self.viewer.finishTm,
                                       signed, sampling)
        first = self.analog_splitter is None
        self._ensure_analog_pane()
        self._add_analog_subplot([AnalogWaveRow(name, pipeline)], label=None)
        n = len(self._analog_rows)
        self._fit_analog_height(n)
        if first:
            self._top_splitter.setSizes([500, n * self._per_subplot_height])
        self._sync_analog_from_digital()
        self.statusBar().showMessage(f"{name} drawn as an analog curve ({kind})", 8000)

    @staticmethod
    def _fft_partner(name: str, names: list[str]) -> str | None:
        """The likely imaginary part of a bus: DATA_6 -> DATA_7, X3R -> X3Q; None if absent."""
        m = re.match(r'^(.*?)(\d+)$', name)
        cands = [f'{m.group(1)}{int(m.group(2)) + 1}'] if m else []
        if name.endswith('R'):
            cands.append(name[:-1] + 'Q')
        return next((c for c in cands if c in names), None)

    def _setup_stale_check(self) -> None:
        """A red status-bar warning while the shown data may not be the latest run's
        (stale_data_reason), checked now and every 5 s; a dialog the first time each reason appears."""
        try:
            self._loaded_catalog_ns = (Path(_glbls.data_dir) / 'catalog.json').stat().st_mtime_ns
        except OSError:
            self._loaded_catalog_ns = None
        self._stale_label = QLabel('')
        self._stale_label.setStyleSheet('color:#ffffff; background:#b00020; padding:2px 6px;')
        self._stale_label.setWordWrap(True)
        self._stale_label.setVisible(False)
        self.statusBar().addPermanentWidget(self._stale_label, 1)
        self._stale_shown = None
        self._stale_timer = QTimer(self)
        self._stale_timer.timeout.connect(self._check_stale)
        self._stale_timer.start(5000)
        QTimer.singleShot(0, self._check_stale)

    def _check_stale(self) -> str | None:
        reason = stale_data_reason(_glbls.data_dir, self._loaded_catalog_ns)
        self._stale_label.setText(reason or '')
        self._stale_label.setVisible(bool(reason))
        if reason and reason != self._stale_shown:
            self._stale_shown = reason
            QMessageBox.warning(self, 'Waveforms may be out of date', reason)
        elif not reason:
            self._stale_shown = None
        return reason

    def _on_fft_requested(self, wave) -> None:
        """"FFT..." (a bus's right-click menu, on its name or waveform, or Waves -> FFT...,
        wave None): the frequency response of a recorded impulse response, from the impulse
        onward (wave_fft.py; SimLib docs/Bench_FFT.md)."""
        import wave_fft as WF
        from PySide6.QtWidgets import QDialog
        from vcd_to_dat_files import sample_bus
        reason = stale_data_reason(_glbls.data_dir, getattr(self, '_loaded_catalog_ns', None))
        if reason and QMessageBox.warning(
                self, 'FFT of out-of-date waveforms?', reason + '\n\nPlot the FFT anyway?',
                QMessageBox.Yes | QMessageBox.Cancel, QMessageBox.Cancel) != QMessageBox.Yes:
            return
        per_s = getattr(self.viewer, '_period_s', 0.0)
        sampling = self._sampling()
        if not per_s or not sampling:
            self.statusBar().showMessage("FFT needs a simulation whose specs have a clock", 8000)
            return
        short = lambda w: w.label_text.split('.')[-1]
        buses = [w for w in self.viewer.waves if isinstance(w, DigitalWaveRow) and w.nbits > 1]
        if not buses:
            self.statusBar().showMessage("FFT: no bus (multi-bit signal) is shown", 8000)
            return
        names = [short(w) for w in buses]
        specs_path = WF.specs_path_from_catalog(_glbls.data_dir)
        prefs = WF.load_prefs(specs_path)    # the entries last plotted for this bench
        if wave is None:                 # Waves -> FFT...: the last one, else the first with a likely partner
            wave = (next((w for w in buses if short(w) == prefs.get('real')), None)
                    or next((w for w in buses if self._fft_partner(short(w), names)), buses[0]))
        impulse = None
        if specs_path is not None:
            try:
                impulse = WF.find_impulse(yaml.safe_load(specs_path.read_text()) or {})
            except (OSError, yaml.YAMLError):
                impulse = None
        times = sampling['times_s']
        dlg = WF.FftDialog(self, [(short(w), w.nbits) for w in buses], short(wave),
                           self._fft_partner, impulse, specs_path, len(times), prefs)
        if dlg.exec() != QDialog.Accepted:
            return
        vals = dlg.values()
        if vals is None:
            self.statusBar().showMessage("FFT: the amplitude or a Y limit is not a number, "
                                         "or Y min is not below Y max", 8000)
            return
        not_kept = WF.save_prefs(specs_path, dlg.prefs())
        real_name, imag_name, offset, amp, ylim, title = vals
        wave = next(w for w in buses if short(w) == real_name)

        def seq(w):
            nb, pad = w.nbits, tie_padding_bits(w.label_text)
            if 0 < pad < nb:
                nb -= pad
            raw = sample_bus([(g.start * per_s, g.value) for g in w.segments], times)
            return _np.array(WF.signed_samples(raw, nb))

        first = offset + WF.LINE_AFTER_PERIOD
        h = seq(wave)[first:]
        name = short(wave)
        if imag_name:
            h = h + 1j * seq(next(w for w in buses if short(w) == imag_name))[first:]
            name += f' + j{imag_name}'
        if len(h) < 2:
            self.statusBar().showMessage(f"FFT: no samples after period {offset}", 8000)
            return
        info = (f"Offset: period {offset}; sample 0 taken at {times[first] / per_s:.2f} PER "
                f"(before {sampling['clock']} {sampling['edge']}); divided by {amp:g}.")
        win = WF.FftWindow(self, title, h / amp, info, ylim)
        win.show()
        self.statusBar().showMessage(f"FFT of {name}: {len(h)} samples from period {first}"
                                     + (f"; the entries were not saved: {not_kept}" if not_kept else ''), 8000)

    def _add_analog_subplot(self, waves, label: str | None = None) -> ViewAnalogSubplotWidget:
        """Build a (container, header, subplot) row, wire its signals, and add
        it to self.analog_splitter. Used both at startup and by "copy N
        selected signals to new subplot"."""
        container = QWidget()
        container.setStyleSheet("background: #11161c;")
        cvbox = QVBoxLayout(container)
        cvbox.setContentsMargins(0, 0, 0, 0)
        cvbox.setSpacing(0)

        lbl: QLabel | None = None
        if label:
            lbl = QLabel(label)
            lbl.setFont(QFont("monospace", 10))
            lbl.setStyleSheet("color: #9fb3c8; background: #11161c; padding: 2px 6px;")
            lbl.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
            lbl.setCursor(Qt.OpenHandCursor)
            lbl.installEventFilter(self)
            cvbox.addWidget(lbl)

        sp = ViewAnalogSubplotWidget(waves, per_s=self._analog_per_s)
        sp.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        sp.setMinimumHeight(120)
        cvbox.addWidget(sp, 1)

        sp.x_ticks_fn = self._analog_x_ticks
        sp.cursor_moved.connect(self._on_analog_cursor_moved)
        # one time axis for every pane (designer 2026-11-20)
        sp.x_range_changed.connect(lambda lo, hi, _sp=sp: self._on_analog_x_range(_sp, lo, hi))
        sp.geometry_changed.connect(self._sync_analog_from_digital)
        sp.label_width_changed.connect(lambda w, _sp=sp: self._on_analog_label_width(_sp, w))
        sp.expand_requested.connect(self._on_expand_requested)
        sp.copy_selected_rq.connect(self._on_copy_selected_rq)

        row = (container, lbl, sp)
        sp.hide_self_requested.connect(lambda _row=row: self._on_hide_subplot_requested(_row))
        # right-click "Delete this graph" (was never connected here; designer 2026-11-20)
        sp.delete_self_rq.connect(lambda _row=row: self._remove_analog_row(_row))

        self.analog_splitter.addWidget(container)
        self._analog_rows.append(row)

        if label and label in self._hidden_subplot_labels:
            container.setVisible(False)

        return sp

    def showEvent(self, event):
        super().showEvent(event)
        if not self._screen_clamped:
            self._screen_clamped = True
            QTimer.singleShot(100, self._clamp_to_screen)

    def _clamp_to_screen(self):
        """Clamp geometry to the current screen's available area -- a
        restored geometry from a previous session/monitor setup can
        otherwise reopen partly or fully off-screen.

        Must run after the window is actually shown AND after the window
        manager has finished reparenting/framing it, not right after
        restoreGeometry() in __init__ or even synchronously in showEvent:
        confirmed live (not just assumed) that on this X11 setup, position
        can still shift *after* showEvent and after qWaitForWindowActive()
        returns -- WM frame reconciliation is asynchronous here. Deferred
        via a short singleShot from showEvent (called once) rather than
        run inline, so it executes after that settles.
        """
        screen = self.screen() or QApplication.primaryScreen()
        if screen is None:
            return
        avail = screen.availableGeometry()
        scr = (f'screen {screen.name()} available {_rect_str(avail)} '
               f'ratio {screen.devicePixelRatio()}')
        if avail.width() < _MIN_W or avail.height() < _MIN_H:
            # A screen this small is not believable (a monitor reconnecting, a remote
            # session starting): don't shrink the window to it.
            _geom_log(self._settings, 'clamp-skipped', f'window {_rect_str(self.geometry())}; {scr}')
            return
        new_w = min(self.width(), avail.width())
        new_h = min(self.height(), avail.height())
        if (new_w, new_h) != (self.width(), self.height()):
            _geom_log(self._settings, 'clamp-resize',
                      f'{self.width()} x {self.height()} -> {new_w} x {new_h}; {scr}')
            self.resize(new_w, new_h)
        x = min(max(self.x(), avail.x()), avail.x() + avail.width() - new_w)
        y = min(max(self.y(), avail.y()), avail.y() + avail.height() - new_h)
        self.move(x, y)

    def closeEvent(self, event):
        _geom_log(self._settings, 'save-close', _rect_str(self.geometry()))
        self._settings.setValue('main/geometry', self.saveGeometry())
        super().closeEvent(event)

    def _on_digital_cursor_moved(self, t_s):
        for sp in self.analog_subplots:
            sp.set_cursor_time(t_s)

    def _on_analog_cursor_moved(self, t_s):
        self.viewer.set_cursor_from_time_s(t_s)

    # ------------------------------------------------------------------
    # One time axis: the digital rows and every analog subplot always show
    # the same time window, with plot edges in the same screen columns, so a
    # time sits at the same x in every pane. The digital canvas is the
    # reference: an analog pan/zoom is applied to it, and its view_changed
    # then re-aligns every analog subplot.

    def _x_offset(self, sp) -> int:
        """Screen x of sp's left edge minus the digital canvas's."""
        return (sp.mapToGlobal(QPoint(0, 0)).x()
                - self.viewer.mapToGlobal(QPoint(0, 0)).x())

    def _sync_analog_from_digital(self):
        v = self.viewer
        per = v._period_s
        if self._x_syncing or per <= 0 or not v._initial_range_applied:
            return
        self._x_syncing = True
        try:
            for sp in self.analog_subplots:
                if not sp._ready:
                    continue
                off = self._x_offset(sp)
                sp.set_plot_left(v.waveform_left_x() - off)
                pl, pr = sp._label_panel_w, sp.width() - _ASP_RIGHT_M
                lo = v.x_to_time(pl + off) * per
                hi = v.x_to_time(pr + off) * per
                if hi > lo and (lo, hi) != (sp.view_x_lo, sp.view_x_hi):
                    sp.set_x_range(lo, hi)
                sp.update()                 # the axis unit may have changed (U)
        finally:
            self._x_syncing = False

    def _analog_x_ticks(self, lo_s: float, hi_s: float):
        """The digital axis's ticks for an analog subplot, times in s; the unit follows the last label."""
        per = self.viewer._period_s
        if per <= 0:
            return None                     # its own real-time axis
        ticks, unit = self.viewer.axis_ticks(lo_s / per, hi_s / per)
        return [(t * per, f'{s} {unit}' if i == len(ticks) - 1 else s) for i, (t, s) in enumerate(ticks)]

    def _on_analog_x_range(self, sp, lo: float, hi: float):
        """A pan/zoom in analog subplot sp: move the digital rows to it."""
        v = self.viewer
        per = v._period_s
        pl, pr = sp._label_panel_w, sp.width() - _ASP_RIGHT_M
        if self._x_syncing or per <= 0 or hi <= lo or pr <= pl:
            return
        periods_per_px = (hi - lo) / per / (pr - pl)
        v.major_grid_px = 1.0 / periods_per_px
        v.left_time = lo / per - (pl + self._x_offset(sp) - v.waveform_left_x()) * periods_per_px
        v.clamp_left_time()
        v.update_scrollbars()
        v.refresh_label_layout()
        v.update()   # its paint emits view_changed -> every analog subplot follows

    def _on_analog_label_width(self, sp, w: int):
        """The label divider dragged in an analog subplot: move the digital
        plot edge to the same screen column (the rest follows)."""
        self.viewer.set_label_width(w + self._x_offset(sp))

    def _on_digital_measurement_updated(self, text: str):
        self.statusBar().showMessage(text)

    def _on_digital_measurement_mode_changed(self, enabled: bool):
        if enabled:
            self.statusBar().showMessage(
                "Measure mode ON — drag between two points to measure  ·  Shift+M or Esc to exit"
            )
        else:
            self.statusBar().clearMessage()

    def _activate_marker_mode(self):
        self.viewer.arm_marker()
        self.statusBar().showMessage(
            "Marker mode — click in the waveform to drop a marker  (Esc to cancel)", 5000
        )

    def _on_expand_requested(self, pane):
        """Double-click toggle (designer, 2026-11-20): pane -- the digital
        viewer or one analog subplot -- fills the whole plot area, every other
        pane hidden; a second double-click restores the layout. Like an
        expanded analog subplot in SimLib's ngspice viewer."""
        if self._analog_scroll is None:
            return                      # digital rows only: nothing to give way
        if self._full_pane is None:
            self._saved_splitter_sizes = self.analog_splitter.sizes()
            self._saved_top_sizes = self._top_splitter.sizes()
            self._full_pane = pane
            if pane is self.viewer:
                self._analog_scroll.setVisible(False)
            else:
                self.viewer.setVisible(False)
                self._expanded_subplot = pane
                for container, _, sp in self._analog_rows:
                    container.setVisible(sp is pane)
                # free the fixed height so the one subplot can fill the area
                self.analog_splitter.setMinimumHeight(0)
                self.analog_splitter.setMaximumHeight(16777215)
                self._analog_wrapper_layout.setStretch(0, 1)   # splitter takes the space,
                self._analog_wrapper_layout.setStretch(1, 0)   # not the spacer below it
                self._analog_scroll.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        else:
            self._full_pane = None
            self._expanded_subplot = None
            self.viewer.setVisible(True)
            self._analog_scroll.setVisible(True)
            self._analog_scroll.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
            for container, lbl, sp in self._analog_rows:
                label_text = lbl.text() if lbl is not None else ''
                container.setVisible(label_text not in self._hidden_subplot_labels)
            self._analog_wrapper_layout.setStretch(0, 1)
            self._analog_wrapper_layout.setStretch(1, 0)
            self._fit_analog_height(len(self._analog_rows))
            if self._saved_splitter_sizes:
                self.analog_splitter.setSizes(self._saved_splitter_sizes)
            if getattr(self, '_saved_top_sizes', None):
                self._top_splitter.setSizes(self._saved_top_sizes)
            # the panes may have moved: line the analog plots up with the digital rows again
            QTimer.singleShot(0, self._sync_analog_from_digital)

    def _remove_analog_row(self, row) -> None:
        """Delete one analog subplot (its right-click "Delete this graph"); the analog pane
        goes when the last one does."""
        if row not in self._analog_rows:
            return
        if self._full_pane is not None:
            self._on_expand_requested(self._full_pane)     # back to the normal layout first
        container, _, sp = row
        self._analog_rows.remove(row)
        container.setParent(None)
        container.deleteLater()
        n = len(self._analog_rows)
        if n:
            self._fit_analog_height(n)
        else:
            self._analog_scroll.setParent(None)
            self._analog_scroll.deleteLater()
            self._analog_scroll = None
            self.analog_splitter = None
            self._top_splitter.setSizes([500])
        self.analog_subplot = self.analog_subplots[0] if self.analog_subplots else None
        self.statusBar().showMessage("Deleted the graph", 5000)

    def _on_hide_subplot_requested(self, row):
        container, lbl, sp = row
        if sp is self._expanded_subplot:
            return
        label_text = lbl.text() if lbl is not None else ''
        container.setVisible(False)
        if label_text:
            self._hidden_subplot_labels.add(label_text)
        self.statusBar().showMessage(
            f"Hid subplot ({label_text}) — Waves > Show All Hidden Subplots to restore"
            if label_text else "Hid subplot — Waves > Show All Hidden Subplots to restore",
            6000,
        )

    def _show_all_hidden_subplots(self):
        self._hidden_subplot_labels.clear()
        if self._expanded_subplot is None:
            for container, _, _ in self._analog_rows:
                container.setVisible(True)
        self.statusBar().showMessage("All hidden subplots restored", 5000)

    def _on_copy_selected_rq(self, waves: list):
        """Create a new subplot containing copies of the selected waves (non-destructive)."""
        if not waves or self.analog_splitter is None:
            return
        src_sp = self.sender()
        ref_lo = ref_hi = None
        if src_sp is not None and getattr(src_sp, '_ready', False):
            ref_lo, ref_hi = src_sp.view_x_lo, src_sp.view_x_hi

        new_sp = self._add_analog_subplot(waves)
        self._fit_analog_height(len(self._analog_rows))

        if ref_lo is not None:
            from PySide6.QtCore import QTimer

            def _sync():
                new_sp.view_x_lo, new_sp.view_x_hi = ref_lo, ref_hi
                new_sp._clamp_view()
                new_sp.update()

            QTimer.singleShot(0, _sync)
        self.statusBar().showMessage(
            f"Copied {len(waves)} signal(s) to a new subplot", 5000
        )

    def open_yaml(self):
        base_dir = Path(sys.argv[0]).resolve().parent
        flnm, _ = QFileDialog.getOpenFileName(
            self, "Open", str(base_dir), "YAML Files (*.yml *.yaml)",
        )
        if not flnm:
            return
        try:
            self.viewer.load_base_yaml(Path(flnm))
            self.statusBar().showMessage(f"Loaded {flnm}", 5000)
        except Exception as exc:
            QMessageBox.critical(self, "Load failed", str(exc))

    def _focus_sim(self):
        """Raise/activate the Main Simulation window (run_sim_ui.py).

        This viewer runs as a separate OS process (see the __main__ shutdown
        comment below), so a plain Python callback can't reach the other
        process's window -- shell out to xdotool instead.

        Matched by window TITLE (self._focus_title, a fixed "NgSpice Sim UI"
        prefix; the per-symbol suffix, e.g. "— TST_CMPL12", is left
        unmatched on purpose so this works regardless of which symbol is
        loaded), not by PID: on this machine (GNOME/Mutter on X11) every
        window's _NET_WM_PID reports the mutter-x11-frames decoration
        helper's PID, not the actual owning process's, so PID-based
        xdotool/wmctrl matching can't distinguish between windows at all
        (confirmed directly: run_sim_ui.py's own window and xschem's both
        reported the same PID, that of /usr/libexec/mutter-x11-frames).
        """
        try:
            result = subprocess.run(
                ['xdotool', 'search', '--name', self._focus_title, 'windowactivate'],
                capture_output=True, text=True, timeout=2,
            )
            if result.returncode != 0:
                self.statusBar().showMessage(
                    f"Could not focus Main Simulation window "
                    f"(no window title matches {self._focus_title!r})", 4000)
        except FileNotFoundError:
            self.statusBar().showMessage(
                "xdotool not installed — cannot focus Main Simulation window", 4000)
        except Exception as exc:
            self.statusBar().showMessage(f"Focus failed: {exc}", 4000)

    def _on_add_signals(self) -> None:
        """Waves -> Add Signals... (a VCD opened on its own): adds the chosen signals, keeping the time shown."""
        from signal_picker import pick_signals
        v = self.viewer
        known = set(self._source.names)
        shown = [w.label_text for w in v.waves if not isinstance(w, _BitRow) and w.label_text in known]
        chosen = pick_signals(self, self._source.names, set(shown))
        if not chosen:
            return
        QApplication.setOverrideCursor(Qt.WaitCursor)
        try:
            missing = self._source.show(shown + chosen)
            period_s, finish_s, rows, _ = load_dat_files(
                str(Path(_glbls.data_dir) / 'dat_files.yml'), _glbls.data_dir)
            # the converted data was rewritten by this window itself, not by a newer run
            self._loaded_catalog_ns = (Path(_glbls.data_dir) / 'catalog.json').stat().st_mtime_ns
        except Exception as exc:
            QApplication.restoreOverrideCursor()
            QMessageBox.critical(self, "Signals not added", str(exc))
            return
        QApplication.restoreOverrideCursor()
        t0, span = v.left_time, v.visible_time_span()
        first = not shown
        v.load_from_dat_rows(rows, period_s, finish_s)
        v._undo_stack = UndoStack(v._snapshot, v._restore_snapshot)    # earlier steps name rows that are gone
        v._selection.clear()
        self._analog_per_s = period_s
        v.show_range(0.0, min(10.0, v.finishTm)) if first else v.show_range(t0, t0 + span)
        text = (f"No values recorded for: {', '.join(missing)}" if missing else f"Added {len(chosen)} signal(s)")
        self.statusBar().showMessage(text, 8000)

    def show_help(self, full: bool = False):
        base_dir = Path(__file__).resolve().parent
        doc_path = base_dir / "wave_view.md"
        if self._source is not None and not full:
            doc_path = self._source.guide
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
            "About Waveform Viewer",
            (
                "Waveform Viewer\n\n"
                "Read-only viewer for digital and analog simulation waveforms.\n\n"
                "See Help → Help for full documentation."
            ),
        )

    def _build_menu(self):
        file_menu = self.menuBar().addMenu("File")

        open_action = QAction("Open", self)
        open_action.setShortcut(QKeySequence("Ctrl+O"))
        open_action.triggered.connect(self._source.open_file if self._source else self.open_yaml)
        file_menu.addAction(open_action)

        file_menu.addSeparator()
        print_action = QAction("Print…\tCtrl+P", self)
        print_action.triggered.connect(self._print_to_printer)
        file_menu.addAction(print_action)
        QShortcut(QKeySequence("Ctrl+P"), self,
                  context=Qt.WindowShortcut).activated.connect(self._print_to_printer)

        save_action = QAction("Save As (PDF, PNG, JPG)…", self)
        save_action.setShortcut(QKeySequence("Ctrl+S"))
        save_action.triggered.connect(lambda: self._save_as())
        file_menu.addAction(save_action)

        file_menu.addSeparator()
        close_action = QAction("Close", self)
        close_action.setShortcut(QKeySequence("Ctrl+W"))
        close_action.triggered.connect(self.close)
        file_menu.addAction(close_action)

        zoom_menu = self.menuBar().addMenu("Zoom")

        zoom_menu.addSection("Digital")
        full_action = QAction("Full\tCtrl+F", self)
        full_action.triggered.connect(self.viewer.zoom_full)
        zoom_menu.addAction(full_action)
        QShortcut(QKeySequence("Ctrl+F"), self.viewer,
                  context=Qt.WidgetShortcut).activated.connect(self.viewer.zoom_full)

        pan_start_action = QAction("Pan to Start\tCtrl+0", self)
        pan_start_action.triggered.connect(self.viewer.pan_to_start)
        zoom_menu.addAction(pan_start_action)
        QShortcut(QKeySequence("Ctrl+0"), self.viewer,
                  context=Qt.WidgetShortcut).activated.connect(self.viewer.pan_to_start)

        digital_back_action = QAction("Back\tCtrl+B", self)
        digital_back_action.triggered.connect(self.viewer.zoom_back)
        zoom_menu.addAction(digital_back_action)
        QShortcut(QKeySequence("Ctrl+B"), self.viewer,
                  context=Qt.WidgetShortcut).activated.connect(self.viewer.zoom_back)

        digital_goto_action = QAction("Go to Time…\tCtrl+G", self)
        digital_goto_action.triggered.connect(self.viewer.goto_dialog)
        zoom_menu.addAction(digital_goto_action)
        QShortcut(QKeySequence("Ctrl+G"), self.viewer,
                  context=Qt.WidgetShortcut).activated.connect(self.viewer.goto_dialog)

        zoom_menu.addSection("Analog")
        analog_initial_action = QAction("Initial Span\tCtrl+F", self)
        analog_initial_action.triggered.connect(self._dispatch_analog_zoom_to_initial)
        zoom_menu.addAction(analog_initial_action)

        analog_back_action = QAction("Back\tCtrl+B", self)
        analog_back_action.triggered.connect(self._dispatch_analog_zoom_back)
        zoom_menu.addAction(analog_back_action)

        analog_normalize_action = QAction("Normalize (2 periods)\tCtrl+N", self)
        analog_normalize_action.triggered.connect(self._dispatch_analog_zoom_normalize)
        zoom_menu.addAction(analog_normalize_action)

        analog_goto_action = QAction("Go to Time…\tCtrl+G", self)
        analog_goto_action.triggered.connect(self._dispatch_analog_goto_time)
        zoom_menu.addAction(analog_goto_action)

        waves_menu = self.menuBar().addMenu("Waves")

        if self._source is not None:
            add_action = QAction("Add Signals…", self)
            add_action.setShortcut(QKeySequence("Ctrl+L"))
            add_action.triggered.connect(self._on_add_signals)
            waves_menu.addAction(add_action)
            waves_menu.addSeparator()

        n_spec = len(getattr(self, '_spec_analog_groups', []) or [])
        self._show_analog_action = QAction(f"Show Analog Graphs ({n_spec})", self)
        self._show_analog_action.setEnabled(n_spec > 0)
        self._show_analog_action.setToolTip(
            "Open the analog graphs listed under AnalogBuses in the specs file")
        self._show_analog_action.triggered.connect(self._show_spec_analog_graphs)
        waves_menu.addAction(self._show_analog_action)
        fft_action = QAction("FFT…", self)
        fft_action.setToolTip("Frequency response of a bus's recorded impulse response "
                              "(also: right-click a bus name or waveform)")
        fft_action.triggered.connect(lambda: self._on_fft_requested(None))
        waves_menu.addAction(fft_action)
        waves_menu.addSeparator()

        add_marker_action = QAction("Add Marker  (press M, then click)", self)
        add_marker_action.triggered.connect(self._activate_marker_mode)
        waves_menu.addAction(add_marker_action)

        del_marker_action = QAction("Delete Last Marker\tCtrl+M", self)
        del_marker_action.triggered.connect(self.viewer.delete_last_marker)
        waves_menu.addAction(del_marker_action)
        QShortcut(QKeySequence("Ctrl+M"), self,
                  context=Qt.WindowShortcut).activated.connect(self.viewer.delete_last_marker)

        waves_menu.addSeparator()
        toggle_meas_action = QAction("Toggle Measure Mode\tShift+M", self)
        toggle_meas_action.triggered.connect(self.viewer.toggle_measurement_mode)
        waves_menu.addAction(toggle_meas_action)
        QShortcut(QKeySequence("Shift+M"), self,
                  context=Qt.WindowShortcut).activated.connect(self.viewer.toggle_measurement_mode)

        waves_menu.addSeparator()
        if self._source is None:             # a file opened on its own has no Sim UI
            focus_sim_action = QAction("Focus Main Simulation Window\tAlt+M", self)
            focus_sim_action.triggered.connect(self._focus_sim)
            waves_menu.addAction(focus_sim_action)
            QShortcut(QKeySequence("Alt+M"), self,
                      context=Qt.WindowShortcut).activated.connect(self._focus_sim)

        axis_action = QAction("Time Axis: Periods / Real Time\tU", self)
        axis_action.triggered.connect(self.viewer.toggle_axis_units)
        waves_menu.addAction(axis_action)

        waves_menu.addSeparator()
        show_hidden_action = QAction("Show All Hidden Subplots", self)
        show_hidden_action.triggered.connect(self._show_all_hidden_subplots)
        waves_menu.addAction(show_hidden_action)

        help_menu = self.menuBar().addMenu("Help")

        help_action = QAction("User Guide and Tutorial\tF1" if self._source else "Help\tF1", self)
        help_action.triggered.connect(lambda: self.show_help())
        help_menu.addAction(help_action)
        if self._source is not None:
            full_action = QAction("All Functions of This Window", self)
            full_action.triggered.connect(lambda: self.show_help(full=True))
            help_menu.addAction(full_action)
        QShortcut(QKeySequence("F1"), self,
                  context=Qt.WindowShortcut).activated.connect(lambda: self.show_help())

        self._summary_action = QAction("Key Shortcuts\tF2", self)
        self._summary_action.setCheckable(True)
        self._summary_action.setChecked(False)
        self._summary_action.toggled.connect(lambda on: self._help_label.setVisible(on))
        help_menu.addAction(self._summary_action)
        QShortcut(QKeySequence("F2"), self, context=Qt.WindowShortcut).activated.connect(
            self._summary_action.toggle)

        about_action = QAction("About", self)
        about_action.triggered.connect(self.show_about)
        help_menu.addAction(about_action)

    def _focused_analog_subplot(self) -> ViewAnalogSubplotWidget | None:
        w = QApplication.focusWidget()
        while w is not None:
            if w in self.analog_subplots:
                return w  # type: ignore[return-value]
            w = w.parent()
        return None

    def _dispatch_analog_zoom_to_initial(self):
        sp = self._focused_analog_subplot() or (self.analog_subplots[0] if self.analog_subplots else None)
        if sp:
            sp._zoom_to_initial()

    def _dispatch_analog_zoom_back(self):
        sp = self._focused_analog_subplot() or (self.analog_subplots[0] if self.analog_subplots else None)
        if sp:
            sp._zoom_back()

    def _dispatch_analog_zoom_normalize(self):
        sp = self._focused_analog_subplot() or (self.analog_subplots[0] if self.analog_subplots else None)
        if sp:
            sp._zoom_normalize()

    def _dispatch_analog_goto_time(self):
        sp = self._focused_analog_subplot() or (self.analog_subplots[0] if self.analog_subplots else None)
        if sp:
            sp._goto_dialog()

    # ------------------------------------------------------------------
    # Subplot drag-to-reorder (title bar drag)

    def eventFilter(self, obj, event):
        if event.type() == QEvent.Type.MouseButtonPress and event.button() == Qt.LeftButton:
            for idx, (_, lbl, _) in enumerate(self._analog_rows):
                if lbl is obj:
                    self._subplot_drag_src    = idx
                    self._subplot_drag_dst    = idx
                    self._subplot_drag_active = True
                    self._subplot_drag_lbl    = lbl
                    lbl.grabMouse()
                    lbl.setCursor(Qt.ClosedHandCursor)
                    return True
        elif event.type() == QEvent.Type.MouseMove and self._subplot_drag_active:
            dst = self._find_subplot_at(event.globalPosition().toPoint())
            if dst is not None:
                self._subplot_drag_dst = dst
            return True
        elif event.type() == QEvent.Type.MouseButtonRelease and self._subplot_drag_active:
            if self._subplot_drag_lbl is not None:
                self._subplot_drag_lbl.releaseMouse()
                self._subplot_drag_lbl.setCursor(Qt.OpenHandCursor)
            src, dst = self._subplot_drag_src, self._subplot_drag_dst
            self._subplot_drag_active = False
            self._subplot_drag_src    = None
            self._subplot_drag_dst    = None
            self._subplot_drag_lbl    = None
            if src is not None and dst is not None and src != dst:
                self._reorder_subplots(src, dst)
            return True
        return super().eventFilter(obj, event)

    def _find_subplot_at(self, global_pos: QPoint) -> int | None:
        """Return the subplot index whose container's vertical centre is closest to global_pos."""
        if not self._analog_rows:
            return None
        best_idx, best_dist = 0, float('inf')
        for idx, (container, _, _) in enumerate(self._analog_rows):
            tl = container.mapToGlobal(QPoint(0, 0))
            center_y = tl.y() + container.height() // 2
            dist = abs(center_y - global_pos.y())
            if dist < best_dist:
                best_dist = dist
                best_idx = idx
        return best_idx

    def _reorder_subplots(self, from_idx: int, to_idx: int):
        if from_idx == to_idx or not (0 <= from_idx < len(self._analog_rows)):
            return
        to_idx = max(0, min(to_idx, len(self._analog_rows) - 1))
        sizes = self.analog_splitter.sizes()
        row = self._analog_rows.pop(from_idx)
        self._analog_rows.insert(to_idx, row)
        self.analog_splitter.insertWidget(to_idx, row[0])
        if sizes:
            s = sizes.pop(from_idx)
            sizes.insert(to_idx, s)
            self.analog_splitter.setSizes(sizes)

    # ------------------------------------------------------------------
    # Printing / PDF export

    def _print_to_printer(self):
        from PySide6.QtPrintSupport import QPrintDialog, QPrinter
        printer = QPrinter(QPrinter.PrinterMode.HighResolution)
        printer.setPageOrientation(QPageLayout.Orientation.Landscape)
        if QPrintDialog(printer, self).exec() == QPrintDialog.DialogCode.Accepted:
            self._render_to_printer(printer)

    def _printed_panes(self) -> list:
        """What printing and saving draw: the digital rows and every graph not hidden; one alone when it fills the window."""
        panes: list = [self.viewer] if self.viewer.isVisible() else []
        if self._expanded_subplot is not None:
            panes.append(self._expanded_subplot)
        else:
            panes.extend(sp for container, _, sp in self._analog_rows if container.isVisible())
        return panes

    def _save_as(self):
        from wave_save import ask_and_save
        name = self._source.title.split(' — ')[-1] if self._source else self.base_name
        ask_and_save(self, self._render_to_printer, self._printed_panes(), Path(name).stem)

    def _render_to_printer(self, printer):
        """Draws the panes on a printer, a PDF or a picture (QImage; there each pane keeps its height on the screen)."""
        panes = self._printed_panes()
        if not panes:
            return
        painter = QPainter(printer)
        if not painter.isActive():
            return
        page = painter.viewport()
        n = len(panes)
        total = sum(pane.height() for pane in panes)
        top = page.y()
        for pane in panes:
            h = page.height() * pane.height() // total if isinstance(printer, QImage) else page.height() // n
            target = QRect(page.x(), top, page.width(), h)
            top += h
            painter.save()
            painter.translate(target.topLeft())
            sx = target.width()  / max(pane.width(),  1)
            sy = target.height() / max(pane.height(), 1)
            painter.scale(sx, sy)
            if hasattr(pane, '_enter_print_mode'):
                pane._enter_print_mode()
            else:
                pane._print_mode = True
            try:
                pane.render(painter, QPoint(), pane.rect())
            finally:
                if hasattr(pane, '_exit_print_mode'):
                    pane._exit_print_mode()
                else:
                    pane._print_mode = False
            painter.restore()
        painter.end()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    args = sys.argv[1:]
    if '--data-dir' in args:
        i = args.index('--data-dir')
        _glbls.data_dir = args[i + 1]
        del args[i:i + 2]
    focus_title = "NgSpice Sim UI"
    if '--focus-title' in args:
        i = args.index('--focus-title')
        focus_title = args[i + 1]
        del args[i:i + 2]
    arg = args[0] if args else "waveforms"
    full = Path(arg)
    if full.is_absolute() and full.suffix in (".yml", ".yaml") and full.exists():
        w = MainWindow(base_name=full.stem, sim_path=full, focus_title=focus_title)
    else:
        w = MainWindow(base_name=Path(arg).stem, focus_title=focus_title)
    w.show()

    # run_sim_ui.py (the usual launcher) closes this window by calling
    # subprocess.Popen.terminate() on this whole process -- i.e. SIGTERM --
    # rather than asking Qt to close the window, whenever the main UI
    # itself closes or relaunches the viewer. PySide6 installs no SIGTERM
    # handler by default, so that kills the process before
    # MainWindow.closeEvent() (where a resized/moved geometry gets saved)
    # ever runs: every session ended that way, the saved geometry silently
    # stayed whatever it was from the last time the window's own close (X)
    # button was used instead. Save geometry directly from a handler for
    # this shutdown path specifically, then exit immediately (os._exit,
    # not app.quit()) rather than trying to route back through Qt's normal
    # close machinery from inside a signal handler.
    def _save_geometry_and_exit(signum, frame):
        try:
            _geom_log(w._settings, 'save-sigterm', _rect_str(w.geometry()))
            w._settings.setValue('main/geometry', w.saveGeometry())
            w._settings.sync()
        except Exception:
            pass
        os._exit(0)

    signal.signal(signal.SIGTERM, _save_geometry_and_exit)

    # Python only services a pending signal between bytecode instructions;
    # Qt's native event loop can block for a while waiting on X11 events
    # without returning control to the interpreter, which can otherwise
    # delay the handler above well past when the caller expects this
    # process to be gone. A harmless periodic timer keeps that handoff
    # happening often enough for the signal to be noticed promptly.
    _signal_wakeup = QTimer()
    _signal_wakeup.timeout.connect(lambda: None)
    _signal_wakeup.start(200)

    sys.exit(app.exec())
