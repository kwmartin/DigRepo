"""Change-times dialog for one data_input port of Edit Input Signals
(gen_verilog_tb.py's Edit button).

1-bit port: an Initial toggle button (0/1) and a column of Change Times; the
signal toggles at each time. Typing into the last time field adds another
empty one below it.

Multi-bit port: an Initial value and rows of (Change Time, Value). Enter or
Tab in a Value field whose row has both entries adds the next row and moves
to its Change Time (Tab after a Change Time goes to its Value).

Times are in PER, truncated to 0.1. Enter on an empty last time field
finishes the dialog (same as OK); Esc cancels. Clear removes every change,
leaving the signal at its initial value. Impulse... replaces every change with
one pulse: the signal holds its initial value, takes the Impulse value at the
Delay (PER) for Width periods (default 1), then returns to its initial value
(designer, 2026-12-07: the filter benches need an impulse at a chosen delay).
"""

from __future__ import annotations

import math

from PySide6.QtCore import QEvent, QRegularExpression, Qt
from PySide6.QtGui import QRegularExpressionValidator
from PySide6.QtWidgets import (
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

_TIME_RE = QRegularExpression(r'\d*\.?\d*')


def trunc01(t: float) -> float:
    """Truncate a PER time to one decimal place (2.37 -> 2.3)."""
    return math.floor(t * 10.0 + 1e-9) / 10.0


def fmt_value(val: int, fmt_code: str) -> str:
    """Show a bus value in the port's Format column style."""
    if fmt_code == 'h':
        return f'0x{val:X}'
    if fmt_code == 'b':
        return f'0b{val:b}'
    return str(val)


def toggle_times(init_val: int, changes: list[tuple[float, int]]) -> list[float]:
    """Times at which a 1-bit signal actually changes, starting from init_val
    (entries that repeat the current value are dropped)."""
    times, cur = [], init_val & 1
    for t, v in sorted(changes):
        if (v & 1) != cur:
            times.append(t)
            cur = v & 1
    return times


class ChangeTimesDialog(QDialog):

    def __init__(self, port: str, nbits: int, fmt_code: str, init_val: int,
                 changes: list[tuple[float, int]], finish_pu: float,
                 parse_value, parent: QWidget | None = None):
        super().__init__(parent)
        self.port = port
        self.nbits = max(1, nbits)
        self.fmt_code = fmt_code
        self.finish_pu = finish_pu
        self._parse_value = parse_value
        self.is_bit = self.nbits == 1
        self._rows: list[tuple[QLineEdit, QWidget]] = []
        self.result_init: int = init_val
        self.result_changes: list[tuple[float, int]] = []

        self.setWindowTitle(f'Change Times — {port}')
        self.resize(360 if self.is_bit else 440, 420)
        self._build_ui(init_val, changes)

    # ── UI ────────────────────────────────────────────────────────────────────
    def _build_ui(self, init_val: int, changes: list[tuple[float, int]]):
        lay = QVBoxLayout(self)
        lay.addWidget(QLabel(f'Signal <b>{self.port}</b> ({self.nbits} bit'
                             f'{"s" if self.nbits != 1 else ""})'))

        top = QHBoxLayout()
        top.addWidget(QLabel('Initial value'))
        if self.is_bit:
            self._init_btn = QPushButton()
            self._init_btn.setCheckable(True)
            self._init_btn.setChecked(bool(init_val & 1))
            self._init_btn.setFixedWidth(48)
            self._init_btn.setAutoDefault(False)
            self._init_btn.toggled.connect(self._refresh_bit_values)
            self._init_btn.setToolTip('Click to toggle the value at t=0')
            top.addWidget(self._init_btn)
        else:
            self._init_edit = QLineEdit(fmt_value(init_val, self.fmt_code))
            self._init_edit.setFixedWidth(140)
            top.addWidget(self._init_edit)
        top.addStretch()
        lay.addLayout(top)

        self._grid = QGridLayout()
        self._grid.setColumnStretch(2, 1)
        self._grid.addWidget(QLabel('<b>Change Time (PER)</b>'), 0, 0)
        self._grid.addWidget(QLabel('<b>Value</b>' if not self.is_bit else '<b>New value</b>'), 0, 1)
        inner = QWidget()
        inner_lay = QVBoxLayout(inner)
        inner_lay.addLayout(self._grid)
        inner_lay.addStretch()
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setWidget(inner)
        lay.addWidget(scroll, stretch=1)

        how = ('Type a time to add the next line.' if self.is_bit else
               'Tab or Enter after a Value adds the next line.')
        info = QLabel(f'{how} Times are in PER, truncated to 0.1, '
                      f'and must be below FinishTime ({self.finish_pu:g}). '
                      'Enter on an empty time finishes.')
        info.setWordWrap(True)
        info.setStyleSheet('color:#557; font-size:11px;')
        lay.addWidget(info)

        self._err = QLabel('')
        self._err.setStyleSheet('color:#c00;')
        self._err.setWordWrap(True)
        lay.addWidget(self._err)

        box = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        clear_btn = box.addButton('Clear', QDialogButtonBox.ResetRole)
        clear_btn.setToolTip('Remove all change times; the signal stays at its initial value')
        clear_btn.clicked.connect(self._clear)
        imp_btn = box.addButton('Impulse…', QDialogButtonBox.ActionRole)
        imp_btn.setToolTip('Replace every change with one impulse: the initial value, then the '
                           'impulse value at a chosen delay for a chosen width, then the initial '
                           'value again')
        imp_btn.clicked.connect(self._impulse)
        for b in box.buttons():
            b.setAutoDefault(False)   # Enter in a field moves on, it doesn't close
            b.setDefault(False)
        box.accepted.connect(self._on_ok)
        box.rejected.connect(self.reject)
        lay.addWidget(box)

        if self.is_bit:
            for t in toggle_times(init_val, changes):
                self._add_row(f'{t:g}')
        else:
            for t, v in sorted(changes):
                self._add_row(f'{t:g}', fmt_value(v, self.fmt_code))
        self._add_row()
        self._refresh_bit_values()
        self._rows[-1][0].setFocus(Qt.OtherFocusReason)

    def _add_row(self, t_text: str = '', v_text: str = ''):
        r = len(self._rows) + 1
        t_edit = QLineEdit(t_text)
        t_edit.setValidator(QRegularExpressionValidator(_TIME_RE, t_edit))
        t_edit.setFixedWidth(110)
        self._grid.addWidget(t_edit, r, 0)
        if self.is_bit:
            v_widget = QLabel('')
            t_edit.textChanged.connect(lambda _txt, e=t_edit: self._on_bit_text(e))
        else:
            v_widget = QLineEdit(v_text)
            v_widget.setFixedWidth(140)
            v_widget.returnPressed.connect(lambda e=v_widget: self._on_value_enter(e))
            v_widget.installEventFilter(self)
        self._grid.addWidget(v_widget, r, 1)
        t_edit.returnPressed.connect(lambda e=t_edit: self._on_time_enter(e))
        self._rows.append((t_edit, v_widget))
        if self.isVisible():
            # Rows added while open aren't shown until the layout updates,
            # and setFocus() on a hidden field is ignored.
            t_edit.show()
            v_widget.show()

    def _clear(self):
        for t_edit, v_widget in self._rows:
            for w in (t_edit, v_widget):
                self._grid.removeWidget(w)
                w.hide()          # deleteLater() only runs on the next event-loop pass
                w.deleteLater()
        self._rows = []
        self._err.setText('')
        self._add_row()
        self._refresh_bit_values()
        self._rows[0][0].setFocus(Qt.OtherFocusReason)

    def _impulse(self):
        """Ask for Delay, Width and value, then show the impulse as the change rows
        (OK still has to be pressed, so the result can be seen and edited first)."""
        d = QDialog(self)
        d.setWindowTitle(f'Impulse — {self.port}')
        form = QFormLayout(d)
        delay = QLineEdit('17.5')
        delay.setValidator(QRegularExpressionValidator(_TIME_RE, delay))
        width = QLineEdit('1')
        width.setValidator(QRegularExpressionValidator(_TIME_RE, width))
        form.addRow('Delay (PER, from t = 0)', delay)
        form.addRow('Width (PER)', width)
        value = None
        if not self.is_bit:
            top = (1 << (self.nbits - 1)) - 1
            value = QLineEdit(fmt_value(top, self.fmt_code))
            form.addRow('Impulse value', value)
            note = QLabel(f'Default: the largest positive value of a signed {self.nbits}-bit '
                          f'signal, 2^{self.nbits - 1} − 1 = {top}. Before and after the impulse '
                          'the signal holds its Initial value.')
        else:
            note = QLabel('The signal is inverted from its Initial value for Width periods.')
        note.setWordWrap(True)
        note.setStyleSheet('color:#557; font-size:11px;')
        form.addRow(note)
        err = QLabel('')
        err.setStyleSheet('color:#c00;')
        err.setWordWrap(True)
        form.addRow(err)
        box = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        form.addRow(box)
        box.rejected.connect(d.reject)
        out = {}

        def ok():
            try:
                t0 = trunc01(float(delay.text() or 'nan'))
                w = trunc01(float(width.text() or 'nan'))
                if not (t0 > 0 and w > 0 and t0 + w < self.finish_pu):
                    raise ValueError('Delay must be above 0, Width above 0 and Delay + Width '
                                     f'below FinishTime ({self.finish_pu:g})')
                out['t0'], out['w'] = t0, w
                if value is not None:
                    out['v'] = self._parse_bus(value.text(), 'Impulse value')
            except ValueError as exc:
                err.setText(str(exc))
                return
            d.accept()
        box.accepted.connect(ok)
        self._impulse_dialog = d          # tests reach it here
        if d.exec() != QDialog.Accepted:
            return
        t0, t1 = out['t0'], trunc01(out['t0'] + out['w'])
        self._clear()
        if self.is_bit:
            self._rows[0][0].setText(f'{t0:g}')       # typing adds the next row
            self._rows[1][0].setText(f'{t1:g}')
        else:
            base = self._parse_bus(self._init_edit.text(), 'Initial value')
            self._rows[0][0].setText(f'{t0:g}')
            self._rows[0][1].setText(fmt_value(out['v'], self.fmt_code))
            self._add_row(f'{t1:g}', fmt_value(base, self.fmt_code))
            self._add_row()
        self._refresh_bit_values()

    def _row_of(self, widget) -> int:
        return next(i for i, (t, v) in enumerate(self._rows) if widget in (t, v))

    # ── keyboard flow ─────────────────────────────────────────────────────────
    def _on_bit_text(self, t_edit: QLineEdit):
        if t_edit is self._rows[-1][0] and t_edit.text().strip():
            self._add_row()
        self._refresh_bit_values()

    def _on_time_enter(self, t_edit: QLineEdit):
        i = self._row_of(t_edit)
        if not t_edit.text().strip() and i == len(self._rows) - 1:
            self._on_ok()
            return
        if self.is_bit:
            self._rows[min(i + 1, len(self._rows) - 1)][0].setFocus()
        else:
            self._rows[i][1].setFocus()

    def _on_value_enter(self, v_edit: QLineEdit) -> bool:
        """Enter/Tab in a Value: add the next row if this last row is complete,
        then go to the next row's Change Time. False if there is no next row."""
        i = self._row_of(v_edit)
        t_edit = self._rows[i][0]
        if t_edit.text().strip() and v_edit.text().strip() and i == len(self._rows) - 1:
            self._add_row()
        if i + 1 < len(self._rows):
            self._rows[i + 1][0].setFocus(Qt.TabFocusReason)
            return True
        return False

    def keyPressEvent(self, event):
        # Each field handles Enter itself (returnPressed). QDialogButtonBox
        # makes OK the default button when shown and QLineEdit passes Enter
        # on, so without this every Enter would also press OK.
        if event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
            event.accept()
            return
        super().keyPressEvent(event)

    def eventFilter(self, obj, event):
        # Plain Tab in a bus Value field behaves like Enter (Shift+Tab is
        # Key_Backtab and keeps its normal meaning).
        if (event.type() == QEvent.Type.KeyPress and event.key() == Qt.Key.Key_Tab
                and not event.modifiers() & Qt.KeyboardModifier.ControlModifier
                and any(obj is v for _, v in self._rows)):
            return self._on_value_enter(obj)
        return super().eventFilter(obj, event)

    def _refresh_bit_values(self):
        if not self.is_bit:
            return
        self._init_btn.setText('1' if self._init_btn.isChecked() else '0')
        # Show the value each change sets, in time order.
        timed = []
        for t_edit, lbl in self._rows:
            lbl.setText('')
            try:
                timed.append((trunc01(float(t_edit.text())), lbl))
            except ValueError:
                pass
        val = 1 if self._init_btn.isChecked() else 0
        for _, lbl in sorted(timed, key=lambda x: x[0]):
            val = 1 - val
            lbl.setText(f'→ {val}')

    # ── result ────────────────────────────────────────────────────────────────
    def _parse_bus(self, text: str, what: str) -> int:
        val = self._parse_value(text)
        if not isinstance(val, int):
            raise ValueError(f'{what}: "{text}" is not a number')
        return val & ((1 << self.nbits) - 1)

    def _on_ok(self):
        try:
            if self.is_bit:
                init = 1 if self._init_btn.isChecked() else 0
            else:
                init = self._parse_bus(self._init_edit.text(), 'Initial value')
            entries = []
            for t_edit, v_widget in self._rows:
                t_txt = t_edit.text().strip()
                v_txt = '' if self.is_bit else v_widget.text().strip()
                if not t_txt and not v_txt:
                    continue
                if not t_txt:
                    raise ValueError(f'Value "{v_txt}" has no Change Time')
                t = trunc01(float(t_txt))
                if t <= 0 or t >= self.finish_pu:
                    raise ValueError(f'Change Time {t:g} must be above 0 and below '
                                     f'FinishTime ({self.finish_pu:g})')
                if self.is_bit:
                    entries.append((t, None))
                else:
                    if not v_txt:
                        raise ValueError(f'Change Time {t:g} has no Value')
                    entries.append((t, self._parse_bus(v_txt, f'Value at {t:g}')))
            entries.sort(key=lambda e: e[0])
            times = [t for t, _ in entries]
            dup = next((t for a, t in zip(times, times[1:]) if a == t), None)
            if dup is not None:
                raise ValueError(f'Change Time {dup:g} is entered twice')
        except ValueError as exc:
            self._err.setText(str(exc))
            return
        if self.is_bit:
            val, changes = init, []
            for t, _ in entries:
                val = 1 - val
                changes.append((t, val))
        else:
            changes = entries
        self.result_init = init
        self.result_changes = changes
        self.accept()
