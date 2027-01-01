import run_watch
run_watch.install()      # reports repeated reads and slow steps: docs/run_watch.md
import importlib.util
import sys
from pathlib import Path
from lib.folders import local

_LIB = str(Path(__file__).resolve().parent / 'lib')
# Put SimLib/lib first even when it is already on sys.path: run_sim_ui puts
# verilogParse's root at sys.path[0] for its pipeline, and verilogParse has
# its own older analog_subplot.py / analog_graph.py / help_viewer.py. Picking
# those up broke the viewer ("'AnalogSubplotWidget' object has no attribute
# 'x_range_changed'"). Also drop any of them already imported from there.
if _LIB in sys.path:
    sys.path.remove(_LIB)
sys.path.insert(0, _LIB)
for _name in ('analog_subplot', 'analog_graph', 'help_viewer'):
    _mod = sys.modules.get(_name)
    if _mod is not None and not str(getattr(_mod, '__file__', '') or '').startswith(_LIB):
        del sys.modules[_name]

_VENV_SP = str(local('/home/Dropbox/programming/Python/lib/venv312/lib/python3.12/site-packages'))
if _VENV_SP not in sys.path and importlib.util.find_spec('PySide6') is None:    # the Python running may have its own
    sys.path.insert(0, _VENV_SP)

import numpy as np
from PySide6.QtCore import Qt, Signal, QEvent, QPoint, QSettings
from PySide6.QtGui import QAction, QFont, QKeySequence, QShortcut
from PySide6.QtWidgets import (
    QApplication, QFileDialog, QLabel, QMainWindow, QMessageBox,
    QScrollArea, QSizePolicy, QSplitter, QStatusBar, QVBoxLayout, QWidget,
)

from raw_load import open_raw
from analog_subplot import AnalogSubplotWidget
from wave_decimate import BUCKETS, decimate

try:
    import glbls as _glbls
except ImportError:
    _glbls = None

BUFFER_POINTS     = 4000
BUFFER_MULTIPLIER = 4

_HELP_BAR_TEXT = (
    "Ctrl+Scroll: x-zoom  ·  Shift+Ctrl+Scroll: xy-zoom  ·  Ctrl+Alt+Scroll: y-zoom  ·  "
    "Drag: pan  ·  Z+drag: rect-zoom  ·  M+click: marker  ·  Ctrl+M: del marker  ·  "
    "Shift+M: measure mode  ·  Alt+M: focus sim  ·  Ctrl+F: full  ·  Ctrl+B: back  ·  Ctrl+0: start  ·  Ctrl+G: go to time  ·  Ctrl+N: normalize  ·  "
    "Ctrl+drag label: copy wave to another subplot  ·  "
    "Dbl-click label: expand/collapse  ·  Ctrl+S: save as PDF/PNG/JPG  ·  F2: hide/show these keys  ·  F1: help"
)


def _fmt_measurement(x1: float, y1: float, x2: float, y2: float) -> str:
    """Format measurement readout for the status bar."""
    from analog_subplot import _x_scale  # already on path

    def fmt_t(t: float) -> str:
        s, u = _x_scale(abs(t)) if t != 0 else (1e9, 'ns')
        return f'{t * s:.4g} {u}'

    def fmt_v(v: float) -> str:
        av = abs(v)
        if av >= 1.0 or av == 0:
            return f'{v:.4g} V'
        if av >= 1e-3:
            return f'{v * 1e3:.4g} mV'
        if av >= 1e-6:
            return f'{v * 1e6:.4g} μV'
        return f'{v:.4g} V'

    dx = x2 - x1
    dy = y2 - y1
    if dx != 0:
        freq = 1.0 / abs(dx)
        if freq >= 1e9:
            freq_str = f'{freq / 1e9:.4g} GHz'
        elif freq >= 1e6:
            freq_str = f'{freq / 1e6:.4g} MHz'
        elif freq >= 1e3:
            freq_str = f'{freq / 1e3:.4g} kHz'
        else:
            freq_str = f'{freq:.4g} Hz'
    else:
        freq_str = '∞'

    return (f'X1: {fmt_t(x1)}  Y1: {fmt_v(y1)}  '
            f'X2: {fmt_t(x2)}  Y2: {fmt_v(y2)}  '
            f'ΔX: {fmt_t(dx)}  ΔY: {fmt_v(dy)}  FREQ: {freq_str}')

_HANDLE_STYLE = (
    "QSplitter::handle:vertical { background: #344454; height: 5px; }"
    "QSplitter::handle:vertical:hover { background: #5a8fa8; }"
)


