"""Dialogs that stay on the screen (docs/status_line.yml, rule "Dialogs").

install(app)      every dialog the application shows (QMessageBox, QDialog) is fitted
                  once it appears: at most 2/3 of the screen wide and 85% high, moved
                  fully onto the screen; a QMessageBox whose text is too long gets its
                  text in a scrolling area and is made wide rather than tall.
show_text(...)    a modal dialog for a long message: icon, scrolling text, OK.
"""
from __future__ import annotations

MAX_W_FRAC = 2 / 3      # of the screen's available width
MAX_H_FRAC = 0.85       # of the screen's available height
MIN_TEXT_W = 480        # px: narrower text is hard to read


def _limits(widget):
    from PySide6.QtGui import QGuiApplication
    scr = widget.screen() or QGuiApplication.primaryScreen()
    avail = scr.availableGeometry()
    return avail, int(avail.width() * MAX_W_FRAC), int(avail.height() * MAX_H_FRAC)


def _text_width(fm, text: str) -> int:
    """Pixel width of the longest line of text."""
    return max((fm.horizontalAdvance(ln) for ln in (text.splitlines() or [''])), default=0)


def _move_onto_screen(w, avail) -> None:
    g = w.frameGeometry()
    x = min(max(g.x(), avail.x()), avail.right() - g.width() + 1)
    y = min(max(g.y(), avail.y()), avail.bottom() - g.height() + 1)
    w.move(max(x, avail.x()), max(y, avail.y()))


def _fit_message_box(box, avail, max_w: int, max_h: int) -> None:
    """Give a long QMessageBox text a scrolling area; make the box wide, not tall."""
    from PySide6.QtCore import Qt
    from PySide6.QtWidgets import QLabel, QScrollArea, QFrame
    lab = box.findChild(QLabel, 'qt_msgbox_label')
    grid = box.layout()
    # Already fitted: the text is in the scrolling area, no longer in the grid. Ask the grid, not a Python
    # attribute of box: that is lost with its wrapper, and a box shown twice then got the label's position -1,
    # so addWidget was called with garbage and the UI crashed or filled memory (2026-12-22).
    if lab is None or grid is None or grid.indexOf(lab) < 0:
        return
    hint = box.sizeHint()
    text_w = _text_width(lab.fontMetrics(), lab.text()) + 40
    too_tall = hint.height() > max_h
    narrow_and_long = lab.heightForWidth(lab.width()) > 12 * lab.fontMetrics().height()
    if not (too_tall or narrow_and_long or hint.width() > max_w):
        return
    width = min(max(text_w, MIN_TEXT_W), max_w - 120)
    lab.setWordWrap(True)
    lab.setTextInteractionFlags(Qt.TextSelectableByMouse)
    lab.setMinimumWidth(0)
    lab.setMaximumWidth(16777215)
    r, c, rs, cs = grid.getItemPosition(grid.indexOf(lab))
    grid.removeWidget(lab)
    area = QScrollArea(box)
    area.setFrameShape(QFrame.NoFrame)
    area.setWidgetResizable(True)
    area.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
    area.setWidget(lab)
    text_h = lab.heightForWidth(width - 20)
    area.setFixedSize(width, min(text_h + 8, max_h - 160))
    grid.addWidget(area, r, c, rs, cs)
    box.setMinimumSize(0, 0)
    box.setMaximumSize(16777215, 16777215)
    hint = box.sizeHint()
    box.setFixedSize(min(hint.width(), max_w), min(hint.height(), max_h))


def fit(w) -> None:
    """Fit one top-level dialog to the screen (see module doc)."""
    from PySide6.QtWidgets import QMessageBox
    try:
        avail, max_w, max_h = _limits(w)
        if isinstance(w, QMessageBox):
            _fit_message_box(w, avail, max_w, max_h)
        if w.width() > max_w or w.height() > max_h:
            nw, nh = min(w.width(), max_w), min(w.height(), max_h)
            if w.minimumWidth() > nw or w.minimumHeight() > nh:
                w.setMinimumSize(min(w.minimumWidth(), nw), min(w.minimumHeight(), nh))
            if w.maximumWidth() < 16777215 and w.maximumWidth() == w.minimumWidth():
                w.setFixedSize(nw, nh)
            else:
                w.resize(nw, nh)
        _move_onto_screen(w, avail)
    except RuntimeError:            # the dialog was closed before it could be fitted
        pass


class _DialogFitter:
    """Application event filter: fit every dialog shortly after it is shown."""

    def __init__(self):
        from PySide6.QtCore import QObject, QEvent, QTimer
        from PySide6.QtWidgets import QDialog

        class F(QObject):
            def eventFilter(self, obj, ev):
                if ev.type() == QEvent.Show and isinstance(obj, QDialog) and obj.isWindow():
                    QTimer.singleShot(0, lambda o=obj: fit(o))
                return False
        self.filter = F()


_fitter = None


def install(app) -> None:
    """Fit every dialog of app to the screen when it appears (idempotent)."""
    global _fitter
    if _fitter is None:
        _fitter = _DialogFitter()
        app.installEventFilter(_fitter.filter)


def show_text(parent, title: str, text: str, level: str = 'warning') -> None:
    """Modal dialog for a message that may be long: icon, scrolling text, OK.
    Wide rather than tall; never larger than the screen limits."""
    from PySide6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel,
                                   QPlainTextEdit, QDialogButtonBox, QStyle)
    dlg = QDialog(parent)
    dlg.setWindowTitle(title)
    icon = {'warning': QStyle.SP_MessageBoxWarning, 'error': QStyle.SP_MessageBoxCritical,
            'info': QStyle.SP_MessageBoxInformation}.get(level, QStyle.SP_MessageBoxWarning)
    lay = QVBoxLayout(dlg)
    row = QHBoxLayout()
    ic = QLabel()
    ic.setPixmap(dlg.style().standardIcon(icon).pixmap(40, 40))
    row.addWidget(ic, 0)
    box = QPlainTextEdit(text)
    box.setReadOnly(True)
    box.setFrameShape(QPlainTextEdit.NoFrame)
    row.addWidget(box, 1)
    lay.addLayout(row)
    btns = QDialogButtonBox(QDialogButtonBox.Ok)
    btns.accepted.connect(dlg.accept)
    lay.addWidget(btns)
    avail, max_w, max_h = _limits(parent if parent is not None else dlg)
    fm = box.fontMetrics()
    w = min(max(_text_width(fm, text) + 120, MIN_TEXT_W), max_w)
    # wrapped line count at that width, to size the height
    per_line = max(1, (w - 120) // max(1, fm.averageCharWidth()))
    n_lines = sum(max(1, -(-len(ln) // per_line)) for ln in (text.splitlines() or ['']))
    h = min(n_lines * fm.lineSpacing() + 110, max_h)
    dlg.resize(w, max(h, 150))
    dlg.exec()
