"""The do_not_check list in a window (designer 2026-12-20): a search box over every schematic and symbol pair of the libraries, and a tick
box on each; a tick puts the pair on the list (lib/do_not_check.yaml), no tick takes it off. Every change is saved at once.

The search is fuzzy: the letters typed must appear in the name in that order, not necessarily side by side (cntr8g finds CNTR8G and
TST_CNTR8G); names where they are side by side, or at the start, come first. Run from the CarrySave root: vy tools/do_not_check_ui.py.
Explained in docs/do_not_check_ui.md; the list itself in docs/xsch_skip.md."""
import argparse, sys
from pathlib import Path
from string import Template

sys.path.insert(0, str(Path.cwd() / 'lib'))
import step_by_step as sbs
import xsch_skip as xs
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QApplication, QCheckBox, QLabel, QLineEdit, QListWidget, QListWidgetItem, QVBoxLayout, QWidget

setTmplt = lambda tmpl, dct: Template(tmpl).substitute(dct)
UI = xs.CFG['ui']


def fuzzy(query, name):
    """How well name matches what was typed: None if the letters of query do not all appear in name in that order (case ignored).
    Otherwise a score: 1 for each letter, 3 if it follows the one before directly, 5 more if the match starts the name, 10 more if query
    appears whole; less a hundredth per letter of the name, so shorter names come first among equals."""
    q = query.lower()
    n = name.lower()
    if not q: return 0.0
    score, pos, last = 0.0, 0, -2
    for ch in q:
        at = n.find(ch, pos)
        if at < 0: return None
        score += 3 if at == last + 1 else 1
        if at == 0: score += 5
        last = at
        pos = at + 1
    if q in n: score += 10
    return score - len(n) / 100


class Dialog(QWidget):
    """The window: the search box, the tick box "show only pairs on the list", the list of pairs, and a status line."""

    def __init__(self):
        super().__init__()
        self.setWindowTitle(UI['title'])
        self.resize(720, 640)
        self.keys = xs.all_keys()
        self.files = {k: '/'.join(sorted(p.suffix[1:] for p in xs.files_of(k))) for k in self.keys}
        self.data = xs.refresh()
        self.search = QLineEdit()
        self.search.setPlaceholderText(UI['search'])
        self.only = QCheckBox(UI['only'])
        self.items = QListWidget()
        self.status = QLabel()
        self.status.setWordWrap(True)
        layout = QVBoxLayout(self)
        for widget in (self.search, self.only, self.items, self.status): layout.addWidget(widget)
        self.search.textChanged.connect(self.fill)
        self.search.returnPressed.connect(self.to_list)
        self.only.toggled.connect(self.fill)
        self.items.itemChanged.connect(self.changed)
        self.fill()

    def fill(self):
        """Show the pairs that match the search, best first; those on the list first among equals; each ticked if it is on the list."""
        query = self.search.text().strip()
        listed = self.data['do_not_check']
        ranked = []
        for key in self.keys:
            score = fuzzy(query, key.split('/')[1])
            if score is None: continue
            if self.only.isChecked() and key not in listed: continue
            ranked.append((-score, key not in listed, key))
        ranked.sort()
        self.items.blockSignals(True)
        self.items.clear()
        for _, _, key in ranked:
            entry = listed.get(key)
            since = setTmplt(UI['since'], entry) if entry else ''
            item = QListWidgetItem(setTmplt(UI['row'], dict(key=key, files=self.files[key], since=since)))
            item.setData(Qt.ItemDataRole.UserRole, key)
            item.setFlags(item.flags() | Qt.ItemFlag.ItemIsUserCheckable)
            item.setCheckState(Qt.CheckState.Checked if entry else Qt.CheckState.Unchecked)
            self.items.addItem(item)
        self.items.blockSignals(False)
        self.status.setText(setTmplt(UI['status'], dict(shown=len(ranked), total=len(self.keys), listed=len(listed))))

    def to_list(self):
        """Return in the search box: go to the first pair shown, so that Space ticks it."""
        self.items.setFocus()
        self.items.setCurrentRow(0)

    def changed(self, item):
        """A tick changed: put the pair on the list or take it off, save, and say so."""
        key = item.data(Qt.ItemDataRole.UserRole)
        on = item.checkState() == Qt.CheckState.Checked
        xs.set_listed(key, on, UI['why'])
        self.data = xs.load()
        entry = self.data['do_not_check'].get(key)
        since = setTmplt(UI['since'], entry) if entry else ''
        self.items.blockSignals(True)
        item.setText(setTmplt(UI['row'], dict(key=key, files=self.files[key], since=since)))
        self.items.blockSignals(False)
        what = UI['put_on'] if on else UI['taken_off']
        self.status.setText(setTmplt(UI['saved'], dict(key=key, what=what)))


def run(query):
    """The example: the names of ui: example in xsch_skip.yaml scored against query, best first (None: no match), as the window ranks them."""
    names = UI['example']['names']
    scores = [fuzzy(query, name) for name in names]
    found = [(score, name) for score, name in zip(scores, names) if score is not None]
    ranked = sorted(found, reverse=True)
    return ranked


def main():
    """Open the window. --example: the fuzzy search of the YAML's example printed step by step; --debug: then in the debugger."""
    ap = argparse.ArgumentParser(description='The do_not_check list in a window: docs/do_not_check_ui.md')
    ap.add_argument('--example', action='store_true', help="print the fuzzy search of the YAML's example, step by step")
    ap.add_argument('--debug', action='store_true', help='then step through it in the debugger')
    ap.add_argument('--stops', default=','.join(UI['example']['stops']), help='functions to stop in, separated by commas')
    a = ap.parse_args()
    if a.example or a.debug:
        query = UI['example']['query']
        ranked = run(query)
        sbs.show_example(__file__, run, query, UI, dict(query=query), dict(ranked=ranked))
        if a.debug: sbs.debug(__file__, run, query, [s for s in a.stops.split(',') if s], UI['texts']['debug_head'])
        return
    app = QApplication(sys.argv)
    dialog = Dialog()
    dialog.show()
    sys.exit(app.exec())


if __name__ == '__main__':
    main()