class SpiceRawPipeline:
    """Wraps a trace (time and values from lib/raw_load.py) so AnalogSubplotWidget can consume it.

    AnalogDataPipeline assumes uniform samples; ngspice transient output uses
    adaptive timesteps.  We keep the actual time array and return real slices
    rather than reconstructed ones, so the x-axis is always correct.
    sample_step is the mean interval — used only for index arithmetic in the
    buffer-reload path, where an approximation is acceptable.
    """

    def __init__(self, time_arr: np.ndarray, y_arr: np.ndarray):
        self._t = time_arr.astype(np.float64)
        self._y = y_arr.astype(np.float64)
        self.valid = len(self._t) > 0
        if self.valid and len(self._t) > 1:
            self.sample_step = float(self._t[-1] - self._t[0]) / (len(self._t) - 1)
        else:
            self.sample_step = 1e-12
        self.data_t_lo = float(self._t[0])  if self.valid else 0.0
        self.data_t_hi = float(self._t[-1]) if self.valid else 0.0

    def window(self, t_lo: float, t_hi: float, buckets: int = BUCKETS):
        """Points to draw for [t_lo, t_hi]: the samples themselves when fewer
        than 2*buckets, else min/max per equal-time bucket (lib/wave_decimate.py)."""
        if not self.valid:
            return np.array([]), np.array([])
        return decimate(self._t, self._y, t_lo, t_hi, buckets)

    def value_at(self, t: float) -> float:
        """Value at time t, interpolated on the full (undecimated) data."""
        return float(np.interp(t, self._t, self._y))

    def generate_buffer(self, start_sample: int, n_visible: int,
                        buffer_points: int = BUFFER_POINTS,
                        buffer_multiplier: int = BUFFER_MULTIPLIER):
        """Index-range interface kept for older callers: the samples
        [start_sample, start_sample + n_visible*buffer_multiplier) as a time
        window, decimated with buffer_multiplier*BUCKETS buckets."""
        if not self.valid:
            return np.array([]), np.array([]), False
        n = len(self._t)
        i0 = min(max(start_sample, 0), n - 1)
        i1 = min(i0 + max(n_visible, 1) * buffer_multiplier, n) - 1
        t, y = self.window(float(self._t[i0]), float(self._t[i1]),
                           BUCKETS * buffer_multiplier)
        if len(t) == 0:
            return np.array([]), np.array([]), False
        return t, y, True


class SpiceWaveRow:
    def __init__(self, label_text: str, pipeline: SpiceRawPipeline,
                 raw_trace_name: str = ''):
        self.label_text     = label_text
        self.pipeline       = pipeline
        self.raw_trace_name = raw_trace_name
        self.valid          = pipeline.valid


def load_raw_waves(raw_file: str, signals: list[str] | None = None) -> list[SpiceWaveRow]:
    raw  = open_raw(raw_file)
    time = raw.get_trace('time').get_wave(step=0)
    if signals is None:
        signals = [n for n in raw.get_trace_names()
                   if n.lower() not in ('time', 'frequency')]
    waves = []
    for sig in signals:
        try:
            y = raw.get_trace(sig).get_wave(step=0)
            waves.append(SpiceWaveRow(sig, SpiceRawPipeline(time, y)))
        except Exception:
            pass
    return waves


