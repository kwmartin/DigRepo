"""Window for choosing which dependencies of the source repos DigRepo follows.

usage: sync.py, or deps_ui.py [--sources FILE]
Left: a tree. For std28_lib repo -> folder -> test bench -> the cells it uses, level by level, read from the schematics
themselves at every start; for the other repos repo -> program -> the modules and files it uses, read from the programs.
Right, on the same row: Include, Exclude, Partial (std28_lib only), and Change: what is different in DigRepo.
Dry-run shows what an update of DigRepo would do. Update shows it too, asks, then writes the marks to
sync/updates.yml and runs sync/sync.py for the repos set up here, which copies the files, tests and commits.
The source repos are never changed. Settings and texts: sync/deps_ui.yaml.
What the marks mean: sync/dep_graph.py (Choice). The programs: sync/prog_graph.py. How to use it: docs/Help.md. Explained in docs/deps_ui.md."""
import argparse
import time
import signal
import sys
from collections import Counter
from pathlib import Path

import yaml
from PySide6.QtCore import QByteArray, QEvent, QPointF, QProcess, QRectF, Qt
from PySide6.QtGui import QAction, QColor, QFontDatabase, QKeySequence, QPainter, QPalette, QPen
from PySide6.QtWidgets import (QAbstractItemView, QApplication, QDialog, QDialogButtonBox, QHBoxLayout, QHeaderView,
                               QLabel, QLineEdit, QMainWindow, QMenu, QMessageBox, QPlainTextEdit, QPushButton, QSizePolicy,
                               QStyledItemDelegate, QTextBrowser, QToolTip, QTreeWidget, QTreeWidgetItem, QVBoxLayout, QWidget)

SYNC = Path(__file__).resolve().parent
ROOT = SYNC.parent
HELP = ROOT / 'docs' / 'Help.md'
PROG_DEPS = SYNC / 'prog_deps.yaml'                       # uses that can't be read from the programs
sys.path.insert(0, str(SYNC))
import dep_graph  # noqa: E402
import marks  # noqa: E402
import prog_graph  # noqa: E402
import sync as sync_tool  # noqa: E402  (sync/sync.py)
from dep_graph import EXCLUDE, IGNORE, INCLUDE, MARKS, setTmplt  # noqa: E402

CFG = yaml.safe_load((SYNC / 'deps_ui.yaml').read_text())
T, COLORS = CFG['texts'], CFG['colors']
KEY = Qt.UserRole            # item data: the cell, folder or repo
PATH = Qt.UserRole + 1       # item data: its place in the tree, as a list of names
REPO = Qt.UserRole + 2       # item data: the repo's name
FILLED = Qt.UserRole + 3     # item data: its children have been made
NODE = Qt.UserRole + 4       # item data of a row of a program repo: the file, folder or module; DUE, TESTS, UNUSED, UNUSED:folder
CHANGE = 1 + len(MARKS)      # the column that says what is different in DigRepo
DUE, TESTS, UNUSED = '?due_files', '?tests', '?unused'
UNMARKED = '?unmarked'       # KEY of the branch with the files that have no mark; '?group:km_lib' = one folder in it
GROUP = '?group:'


def load(path):
  """Content of a YAML file, or {}."""
  return (yaml.safe_load(path.read_text()) or {}) if path.is_file() else {}


def dump(data):
  """Data as YAML text."""
  return yaml.safe_dump(data, sort_keys=False, width=110)


def selection(name, folder):
  """(files sync.py copies of a repo by the rules of the manifest and the extras, files these name that are not there)."""
  spec = load(SYNC / 'manifest.yaml')[name]
  chosen, missing = sync_tool.select(folder, spec)
  extra, extra_missing = sync_tool.extra_files(sync_tool.head_files(folder), load(SYNC / 'extras.yaml').get(name),
                                               spec.get('exclude', []))
  return {*chosen, *extra}, missing + extra_missing


def dark_palette():
  """Dark window, so that the bright colours of the tree have a high contrast."""
  p = QPalette()
  c = {n: QColor(v) for n, v in COLORS.items()}
  for role, name in ((QPalette.Window, 'panel'), (QPalette.Base, 'background'), (QPalette.Button, 'panel'),
                     (QPalette.AlternateBase, 'panel'), (QPalette.ToolTipBase, 'panel'), (QPalette.Highlight, 'selection'),
                     (QPalette.WindowText, 'text'), (QPalette.Text, 'text'), (QPalette.ButtonText, 'text'),
                     (QPalette.ToolTipText, 'text'), (QPalette.PlaceholderText, 'later'),
                     (QPalette.HighlightedText, 'text')):
    p.setColor(role, c[name])
  return p


class Boxes(QStyledItemDelegate):
  """Draws the check boxes. Filled: marked here. Outline with a tick: follows from another mark."""

  def __init__(self, window):
    super().__init__(window)
    self.window = window

  def sizeHint(self, option, index):
    """A little more height than the text needs, so that the rows are not cramped."""
    size = super().sizeHint(option, index)
    size.setHeight(option.fontMetrics.height() + 6)
    return size

  def paint(self, painter, option, index):
    """One check box; the state is asked from Choice each time, so every place of a cell shows the same."""
    super().paint(painter, option, index)
    item = self.window.tree.itemFromIndex(index)
    choice = self.window.choices.get(item.data(0, REPO))
    if choice is None or item.data(0, KEY) is None:
      return
    column = MARKS[index.column() - 1]
    ticked, own = self.window.box(item, column)
    size = round(option.fontMetrics.height() * 0.8)
    box = QRectF(0, 0, size, size)
    box.moveCenter(QRectF(option.rect).center())
    color = QColor(COLORS[column] if ticked else COLORS['text'])
    painter.save()
    painter.setRenderHint(QPainter.Antialiasing)
    painter.setPen(QPen(color, 1.5))
    if ticked and own:
      painter.setBrush(color)
    painter.drawRoundedRect(box, 2, 2)
    if ticked:
      painter.setPen(QPen(QColor(COLORS['background']) if own else color, 2.2))
      a = box.topLeft()
      points = [(0.22, 0.52), (0.43, 0.74), (0.80, 0.28)]
      p = [QPointF(a.x() + x * size, a.y() + y * size) for x, y in points]
      painter.drawLine(p[0], p[1])
      painter.drawLine(p[1], p[2])
    painter.restore()


  def helpEvent(self, event, view, option, index):
    """Tooltip of a check box: why the row has a mark that was not set on it."""
    QToolTip.showText(event.globalPos(), self.window.why(self.window.tree.itemFromIndex(index)), view)
    return True


