"""Tests of sync/dep_graph.py, sync/prog_graph.py and sync/deps_ui.py on small made-up source repos (no screen needed):
the graph and its faults, what the marks mean, the window's check boxes and menus, updates.yml, the state
kept between starts, the dry run, and the contrast of the colours.
Programs: what each language's files use, the programs, tests and unused files, what differs from DigRepo's copy.
TB1 uses A and C; A uses B. TB2 uses B and D. BAD uses E, which places a symbol that does not exist."""
import os, subprocess, sys, tempfile, unittest
from pathlib import Path

os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import dep_graph  # noqa: E402
import deps_ui  # noqa: E402
import prog_graph  # noqa: E402
from PySide6.QtCore import QEvent, QPointF, Qt  # noqa: E402
from PySide6.QtGui import QMouseEvent  # noqa: E402
from PySide6.QtTest import QTest  # noqa: E402
from PySide6.QtWidgets import QApplication  # noqa: E402

APP = QApplication.instance() or QApplication([])
WINDOWS = []      # kept: Qt crashes if Python's garbage collector destroys an old window while the next one is being built
HEAD = 'v {xschem version=3.4.8RC file_version=1.2}\n'
USES = {'tb/TST_1': ['k/A', 'k/C'], 'tb/TST_2': ['k/B', 'k/D'], 'tb/TST_10': [], 'tb/TST_BAD': ['k/E'],
        'k/A': ['k/B'], 'k/B': [], 'k/C': [], 'k/D': [], 'k/E': ['gone/X']}
CELLS = {'name': 'lib', 'dest': 'lib', 'bench_folder': 'tb', 'bench_prefix': 'TST_', 'folders': ['tb', 'k'],
         'verilog_models': ['models.v']}


def sh(cwd, *cmd):
  subprocess.run(cmd, cwd=cwd, check=True, capture_output=True)


def path(key, kind):
  folder, name = key.split('/')
  return f'{folder}/{kind}/{name}.{kind}'


def write(top, uses):
  for key, used in uses.items():
    for kind in ('sch', 'sym'):
      f = top / path(key, kind)
      f.parent.mkdir(parents=True, exist_ok=True)
      lines = [f'C {{{path(u, "sym")}}} 0 0 0 0 {{name=x{i}}}\n' for i, u in enumerate(used)]
      f.write_text(HEAD + (''.join(lines) if kind == 'sch' else 'K {type=subcircuit\n}\n'))


def commit(repo):
  sh(repo, 'git', 'add', '-A')
  sh(repo, 'git', '-c', 'user.name=t', '-c', 'user.email=t@t', 'commit', '-qm', 'c')


class Base(unittest.TestCase):

  def setUp(self):
    self.top = Path(tempfile.mkdtemp(prefix='depsuitest_'))
    self.lib = self.top / 'lib'
    write(self.lib, USES)
    (self.lib / 'models.v').write_text('module C(input a);\nendmodule\n')
    sh(self.top, 'git', 'init', '-q', '-b', 'main', str(self.lib))
    commit(self.lib)
    self.graph = dep_graph.Graph(self.lib, CELLS, self.top / 'noxschem', self.top / 'norc')
    self.graph.scan()


class GraphTest(Base):

  def test_uses_and_order(self):
    self.assertEqual(self.graph.benches, ['tb/TST_1', 'tb/TST_2', 'tb/TST_10', 'tb/TST_BAD'])
    self.assertEqual(self.graph.cells['tb/TST_1'].uses, ['k/A', 'k/C'])
    self.assertEqual(self.graph.cells['k/C'].uses, ['models.v'])
    self.assertEqual(list(self.graph.reach(['tb/TST_1'])), ['tb/TST_1', 'k/A', 'k/C', 'k/B', 'models.v'])

  def test_fault_names_the_way_to_it(self):
    [(chain, fault)] = self.graph.faults('tb/TST_BAD')
    self.assertEqual(chain, ['tb/TST_BAD', 'k/E'])
    self.assertEqual((fault.where, fault.ref, fault.found), ('k/sch/E.sch', 'gone/sym/X.sym', ''))

  def test_repair_is_seen(self):
    self.assertFalse(self.graph.scan())
    write(self.lib, {'k/E': ['k/B']})
    self.assertTrue(self.graph.scan())
    self.assertEqual(self.graph.faults('tb/TST_BAD'), [])


class ChoiceTest(Base):

  def choice(self, **marks):
    return dep_graph.Choice(self.graph, {k: m for m, keys in marks.items() for k in keys})

  def test_include_covers_all_beneath(self):
    c = self.choice(include=['tb/TST_1'])
    self.assertEqual(c.of('include'), ['k/A', 'k/B', 'k/C', 'models.v', 'tb/TST_1'])
    self.assertEqual(c.status('k/B'), ('include', False))
    self.assertEqual(c.needed_by('k/B'), ['tb/TST_1'])

  def test_exclude_keeps_what_an_included_bench_needs(self):
    c = self.choice(include=['tb/TST_1'], exclude=['tb/TST_2'])
    self.assertEqual(c.of('exclude'), ['k/D', 'tb/TST_2'])
    self.assertEqual(c.status('k/B')[0], 'include')

  def test_partial_beneath_include(self):
    c = self.choice(include=['tb/TST_1'], partial=['k/A'])
    self.assertEqual(c.of('partial'), ['k/A', 'k/B'])
    self.assertEqual(c.of('include'), ['k/C', 'models.v', 'tb/TST_1'])

  def test_folder_skips_faulty_bench(self):
    c = self.choice(include=['tb'])
    self.assertEqual(c.status('tb/TST_2'), ('include', False))
    self.assertEqual(c.status('tb/TST_BAD'), (None, False))

  def test_need_is_stronger_than_ignore(self):
    c = self.choice(include=['tb/TST_1'], ignore=['k/B'])
    self.assertEqual(c.status('k/B')[0], 'include')

  def test_excluded_cell_is_a_problem(self):
    c = self.choice(exclude=['k/B'])
    self.assertEqual(c.problems('tb/TST_1'), ([], ['k/B']))


