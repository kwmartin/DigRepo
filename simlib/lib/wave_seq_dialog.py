"""Counting-sequence / clock dialog shared by the digital Waveform Editor
(Swift/TwosCmplt tools/waveform_edit.py) and Edit Input Signals
(~/.xschem/verilogParse/gen_verilog_tb.py), so both show the identical dialog.

Times are entered in PER with 0.1 resolution, like every other digital time.
A 1-bit signal gets a clock layout (Initial, Period, Delay) since
Start/Final/Value increment mean nothing there; Period steps in 0.2 so every
half-period edge lands on the 0.1 grid. Delay means the clock starts at Delay:
Initial is held for Delay and the first edge is at Delay + Period/2 (the same
as makeTB's clock and the editor's CLK row).

A counting sequence gives Final values (Start, Start + increment, ...) and then holds
the last one, or with "Keep counting" (params "repeat", designer 2026-11-14) starts
again at Start and keeps counting until the end of the simulation (finish_tm).

params() returns the dialog's values as a plain dict, which callers persist
(the spec YAML's SeqParams, or a Clock entry) and pass back as `params` the
next time, so the dialog reopens with the last values used for that signal.
"""

from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtGui import QKeySequence, QShortcut
from PySide6.QtWidgets import (
    QCheckBox,
    QDialog,
    QDialogButtonBox,
    QDoubleSpinBox,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QRadioButton,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)

from wave_data_model import clock_sequence_values, counting_sequence_values, snap01

_DIALOG_STYLE = (
    "QDialog { background:#11161c; }"
    "QLabel  { color:#d7e3f4; }"
    "QSpinBox, QDoubleSpinBox { background:#1b2430; color:#d7e3f4;"
    "           border:1px solid #344454; padding:4px; }"
    "QPushButton { background:#1b2430; color:#d7e3f4;"
    "              border:1px solid #344454; padding:4px 14px; }"
    "QPushButton:hover { background:#2a3a50; }"
)
_INFO_STYLE = "color:#7a95b0; font-size:11px;"


def _mask(value: int, nbits: int) -> int:
    return int(value) & ((1 << nbits) - 1)