class Tree(QTreeWidget):
  """A click on a check box marks; it doesn't change which rows are selected."""

  def __init__(self, window):
    super().__init__()
    self.window = window

  def mousePressEvent(self, event):
    """A left click in a box column goes to Window.click."""
    index = self.indexAt(event.position().toPoint())
    if event.button() == Qt.LeftButton and index.isValid() and 0 < index.column() < CHANGE:
      item = self.itemFromIndex(index)
      if item.data(0, KEY) is not None:
        self.window.click(item, MARKS[index.column() - 1])
      return
    super().mousePressEvent(event)

  def mouseMoveEvent(self, event):
    """Moving the mouse with a button down selects nothing: only Shift or Ctrl with a click selects several rows."""
    if event.buttons() == Qt.NoButton:
      super().mouseMoveEvent(event)

  def mouseDoubleClickEvent(self, event):
    """Opens or closes a branch, except in a box column."""
    if 0 < self.indexAt(event.position().toPoint()).column() < CHANGE:
      self.mousePressEvent(event)          # two quick clicks on a box are two clicks
    else:
      super().mouseDoubleClickEvent(event)


class Window(QMainWindow):

  def __init__(self, sources, output=None, state=None, sources_file=None):
    super().__init__()
    self.sources_file = sources_file
    self.process = None                                     # the running update of DigRepo
    self.output = Path(output or ROOT / CFG['output'])
    self.state_file = Path(state or ROOT / CFG['state'])
    self.setWindowTitle(T['title'])
    self.graphs, self.choices = {}, {}
    self.copies = {}                                        # repo -> paths of its files in DigRepo
    self.listed = {}                                        # repo -> what the branch without marks shows
    self.messages = {}                                      # title -> the open message with that title
    saved, written = load(self.state_file), load(self.output)
    self.written = {name: self._marks(entry) for name, entry in written.items()}
    drafts = saved.get('marks', {}) if saved.get('written') == written else {}   # a newer updates.yml wins
    for cfg in CFG['repos']:
      if 'folders' in cfg:
        graph = dep_graph.Graph(sources[cfg['name']], cfg, CFG['xschem_sharedir'], CFG['xschemrc'])
        graph.scan()
        self.graphs[cfg['name']] = graph
        self.read_copies(cfg['name'])
        marks = drafts.get(cfg['name'], self.written.get(cfg['name'], {}))
        self.choices[cfg['name']] = dep_graph.Choice(graph, marks)
    programs = [cfg for cfg in CFG['repos'] if 'look_in' in cfg]
    self.programs = prog_graph.Programs(programs, sources, ROOT, selection, load(PROG_DEPS))
    self.programs.scan()
    self.include_copies()
    self.changes = {}                                       # repo with marks -> (states, states beneath, counts of files)
    self.find_changes()
    self._build()
    self.fill()
    self.open_paths(saved.get('open', [[CFG['repos'][0]['name']]]))
    if saved.get('geometry'):
      self.restoreGeometry(QByteArray.fromHex(saved['geometry'].encode()))
    else:
      self.resize(1, 800)                                   # as narrow as its contents allow
    self.fit_width()
    self.tree.verticalScrollBar().setValue(saved.get('scroll', 0))
    self.show_status()

  # ── the window ────────────────────────────────────────────────────────────

  def _build(self):
    """Tree, colour legend, Help menu, four buttons and status line."""
    self.tree = tree = Tree(self)
    tree.setColumnCount(1 + CHANGE)
    tree.setHeaderLabels(T['columns'])
    tree.setSelectionMode(QAbstractItemView.ExtendedSelection)
    tree.setUniformRowHeights(True)
    tree.setContextMenuPolicy(Qt.CustomContextMenu)
    tree.customContextMenuRequested.connect(self.context_menu)
    tree.itemExpanded.connect(self.on_expanded)
    tree.itemCollapsed.connect(self.on_collapsed)
    header = tree.header()
    header.setStretchLastSection(False)
    header.setMinimumSectionSize(10)
    header.setSectionsMovable(False)
    metrics = header.fontMetrics()
    self.boxes = Boxes(self)
    for i, mark in enumerate(MARKS, 1):
      tree.headerItem().setTextAlignment(i, Qt.AlignCenter)
      tree.headerItem().setToolTip(i, T['tip_columns'][mark])
      header.setSectionResizeMode(i, QHeaderView.Fixed)
      header.resizeSection(i, metrics.horizontalAdvance(T['columns'][i]) + 28)
      tree.setItemDelegateForColumn(i, self.boxes)
    header.setSectionResizeMode(0, QHeaderView.Fixed)
    header.setSectionResizeMode(CHANGE, QHeaderView.Fixed)
    tree.headerItem().setToolTip(CHANGE, T['tip_columns']['change'])

    legend = QHBoxLayout()
    legend.setSpacing(16)
    for kind in CFG['legend']:
      label = QLabel(T['kinds'][kind])
      label.setStyleSheet(f'color: {COLORS[kind]}')
      legend.addWidget(label)
    legend.addStretch()
    self.help_button = QPushButton(T['help'])
    self.help_button.setMenu(self.help_menu())
    legend.addWidget(self.help_button)

    self.filter = QLineEdit()
    self.filter.setPlaceholderText(T['filter'])
    self.filter.setToolTip(T['tip_filter'])
    self.filter.setClearButtonEnabled(True)
    self.filter.textChanged.connect(self.on_filter)
    find = QAction(self)
    find.setShortcut(QKeySequence.Find)
    find.triggered.connect(self.filter.setFocus)
    self.addAction(find)

    self.update_button = QPushButton(T['update'])
    self.update_button.setToolTip(setTmplt(T['tip_update'], {'output': self.output}))
    self.update_button.clicked.connect(self.update_digrepo)
    self.dry_button = QPushButton(T['dry_run'])
    self.dry_button.setToolTip(T['tip_dry_run'])
    self.dry_button.clicked.connect(self.dry_run)
    self.broken = QPushButton(T['broken'])
    self.broken.setToolTip(T['tip_broken'])
    self.broken.setCheckable(True)
    self.broken.setStyleSheet(setTmplt('QPushButton:checked {background: $fault; color: $background}', COLORS))
    self.broken.toggled.connect(self.on_broken)
    self.before = [], 0                                     # open branches and scroll position before 'Broken TBs'
    buttons = QHBoxLayout()
    buttons.addWidget(self.broken)
    self.refresh_button = QPushButton(T['refresh'])
    self.refresh_button.setToolTip(T['tip_refresh'])
    self.refresh_button.setShortcut(QKeySequence('F5'))
    self.refresh_button.clicked.connect(self.refresh_all)
    buttons.addWidget(self.refresh_button)
    buttons.addStretch()
    buttons.addWidget(self.dry_button)
    buttons.addWidget(self.update_button)

    central = QWidget()
    self.layout_ = QVBoxLayout(central)
    self.layout_.setContentsMargins(10, 8, 10, 6)
    self.layout_.setSpacing(8)
    self.layout_.addLayout(legend)
    self.layout_.addWidget(self.filter)
    self.layout_.addWidget(tree, 1)
    self.layout_.addLayout(buttons)
    self.setCentralWidget(central)
    self.statusBar().setSizeGripEnabled(True)
    self.status = QLabel()
    self.status.setContentsMargins(8, 0, 0, 0)
    self.status.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Preferred)   # a long text never widens the window
    self.statusBar().addWidget(self.status, 1)
    leave = QAction(self)
    leave.setShortcut(QKeySequence('Ctrl+Q'))
    leave.triggered.connect(self.close)
    self.addAction(leave)

  def add(self, parent, text, kind, repo, key, name, has_children):
    """One row. key None: a row without check boxes."""
    item = QTreeWidgetItem(parent, [text])
    item.setForeground(0, QColor(COLORS[kind]))
    item.setData(0, KEY, key)
    item.setData(0, REPO, repo)
    above = parent.data(0, PATH) if isinstance(parent, QTreeWidgetItem) else []
    item.setData(0, PATH, above + [name])
    if has_children:
      item.setChildIndicatorPolicy(QTreeWidgetItem.ShowIndicator)
    return item

  def fill(self):
    """The top of the tree; a branch's children are made when it is opened."""
    self.tree.clear()
    for cfg in CFG['repos']:
      name = cfg['name']
      if name in self.graphs:
        self.add(self.tree, name, 'repo', name, name, name, True)
      elif name in self.programs.repos:
        self.add(self.tree, name, 'repo', name, None, name, True).setData(0, NODE, name)
      else:
        self.add(self.tree, setTmplt(T['later'], {'name': name}), 'later', name, None, name, False)
    self.show_changes()

  def fill_children(self, item):
    """The rows beneath one branch, made the first time it is opened."""
    if item.data(0, FILLED):
      return
    item.setData(0, FILLED, True)
    if item.data(0, NODE):
      self.fill_programs(item)
    else:
      self.fill_cells(item)
    self.show_changes(item)

  def fill_programs(self, item):
    """fill_children for the repos with programs: programs, tests, files nothing leads to, and what each file uses."""
    programs, repo, node = self.programs, item.data(0, REPO), item.data(0, NODE)
    if node == repo:
      self.add_group(item, DUE, 'tip_due')
      for key in programs.programs(repo):
        self.add_node(item, key)
      self.add_group(item, TESTS, 'tip_tests')
      self.add_group(item, UNUSED, 'tip_unused')
    elif node == UNUSED:
      for folder, keys in programs.unused(repo).items():
        row = self.add(item, T['group_top'] if folder == '.' else folder, 'group', repo, None, folder, True)
        row.setData(0, NODE, f'{UNUSED}:{folder}')
    elif node.startswith('?'):
      for key in self.group(repo, node):
        self.add_node(item, key)
    else:
      for key in programs.nodes[node].uses:
        self.add_node(item, key)
    if node == repo or node.startswith('?'):
      self.apply_filter()

  def group(self, repo, node):
    """The files in a branch that is not a file itself: to update, tests, not used (all, or those of one folder)."""
    if node == DUE:
      return self.programs.due(repo)
    if node == TESTS:
      return self.programs.tests(repo)
    return [k for folder, keys in self.programs.unused(repo).items() for k in keys if node in (UNUSED, f'{UNUSED}:{folder}')]

  def add_group(self, parent, node, tip):
    """The row of such a branch; none if it is empty."""
    n = len(self.group(parent.data(0, REPO), node))
    if n:
      row = self.add(parent, setTmplt(T[node[1:]], {'n': n}), 'unmarked', parent.data(0, REPO), None, node, True)
      row.setData(0, NODE, node)
      row.setToolTip(0, T[tip])

  def add_node(self, parent, key):
    """One file, folder or Swift module; REPO stays that of the branch, the row says when the file is in another repo."""
    programs, repo = self.programs, parent.data(0, REPO)
    node = programs.nodes[key]
    kind = {'module': 'circuit', 'swift': 'circuit', 'file': 'file', 'folder': 'folder'}[node.kind]
    state = programs.state.get(key, [])
    if prog_graph.MISSING in state:
      kind = 'fault'
    elif prog_graph.NOT_COPIED in state:
      kind = 'later'
    elif parent.data(0, NODE) in (repo, TESTS):
      kind = 'bench'
    text = key.split(':')[-1] if node.kind == 'swift' else node.path
    if node.kind == 'folder':
      text = setTmplt(T['folder'], {'name': text, 'n': len(node.uses)})
    if node.repo != repo:
      text = setTmplt(T['other_repo'], {'name': text, 'repo': node.repo})
    row = self.add(parent, text, kind, repo, None, key, bool(node.uses))
    row.setData(0, NODE, key)
    tip = setTmplt(T['tip_file'], {'source': programs.full(key), 'copy': ROOT / programs.repos[node.repo]['dest'] / node.path})
    if key in programs.unclear:
      tip += setTmplt(T['tip_unclear'], {'names': ', '.join(programs.unclear[key])})
    row.setToolTip(0, tip)

  def fill_cells(self, item):
    """fill_children for a repo with marks."""
    repo, key = item.data(0, REPO), item.data(0, KEY)
    graph = self.graphs[repo]
    folder = graph.cfg['bench_folder']
    if key == repo:
      self.add(item, folder, 'folder', repo, folder, folder, True)
      row = self.add(item, '', 'unmarked', repo, None, UNMARKED, True)
      row.setToolTip(0, T['tip_unmarked'])
      self.show_unmarked_count()
      return
    if key is None and item.data(0, PATH)[-1] == UNMARKED:
      self.listed[repo] = dep_graph.unmarked(self.choices[repo], self.copies[repo])
      for group in self.listed[repo]:
        self.add(item, T['group_top'] if group == '.' else group, 'group', repo, GROUP + group, group, True)
      self.apply_filter()
      return
    if key.startswith(GROUP):
      for child, files in self.listed[repo][key[len(GROUP):]].items():
        cell = graph.cells[child]
        text = Path(child).name if cell.kind == 'file' else cell.name
        kind = 'fault' if graph.faults(child) else cell.kind
        row = self.add(item, text, kind, repo, child, child, bool(cell.uses or cell.faults))
        row.setToolTip(0, '\n'.join(str(ROOT / graph.cfg['dest'] / f) for f in files))
      self.apply_filter()
      return
    if key == folder:
      children = graph.benches
    else:
      children = graph.cells[key].uses
      for fault in graph.cells[key].faults:
        text, tip = self.fault_texts(repo, fault)
        row = self.add(item, text, 'fault', repo, None, fault.ref, False)
        row.setToolTip(0, tip)
    for child in children:
      cell = graph.cells[child]
      kind = 'fault' if graph.faults(child) else cell.kind
      row = self.add(item, cell.name, kind, repo, child, child, bool(cell.uses or cell.faults))
      row.setToolTip(0, '\n'.join(graph.full(f) for f in cell.files))
    if key == folder:
      self.apply_filter()

  def fault_texts(self, repo, fault):
    """(row, tooltip) of a file that is not in the repo: the cell's name as in the other rows, then the file and what is
    wrong with it. The tooltip also names the repo's cells with the same name, which are other files."""
    path = Path(fault.ref)
    values = {'name': path.stem if path.suffix in ('.sym', '.sch') else path.name, 'ref': fault.ref, 'repo': repo}
    graph = self.graphs[repo]
    same = [graph.full(f) for c in graph.cells.values() for f in c.files if Path(f).name == path.name]
    tip = fault.found or fault.ref
    if same:
      tip += '\n' + setTmplt(T['tip_same_name'], {**values, 'files': '\n'.join(same)})
    return setTmplt(T['fault_row_outside' if fault.found else 'fault_row'], values), tip

  def on_expanded(self, item):
    """A branch was opened."""
    self.fill_children(item)
    self.fit_width()
    self.save_state()

  def on_collapsed(self, item):
    """A branch was closed. The one without marks is made anew at the next opening."""
    if item.data(0, PATH)[-1] == UNMARKED:
      item.takeChildren()
      item.setData(0, FILLED, False)
      item.setChildIndicatorPolicy(QTreeWidgetItem.ShowIndicator)
    self.save_state()

  def read_copies(self, repo):
    """The files DigRepo has now of one repo. Returns True if they changed."""
    graph = self.graphs[repo]
    paths = set(dep_graph.copy_blobs(ROOT, graph.cfg['dest']))
    changed = paths != self.copies.get(repo)
    self.copies[repo] = paths
    graph.add_files(sorted(paths))
    return changed

  def in_digrepo(self, repo, key):
    """True if the row is a test bench of which DigRepo has a file now."""
    graph = self.graphs[repo]
    return key in graph.benches and any(f in self.copies[repo] for f in graph.cells[key].files)

  def include_copies(self):
    """Mark Include every test bench DigRepo has that has no mark, so that the ticks in Include show what DigRepo has.
    One with a fault can't be included; box() shows it."""
    for name, choice in self.choices.items():
      for bench in choice.graph.benches:
        if self.in_digrepo(name, bench) and choice.status(bench)[0] is None and not any(choice.problems(bench)):
          choice.set(bench, INCLUDE)

  def show_unmarked_count(self):
    """The number of files without a mark, in the row of that branch."""
    for i in range(self.tree.topLevelItemCount()):
      top = self.tree.topLevelItem(i)
      for row in (top.child(j) for j in range(top.childCount())):
        if row.data(0, PATH)[-1] == UNMARKED:
          repo = row.data(0, REPO)
          groups = dep_graph.unmarked(self.choices[repo], self.copies[repo]).values()
          n = sum(len(files) for cells in groups for files in cells.values())
          row.setText(0, setTmplt(T['unmarked'], {'n': n}))

  # ── what is different in DigRepo ──────────────────────────────────────────

  def find_changes(self):
    """Compare DigRepo's copy of the repos with marks with their sources; the programs do it in their scan()."""
    for name, choice in self.choices.items():
      self.changes[name] = dep_graph.changes(choice, ROOT, choice.graph.cfg['dest'])

  def states(self, item):
    """(the STATES of the row's own file or cell, Counter of those beneath it)"""
    repo, node, key = item.data(0, REPO), item.data(0, NODE), item.data(0, KEY)
    if node:
      p = self.programs
      if node == repo:
        return [], p.total(repo)
      if node.startswith('?'):
        return [], Counter() if node == DUE else p.inside(self.group(repo, node))
      return p.state.get(node, []), p.below.get(node, Counter())
    if key is None or repo not in self.changes:
      return [], Counter()
    state, below, total = self.changes[repo]
    if key in (repo, self.graphs[repo].cfg['bench_folder']):
      return [], total
    if key.startswith(GROUP):
      return [], Counter()                                  # files without a mark are not compared
    return state.get(key, []), below.get(key, Counter())

  @staticmethod
  def counted(counter):
    """2 changed, 1 new"""
    return ', '.join(setTmplt(T['count'], {'n': counter[s], 'state': T['states'][s]}) for s in prog_graph.STATES if counter[s])

  def show_changes(self, parent=None):
    """Fill in the column Change of the rows beneath a branch, or of all rows."""
    if parent is None:
      rows = [self.tree.topLevelItem(i) for i in range(self.tree.topLevelItemCount())]
      todo = list(rows)
      while todo:
        item = todo.pop()
        below = [item.child(i) for i in range(item.childCount())]
        rows += below
        todo += below
    else:
      rows = [parent.child(i) for i in range(parent.childCount())]
    for item in rows:
      own, below = self.states(item)
      text = [T['states'][s] for s in own]
      if below:
        top = item.parent() is None
        text.append(self.counted(below) if top else setTmplt(T['below'], {'list': self.counted(below)}))
      item.setText(CHANGE, ', '.join(text))
      item.setForeground(CHANGE, QColor(COLORS['later' if own == [prog_graph.NOT_COPIED] else 'change']))
      item.setToolTip(CHANGE, '\n'.join(T['tip_states'][s] for s in own))

  # ── filter ────────────────────────────────────────────────────────────────

  def matches(self, text):
    """True if a name contains the text of the filter line (capitals or not)."""
    return self.filter.text().strip().lower() in text.lower()

  def filtering(self):
    """True if the filter line or the button 'Broken TBs' hides test benches."""
    return self.broken.isChecked() or bool(self.filter.text().strip())

  def shown(self, repo, bench):
    """True if the filter line and the button 'Broken TBs' let this test bench be seen."""
    graph = self.graphs[repo]
    return self.matches(graph.cells[bench].name) and (not self.broken.isChecked() or bool(graph.faults(bench)))

  def on_broken(self, on):
    """The button 'Broken TBs': only the broken test benches, or everything again as it was before."""
    bar = self.tree.verticalScrollBar()
    if on:
      self.before = self.opened(), bar.value()
    self.on_filter()
    if not on and not self.filtering():
      opened, scroll = self.before
      for i in range(self.tree.topLevelItemCount()):
        top = self.tree.topLevelItem(i)
        for item in [top.child(j) for j in range(top.childCount())] + [top]:
          if item.data(0, KEY) is not None and item.data(0, PATH) not in opened:
            item.setExpanded(False)
      self.fit_width()
      bar.setValue(scroll)

  def on_filter(self):
    """What the filter shows has changed: open the test benches and show those that match."""
    if self.filtering():
      for i in range(self.tree.topLevelItemCount()):
        top = self.tree.topLevelItem(i)
        if top.data(0, KEY) is not None:
          top.setExpanded(True)
          top.child(0).setExpanded(True)
        elif top.data(0, NODE) and not self.broken.isChecked():
          top.setExpanded(True)
    self.apply_filter()
    self.fit_width()
    self.show_status()

  def apply_filter(self):
    """Hide the test benches and the files without a mark whose name doesn't match, and folders left empty.
    With 'Broken TBs' on, also the test benches without a fault and the whole branch without marks."""
    for i in range(self.tree.topLevelItemCount()):
      top = self.tree.topLevelItem(i)
      if top.data(0, NODE):
        top.setHidden(self.broken.isChecked())              # that button is about test benches
        self.filter_programs(top)
        continue
      for branch in (top.child(j) for j in range(top.childCount())):
        branch.setHidden(self.broken.isChecked() and branch.data(0, KEY) is None)
        for row in (branch.child(j) for j in range(branch.childCount())):
          if branch.data(0, KEY) is None:
            names = self.listed[row.data(0, REPO)][row.data(0, KEY)[len(GROUP):]]
            row.setHidden(not any(self.matches(Path(k).name) for k in names))
            for cell in (row.child(j) for j in range(row.childCount())):
              cell.setHidden(not self.matches(Path(cell.data(0, KEY)).name))
          else:
            row.setHidden(not self.shown(row.data(0, REPO), row.data(0, KEY)))

  def filter_programs(self, branch):
    """apply_filter for a repo with programs: a program, test or unused file is shown if its name matches."""
    repo = branch.data(0, REPO)
    name = lambda key: key.split(':')[-1].removeprefix(f'{repo}/')
    for row in (branch.child(i) for i in range(branch.childCount())):
      node = row.data(0, NODE)
      row.setHidden(not any(self.matches(name(k)) for k in (self.group(repo, node) if node.startswith('?') else [node])))
      if node.startswith('?'):
        self.filter_programs(row)

  def members(self, repo, key):
    """The cells a mark on this row is given to: the row itself, but the cells in a folder without marks, and
    while a filter is in use only the test benches shown instead of their folder or repo."""
    graph = self.graphs[repo]
    if key.startswith(GROUP):
      choice = self.choices[repo]                           # not the cells that got a mark from another one
      return [k for k in self.listed[repo][key[len(GROUP):]]
              if self.matches(Path(k).name) and (k in choice.marks or not choice.status(k)[0])]
    if key in (repo, graph.cfg['bench_folder']) and self.filtering():
      return [b for b in graph.benches if self.shown(repo, b)]
    return [key]

  def status_of(self, item):
    """(mark, set by hand here?) of a row; a folder without marks has the mark all its cells got."""
    repo, key = item.data(0, REPO), item.data(0, KEY)
    if not key.startswith(GROUP):
      return self.choices[repo].status(key)
    marks = {self.choices[repo].status(k)[0] for k in self.members(repo, key)}
    return (marks.pop() if len(marks) == 1 else None), False

  def box(self, item, column):
    """(ticked, filled) of a check box. Include stays ticked as long as DigRepo has the test bench: also when it is marked
    Exclude, until Update has removed it, and when a fault keeps it from being updated (outlined)."""
    mark, own = self.status_of(item)
    if column == INCLUDE and mark in (None, EXCLUDE) and self.in_digrepo(item.data(0, REPO), item.data(0, KEY)):
      return True, mark == EXCLUDE
    return mark == column, own

  def fit_width(self):
    """The first and the last column as wide as their widest row, and the window wide enough for all columns."""
    widest, change = 0, 0
    metrics = self.tree.fontMetrics()
    for item, depth in self.rows():
      width = metrics.horizontalAdvance(item.text(0)) + (depth + 1) * self.tree.indentation()
      widest = max(widest, width)
      change = max(change, metrics.horizontalAdvance(item.text(CHANGE)))
    header = self.tree.header()
    header.resizeSection(0, widest + 24)
    header.resizeSection(CHANGE, max(change, metrics.horizontalAdvance(T['columns'][CHANGE])) + 24)
    bar = self.tree.verticalScrollBar().sizeHint().width()
    margins = self.layout_.contentsMargins()
    need = header.length() + bar + margins.left() + margins.right() + 6
    limit = self.screen().availableGeometry().width() if self.screen() else need
    if self.width() < need:
      self.resize(min(need, limit), self.height())

  def rows(self):
    """(item, depth) of every row whose branches above are open."""
    def walk(item, depth):
      if item.isHidden():
        return
      yield item, depth
      if item.isExpanded():
        for i in range(item.childCount()):
          yield from walk(item.child(i), depth + 1)
    for i in range(self.tree.topLevelItemCount()):
      yield from walk(self.tree.topLevelItem(i), 0)

  def open_paths(self, paths):
    """Open the branches named, each a list of names from the repo down; one that is gone is left out."""
    wanted = {tuple(p) for p in paths}
    self.tree.blockSignals(True)
    todo = [self.tree.topLevelItem(i) for i in range(self.tree.topLevelItemCount())]
    while todo:
      item = todo.pop()
      if tuple(item.data(0, PATH)) in wanted and (item.data(0, REPO) in self.graphs or item.data(0, NODE)):
        self.fill_children(item)
        item.setExpanded(True)
        todo += [item.child(i) for i in range(item.childCount())]
    self.tree.blockSignals(False)

  # ── marks ─────────────────────────────────────────────────────────────────

  def targets(self, item):
    """The selected rows when item is one of them, else item alone: [(repo, cell)], each once.
    A repo or folder is marked only by a click on its own row, and then alone: a block of selected rows
    must not mark everything by accident. A row hidden by the filter is never marked."""
    chosen = [item]
    if item.isSelected() and not self.is_folder(item):
      chosen = [i for i in self.tree.selectedItems() if not self.is_folder(i)]
    shown = [i for i in chosen if i.data(0, KEY) is not None and not self.hidden(i)]
    return list(dict.fromkeys((i.data(0, REPO), k) for i in shown
                              for k in self.members(i.data(0, REPO), i.data(0, KEY))))

  def is_folder(self, item):
    """True for a row that stands for many cells: a repo, its test bench folder, a folder without marks."""
    repo, key = item.data(0, REPO), item.data(0, KEY)
    return key is not None and (key in (repo, self.graphs[repo].cfg['bench_folder']) or key.startswith(GROUP))

  @staticmethod
  def hidden(item):
    """True if the filter hides the row or a branch above it."""
    while item is not None:
      if item.isHidden():
        return True
      item = item.parent()
    return False

  def click(self, item, mark):
    """A click on a check box; on a selected row it counts for all selected rows but folders."""
    choice = self.choices[item.data(0, REPO)]
    members = self.members(item.data(0, REPO), item.data(0, KEY))
    on = any(choice.status(k)[0] != mark for k in members)
    self.apply(self.targets(item), mark if on else None)

  def apply(self, targets, mark, whole=False):
    """Give each target the mark (None: no mark). whole: '... all', marks beneath it are taken away first."""
    refused, kept, note = [], [], ''
    for repo, key in targets:
      choice = self.choices[repo]
      name = key.rsplit('/', 1)[-1]
      before = dict(choice.marks)
      if mark is None and not whole and choice.status(key)[0] == INCLUDE and self.in_digrepo(repo, key):
        note = setTmplt(T['still_there'], {'name': name})
        continue
      if whole:
        choice.clear_beneath(key)
      if mark == INCLUDE:
        benches = key in (repo, choice.graph.cfg['bench_folder'])
        bad = [b for b in (choice.graph.benches if benches else [key]) if any(choice.problems(b))]
        refused += [(repo, b) for b in bad]
        if bad and not benches:
          choice.marks = before
          choice.refresh()
          continue
      if mark == EXCLUDE:
        users = choice.needed_by(key)
        if users:
          choice.marks = before
          choice.refresh()
          kept.append((name, users))
          continue
      choice.set(key, mark)
      if mark is None and choice.status(key)[0]:               # still marked from above
        users = choice.needed_by(key)
        if users:
          note = setTmplt(T['needed'], {'name': name, 'users': self.names(users)})
        else:
          choice.set(key, IGNORE)
      if mark == EXCLUDE and key in choice.graph.cells:
        n = sum(choice.status(k)[0] == INCLUDE for k in choice.graph.reach([key]) if k != key)
        note = setTmplt(T['kept'], {'name': name, 'n': n}) if n else note
    self.include_copies()
    self.find_changes()
    self.show_changes()
    self.tree.viewport().update()
    self.save_state()
    self.show_unmarked_count()
    self.show_status(note)
    if refused:
      self.tell(T['refused_title'], self.refusal(list(dict.fromkeys(refused))))      # each once
    if kept:
      lines = [setTmplt(T['exclude_line'], {'name': name, 'users': self.names(users, 8)}) for name, users in kept]
      self.tell(T['exclude_title'], setTmplt(T['exclude_refused'], {'list': '\n'.join(lines)}))

  def context_menu(self, pos):
    """Right click on a branch."""
    item = self.tree.itemAt(pos)
    if item is None or item.data(0, KEY) is None:
      return
    menu = QMenu(self.tree)
    actions = {menu.addAction(T['menu'][m]): m for m in (INCLUDE, EXCLUDE, IGNORE)}
    action = menu.exec(self.tree.viewport().mapToGlobal(pos))
    if action in actions:
      self.mark_all(item, actions[action])

  def mark_all(self, item, mark):
    """Update all, Exclude all, Ignore all: the branch and everything beneath it."""
    self.apply(self.targets(item), None if mark == IGNORE else mark, whole=True)

  # ── texts ─────────────────────────────────────────────────────────────────

  def tell(self, title, text, action=None):
    """A dialog with the text; no line is broken, so a full file name can be read and copied.
    Without action: a message; it stays open beside the window, which can be used meanwhile. A new message
    takes the place of the one with the same title.
    action: the text of a button that goes on; the window waits, and True is returned if it was pressed."""
    dialog = QDialog(self)
    dialog.setWindowTitle(title)
    view = QPlainTextEdit(text)
    view.setReadOnly(True)
    view.setLineWrapMode(QPlainTextEdit.NoWrap)
    view.setFont(QFontDatabase.systemFont(QFontDatabase.FixedFont))
    close = QDialogButtonBox(QDialogButtonBox.Cancel if action else QDialogButtonBox.Close)
    close.rejected.connect(dialog.reject)
    if action:
      close.addButton(action, QDialogButtonBox.AcceptRole)
      close.accepted.connect(dialog.accept)
    layout = QVBoxLayout(dialog)
    layout.addWidget(view)
    layout.addWidget(close)
    lines = text.splitlines()
    metrics = view.fontMetrics()
    width = max(metrics.horizontalAdvance(line) for line in lines) + 70
    height = (len(lines) + 2) * metrics.lineSpacing() + 80
    room = self.screen().availableGeometry()
    dialog.resize(min(width, int(room.width() * 0.8)), min(height, int(room.height() * 0.8)))
    if action:
      return dialog.exec() == QDialog.Accepted
    self.open_beside(title, dialog)
    return False

  def open_beside(self, title, dialog):
    """Open a dialog that stays beside the window, in the place of the one with the same title."""
    if title in self.messages:
      self.messages[title].close()
    self.messages[title] = dialog
    dialog.show()

  def help_menu(self):
    """The Help menu: the whole of docs/Help.md (F1), then one line for each of its sections."""
    menu = QMenu(self)
    whole = menu.addAction(T['help_all'], lambda: self.show_help())
    whole.setShortcut(QKeySequence('F1'))
    self.addAction(whole)                                   # so that F1 works while the menu is closed
    menu.addSeparator()
    for line in HELP.read_text().splitlines():
      if line.startswith('## '):
        menu.addAction(line[3:], lambda section=line[3:]: self.show_help(section))
    return menu

  def show_help(self, section=None):
    """Show docs/Help.md beside the window, at the section with this heading or at the top."""
    dialog = QDialog(self)
    dialog.setWindowTitle(T['help_title'])
    view = QTextBrowser()
    layout = QVBoxLayout(dialog)
    layout.addWidget(view)
    close = QDialogButtonBox(QDialogButtonBox.Close)
    close.rejected.connect(dialog.reject)
    layout.addWidget(close)
    view.setMarkdown(HELP.read_text())
    room = self.screen().availableGeometry()
    dialog.resize(min(900, int(room.width() * 0.8)), min(900, int(room.height() * 0.8)))
    self.open_beside(T['help_title'], dialog)
    block = view.document().begin()
    while section and block.isValid():
      if block.blockFormat().headingLevel() and block.text() == section:
        top = view.document().documentLayout().blockBoundingRect(block).top()
        view.verticalScrollBar().setValue(int(top))
        break
      block = block.next()

  def names(self, keys, most=3):
    """Short list of cell names: A, B, C and 4 more."""
    text = ', '.join(k.rsplit('/', 1)[-1] for k in keys[:most])
    return text + (setTmplt(T['and_more'], {'n': len(keys) - most}) if len(keys) > most else '')

  def problem_text(self, repo, key):
    """Everything that stops one cell from being included, with full file names."""
    choice = self.choices[repo]
    graph = choice.graph
    faults, blocked = choice.problems(key)
    out = []
    for chain, fault in faults:
      through = [graph.full(next((f for f in graph.cells[k].files if f.endswith('.sch')), graph.cells[k].files[0]))
                 for k in chain]
      ref = fault.ref.removeprefix('../').removeprefix(f'{graph.repo.name}/')
      values = {'repo': repo, 'file': fault.found or graph.full(ref), 'where': graph.full(fault.where),
                'chain': '\n      '.join(through)}
      out.append(setTmplt(T['fault_outside' if fault.found else 'fault_missing'], values))
    for k in blocked:
      out.append(setTmplt(T['fault_excluded'], {'files': '\n      '.join(graph.full(f) for f in graph.cells[k].files)}))
    return '\n'.join(out)

  def refusal(self, refused, template=None):
    """Text of the dialog for the cells that can't be included."""
    if len(refused) == 1 and not template:
      repo, key = refused[0]
      return setTmplt(T['refused'], {'name': key.rsplit('/', 1)[-1], 'list': self.problem_text(repo, key)})
    each = [setTmplt(T['bench'], {'name': k.rsplit('/', 1)[-1], 'list': self.problem_text(r, k)}) for r, k in refused]
    return setTmplt(template or T['refused_many'], {'n': len(refused), 'list': '\n'.join(each)})

  def show_status(self, note=''):
    """The status line: a note, else the number of included test benches and their files."""
    benches = files = 0
    for choice in self.choices.values():
      included = choice.of(INCLUDE)
      benches += sum(choice.graph.cells[k].kind == 'bench' for k in included)
      files += sum(len(choice.graph.cells[k].files) for k in included)
    if not note and self.filtering():
      every = [(name, b) for name, g in self.graphs.items() for b in g.benches]
      text = T['filtered_broken' if self.broken.isChecked() else 'filtered']
      note = setTmplt(text, {'n': sum(self.shown(*b) for b in every), 'all': len(every)})
    unwritten = T['unwritten'] if self.unwritten() else ''
    values = {'benches': benches, 'files': files, 'unwritten': unwritten, 'due': self.due()}
    self.status.setText(note or setTmplt(T['status'], values))
    self.status.setToolTip(self.status.text())

  def due(self):
    """For the status line: the repos whose copy in DigRepo is not up to date."""
    totals = {name: total for name, (_, _, total) in self.changes.items()}
    totals.update({name: self.programs.total(name) for name in self.programs.repos})
    parts = [setTmplt(T['due_repo'], {'repo': name, 'list': self.counted(total)}) for name, total in totals.items() if total]
    return setTmplt(T['due'], {'list': ', '.join(parts)}) if parts else ''

  def why(self, item):
    """Why a row has its mark."""
    choice, key = self.choices.get(item.data(0, REPO)), item.data(0, KEY)
    if choice is None or key is None:
      return ''
    mark, own = self.status_of(item)
    if mark is None and self.in_digrepo(item.data(0, REPO), key):
      return T['tip_not_updated']
    if mark is None or own:
      return ''
    users = choice.needed_by(key) if mark == INCLUDE else []
    return setTmplt(T['tip_needed'], {'users': self.names(users)}) if users else T['tip_from']

  # ── files ─────────────────────────────────────────────────────────────────

  @staticmethod
  def _marks(entry):
    """{key: mark} from a repo's entry in updates.yml ({mark: [keys]})."""
    return {k: m for m, keys in (entry or {}).items() for k in keys or []}

  def as_file(self):
    """The content of updates.yml: per repo, the cells of each mark."""
    out = {}
    for name, choice in self.choices.items():
      out[name] = {m: sorted((k for k, v in choice.marks.items() if v == m), key=dep_graph.natural)
                   for m in MARKS + (IGNORE,)}
      if not out[name][IGNORE]:
        del out[name][IGNORE]
    return out

  def unwritten(self):
    """True if the marks differ from updates.yml."""
    return any(c.marks != self.written.get(n, {}) for n, c in self.choices.items())

  def opened(self):
    """The open branches, each a list of names from the repo down."""
    every = [self.tree.topLevelItem(i) for i in range(self.tree.topLevelItemCount())]
    out = []
    while every:
      item = every.pop(0)
      if item.isExpanded():
        out.append(item.data(0, PATH))
        every += [item.child(i) for i in range(item.childCount())]
    return out

  def save_state(self):
    """What the next start needs: open branches, marks, window size."""
    data = {'geometry': bytes(self.saveGeometry().toHex()).decode(), 'scroll': self.tree.verticalScrollBar().value(),
            'written': load(self.output), 'marks': {n: c.marks for n, c in self.choices.items()},
            'open': self.opened()}
    self.state_file.parent.mkdir(parents=True, exist_ok=True)
    self.state_file.write_text(dump(data))

  def refresh_all(self):
    """The Refresh button: read everything again, changed or not, and say when and what was found."""
    self.refresh(everything=True)
    every = [bool(g.faults(b)) for g in self.graphs.values() for b in g.benches]
    self.show_status(setTmplt(T['refreshed'], {'time': time.strftime('%H:%M:%S'), 'all': len(every), 'n': sum(every)}))

  def refresh(self, everything=False):
    """Read the schematics again if they changed; an included cell that got a fault loses its mark.
    everything: also if none changed, because a file outside the repo may have come or gone."""
    scanned = [g.scan(everything) for g in self.graphs.values()] + [self.programs.scan(everything)]
    before = {n: total for n, (_, _, total) in self.changes.items()}
    self.find_changes()                                     # a commit changes no file, but what an update would copy
    scanned.append(before != {n: total for n, (_, _, total) in self.changes.items()})
    if not any([self.read_copies(name) for name in self.graphs] + scanned):
      return
    lost, texts = [], []
    for name, choice in self.choices.items():
      for key in [k for k, m in choice.marks.items() if m == INCLUDE and k in choice.graph.cells]:
        if any(choice.problems(key)):
          lost.append((name, key))
    if lost:
      texts = self.refusal(lost, T['now_faulty'])
      for name, key in lost:
        self.choices[name].marks.pop(key)
    for choice in self.choices.values():
      choice.refresh()
    self.include_copies()
    self.find_changes()
    self.rebuild()
    self.show_status()
    self.save_state()
    if lost:
      self.tell(T['refused_title'], texts)

  def rebuild(self):
    """Make the rows anew, with the same branches open."""
    opened = self.opened()
    scroll = self.tree.verticalScrollBar().value()
    self.fill()
    self.open_paths(opened)
    self.apply_filter()
    self.fit_width()
    self.tree.verticalScrollBar().setValue(scroll)

  def write_marks(self):
    """Write updates.yml."""
    data = self.as_file()
    self.output.write_text(CFG['header'] + dump(data))
    self.written = {name: self._marks(entry) for name, entry in data.items()}
    self.save_state()

  def plans(self):
    """{repo: marks.plan() with the marks of the window}: exactly what sync.py would do, at the source's last commit."""
    out = {}
    manifest = load(SYNC / 'manifest.yaml')
    for name, choice in self.choices.items():
      cfg = choice.graph.cfg
      at_head = marks.choice_at_head(name, choice.graph.repo, ROOT, cfg['dest'], CFG['xschem_sharedir'],
                                     sync_tool.stage, SYNC, cfg, choice.marks)
      barred = (manifest.get(name) or {}).get('exclude', [])
      out[name] = plan = marks.plan(at_head, ROOT, cfg['dest'], barred)
      remaining = [p for p in plan['problems'] if not self.corrected(choice, *p)]
      plan['commit_first'] = []
      if len(remaining) < len(plan['problems']):
        plan['commit_first'] = dep_graph.compare(choice, ROOT, cfg['dest'], barred)['uncommitted']
      plan['problems'] = remaining
    return out

  @staticmethod
  def corrected(choice, kind, values):
    """True if a problem of the source's last commit is gone in the files as they are now: only a commit is missing."""
    graph = choice.graph
    if kind == 'marks_fault':
      cell = values['cell']
      now = graph.faults(cell) if cell in graph.cells else []
      return cell in graph.cells and all((f.where, f.ref) != (values['where'], values['file']) for _, f in now)
    if kind == 'marks_unknown':
      return values['cell'] in graph.cells
    return kind == 'marks_not_committed' and (graph.repo / values['file']).is_file()

  def program_plans(self):
    """{repo: Programs.plan()} for the repos with programs, with the reasons to refuse as in plans()."""
    out = {name: self.programs.plan(name) for name in self.programs.repos}
    for plan in out.values():
      plan['problems'] = [setTmplt(T['dry_absent'], {'file': f}) for f in plan['absent']]
    return out

  def program_text(self, plans):
    """The plans of the repos with programs as text; those with nothing to do share one line."""
    out, same = [], []
    for name, plan in plans.items():
      parts = {T['dry_problems']: plan['problems'], **{title: plan.get(part) for part, title in T['dry_titles'].items()}}
      if not any(parts.values()):
        same.append(name)
        continue
      out.append('\n' + setTmplt(T['dry_head'], {'repo': self.programs.folders[name],
                                                 'dest': ROOT / self.programs.repos[name]['dest']}))
      for title, files in parts.items():
        if files:
          lines = ''.join(setTmplt(T['dry_file'], {'file': f}) for f in files)
          out.append(setTmplt(T['dry_section'], {'title': title, 'n': len(files), 'files': lines}))
    if same:
      out.append(setTmplt(T['dry_same'], {'repos': ', '.join(same)}))
    if self.programs.wrong:
      out.append(setTmplt(T['dry_wrong'], {'names': ', '.join(self.programs.wrong)}))
    return '\n'.join(out)

  def plan_text(self, plans):
    """The plans as text: reasons to refuse first, then the files."""
    out = []
    for name, plan in plans.items():
      graph = self.graphs[name]
      out.append(setTmplt(T['dry_head'], {'repo': graph.repo, 'dest': ROOT / graph.cfg['dest']}))
      if plan['problems']:
        lines = [setTmplt(T['dry_file'], {'file': setTmplt(sync_tool.CFG[k], v)}) for k, v in plan['problems']]
        out.append(setTmplt(T['dry_section'], {'title': T['dry_problems'], 'n': len(lines), 'files': ''.join(lines)}))
      if plan['commit_first']:
        lines = [setTmplt(T['dry_file'], {'file': f}) for f in plan['commit_first']]
        out.append(setTmplt(T['dry_section'], {'title': T['dry_commit'], 'n': len(lines), 'files': ''.join(lines)}))
        continue                                           # what the old commit would bring is of no use
      for part, title in T['dry_titles'].items():
        if plan.get(part) or part in ('add', 'change', 'remove'):
          files = ''.join(setTmplt(T['dry_file'], {'file': f}) for f in plan[part])
          out.append(setTmplt(T['dry_section'], {'title': title, 'n': len(plan[part]), 'files': files}))
      out.append(setTmplt(T['dry_counts'], {'same': len(plan['same']), 'left': len(plan['left'])}))
    return '\n'.join(out)

  def dry_run(self):
    """The Dry-run button."""
    self.refresh()
    self.tell(T['dry_title'], self.plan_text(self.plans()) + '\n' + self.program_text(self.program_plans()))

  def update_digrepo(self):
    """The Update button: show what will happen, ask, write the marks and let sync.py do it."""
    self.refresh()
    plans, programs = self.plans(), self.program_plans()
    text = self.plan_text(plans) + '\n' + self.program_text(programs)
    if any(p['problems'] or p.get('commit_first') for p in [*plans.values(), *programs.values()]):
      self.tell(T['stopped_title'], T['stopped'] + '\n\n' + text)
      return
    if not any(p[part] for p in [*plans.values(), *programs.values()] for part in ('add', 'change', 'remove')):
      gone = [(name, key) for name, p in plans.items() for key in p['done']]
      for name, key in gone:
        self.choices[name].set(key, None)
      self.write_marks()
      self.tree.viewport().update()
      self.show_unmarked_count()
      text = setTmplt(T['nothing_to_remove'], {'names': self.names([key for _, key in gone])}) if gone else T['nothing_to_do']
      self.show_status(text)
      return
    if not self.tell(T['ask_title'], text, T['ask_action']):
      return
    self.write_marks()
    self.run_sync()

  def sync_command(self):
    """The arguments of sync.py: the repos of this window. New cells were shown and accepted just now."""
    sources = ['--sources', str(self.sources_file)] if self.sources_file else []
    return [str(SYNC / 'sync.py'), *sources, '--only', *self.choices, *self.programs.repos, '--accept-new']

  def run_sync(self):
    """Start sync.py; the window stays usable to look at, but its buttons and boxes wait."""
    self.set_busy(True)
    self.process = QProcess(self)
    self.process.setProcessChannelMode(QProcess.MergedChannels)
    self.process.finished.connect(lambda code, how: self.sync_done(code if how == QProcess.NormalExit else 1))
    self.process.errorOccurred.connect(lambda e: self.sync_done(1) if e == QProcess.FailedToStart else None)
    self.process.start(sys.executable, self.sync_command())

  def set_busy(self, busy):
    """While DigRepo is being updated nothing can be marked or started."""
    for widget in (self.update_button, self.dry_button, self.broken, self.refresh_button, self.tree, self.filter):
      widget.setEnabled(not busy)
    if busy:
      self.show_status(T['busy'])

  def sync_done(self, code):
    """sync.py has ended: show its report. Exit code 0: DigRepo is updated and committed, and the Exclude marks
    that are done have been taken out of updates.yml (marks.finish); the window does the same."""
    report = bytes(self.process.readAll()).decode(errors='replace') or self.process.errorString()
    self.process = None
    self.set_busy(False)
    if code == 0:
      written = load(self.output)
      self.written = {name: self._marks(written.get(name)) for name in self.choices}
      for name, choice in self.choices.items():
        choice.marks = dict(self.written[name])
    self.refresh(everything=code == 0)
    self.show_status(T['done'] if code == 0 else T['failed'])
    self.tell(T['done'] if code == 0 else T['stopped_title'], report if code == 0 else T['stopped'] + '\n\n' + report)

  # ── events ────────────────────────────────────────────────────────────────

  def showEvent(self, event):
    """The window appears, with the size of the last time: widen it if the columns need more now."""
    super().showEvent(event)
    self.fit_width()

  def changeEvent(self, event):
    """Coming back to the window, e.g. after a repair in xschem: the tree follows the schematics."""
    super().changeEvent(event)
    if event.type() == QEvent.ActivationChange and self.isActiveWindow() and self.process is None:
      self.refresh()

  def closeEvent(self, event):
    """The window is closed, and its messages with it: keep its state. Not while DigRepo is being changed."""
    if self.process is not None:
      event.ignore()
      return
    self.save_state()
    for message in self.messages.values():                  # else they would stay, and the program with them
      message.close()
    super().closeEvent(event)


def main():
  """Reads the sources file, checks that the folders exist and opens the window."""
  ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
  ap.add_argument('--sources', default=CFG['sources_file'], help='YAML file: source name -> its folder')
  a = ap.parse_args()
  signal.signal(signal.SIGINT, signal.SIG_DFL)       # Ctrl-C in the terminal ends the program at once
  app = QApplication(sys.argv[:1])
  app.setStyle('Fusion')
  app.setPalette(dark_palette())
  sources_file = Path(a.sources).expanduser()
  sources = load(sources_file)
  for cfg in CFG['repos']:
    folder = sources.get(cfg['name'], '')
    if ('folders' in cfg or 'look_in' in cfg) and not Path(folder or '?').is_dir():
      values = {'name': cfg['name'], 'path': folder, 'file': sources_file}
      QMessageBox.critical(None, T['error_title'], setTmplt(T['no_source'], values))
      return 1
  window = Window(sources, sources_file=sources_file)
  window.show()
  return app.exec()


if __name__ == '__main__':
  sys.exit(main())