class WindowTest(Base):

  def setUp(self):
    super().setUp()
    self.dig = self.top / 'DigRepo'
    write(self.dig / 'lib', {'tb/OLD': [], 'k/D': [], 'k/B': []})
    sh(self.top, 'git', 'init', '-q', '-b', 'main', str(self.dig))
    (self.dig / 'lib/k/sym/yaml').mkdir()
    (self.dig / 'lib/k/sym/yaml/OLD.yml').write_text('a: 1\n')
    commit(self.dig)
    self.saved = deps_ui.CFG['repos'], deps_ui.ROOT
    deps_ui.CFG['repos'], deps_ui.ROOT = [CELLS, {'name': 'other'}], self.dig
    self.told, self.runs, self.answer = [], [], True
    self.window = self.start()

  def tearDown(self):
    deps_ui.CFG['repos'], deps_ui.ROOT = self.saved

  def start(self):
    w = deps_ui.Window({'lib': self.lib}, self.top / 'updates.yml', self.top / 'state.yml')
    WINDOWS.append(w)
    w.tell = lambda title, text, action=None: self.told.append(text) or self.answer
    w.run_sync = lambda: self.runs.append(w.sync_command())            # the real run: test_sync.py --only
    return w

  def have(self, bench):
    """DigRepo gets an older copy of this test bench."""
    write(self.dig / 'lib', {bench: []})
    commit(self.dig)
    self.window.refresh()

  def row(self, *names, w=None):
    item = (w or self.window).tree.topLevelItem(0)
    for n in names:
      item.setExpanded(True)
      item = next(item.child(i) for i in range(item.childCount()) if item.child(i).text(0) == n)
    return item

  def mark(self, *names):
    item = self.row(*names)
    return self.window.choices['lib'].status(item.data(0, deps_ui.KEY))[0]

  def test_first_start_only_the_first_branch_open(self):
    top = self.window.tree.topLevelItem(0)
    self.assertTrue(top.isExpanded())
    self.assertFalse(top.child(0).isExpanded())
    self.assertIn('not set up', self.window.tree.topLevelItem(1).text(0))
    self.assertEqual(self.window.choices['lib'].marks, {})

  def test_boxes_exclude_each_other_and_untick(self):
    row = self.row('tb', 'TST_1')
    for mark in ('include', 'exclude', 'partial'):
      self.window.click(row, mark)
      self.assertEqual(self.window.choices['lib'].marks, {'tb/TST_1': mark})
    self.window.click(row, 'partial')
    self.assertEqual(self.window.choices['lib'].marks, {})

  def test_faulty_bench_is_refused_with_full_names(self):
    self.window.click(self.row('tb', 'TST_BAD'), 'include')
    self.assertIsNone(self.mark('tb', 'TST_BAD'))
    for f in ('gone/sym/X.sym', 'k/sch/E.sch', 'tb/sch/TST_BAD.sch'):
      self.assertIn(str(self.lib.resolve() / f), self.told[0])

  def test_needed_cell_cannot_be_excluded_or_unticked(self):
    self.window.click(self.row('tb', 'TST_1'), 'include')
    self.window.click(self.row('tb', 'TST_2', 'B'), 'exclude')
    self.assertIn('TST_1', self.told[0])
    self.window.click(self.row('tb', 'TST_1', 'A'), 'include')
    self.assertEqual(self.mark('tb', 'TST_1', 'A'), 'include')
    self.assertIn('TST_1', self.window.status.text())

  def test_untick_one_bench_of_an_included_folder(self):
    self.window.click(self.row('tb'), 'include')
    self.assertIn('TST_BAD', self.told[0])
    self.window.click(self.row('tb', 'TST_2'), 'include')
    self.assertIsNone(self.mark('tb', 'TST_2'))
    self.assertEqual(self.mark('tb', 'TST_1'), 'include')

  def test_click_counts_for_all_selected_rows(self):
    a, b = self.row('tb', 'TST_1'), self.row('tb', 'TST_2')
    a.setSelected(True)
    b.setSelected(True)
    self.window.click(a, 'include')
    self.assertEqual(set(self.window.choices['lib'].marks), {'tb/TST_1', 'tb/TST_2'})

  def test_selected_block_never_marks_a_folder(self):
    rows = [self.window.tree.topLevelItem(0), self.row('tb'), self.row('tb', 'TST_1'), self.row('tb', 'TST_BAD')]
    for row in rows:
      row.setSelected(True)
    self.window.click(rows[2], 'include')
    self.assertEqual(self.window.choices['lib'].marks, {'tb/TST_1': 'include'})
    self.assertEqual(self.told[0].count('Missing file'), 1)
    self.window.mark_all(rows[2], 'partial')
    self.assertEqual(self.window.choices['lib'].marks, {'tb/TST_1': 'partial', 'tb/TST_BAD': 'partial'})
    self.window.mark_all(rows[1], 'ignore')
    self.window.click(rows[1], 'include')                                      # the folder's own box
    self.assertEqual(self.window.choices['lib'].marks, {'tb': 'include'})

  def drag(self, start, end, column=0, keys=Qt.NoModifier):
    """Press on one row, move to another with the button down, release there; the same row: a plain click."""
    tree = self.window.tree
    at = [tree.visualRect(tree.indexFromItem(i, column)).center() for i in (start, end)]
    QTest.mousePress(tree.viewport(), Qt.LeftButton, keys, at[0])
    if start is not end:                                                       # QTest's own move has no button down
      APP.sendEvent(tree.viewport(), QMouseEvent(QEvent.MouseMove, QPointF(at[1]), tree.viewport().mapToGlobal(QPointF(at[1])),
                                                 Qt.NoButton, Qt.LeftButton, keys))
    QTest.mouseRelease(tree.viewport(), Qt.LeftButton, keys, at[1])
    return [i.text(0) for i in tree.selectedItems()]

  def test_only_shift_or_ctrl_selects_several_rows(self):
    self.window.show()
    one, two, ten = (self.row('tb', n) for n in ('TST_1', 'TST_2', 'TST_10'))
    self.assertEqual(self.drag(one, ten), ['TST_1'])
    self.assertEqual(self.drag(two, ten, column=1), ['TST_1'])                 # a box: the selection stays
    self.assertEqual(self.window.choices['lib'].marks, {'tb/TST_2': 'include'})
    self.assertEqual(self.drag(two, two), ['TST_2'])
    self.assertEqual(self.drag(ten, ten, keys=Qt.ControlModifier), ['TST_2', 'TST_10'])
    self.assertEqual(self.drag(one, one), ['TST_1'])
    self.assertEqual(self.drag(ten, ten, keys=Qt.ShiftModifier), ['TST_1', 'TST_2', 'TST_10'])
    self.assertEqual(self.drag(one, one, column=2), ['TST_1', 'TST_2', 'TST_10'])
    self.assertEqual(self.drag(two, two), ['TST_2'])                           # a plain click: this row alone

  def test_faulty_bench_is_listed_once(self):
    self.window.apply([('lib', 'lib'), ('lib', 'tb'), ('lib', 'tb/TST_BAD')], 'include')
    self.assertEqual(self.told[0].count('Missing file'), 1)

  def test_message_does_not_block_the_window(self):
    del self.window.tell                                                       # the real one
    self.window.show()
    self.window.click(self.row('tb', 'TST_BAD'), 'include')                    # returns although nobody closes it
    first = self.window.messages['Not included']
    self.assertTrue(first.isVisible())
    self.assertFalse(first.isModal())
    self.assertIs(first.parent(), self.window)                                 # so it stays in front of the window
    self.window.click(self.row('tb', 'TST_1'), 'include')
    self.assertEqual(self.mark('tb', 'TST_1'), 'include')
    self.window.click(self.row('tb', 'TST_BAD'), 'include')
    self.assertFalse(first.isVisible())                                        # the new one took its place
    self.assertTrue(self.window.messages['Not included'].isVisible())
    self.window.dry_run()
    self.assertTrue(self.window.messages['Dry-run'].isVisible())
    self.assertTrue(self.window.messages['Not included'].isVisible())
    self.assertTrue(self.window.close())
    self.assertFalse(any(m.isVisible() for m in self.window.messages.values()))

  def test_menu(self):
    self.window.click(self.row('tb', 'TST_2', 'D'), 'partial')
    self.window.mark_all(self.row('tb'), 'include')
    self.assertEqual(self.window.choices['lib'].marks, {'tb': 'include'})
    self.window.mark_all(self.row('tb', 'TST_2'), 'exclude')
    self.assertEqual(self.mark('tb', 'TST_2', 'D'), 'exclude')
    self.window.mark_all(self.row('tb'), 'ignore')
    self.assertEqual(self.window.choices['lib'].marks, {})

  def test_update_asks_first(self):
    self.answer = False
    self.window.click(self.row('tb', 'TST_1'), 'include')
    self.window.update_digrepo()
    self.assertIn('k/sch/A.sch', self.told[0])
    self.assertEqual(self.runs, [])
    self.assertFalse((self.top / 'updates.yml').exists())

  def test_update_refused_when_something_must_be_solved(self):
    write(self.lib, {'tb/TST_NEW': ['k/B']})                                  # not committed
    self.window.refresh()
    self.window.apply([('lib', 'tb/TST_NEW')], 'include')
    self.window.update_digrepo()
    self.assertIn('was not updated', self.told[-1])
    self.assertIn('tb/sch/TST_NEW.sch', self.told[-1])                        # to be committed
    self.window.choices['lib'].marks = {'k/NOPE': 'partial'}                  # no commit solves this one
    self.window.update_digrepo()
    self.assertIn('Must be solved first: 1', self.told[-1])
    self.assertIn('k/NOPE', self.told[-1])
    self.assertEqual(self.runs, [])

  def test_corrected_but_not_committed(self):
    """The message names the files to commit, not the fault that is gone; after the commit the update runs."""
    write(self.lib, {'k/E': ['k/B']})
    self.window.refresh()
    self.window.click(self.row('tb', 'TST_BAD'), 'include')
    self.window.update_digrepo()
    self.assertIn('Commit them in the source first: 1\n    k/sch/E.sch', self.told[-1])
    self.assertNotIn('gone/sym/X.sym', self.told[-1])
    self.assertEqual(self.runs, [])
    commit(self.lib)
    self.window.update_digrepo()
    self.assertEqual(len(self.runs), 1)

  def test_update_with_nothing_to_do_only_saves_the_marks(self):
    self.window.click(self.row('tb', 'TST_2', 'D'), 'partial')
    self.window.update_digrepo()
    self.assertEqual((self.told, self.runs), ([], []))
    self.assertTrue((self.top / 'updates.yml').exists())

  def test_nothing_can_be_started_or_closed_during_an_update(self):
    self.window.process = object()
    self.window.set_busy(True)
    self.assertFalse(self.window.update_button.isEnabled() or self.window.tree.isEnabled())
    self.assertFalse(self.window.close())
    self.window.process = None
    self.window.set_busy(False)
    self.assertTrue(self.window.update_button.isEnabled())

  def test_update_writes_the_marks_and_runs_the_sync(self):
    self.window.click(self.row('tb', 'TST_1'), 'include')
    self.assertFalse((self.top / 'updates.yml').exists())
    self.window.update_digrepo()
    self.assertEqual(self.runs, [[str(deps_ui.SYNC / 'sync.py'), '--only', 'lib', '--accept-new']])
    self.assertEqual(deps_ui.load(self.top / 'updates.yml'),
                     {'lib': {'include': ['tb/TST_1'], 'exclude': [], 'partial': []}})
    self.assertFalse(self.window.unwritten())
    self.assertEqual(dep_graph.git(self.dig, 'status', '--porcelain'), '')
    self.assertEqual(dep_graph.git(self.lib, 'status', '--porcelain'), '')

  def test_next_start_is_the_same(self):
    self.window.click(self.row('tb', 'TST_1', 'A'), 'partial')
    self.window.close()
    w = self.start()
    self.assertTrue(self.row('tb', w=w).child(0).isExpanded())
    self.assertEqual(w.choices['lib'].marks, {'k/A': 'partial'})
    self.assertTrue(w.unwritten())

  def test_included_bench_that_gets_a_fault_loses_its_mark(self):
    self.window.click(self.row('tb', 'TST_1'), 'include')
    write(self.lib, {'k/A': ['gone/Y']})
    self.window.refresh()
    self.assertIsNone(self.mark('tb', 'TST_1'))
    self.assertIn('gone/sym/Y.sym', self.told[0])

  def test_filter_shows_only_matching_benches(self):
    self.window.filter.setText('st_1')
    folder = self.row('tb')
    shown = [folder.child(i).text(0) for i in range(folder.childCount()) if not folder.child(i).isHidden()]
    self.assertEqual(shown, ['TST_1', 'TST_10'])
    self.assertIn('2 of 4', self.window.status.text())
    self.window.filter.clear()
    self.assertFalse(any(folder.child(i).isHidden() for i in range(folder.childCount())))

  def test_filter_limits_a_mark_on_the_folder(self):
    other = self.row('tb', 'TST_2')
    other.setSelected(True)
    self.window.filter.setText('TST_1')
    self.window.mark_all(self.row('tb'), 'include')
    self.assertEqual(self.window.choices['lib'].marks, {'tb/TST_1': 'include', 'tb/TST_10': 'include'})
    self.window.click(self.row('tb'), 'include')
    self.assertEqual(self.window.choices['lib'].marks, {})
    both = self.row('tb', 'TST_1')
    both.setSelected(True)
    self.window.click(both, 'exclude')
    self.assertEqual(self.window.choices['lib'].marks, {'tb/TST_1': 'exclude'})

  def test_broken_button_shows_only_broken_benches_and_back(self):
    top = self.window.tree.topLevelItem(0)
    self.assertFalse(top.child(0).isExpanded())
    self.window.broken.click()
    folder = top.child(0)
    seen = lambda: [folder.child(i).text(0) for i in range(folder.childCount()) if not folder.child(i).isHidden()]
    self.assertTrue(folder.isExpanded())
    self.assertEqual(seen(), ['TST_BAD'])
    self.assertTrue(top.child(1).isHidden())
    self.assertIn('Broken test benches shown: 1 of 4', self.window.status.text())
    self.window.mark_all(folder, 'exclude')                                    # only the benches shown
    self.assertEqual(self.window.choices['lib'].marks, {'tb/TST_BAD': 'exclude'})
    self.window.mark_all(folder, 'ignore')
    self.window.broken.click()
    self.assertFalse(folder.isExpanded())                                      # as it was before
    self.assertEqual(len(seen()), 4)
    self.assertFalse(top.child(1).isHidden())
    self.assertIn('included', self.window.status.text())

  def test_row_of_a_fault_says_which_file_and_what_is_wrong(self):
    row = self.row('tb', 'TST_BAD', 'E')
    row.setExpanded(True)
    self.assertEqual(row.child(0).text(0), 'X   (gone/sym/X.sym is missing)')
    text, tip = self.window.fault_texts('lib', dep_graph.Fault('k/sch/E.sch', 'old/sym/A.sym', '/other/old/sym/A.sym'))
    self.assertEqual(text, 'A   (old/sym/A.sym is outside lib)')
    self.assertIn('/other/old/sym/A.sym', tip)
    self.assertIn(self.graph.full('k/sym/A.sym'), tip)                         # the one with the same name

  def boxes(self, *names):
    """The ticked boxes of a row."""
    return [m for m in deps_ui.MARKS if self.window.box(self.row(*names), m)[0]]

  def test_include_is_ticked_for_what_digrepo_has(self):
    self.assertEqual(self.boxes('tb', 'TST_1'), [])
    self.have('tb/TST_1')
    self.assertEqual(self.window.choices['lib'].marks, {'tb/TST_1': 'include'})
    self.assertEqual(self.start().choices['lib'].marks, {'tb/TST_1': 'include'})
    row = self.row('tb', 'TST_1')
    self.window.click(row, 'include')                                          # can't be unticked: it is there
    self.assertEqual(self.boxes('tb', 'TST_1'), ['include'])
    self.assertIn('tick Exclude and press Update', self.window.status.text())
    self.window.click(row, 'exclude')
    self.assertEqual(self.boxes('tb', 'TST_1'), ['include', 'exclude'])        # until Update has removed it
    self.window.click(row, 'exclude')                                          # changed my mind
    self.assertEqual(self.boxes('tb', 'TST_1'), ['include'])
    self.window.mark_all(self.row('tb'), 'ignore')
    self.assertEqual(self.boxes('tb', 'TST_1'), ['include'])

  def test_faulty_bench_in_digrepo_is_ticked_but_not_filled(self):
    self.have('tb/TST_BAD')
    row = self.row('tb', 'TST_BAD')
    self.assertEqual(self.window.choices['lib'].marks, {})
    self.assertEqual(self.window.box(row, 'include'), (True, False))
    self.assertIn('fault', self.window.why(row))

  def test_exclude_of_a_bench_not_in_digrepo_is_unticked(self):
    self.window.click(self.row('tb', 'TST_10'), 'exclude')
    self.window.update_digrepo()
    self.assertEqual((self.told, self.runs), ([], []))
    self.assertEqual(self.window.choices['lib'].marks, {})
    self.assertEqual(deps_ui.load(self.top / 'updates.yml')['lib']['exclude'], [])
    self.assertIn('nothing to remove: TST_10', self.window.status.text())

  def test_exclude_is_unticked_after_the_update(self):
    self.have('tb/TST_1')
    self.window.click(self.row('tb', 'TST_1'), 'exclude')
    self.window.update_digrepo()
    self.assertEqual(len(self.runs), 1)
    plans = self.window.plans()
    self.assertEqual(plans['lib']['done'], ['tb/TST_1'])
    (self.dig / 'lib/tb').rename(self.top / 'aside')                           # what sync.py does
    (self.top / 'sync').mkdir()
    (self.top / 'updates.yml').rename(self.top / 'sync/updates.yml')
    deps_ui.marks.finish(plans, self.top / 'sync')
    (self.top / 'sync/updates.yml').rename(self.top / 'updates.yml')
    class Ended:
      readAll = staticmethod(lambda: b'committed')
    self.window.process = Ended()
    self.window.sync_done(0)
    self.assertEqual(self.boxes('tb', 'TST_1'), [])
    self.assertFalse(self.window.unwritten())

  def test_exclude_beneath_a_marked_folder_stays(self):
    self.window.choices['lib'].marks = {'tb': 'include', 'tb/TST_10': 'exclude', 'k/D': 'exclude'}
    self.window.choices['lib'].refresh()
    self.assertEqual(deps_ui.marks.done(self.window.choices['lib']), [])       # TST_2 uses D

  def test_help_menu(self):
    actions = [a for a in self.window.help_button.menu().actions() if a.text()]
    text = deps_ui.HELP.read_text()
    self.assertEqual([a.text() for a in actions[1:]], [l[3:] for l in text.splitlines() if l.startswith('## ')])
    self.window.show()
    actions[0].trigger()
    view = self.window.messages['Help'].findChild(deps_ui.QTextBrowser)
    self.assertEqual(view.verticalScrollBar().value(), 0)
    self.assertFalse(self.window.messages['Help'].isModal())
    actions[-1].trigger()
    view = self.window.messages['Help'].findChild(deps_ui.QTextBrowser)
    self.assertGreater(view.verticalScrollBar().value(), 0)
    self.window.close()

  def test_help_names_every_button(self):
    """A button or menu line whose text changes must be changed in docs/Help.md too."""
    text, t = deps_ui.HELP.read_text(), deps_ui.T
    for name in [t['update'], t['dry_run'], t['broken'], t['refresh'], *t['columns'][1:], *t['menu'].values()]:
      self.assertIn(name, text)
    self.assertIn(t['unwritten'].strip('. '), text)

  def test_refresh_button_reads_everything_again(self):
    self.window.click(self.row('tb', 'TST_1'), 'include')
    outside = self.top / 'other/gone/sym/X.sym'                                # not in the repo: its change alone is not noticed
    outside.parent.mkdir(parents=True)
    outside.write_text(HEAD)
    self.window.graphs['lib'].outside.append(self.top / 'other')
    self.window.refresh()
    self.assertEqual(self.window.graphs['lib'].faults('tb/TST_BAD')[0][1].found, '')
    self.window.refresh_button.click()
    self.assertEqual(self.window.graphs['lib'].faults('tb/TST_BAD')[0][1].found, str(outside))
    self.assertIn('4 test benches, 1 broken', self.window.status.text())
    write(self.lib, {'k/E': ['k/B']})
    self.window.refresh_button.click()
    self.assertIn('4 test benches, 0 broken', self.window.status.text())
    self.assertEqual(self.window.choices['lib'].marks, {'tb/TST_1': 'include'})
    self.assertTrue(self.row('tb').isExpanded())

  def test_repaired_bench_leaves_the_broken_ones(self):
    self.window.broken.click()
    write(self.lib, {'k/E': ['k/B']})
    self.window.refresh()
    folder = self.row('tb')
    self.assertTrue(all(folder.child(i).isHidden() for i in range(folder.childCount())))
    self.assertIn('shown: 0 of 4', self.window.status.text())

  def unmarked(self):
    row = self.window.tree.topLevelItem(0).child(1)
    row.setExpanded(True)
    return row

  def test_files_without_a_mark(self):
    row = self.unmarked()
    self.assertIn(': 7 files', row.text(0))
    self.assertEqual([row.child(i).text(0) for i in range(row.childCount())], ['k', 'k/sym/yaml', 'tb/sch', 'tb/sym'])
    self.window.click(row.child(1), 'exclude')
    self.assertEqual(self.window.choices['lib'].marks, {'k/sym/yaml/OLD.yml': 'exclude'})
    self.assertEqual(self.window.status_of(row.child(1)), ('exclude', False))
    self.assertIn(': 6 files', row.text(0))
    self.assertEqual(row.childCount(), 4)
    row.setExpanded(False)
    self.assertEqual(self.unmarked().childCount(), 3)
    plan = dep_graph.compare(self.window.choices['lib'], self.dig, 'lib')
    self.assertEqual(plan['remove'], ['k/sym/yaml/OLD.yml'])
    self.assertEqual(len(plan['left']), 6)

  def test_files_without_a_mark_follow_the_test_benches(self):
    self.window.click(self.row('tb', 'TST_1'), 'include')
    row = self.unmarked()
    row.child(0).setExpanded(True)
    self.assertEqual([row.child(0).child(i).text(0) for i in range(row.child(0).childCount())], ['D'])

  def test_folder_without_marks_skips_what_was_included_since(self):
    row = self.unmarked()
    self.window.click(self.row('tb', 'TST_1'), 'include')
    self.window.click(row.child(0), 'exclude')
    self.assertEqual(self.window.choices['lib'].marks, {'tb/TST_1': 'include', 'k/D': 'exclude'})
    self.assertEqual(self.told, [])

  def test_several_refused_exclusions_give_one_dialog(self):
    self.window.click(self.row('tb', 'TST_1'), 'include')
    self.window.apply([('lib', 'k/A'), ('lib', 'k/B')], 'exclude')
    self.assertEqual(len(self.told), 1)
    self.assertIn('A:  needed by TST_1', self.told[0])

  def test_file_moved_aside_is_gone(self):
    (self.dig / 'lib/tb').rename(self.top / 'aside')
    self.window.refresh()
    self.assertIn(': 5 files', self.unmarked().text(0))
    self.window.click(self.row('tb', 'TST_1'), 'include')
    plan = dep_graph.compare(self.window.choices['lib'], self.dig, 'lib')
    self.assertIn('tb/sch/TST_1.sch', plan['add'])

  def test_dry_run(self):
    self.have('tb/TST_1')
    self.window.click(self.row('tb', 'TST_1'), 'include')
    self.window.click(self.row('tb', 'TST_2'), 'exclude')
    (self.lib / 'k/sch/C.sch').write_text(HEAD + 'edited\n')
    plan = dep_graph.compare(self.window.choices['lib'], self.dig, 'lib')
    self.assertEqual(plan['add'], ['k/sch/A.sch', 'k/sch/C.sch', 'k/sym/A.sym', 'k/sym/C.sym', 'models.v'])
    self.assertEqual(plan['change'], ['tb/sch/TST_1.sch'])
    self.assertEqual(plan['remove'], ['k/sch/D.sch', 'k/sym/D.sym'])
    self.assertEqual(plan['same'], ['k/sch/B.sch', 'k/sym/B.sym', 'tb/sym/TST_1.sym'])
    self.assertEqual(plan['uncommitted'], ['k/sch/C.sch'])
    self.window.dry_run()
    self.assertIn('Remove: 2', self.told[-1])
    self.assertEqual(self.runs, [])