class GenerateCountingSequenceDialog(QDialog):
    """Dialog to generate a counting sequence (clock for 1 bit) for one signal."""

    def __init__(
        self,
        signal_name: str,
        nbits: int,
        finish_tm: float,
        initial_value: int = 0,
        parent: QWidget | None = None,
        params: dict | None = None,
        replace_note: bool = True,
    ):
        super().__init__(parent)
        self.signal_name = signal_name
        self.nbits = max(1, nbits)
        self.finish_tm = finish_tm
        self.initial_value = _mask(initial_value, self.nbits)
        self.is_clock = self.nbits == 1
        self._params = params or {}
        self._replace_note = replace_note

        title = "Clock Sequence" if self.is_clock else "Generate Counting Sequence"
        self.setWindowTitle(f"{title} — {signal_name}")
        self.resize(420, 200 if self.is_clock else 300)

        self._build_ui()

    @staticmethod
    def _per_spin(minimum: float, step: float, value: float) -> QDoubleSpinBox:
        spin = QDoubleSpinBox()
        spin.setDecimals(1)
        spin.setRange(minimum, 100000.0)
        spin.setSingleStep(step)
        spin.setValue(value)
        spin.setSuffix(" PER")
        return spin

    def _p(self, key: str, default):
        val = self._params.get(key, default)
        return default if val is None else val

    def _build_ui(self):
        self.setStyleSheet(_DIALOG_STYLE)
        QShortcut(QKeySequence("Ctrl+W"), self).activated.connect(self.reject)

        layout = QVBoxLayout(self)
        layout.setSpacing(8)
        layout.setContentsMargins(8, 8, 8, 8)

        form = QHBoxLayout()
        form.addWidget(QLabel(f"Signal <b>{self.signal_name}</b> ({self.nbits} bit{'s' if self.nbits != 1 else ''})"))
        form.addStretch()
        layout.addLayout(form)

        if self.is_clock:
            self._build_clock_fields(layout)
        else:
            self._build_count_fields(layout)

        btn_box = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        btn_box.accepted.connect(self.accept)
        btn_box.rejected.connect(self.reject)
        layout.addWidget(btn_box)

    def _build_clock_fields(self, layout: QVBoxLayout):
        row = QHBoxLayout()
        row.addWidget(QLabel("Initial"))
        self._init_spin = QSpinBox()
        self._init_spin.setRange(0, 1)
        self._init_spin.setValue(int(self._p("init", self.initial_value)) & 1)
        row.addWidget(self._init_spin)

        row.addWidget(QLabel("Period"))
        self._period_spin = self._per_spin(0.2, 0.2, float(self._p("period", 1.0)))
        self._period_spin.editingFinished.connect(self._round_period_to_even_tenth)
        row.addWidget(self._period_spin)

        row.addWidget(QLabel("Delay"))
        self._delay_spin = self._per_spin(0.0, 0.1, float(self._p("delay", 0.0)))
        row.addWidget(self._delay_spin)
        layout.addLayout(row)

        note = " Replaces the existing signal entries." if self._replace_note else ""
        info = QLabel(
            "Initial is held for Delay, then the clock starts: it toggles every "
            "Period/2, first at Delay + Period/2." + note
        )
        info.setWordWrap(True)
        info.setStyleSheet(_INFO_STYLE)
        layout.addWidget(info)

        # Tab order follows the most-edited field first: Period, Delay, Initial.
        self.setTabOrder(self._period_spin, self._delay_spin)
        self.setTabOrder(self._delay_spin, self._init_spin)
        self._period_spin.setFocus(Qt.OtherFocusReason)
        self._period_spin.selectAll()

    def _round_period_to_even_tenth(self):
        tenths = int(round(self._period_spin.value() * 10))
        if tenths % 2:
            self._period_spin.setValue((tenths + 1) / 10.0)

    def _build_count_fields(self, layout: QVBoxLayout):
        top = 1 << self.nbits
        grid = QHBoxLayout()
        grid.addWidget(QLabel("Start"))
        self._start_spin = QSpinBox()
        self._start_spin.setRange(0, top - 1)
        self._start_spin.setValue(int(self._p("start", 0)))
        grid.addWidget(self._start_spin)

        grid.addWidget(QLabel("Final"))
        self._final_spin = QSpinBox()
        self._final_spin.setRange(1, top)
        self._final_spin.setValue(int(self._p("final", top)))
        grid.addWidget(self._final_spin)

        grid.addWidget(QLabel("Value increment"))
        self._var_incr_spin = QSpinBox()
        self._var_incr_spin.setRange(-top, top)
        self._var_incr_spin.setValue(int(self._p("var_incr", 1)))
        grid.addWidget(self._var_incr_spin)
        layout.addLayout(grid)

        grid2 = QHBoxLayout()
        grid2.addWidget(QLabel("Time increment"))
        self._time_spin = self._per_spin(0.1, 0.1, float(self._p("time_incr", 1.0)))
        grid2.addWidget(self._time_spin)

        grid2.addWidget(QLabel("Delay"))
        self._delay_spin = self._per_spin(0.0, 0.1, float(self._p("delay", 0.0)))
        grid2.addWidget(self._delay_spin)
        grid2.addStretch()
        layout.addLayout(grid2)

        # Keep counting (designer, 2026-11-14): after the last value start again at
        # Start, until the end of the simulation, instead of holding the last value.
        self._repeat_cb = QCheckBox("Keep counting until the simulation ends (restart at Start)")
        self._repeat_cb.setStyleSheet("color:#d7e3f4;")
        self._repeat_cb.setChecked(bool(self._p("repeat", False)))
        layout.addWidget(self._repeat_cb)

        self._replace_rb = QRadioButton("Replace existing signal entries")
        self._replace_rb.setStyleSheet("color:#d7e3f4;")
        self._merge_rb = QRadioButton("Merge with existing entries (per-signal)")
        self._merge_rb.setStyleSheet("color:#d7e3f4;")
        (self._merge_rb if self._p("merge", False) else self._replace_rb).setChecked(True)
        layout.addWidget(self._replace_rb)
        layout.addWidget(self._merge_rb)

        info = QLabel(
            "Final is the number of values: Start, Start + increment, ... Values are masked "
            "to the signal width. Without Keep counting the last value is held to the end. "
            "The initial value is held until Delay."
        )
        info.setWordWrap(True)
        info.setStyleSheet(_INFO_STYLE)
        layout.addWidget(info)

    def params(self) -> dict:
        """The dialog's current values, for persisting and passing back as `params`."""
        if self.is_clock:
            self._round_period_to_even_tenth()
            return {
                "kind": "clock",
                "init": self._init_spin.value(),
                "period": snap01(self._period_spin.value()),
                "delay": snap01(self._delay_spin.value()),
            }
        return {
            "kind": "count",
            "start": self._start_spin.value(),
            "final": self._final_spin.value(),
            "var_incr": self._var_incr_spin.value(),
            "time_incr": snap01(self._time_spin.value()),
            "delay": snap01(self._delay_spin.value()),
            "repeat": self._repeat_cb.isChecked(),
            "merge": self._merge_rb.isChecked(),
        }

    def get_sequence(self) -> tuple[list[tuple[float, int]], bool] | None:
        """Return (list of (time, value), is_merge) or None if invalid."""
        p = self.params()
        if self.is_clock:
            sequence = clock_sequence_values(p["init"], p["delay"], p["period"], self.finish_tm)
            return sequence, False

        if p["final"] <= p["start"] and p["var_incr"] > 0:
            QMessageBox.warning(self, "Invalid range",
                                "Final must be greater than Start when increment is positive.")
            return None

        until = (self.finish_tm - p["delay"]) if p["repeat"] else None
        sequence = counting_sequence_values(p["start"], p["final"], p["var_incr"],
                                            p["time_incr"], self.nbits, repeat_until=until)
        if p["delay"] > 0:
            sequence = [(0.0, self.initial_value)] + [
                (snap01(tm + p["delay"]), val) for tm, val in sequence
            ]
        return sequence, p["merge"]
