"""The list "Add signals": choose signals of a waveform file by searching their names. Used by both viewers
(SimLib view_waveforms.py, verilogParse wave_view.py) when a file is opened on its own with wv. Explained: docs/wv.md.

    chosen = pick_signals(parent, names, shown)      names already shown are left out; [] when cancelled
"""
from __future__ import annotations

from pathlib import Path
from string import Template

import yaml
from PySide6.QtCore import QItemSelectionModel, QSortFilterProxyModel, QStringListModel, Qt
from PySide6.QtWidgets import (QAbstractItemView, QApplication, QDialog, QDialogButtonBox, QLabel, QLineEdit,
                               QListView, QVBoxLayout)

setTmplt = lambda tmpl, dct : Template(tmpl).substitute(dct)
CFG = yaml.safe_load(Path(__file__).with_suffix('.yaml').read_text())


class _Words(QSortFilterProxyModel):
    """Keeps the names that contain every word typed."""
    words: list[str] = []

    def set_text(self, text: str):
        self.words = text.lower().split()
        self.invalidate()

    def filterAcceptsRow(self, row, parent):
        name = self.sourceModel().index(row, 0, parent).data().lower()
        return all(w in name for w in self.words)


class SignalPicker(QDialog):
    def __init__(self, parent, names: list[str]):
        super().__init__(parent)
        self.setWindowTitle(CFG['title'])
        self.total = len(names)
        self.search = QLineEdit(placeholderText=CFG['search'])
        self.model = _Words(self)
        self.model.setSourceModel(QStringListModel(names, self))
        self.view = QListView()
        self.view.setModel(self.model)
        self.view.setUniformItemSizes(True)                      # a file can list 100,000 names
        self.view.setSelectionMode(QAbstractItemView.ExtendedSelection)
        self.view.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.count = QLabel()
        buttons = QDialogButtonBox(QDialogButtonBox.Cancel)
        self.add = buttons.addButton(CFG['add'], QDialogButtonBox.AcceptRole)
        self.add.setDefault(True)
        box = QVBoxLayout(self)
        for w in (self.search, self.view, self.count, buttons):
            box.addWidget(w)
        self.search.textChanged.connect(self._searched)
        self.view.selectionModel().selectionChanged.connect(self._counted)
        self.view.doubleClicked.connect(self.accept)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        room = (self.screen() or QApplication.primaryScreen()).availableGeometry()
        self.resize(min(CFG['size'][0], room.width()), min(CFG['size'][1], room.height()))
        self._counted()

    def _searched(self, text: str):
        self.model.set_text(text)
        if text.strip() and self.model.rowCount():               # Enter then adds the first match
            self.view.selectionModel().setCurrentIndex(self.model.index(0, 0), QItemSelectionModel.ClearAndSelect)
        self._counted()

    def _counted(self, *_):
        chosen = len(self.view.selectionModel().selectedIndexes())
        self.add.setEnabled(chosen > 0)
        self.count.setText(setTmplt(CFG['count'], {'found': self.model.rowCount(), 'total': self.total,
                                                   'chosen': chosen}))

    def keyPressEvent(self, event):
        if event.key() == Qt.Key_Down and self.search.hasFocus():
            self.view.setFocus()
            return
        super().keyPressEvent(event)

    def chosen(self) -> list[str]:
        rows = sorted(self.view.selectionModel().selectedIndexes(), key=lambda i: i.row())
        return [i.data() for i in rows]


def pick_signals(parent, names: list[str], shown: set[str]) -> list[str]:
    """The names chosen in the list, or [] when it was cancelled."""
    dlg = SignalPicker(parent, [n for n in names if n not in shown])
    return dlg.chosen() if dlg.exec() == QDialog.Accepted else []