FILES = {
  'app/main.py': '"""Starts lib/unused.py? No: this text is documentation."""\nimport os\nfrom lib import tool\nimport shared\n'
                 "NET = 'netlists/a.v'\nRUN = '.build/release/Fast', 'target/release/quick'\nif __name__ == '__main__':\n  pass\n",
  'app/again.py': "import main\nif __name__ == '__main__':\n  pass\n",
  'app/main.yaml': 'a: 1   # not other.yaml\nfile: more.yaml\n', 'app/more.yaml': '', 'app/other.yaml': '',
  'app/lib/__init__.py': '', 'app/lib/tool.py': "import deep\nif __name__ == '__main__':\n  pass\n", 'app/lib/unused.py': '',
  'app/models/deep.py': '', 'app/netlists/a.v': '', 'app/netlists/b.v': '', 'app/notes.txt': '',
  'app/tests/test_main.py': 'import main\n', 'app/private.py': '',
  'kit/lib/shared.py': "OUT = 'made/report.txt'\nTEXT = 'private.py'\n", 'kit/made/report.txt': '',
  'kit/Package.swift': '.target(name: "Base"),\n// .target(name: "Old"),\n.executableTarget(name: "Fast", dependencies: '
                       '[.target(name: "Base"), "Yams"], path: "Examples/Fast"),\n',
  'kit/Sources/Base/b.swift': '', 'kit/Examples/Fast/main.swift': '',
  'kit/Cargo.toml': '', 'kit/src/lib.rs': 'pub mod sim;\n', 'kit/src/sim/mod.rs': 'mod step;\n', 'kit/src/sim/step.rs': '',
  'kit/src/bin/quick.rs': 'use my_lib::sim::Sim;\nfn main() {}\n',
  'kit/run.jl': 'using Core1\n# include("no.jl")\ninclude("part.jl")\n', 'kit/part.jl': '', 'kit/no.jl': '',
  'kit/src/Core1.jl': 'module Core1\nend\n'}