class WaveformViewer(QMainWindow):
    """Multi-subplot waveform viewer.

    signal_groups — optional list of dicts:
        [{'label': str, 'waves': [(display_label, raw_trace_name), ...]}, ...]
    When None, all traces are loaded into one unlabelled subplot.

    Double-click the label panel of any graph to expand it to fill the window;
    double-click again to restore all graphs.
    """

    # Emitted when a wave's display state changes in this viewer.
    # Carries (raw_trace_name, is_now_displayed).
    display_changed = Signal(str, bool)

    # Emitted when the user hides a subplot (Shift+DblClick in its label area).
    # Carries (group_label, is_now_hidden).
    subplot_hidden = Signal(str, bool)

    def __init__(self, raw_file: str | None = None,
                 signal_groups: list[dict] | None = None,
                 hidden_subplot_labels: set | None = None,
                 focus_main_window_cb=None,
                 per_s: float | None = None,
                 source=None):
        """source: a raw file opened on its own (wv.RawSource, command wv): its signals can be added from a list,
        and File -> Open opens another file in its own window."""
        super().__init__()
        self._source = source
        self._focus_main_window_cb = focus_main_window_cb
        self.setWindowTitle("NgSpice Waveform Viewer")

        # _subplot_rows: (container_widget, header_label_or_None, subplot) triples
        self._subplot_rows: list[tuple[QWidget, QLabel | None, AnalogSubplotWidget]] = []
        self._markers:              list[float] = []
        self._syncing_x:            bool = False
        self._expanded_subplot:     AnalogSubplotWidget | None = None
        self._saved_splitter_sizes: list[int] = []
        self._in_measurement_mode:  bool = False
        self._current_raw_path:     str | None = None
        self._subplot_drag_src:     int | None = None
        self._subplot_drag_dst:     int | None = None
        self._subplot_drag_active:  bool = False
        self._subplot_drag_lbl:     QLabel | None = None
        self._hidden_subplot_labels: set[str] = set(hidden_subplot_labels or ())
        self._initial_label_width_applied: bool = False
        # per_s: prefer explicit arg; fall back to glbls.Per (may differ from
        # lib.glbls.Per in run_sim_ui due to Python's double-import of the same file).
        self._per_s: float = per_s if per_s is not None else getattr(_glbls, 'Per', 1e-9)

        self._build_menu()
        self._build_central()
        self.setStatusBar(QStatusBar())

        self._settings = QSettings('GraniteSemi', 'SimLib')
        geom = self._settings.value('waveform/geometry')
        if geom:
            self.restoreGeometry(geom)
        else:
            self.resize(900, 680)

        # Clamp to the current screen's available area — a restored geometry
        # from a previous session with many more (or fewer) subplot groups
        # can otherwise reopen partly or fully off-screen.
        screen = self.screen() or QApplication.primaryScreen()
        if screen is not None:
            avail = screen.availableGeometry()
            new_w = min(self.width(), avail.width())
            new_h = min(self.height(), avail.height())
            if (new_w, new_h) != (self.width(), self.height()):
                self.resize(new_w, new_h)
            x = min(max(self.x(), avail.x()), avail.x() + avail.width() - new_w)
            y = min(max(self.y(), avail.y()), avail.y() + avail.height() - new_h)
            self.move(x, y)

        QShortcut(QKeySequence("Ctrl+M"), self,
                  context=Qt.WindowShortcut).activated.connect(self._delete_last_marker)
        QShortcut(QKeySequence("Shift+M"), self,
                  context=Qt.WindowShortcut).activated.connect(self._toggle_measurement_mode)
        if self._focus_main_window_cb is not None:
            QShortcut(QKeySequence("Alt+M"), self,
                      context=Qt.WindowShortcut).activated.connect(self._focus_main_window_cb)

        if raw_file:
            if signal_groups is not None:
                if signal_groups:
                    self._load_with_groups(raw_file, signal_groups)
                else:
                    # signal_groups was computed and came back explicitly
                    # empty (nothing currently marked Display) — leave the
                    # viewer empty rather than falling back to every trace
                    # in the raw file. Only signal_groups=None (no argument
                    # given at all, e.g. File > Open) gets the all-traces
                    # fallback below.
                    self.setWindowTitle(f"NgSpice Waveform Viewer — {Path(raw_file).name}")
                    self._current_raw_path = raw_file
                    self.statusBar().showMessage(
                        f"{Path(raw_file).name} — no signals selected for display"
                        + (" (Ctrl+L: add signals)" if source is not None else "")
                    )
            else:
                self._load(raw_file)

    # ── convenience property ──────────────────────────────────────────────────

    @property
    def _subplots(self) -> list[AnalogSubplotWidget]:
        return [sp for _, _, sp in self._subplot_rows]

    def showEvent(self, event):
        super().showEvent(event)
        if not self._initial_label_width_applied and self._subplots:
            # Auto-size every subplot's label column to fit the longest
            # signal name and widest Y-axis tick label (drawn just left of
            # the plot area) without the two overlapping -- all subplots
            # get the same (max-needed) width so their columns stay
            # visually aligned, matching what a manual divider drag already
            # does via label_width_changed. Capped at the existing
            # 25%-of-window resize limit via set_label_width.
            needed = max((sp.content_label_width() for sp in self._subplots), default=0)
            if needed > 0:
                for sp in self._subplots:
                    sp.set_label_width(needed)
            self._initial_label_width_applied = True

    # ------------------------------------------------------------------
    # menu

    def _build_menu(self):
        mb = self.menuBar()

        # File
        fm = mb.addMenu("&File")
        if self._source is not None:
            fm.addAction(QAction("&Open…", self, shortcut="Ctrl+O", triggered=lambda: self._source.open_file()))
        else:
            fm.addAction(QAction("&Open .raw…", self, shortcut="Ctrl+O",
                                 triggered=self._open_dialog))
        fm.addSeparator()
        fm.addAction(QAction("&Save As (PDF, PNG, JPG)…", self, shortcut="Ctrl+S",
                             triggered=lambda: self._save_as()))
        fm.addAction(QAction("&Print…", self, shortcut="Ctrl+P",
                             triggered=self._print_to_printer))
        fm.addSeparator()
        fm.addAction(QAction("&Close", self, shortcut="Ctrl+W",
                             triggered=self.close))

        # Waves
        wm = mb.addMenu("&Waves")
        if self._source is not None:
            wm.addAction(QAction("Add &Signals…", self, shortcut="Ctrl+L", triggered=lambda: self._on_add_signals()))
            wm.addSeparator()
        wm.addAction(QAction(
            "Add &Marker  (press M, then click in waveform)", self,
            triggered=self._activate_marker_mode,
        ))
        wm.addAction(QAction(
            "&Delete Last Marker\tCtrl+M", self,
            triggered=self._delete_last_marker,
        ))
        wm.addSeparator()
        wm.addAction(QAction(
            "Toggle &Measure mode\tShift+M", self,
            triggered=self._toggle_measurement_mode,
        ))
        wm.addSeparator()
        wm.addAction(QAction(
            "&Clear All Except Supply Current", self,
            triggered=self._clear_all_except_supply_current,
        ))

        if self._focus_main_window_cb is not None:
            wm.addSeparator()
            wm.addAction(QAction(
                "Focus &Sim Window\tAlt+M", self,
                triggered=self._focus_main_window_cb,
            ))

        # Zoom — use hint text only; WidgetShortcuts on each subplot handle
        # Ctrl+F/B/0 when a subplot is focused, avoiding ambiguous-shortcut warnings.
        zm = mb.addMenu("&Zoom")
        zm.addAction(QAction(
            "Zoom &Full\tCtrl+F", self,
            triggered=self._zoom_full,
        ))
        zm.addAction(QAction(
            "Zoom &Back\tCtrl+B", self,
            triggered=self._zoom_back,
        ))
        zm.addAction(QAction(
            "Pan to &Start\tCtrl+0", self,
            triggered=self._pan_to_start,
        ))
        zm.addAction(QAction(
            "&Go to time…\tCtrl+G", self,
            triggered=self._goto_time,
        ))
        zm.addAction(QAction(
            "Zoom &Normalize\tCtrl+N", self,
            triggered=self._zoom_normalize,
        ))

        # Help
        hm = mb.addMenu("&Help")
        if self._source is not None:
            hm.addAction(QAction("User &Guide and Tutorial\tF1", self, triggered=lambda: self._show_help()))
            hm.addAction(QAction("&All Functions of This Window", self, triggered=lambda: self._show_help(full=True)))
        else:
            hm.addAction(QAction("&Help\tF1", self, triggered=lambda: self._show_help()))
        keys = QAction("&Key Shortcuts", self, shortcut="F2", checkable=True, checked=True)
        keys.toggled.connect(lambda on: self._help_bar.setVisible(on))
        hm.addAction(keys)
        QShortcut(QKeySequence("F1"), self,
                  context=Qt.WindowShortcut).activated.connect(lambda: self._show_help())
        hm.addSeparator()
        hm.addAction(QAction("&About", self, triggered=self._show_about))

    # ------------------------------------------------------------------
    # central widget: help bar + splitter

    def _build_central(self):
        central = QWidget()
        central.setStyleSheet("background: #11161c;")
        vbox = QVBoxLayout(central)
        vbox.setContentsMargins(0, 0, 0, 0)
        vbox.setSpacing(0)

        self._help_bar = QLabel(_HELP_BAR_TEXT if self._source is None else
                                _HELP_BAR_TEXT.replace("Alt+M: focus sim", "Ctrl+L: add signals"))
        self._help_bar.setFont(QFont("monospace", 8))
        self._help_bar.setStyleSheet(
            "color: #ffffff; background: #0d1117; padding: 2px 6px;"
        )
        self._help_bar.setWordWrap(True)
        # Ignored horizontally so the label's text width never constrains the
        # window; heightForWidth kept explicit (setSizePolicy on a QLabel
        # otherwise clobbers the height-for-width policy setWordWrap(True)
        # sets internally) so the bar still grows tall enough to show the
        # full wrapped text instead of clipping it at narrower widths.
        _help_bar_policy = QSizePolicy(QSizePolicy.Ignored, QSizePolicy.Preferred)
        _help_bar_policy.setHeightForWidth(True)
        self._help_bar.setSizePolicy(_help_bar_policy)
        vbox.addWidget(self._help_bar)

        self._splitter = QSplitter(Qt.Vertical)
        self._splitter.setChildrenCollapsible(False)
        self._splitter.setStyleSheet("background: #11161c; " + _HANDLE_STYLE)

        # Wrap in a QScrollArea: with many signal groups (e.g. many probed
        # circuits), the splitter's cumulative minimum height (each subplot
        # has setMinimumHeight(120)) can exceed any monitor's height. Without
        # this wrapper that minimum propagates straight to the QMainWindow,
        # which Qt then refuses to shrink below — the window opens taller
        # than the screen with no way to resize it down and no scrollbar.
        # The scroll area absorbs that minimum instead, leaving the window
        # freely resizable and scrollable.
        scroll = QScrollArea()
        scroll.setWidget(self._splitter)
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QScrollArea.Shape.NoFrame)
        # Horizontal scrolling is intentionally disabled: this outer scroll
        # area exists only to absorb excess subplot *height* (see comment
        # above). If content also went wider than the viewport, an outer
        # horizontal scrollbar would pan the label column and the plot
        # column together as one rigid image, defeating each subplot's own
        # label-panel scrollbar and making labels impossible to read.
        # Horizontal panning of the plotted time range is done inside each
        # subplot (left-drag / Ctrl+wheel), not at this outer level.
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        vbox.addWidget(scroll, 1)

        self.setCentralWidget(central)

    def _add_subplot(self, waves: list[SpiceWaveRow],
                     label: str | None = None) -> AnalogSubplotWidget | None:
        if not waves:
            return None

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
            lbl.setWordWrap(False)
            # Ignored horizontally, like _help_bar above: a long hierarchical
            # group name must never force the splitter (and therefore every
            # subplot row) wider than the viewport. Full text remains
            # available via the tooltip.
            lbl.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Fixed)
            lbl.setToolTip(label)
            lbl.setCursor(Qt.OpenHandCursor)
            lbl.installEventFilter(self)
            cvbox.addWidget(lbl)

        sp = AnalogSubplotWidget(waves, per_s=self._per_s)
        sp.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        sp.setMinimumHeight(120)
        cvbox.addWidget(sp, 1)

        sp.x_range_changed.connect(self._on_x_range_changed)
        sp.marker_dropped.connect(self._on_marker_dropped)
        sp.expand_requested.connect(self._on_expand_requested)
        sp.cursor_moved.connect(self._on_cursor_moved)
        sp.wave_deleted.connect(self._on_wave_deleted)
        sp.wave_restored.connect(self._on_wave_restored)
        sp.label_width_changed.connect(self._on_label_width_changed)
        sp.measurement_updated.connect(self._on_measurement_updated)
        sp.exit_measurement_rq.connect(self._on_exit_measurement_rq)
        sp.copy_selected_rq.connect(self._on_copy_selected_rq)
        sp.set_measurement_mode(self._in_measurement_mode)

        row = (container, lbl, sp)
        sp.delete_self_rq.connect(lambda _row=row: self._remove_row(_row))
        sp.hide_self_requested.connect(lambda _row=row: self._on_hide_subplot_requested(_row))

        self._splitter.addWidget(container)
        self._subplot_rows.append(row)

        # Sync label-panel width to the existing subplots so the plot areas are
        # horizontally aligned from the moment the new subplot appears.
        for _, _, existing in self._subplot_rows:
            if existing is not sp:
                sp.set_label_width(existing._label_panel_w)
                break

        # Apply persisted hidden state immediately on creation
        if label and label in self._hidden_subplot_labels:
            container.setVisible(False)

        self._enforce_x_sync()
        return sp

    def _remove_row(self, row: tuple[QWidget, QLabel | None, AnalogSubplotWidget]):
        container, lbl, sp = row
        # Notify before deletion so listeners can update their state
        for wave in sp.analog_waves:
            if wave.label_text:
                self.display_changed.emit(wave.label_text, False)
        container.setParent(None)
        container.deleteLater()
        if row in self._subplot_rows:
            self._subplot_rows.remove(row)
        if self._expanded_subplot is sp:
            self._expanded_subplot = None
            self._saved_splitter_sizes = []

    def _clear_all_except_supply_current(self):
        """Remove every subplot group except 'Supply Current', to quickly
        declutter the view down to just the currents being probed."""
        for row in list(self._subplot_rows):
            _container, lbl, _sp = row
            label_text = lbl.text() if lbl is not None else ''
            if label_text != 'Supply Current':
                self._remove_row(row)

    def _on_hide_subplot_requested(self, row: tuple):
        container, lbl, sp = row
        label_text = lbl.text() if lbl is not None else ''
        container.setVisible(False)
        self._hidden_subplot_labels.add(label_text)
        self.subplot_hidden.emit(label_text, True)

    def set_subplot_hidden(self, group_label: str, hidden: bool):
        """Show or hide the subplot whose header matches group_label."""
        for container, lbl, sp in self._subplot_rows:
            if lbl is not None and lbl.text() == group_label:
                container.setVisible(not hidden)
                if hidden:
                    self._hidden_subplot_labels.add(group_label)
                else:
                    self._hidden_subplot_labels.discard(group_label)
                return

    # ------------------------------------------------------------------
    # loading

    def _open_dialog(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Open ngspice .raw file", "", "Raw files (*.raw);;All files (*)"
        )
        if path:
            self._clear_subplots()
            self._load(path)

    def _clear_subplots(self):
        for row in list(self._subplot_rows):
            self._remove_row(row)
        self._markers.clear()
        self._expanded_subplot = None
        self._saved_splitter_sizes = []

    def _load(self, path: str):
        try:
            waves = load_raw_waves(path)
        except Exception as e:
            self.statusBar().showMessage(f"Error loading {path}: {e}")
            return
        if not waves:
            self.statusBar().showMessage(f"No traces found in {path}")
            return

        self._add_subplot(waves)
        self.setWindowTitle(f"NgSpice Waveform Viewer — {Path(path).name}")
        self._current_raw_path = path
        self.statusBar().showMessage(Path(path).name)

    def _load_with_groups(self, path: str, signal_groups: list[dict]):
        try:
            raw = open_raw(path)
            time = raw.get_trace('time').get_wave(step=0)
        except Exception as e:
            self.statusBar().showMessage(f"Error loading {path}: {e}")
            return

        total = 0
        for grp in signal_groups:
            waves = []
            for display_label, raw_trace in grp.get('waves', []):
                try:
                    y = raw.get_trace(raw_trace).get_wave(step=0)
                    waves.append(SpiceWaveRow(display_label,
                                              SpiceRawPipeline(time, y),
                                              raw_trace_name=raw_trace))
                    total += 1
                except Exception:
                    print(f'[viewer] signal not in raw file (skipped): {raw_trace!r}'
                          f'  (label: {display_label!r})')
            if waves:
                self._add_subplot(waves, label=grp.get('label'))

        if not self._subplot_rows:
            self.statusBar().showMessage(f"No display waves found in {path}")
            return

        self.setWindowTitle(f"NgSpice Waveform Viewer — {Path(path).name}")
        self._current_raw_path = path
        self.statusBar().showMessage(Path(path).name)

    def reload_raw(self, raw_path: str):
        """Reload waveform data from a new .raw file without changing the viewer layout.

        Updates every wave's pipeline in-place, then refreshes buffers in each
        subplot.  Subplots, zoom, pan, highlights, and user-created copy panels
        are all preserved.  Signals absent from the new raw file keep their old
        pipeline data.
        """
        try:
            raw  = open_raw(raw_path)
            time = raw.get_trace('time').get_wave(step=0)
        except Exception as e:
            self.statusBar().showMessage(f"Reload error: {e}")
            return

        for _, _, sp in self._subplot_rows:
            for wave in sp.analog_waves:
                trace_name = getattr(wave, 'raw_trace_name', '') or wave.label_text
                try:
                    y = raw.get_trace(trace_name).get_wave(step=0)
                    wave.pipeline = SpiceRawPipeline(time, y)
                    wave.valid    = wave.pipeline.valid
                except Exception:
                    pass  # signal missing from new raw — keep old data
            sp._reload_bufs_only()

        self._current_raw_path = raw_path
        self.setWindowTitle(f"NgSpice Waveform Viewer — {Path(raw_path).name}")
        self.statusBar().showMessage(f"Reloaded — {Path(raw_path).name}")

    # ------------------------------------------------------------------
    # expand / collapse

    def _on_expand_requested(self, subplot: AnalogSubplotWidget):
        if self._expanded_subplot is None:
            # Only expand if there are at least 2 non-hidden subplots visible
            visible_count = sum(1 for c, _, __ in self._subplot_rows if c.isVisible())
            if visible_count < 2:
                return
            self._saved_splitter_sizes = self._splitter.sizes()
            self._expanded_subplot = subplot
            for container, _, sp in self._subplot_rows:
                container.setVisible(sp is subplot)
        else:
            # Collapse: restore visibility, respecting the hide state of each subplot
            self._expanded_subplot = None
            for container, lbl, sp in self._subplot_rows:
                label_text = lbl.text() if lbl is not None else ''
                container.setVisible(label_text not in self._hidden_subplot_labels)
            if self._saved_splitter_sizes:
                self._splitter.setSizes(self._saved_splitter_sizes)

    # ------------------------------------------------------------------
    # x-range sync

    def _on_x_range_changed(self, lo: float, hi: float):
        if self._syncing_x:
            return
        self._syncing_x = True
        sender = self.sender()
        for sp in self._subplots:
            if sp is not sender:
                sp.set_x_range(lo, hi)
        self._syncing_x = False

    def _enforce_x_sync(self):
        """Sync every ready subplot's x range to the first established one.

        Called after structural changes (subplot added) so newly created
        subplots adopt the current view instead of starting at t=0.
        """
        ready = [sp for sp in self._subplots if sp._ready]
        if len(ready) < 2:
            return
        ref = ready[0]
        self._syncing_x = True
        for sp in ready[1:]:
            sp.set_x_range(ref.view_x_lo, ref.view_x_hi)
        self._syncing_x = False

    # ------------------------------------------------------------------
    # label panel width sync

    def _on_label_width_changed(self, w: int):
        sender = self.sender()
        for sp in self._subplots:
            if sp is not sender:
                sp.set_label_width(w)

    # ------------------------------------------------------------------
    # cursor sync

    def _on_cursor_moved(self, t_s):
        sender = self.sender()
        for sp in self._subplots:
            if sp is not sender:
                sp.set_cursor_time(t_s)

    # ------------------------------------------------------------------
    # measurement mode

    def _toggle_measurement_mode(self):
        self._in_measurement_mode = not self._in_measurement_mode
        for sp in self._subplots:
            sp.set_measurement_mode(self._in_measurement_mode)
        if self._in_measurement_mode:
            self.statusBar().showMessage(
                'Measure mode ON — drag between two points to measure  ·  Shift+M or Esc to exit'
            )
        elif self._current_raw_path:
            self.statusBar().showMessage(Path(self._current_raw_path).name)
        else:
            self.statusBar().clearMessage()

    def _on_measurement_updated(self, x1: float, y1: float, x2: float, y2: float):
        self.statusBar().showMessage(_fmt_measurement(x1, y1, x2, y2))

    def _on_exit_measurement_rq(self):
        if self._in_measurement_mode:
            self._toggle_measurement_mode()

    # ------------------------------------------------------------------
    # wave deletion / addition

    def _on_wave_deleted(self, label: str):
        if label:
            self.display_changed.emit(label, False)

    def _on_wave_restored(self, label: str):
        """A subplot's undo/redo brought a previously-deleted wave back."""
        if label:
            self.display_changed.emit(label, True)

    def _on_copy_selected_rq(self, waves: list):
        """Create a new subplot containing copies of the selected waves (non-destructive)."""
        if not waves:
            return
        # Capture the source subplot's current view before adding the new widget,
        # because adding to the splitter triggers layout/resize events that run
        # before a synchronous _enforce_x_sync can take effect.
        src_sp = self.sender()
        if src_sp is not None and getattr(src_sp, '_ready', False):
            ref_lo, ref_hi = src_sp.view_x_lo, src_sp.view_x_hi
        else:
            ref_lo = ref_hi = None
            for _, _, sp in self._subplot_rows:
                if sp._ready:
                    ref_lo, ref_hi = sp.view_x_lo, sp.view_x_hi
                    break

        new_sp = self._add_subplot(waves)

        # Deferred sync: apply after Qt finishes processing widget-creation events.
        if new_sp is not None and ref_lo is not None:
            from PySide6.QtCore import QTimer
            QTimer.singleShot(0, lambda: new_sp.set_x_range(ref_lo, ref_hi))

    def _on_add_signals(self):
        """Waves -> Add Signals... (a raw file opened on its own): adds the chosen signals to the graphs."""
        from signal_picker import pick_signals
        chosen = pick_signals(self, self._source.names, self.currently_displayed_labels())
        if chosen:
            self.add_waves(self._source.path, self._source.groups(chosen))
            self.statusBar().showMessage(f"{Path(self._source.path).name}: added {len(chosen)} signal(s)")

    def currently_displayed_labels(self) -> set[str]:
        result: set[str] = set()
        for _, _, sp in self._subplot_rows:
            for wave in sp.analog_waves:
                if wave.label_text:
                    result.add(wave.label_text)
        return result

    def add_waves(self, raw_path: str, signal_groups: list[dict]):
        """Add any waves in signal_groups not already shown in the viewer."""
        already_shown = self.currently_displayed_labels()
        try:
            raw  = open_raw(raw_path)
            time = raw.get_trace('time').get_wave(step=0)
        except Exception:
            return
        for grp in signal_groups:
            grp_label = grp.get('label')
            new_waves = []
            for display_label, raw_trace in grp.get('waves', []):
                if display_label in already_shown:
                    continue
                try:
                    y = raw.get_trace(raw_trace).get_wave(step=0)
                    new_waves.append(SpiceWaveRow(
                        display_label,
                        SpiceRawPipeline(time, y),
                        raw_trace_name=raw_trace,
                    ))
                except Exception:
                    print(f'[viewer] signal not in raw file (skipped): {raw_trace!r}'
                          f'  (label: {display_label!r})')
            if not new_waves:
                continue
            target_sp = None
            for container, lbl, sp in self._subplot_rows:
                if grp_label is not None and lbl is not None and lbl.text() == grp_label:
                    target_sp = sp
                    break
                if grp_label is None and lbl is None:
                    target_sp = sp
                    break
            if target_sp is not None:
                for wave in new_waves:
                    target_sp.analog_waves.append(wave)
                    target_sp._bufs.append(target_sp.buffer_for(wave))
                # Re-fit y to include the new waves
                valid = [(x, y) for x, y in target_sp._bufs if len(x) > 0]
                if valid:
                    y_min = min(float(y.min()) for _, y in valid)
                    y_max = max(float(y.max()) for _, y in valid)
                    pad = (y_max - y_min) * 0.08 if y_max != y_min else max(abs(y_min) * 0.1, 1e-9)
                    target_sp.view_y_lo = y_min - pad
                    target_sp.view_y_hi = y_max + pad
                target_sp.update()
            else:
                self._add_subplot(new_waves, label=grp_label)

    def sync_display(self, raw_path: str, signal_groups: list[dict]):
        """Replace viewer contents to exactly match signal_groups.

        Removes waves/subplots no longer in the selection, then adds any that
        are newly selected.  Does not emit display_changed — the main UI is
        driving this change.
        """
        wanted_labels: set[str] = {
            display_label
            for grp in signal_groups
            for display_label, _ in grp.get('waves', [])
        }

        # Remove waves from existing subplots that are no longer wanted.
        # Bypass delete_wave / wave_deleted so the main UI is not notified.
        for _container, _lbl, sp in self._subplot_rows:
            remove_idx = [
                i for i, wave in enumerate(sp.analog_waves)
                if wave.label_text not in wanted_labels
            ]
            for i in reversed(remove_idx):
                sp.analog_waves.pop(i)
                if i < len(sp._bufs):
                    sp._bufs.pop(i)
            if remove_idx:
                # Re-fit y to remaining waves
                valid = [(x, y) for x, y in sp._bufs if len(x) > 0]
                if valid:
                    y_min = min(float(y.min()) for _, y in valid)
                    y_max = max(float(y.max()) for _, y in valid)
                    pad = (y_max - y_min) * 0.08 if y_max != y_min else max(abs(y_min) * 0.1, 1e-9)
                    sp.view_y_lo = y_min - pad
                    sp.view_y_hi = y_max + pad
                sp.update()

        # Remove now-empty subplots silently (no display_changed emission).
        for row in list(self._subplot_rows):
            container, _lbl, sp = row
            if not sp.analog_waves:
                container.setParent(None)
                container.deleteLater()
                self._subplot_rows.remove(row)
                if self._expanded_subplot is sp:
                    self._expanded_subplot = None
                    self._saved_splitter_sizes = []

        # Update existing waves whose raw_trace_name no longer matches signal_groups.
        # This fixes stale viewer state when the same label is remapped to a different trace
        # (e.g. after a code fix that corrects a port-to-net mapping).
        wanted_trace_map: dict[str, str] = {
            lbl: trace
            for grp in signal_groups
            for lbl, trace in grp.get('waves', [])
        }
        stale_subplots: set = set()
        for _, _, sp in self._subplot_rows:
            for wave in sp.analog_waves:
                correct = wanted_trace_map.get(wave.label_text)
                if correct is not None and getattr(wave, 'raw_trace_name', None) != correct:
                    wave.raw_trace_name = correct
                    stale_subplots.add(sp)
        if stale_subplots:
            try:
                raw  = open_raw(raw_path)
                time = raw.get_trace('time').get_wave(step=0)
            except Exception:
                pass
            else:
                for _, _, sp in self._subplot_rows:
                    if sp not in stale_subplots:
                        continue
                    for wave in sp.analog_waves:
                        try:
                            y = raw.get_trace(wave.raw_trace_name).get_wave(step=0)
                            wave.pipeline = SpiceRawPipeline(time, y)
                            wave.valid    = wave.pipeline.valid
                        except Exception:
                            pass
                    sp._reload_bufs_only()

        # Add any waves that are now selected but not yet shown.
        self.add_waves(raw_path, signal_groups)

    # ------------------------------------------------------------------
    # markers

    def _activate_marker_mode(self):
        for sp in self._subplots:
            sp.current_action_key = 'm'
            sp.setCursor(Qt.CrossCursor)
        self.statusBar().showMessage(
            "Marker mode — click in a waveform to drop a marker  (Esc to cancel)", 5000
        )

    def _on_marker_dropped(self, x: float):
        self._markers.append(x)
        for sp in self._subplots:
            sp.set_markers(self._markers)

    def _delete_last_marker(self):
        if self._markers:
            self._markers.pop()
            for sp in self._subplots:
                sp.set_markers(self._markers)

    # ------------------------------------------------------------------
    # zoom / pan — dispatch to focused subplot, fall back to all

    def _focused_analog_subplot(self) -> AnalogSubplotWidget | None:
        w = QApplication.focusWidget()
        while w is not None:
            if isinstance(w, AnalogSubplotWidget):
                return w
            w = w.parent()
        return None

    def _zoom_full(self):
        focused = self._focused_analog_subplot()
        for sp in ([focused] if focused else self._subplots):
            sp._zoom_to_initial()

    def _zoom_back(self):
        focused = self._focused_analog_subplot()
        for sp in ([focused] if focused else self._subplots):
            sp._zoom_back()

    def _zoom_normalize(self):
        focused = self._focused_analog_subplot()
        for sp in ([focused] if focused else self._subplots):
            sp._zoom_normalize()

    def _pan_to_start(self):
        focused = self._focused_analog_subplot()
        for sp in ([focused] if focused else self._subplots):
            sp.pan_to_start()

    def _goto_time(self):
        sp = self._focused_analog_subplot()
        if sp is None and self._subplots:
            sp = self._subplots[0]
        if sp is not None:
            sp._goto_dialog()

    # ------------------------------------------------------------------
    # subplot drag-reorder

    def eventFilter(self, obj, event):
        if event.type() == QEvent.MouseButtonPress and event.button() == Qt.LeftButton:
            for idx, (_, lbl, _) in enumerate(self._subplot_rows):
                if lbl is obj:
                    self._subplot_drag_src    = idx
                    self._subplot_drag_dst    = idx
                    self._subplot_drag_active = True
                    self._subplot_drag_lbl    = lbl
                    lbl.grabMouse()
                    lbl.setCursor(Qt.ClosedHandCursor)
                    return True
        elif event.type() == QEvent.MouseMove and self._subplot_drag_active:
            dst = self._find_subplot_at(event.globalPosition().toPoint())
            if dst is not None:
                self._subplot_drag_dst = dst
            return True
        elif event.type() == QEvent.MouseButtonRelease and self._subplot_drag_active:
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
        """Return the subplot index whose vertical centre is closest to global_pos."""
        if not self._subplot_rows:
            return None
        best_idx, best_dist = 0, float('inf')
        for idx, (container, _, _) in enumerate(self._subplot_rows):
            tl = container.mapToGlobal(QPoint(0, 0))
            center_y = tl.y() + container.height() // 2
            dist = abs(center_y - global_pos.y())
            if dist < best_dist:
                best_dist = dist
                best_idx = idx
        return best_idx

    def _reorder_subplots(self, from_idx: int, to_idx: int):
        if from_idx == to_idx or not (0 <= from_idx < len(self._subplot_rows)):
            return
        to_idx = max(0, min(to_idx, len(self._subplot_rows) - 1))
        sizes = self._splitter.sizes()
        row = self._subplot_rows.pop(from_idx)
        self._subplot_rows.insert(to_idx, row)
        self._splitter.insertWidget(to_idx, row[0])
        if sizes:
            s = sizes.pop(from_idx)
            sizes.insert(to_idx, s)
            self._splitter.setSizes(sizes)

    # ------------------------------------------------------------------
    # printing

    def _print_to_printer(self):
        from PySide6.QtPrintSupport import QPrinter, QPrintDialog
        from PySide6.QtGui import QPageLayout
        printer = QPrinter(QPrinter.PrinterMode.HighResolution)
        printer.setPageOrientation(QPageLayout.Orientation.Landscape)
        if QPrintDialog(printer, self).exec() == QPrintDialog.DialogCode.Accepted:
            self._render_to_printer(printer)

    def _printed_panes(self) -> list:
        """The graphs that printing and saving draw: the expanded one, else every one not hidden."""
        return ([self._expanded_subplot] if self._expanded_subplot is not None
                else [sp for box, _, sp in self._subplot_rows if not box.isHidden()])

    def _save_as(self):
        from wave_save import ask_and_save
        ask_and_save(self, self._render_to_printer, self._printed_panes(),
                     Path(self._current_raw_path or 'waveforms').stem)

    def _render_to_printer(self, printer):
        """Draws the graphs on a printer, a PDF or a picture (QImage)."""
        from PySide6.QtGui import QImage, QPainter
        from PySide6.QtCore import QRect, QPoint
        subplots = self._printed_panes()
        if not subplots:
            return
        painter = QPainter(printer)
        if not painter.isActive():
            return
        page = painter.viewport()
        total = sum(sp.height() for sp in subplots)
        top = page.y()
        for sp in subplots:          # a picture (QImage) keeps each graph's height on the screen; a page is shared equally
            h = page.height() * sp.height() // total if isinstance(printer, QImage) else page.height() // len(subplots)
            target = QRect(page.x(), top, page.width(), h)
            top += h
            painter.save()
            painter.translate(target.topLeft())
            sx = target.width()  / max(sp.width(),  1)
            sy = target.height() / max(sp.height(), 1)
            painter.scale(sx, sy)
            sp._print_mode = True
            try:
                sp.render(painter, QPoint(), sp.rect())
            finally:
                sp._print_mode = False
            painter.restore()
        painter.end()

    def closeEvent(self, event):
        self._settings.setValue('waveform/geometry', self.saveGeometry())
        # Stop any in-flight buffer reloads before widgets are destroyed,
        # otherwise the worker thread emits into a deleted C++ object and crashes.
        for _, _, sp in self._subplot_rows:
            sp.stop_loading()
        super().closeEvent(event)
        # When closed programmatically (e.g. sim UI replacing old viewer with a
        # new one), skip the cascade so the sim UI and new viewer are unaffected.
        if getattr(self, '_suppress_close_cascade', False):
            return
        # Close any remaining top-level windows (e.g. the sim UI) so that closing
        # the viewer also exits the application.  Deferred so this closeEvent
        # completes before the other windows receive their close events; that gives
        # the sim UI time to run its own dialogs (_QuitFilter revert/keep).
        _self = self
        def _close_others():
            from PySide6.QtWidgets import QApplication
            for w in QApplication.topLevelWidgets():
                if w is not _self and w.isVisible():
                    w.close()
        from PySide6.QtCore import QTimer
        QTimer.singleShot(0, _close_others)

    # ------------------------------------------------------------------
    # help

    def _show_help(self, full: bool = False):
        try:
            from help_viewer import MarkdownHelpWindow
            doc = Path(__file__).resolve().parent / 'docs/view_waveforms.md'
            if self._source is not None and not full:
                doc = self._source.guide
            if not hasattr(self, '_help_windows'):
                self._help_windows = []
            win = MarkdownHelpWindow(doc, self)
            win.show()
            win.raise_()
            win.activateWindow()
            self._help_windows.append(win)
        except Exception as exc:
            QMessageBox.warning(self, "Help unavailable", str(exc))

    def _show_about(self):
        QMessageBox.about(
            self, "About NgSpice Waveform Viewer",
            "NgSpice Waveform Viewer\n\n"
            "Multi-subplot viewer for ngspice .raw transient files.\n\n"
            "Double-click a signal label panel to expand/collapse that graph.\n"
            "Press F1 for full keyboard reference."
        )


def main():
    app = QApplication.instance() or QApplication(sys.argv)
    raw_file = sys.argv[1] if len(sys.argv) > 1 else None
    viewer = WaveformViewer(raw_file)
    viewer.show()
    sys.exit(app.exec())


if __name__ == '__main__':
    main()