PROGRAMS = [{'name': 'app', 'dest': 'app', 'look_in': ['.', 'lib']}, {'name': 'kit', 'dest': 'kit', 'look_in': ['.', 'lib']}]
EXTRA = {'libraries': ['lib'], 'generated': ['kit/made/'], 'folders': {'netlists': ['app/netlists/']}, 'uses': {'app/again.py': ['app/notes.txt']}}


class ProgramBase(unittest.TestCase):

  def setUp(self):
    self.top = Path(tempfile.mkdtemp(prefix='depsuitest_'))
    self.dig = self.top / 'DigRepo'
    self.put(self.top / 'src', FILES)
    self.put(self.dig, {f: text for f, text in FILES.items() if f not in ('app/private.py', 'kit/made/report.txt')})
    for repo in (self.top / 'src/app', self.top / 'src/kit', self.dig):
      sh(self.top, 'git', 'init', '-q', '-b', 'main', str(repo))
      commit(repo)
    self.sources = {'app': self.top / 'src/app', 'kit': self.top / 'src/kit'}
    self.left_out = {'private.py', 'made/report.txt'}
    self.programs = prog_graph.Programs(PROGRAMS, self.sources, self.dig, self.select, EXTRA)
    self.programs.scan()

  def select(self, name, folder):
    return set(dep_graph.git(folder, 'ls-files').split()) - self.left_out, []

  @staticmethod
  def put(top, files):
    for name, text in files.items():
      (top / name).parent.mkdir(parents=True, exist_ok=True)
      (top / name).write_text(text)

  def uses(self, key):
    return self.programs.nodes[key].uses


class ProgramTest(ProgramBase):

  def test_python(self):
    self.assertEqual(set(self.uses('app/main.py')), {'app/lib/__init__.py', 'app/lib/tool.py', 'kit/lib/shared.py', 'app/main.yaml',
                                                     'app/netlists/', 'app/netlists/a.v', 'kit:Fast', 'kit/src/bin/quick.rs'})
    self.assertEqual(self.uses('app/lib/tool.py'), ['app/models/deep.py'])     # its folder is added while running
    self.assertEqual(self.uses('app/main.yaml'), ['app/more.yaml'])
    self.assertEqual(self.uses('app/again.py'), ['app/main.py', 'app/notes.txt'])
    self.assertEqual(self.uses('app/netlists/'), ['app/netlists/a.v', 'app/netlists/b.v'])

  def test_swift_rust_julia(self):
    self.assertEqual(set(self.uses('kit:Fast')), {'kit:Base', 'kit/Examples/Fast/main.swift', 'kit/Package.swift'})
    self.assertEqual(self.uses('kit:Base'), ['kit/Sources/Base/b.swift'])
    self.assertNotIn('kit:Old', self.programs.nodes)
    self.assertEqual(set(self.uses('kit/src/bin/quick.rs')), {'kit/src/lib.rs', 'kit/src/sim/mod.rs', 'kit/Cargo.toml'})
    self.assertEqual(self.uses('kit/src/sim/mod.rs'), ['kit/src/sim/step.rs'])
    self.assertEqual(self.uses('kit/run.jl'), ['kit/part.jl', 'kit/src/Core1.jl'])

  def test_programs_tests_and_unused(self):
    p = self.programs
    self.assertEqual(p.programs('app'), ['app/again.py', 'app/main.py'])       # main.py is imported, but can be run
    self.assertEqual(p.tests('app'), ['app/tests/test_main.py'])
    self.assertEqual(p.unused('app'), {'.': ['app/other.yaml'], 'lib': ['app/lib/unused.py']})
    self.assertEqual(p.programs('kit'), ['kit/no.jl', 'kit/run.jl', 'kit:Fast', 'kit/src/bin/quick.rs'])

  def test_nothing_to_update(self):
    self.assertEqual((self.programs.total('app'), self.programs.total('kit')), ({}, {}))
    self.assertFalse(self.programs.scan())
    self.assertEqual(self.programs.state, {'app/private.py': ['not_copied']})  # named by shared.py; report.txt is made by it

  def test_changed_file_is_seen_in_everything_above_it(self):
    p = self.programs
    (self.sources['kit'] / 'lib/shared.py').write_text('A = 1\n')
    self.assertTrue(p.scan())
    self.assertEqual(p.state['kit/lib/shared.py'], ['uncommitted'])            # an update would not copy it yet
    commit(self.sources['kit'])
    self.assertTrue(p.scan())
    self.assertEqual(p.state, {'kit/lib/shared.py': ['changed']})
    self.assertEqual(p.below['app/main.py'], {'changed': 1})
    self.assertEqual(p.below['app/again.py'], {'changed': 1})
    self.assertNotIn('kit/run.jl', p.below)
    self.assertEqual((p.total('app'), p.total('kit')), ({}, {'changed': 1}))
    self.assertEqual(p.plan('kit')['change'], ['lib/shared.py'])

  def test_new_missing_and_dropped(self):
    p = self.programs
    self.put(self.sources['app'], {'lib/tool.py': 'import deep, extra, private\n', 'lib/extra.py': ''})
    commit(self.sources['app'])
    self.left_out.add('notes.txt')
    p.scan()
    self.assertEqual({k: v for k, v in p.state.items()},
                     {'app/lib/tool.py': ['changed'], 'app/lib/extra.py': ['new'], 'app/private.py': ['missing'],
                      'app/notes.txt': ['dropped']})
    self.assertEqual(p.below['app/again.py'], {'changed': 1, 'new': 1, 'missing': 1, 'dropped': 1})
    plan = p.plan('app')
    self.assertEqual([plan[k] for k in ('add', 'change', 'remove', 'missing')],
                     [['lib/extra.py'], ['lib/tool.py'], ['notes.txt'], ['private.py']])

  def test_wrong_entry_of_the_settings_file_is_reported(self):
    p = prog_graph.Programs(PROGRAMS, self.sources, self.dig, self.select, {'uses': {'app/gone.py': [], 'app/main.py': ['kit/gone/']}})
    p.scan()
    self.assertEqual(p.wrong, ['app/gone.py', 'kit/gone/'])

  def test_the_real_settings_file_fits(self):
    """Every repo named in prog_deps.yaml is one of the window's, with the keys the program reads."""
    extra = deps_ui.load(deps_ui.PROG_DEPS)
    names = {r['name'] for r in deps_ui.CFG['repos']}
    self.assertLessEqual(set(extra), {'libraries', 'generated', 'folders', 'uses', 'programs', 'not_used'})
    keys = [*extra['generated'], *extra['uses'], *sum(extra['uses'].values(), []), *sum(extra['folders'].values(), [])]
    self.assertEqual([k for k in keys if k.split('/')[0] not in names], [])


class ProgramWindowTest(ProgramBase):

  def setUp(self):
    super().setUp()
    self.saved = deps_ui.CFG['repos'], deps_ui.ROOT, deps_ui.selection, deps_ui.PROG_DEPS
    (self.top / 'prog_deps.yaml').write_text(deps_ui.dump(EXTRA))
    deps_ui.CFG['repos'], deps_ui.ROOT, deps_ui.selection = PROGRAMS, self.dig, self.select
    deps_ui.PROG_DEPS = self.top / 'prog_deps.yaml'
    self.told, self.runs = [], []
    self.window = w = deps_ui.Window(self.sources, self.top / 'updates.yml', self.top / 'state.yml')
    WINDOWS.append(w)
    w.tell = lambda title, text, action=None: self.told.append(text) or True
    w.run_sync = lambda: self.runs.append(w.sync_command())

  def tearDown(self):
    deps_ui.CFG['repos'], deps_ui.ROOT, deps_ui.selection, deps_ui.PROG_DEPS = self.saved

  def rows(self, *names):
    """{text: Change} of the rows beneath a branch."""
    items = [self.window.tree.topLevelItem(i) for i in range(2)]
    for n in names:
      item = next(i for i in items if i.text(0) == n)
      item.setExpanded(True)
      items = [item.child(i) for i in range(item.childCount())]
    return {i.text(0): i.text(deps_ui.CHANGE) for i in items if not i.isHidden()}

  def test_tree(self):
    self.assertEqual(self.rows('app'), {'again.py': '', 'main.py': '', 'Tests: 1': '', 'Not used by a program or test: 2 files': ''})
    self.assertIn('lib/shared.py   (in kit)', self.rows('app', 'main.py'))
    self.assertEqual(self.rows('app', 'main.py', 'netlists/   (2 files)'), {'netlists/a.v': '', 'netlists/b.v': ''})
    self.assertEqual(self.rows('app', 'main.py', 'lib/shared.py   (in kit)'), {'private.py': 'not copied'})

  def test_change_is_shown_and_updated(self):
    self.rows('app', 'main.py')
    self.put(self.sources['kit'], {'lib/shared.py': 'A = 1\n'})
    commit(self.sources['kit'])
    self.window.refresh()
    self.assertEqual(self.rows(), {'app': '', 'kit': '1 changed'})
    self.assertEqual(self.rows('app')['main.py'], 'beneath: 1 changed')
    self.assertEqual(self.rows('app')['Tests: 1'], 'beneath: 1 changed')
    self.assertEqual(self.rows('app', 'main.py')['lib/shared.py   (in kit)'], 'changed')
    self.assertEqual(self.rows('kit', 'To update: 1 files'), {'lib/shared.py': 'changed'})
    self.assertIn('To update: kit (1 changed)', self.window.status.text())
    self.window.update_digrepo()
    self.assertIn('Change: 1\n    lib/shared.py', self.told[-1])
    self.assertIn('Nothing to do for: app', self.told[-1])
    self.assertEqual(self.runs, [[str(deps_ui.SYNC / 'sync.py'), '--only', 'app', 'kit', '--accept-new']])

  def test_nothing_to_do(self):
    self.window.update_digrepo()
    self.assertEqual((self.told, self.runs), ([], []))

  def test_no_boxes_and_no_marks(self):
    self.rows('app')
    row = self.window.tree.topLevelItem(0).child(0)
    self.assertIsNone(row.data(0, deps_ui.KEY))
    self.assertEqual(self.window.targets(row), [])
    self.window.context_menu(self.window.tree.visualItemRect(row).center())    # returns at once: no menu

  def test_filter_and_broken_button(self):
    self.window.filter.setText('MAIN')
    self.assertEqual(set(self.rows('app')), {'main.py', 'Tests: 1'})
    self.window.filter.setText('')
    self.window.broken.click()
    self.assertEqual(self.rows(), {})
    self.window.broken.click()
    self.assertEqual(set(self.rows()), {'app', 'kit'})


class ColorTest(unittest.TestCase):

  def test_contrast(self):
    """Contrast (L1 + 0.05) / (L2 + 0.05), L = relative luminance (WCAG 2): at least 7 on every background."""
    def lum(c):
      v = [int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)]
      v = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in v]
      return 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2]
    colors = deps_ui.COLORS
    for name in set(colors) - {'background', 'panel', 'selection'}:
      for behind in ('background', 'panel'):
        self.assertGreaterEqual((lum(colors[name]) + 0.05) / (lum(colors[behind]) + 0.05), 7, (name, behind))


if __name__ == '__main__':
  unittest.main()
