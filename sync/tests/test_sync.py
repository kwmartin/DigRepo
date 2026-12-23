"""Tests of sync/sync.py on a tiny fake source repo and a fake DigRepo (plan section D):
round trip, missing dependency refused, failing DigRepo test refused, dropped cell moved aside (not
deleted), uncommitted DigRepo refused, only the source's committed HEAD copied.
RootsTest (plan parallel-treehouse, 2026-12-18): closure of testbench roots, new cells held until
--accept-new, --check, cells no longer needed moved aside, the extras list.
MarksTest (2026-12-23): a source that follows sync/updates.yml, and --move-aside."""
import shutil, subprocess, sys, tempfile, unittest
from pathlib import Path
import yaml

HERE = Path(__file__).resolve().parent
REAL = HERE.parent.parent          # the DigRepo this test file lives in
PY = sys.executable


def sh(cwd, *cmd):
  return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, check=True).stdout


def write(p, text):
  p.parent.mkdir(parents=True, exist_ok=True); p.write_text(text)


def commit_all(repo, msg='c'):
  sh(repo, 'git', 'add', '-A'); sh(repo, 'git', '-c', 'user.name=t', '-c', 'user.email=t@t', 'commit', '-qm', msg)


SCH = 'v {xschem version=3.4.8RC file_version=1.2}\nC {%s} 0 0 0 0 {name=x1}\n'


class Base(unittest.TestCase):

  def setUp(self):
    self.tmp = Path(tempfile.mkdtemp(prefix='synctest_'))
    self.src = self.tmp / 'src'; self.dig = self.tmp / 'DigRepo'
    # source: lib folders a (whole) and k (cells)
    write(self.src / 'a/sch/TOP.sch', SCH % 'k/sym/CELL1.sym')
    write(self.src / 'a/sym/TOP.sym', 'v {}\n')
    write(self.src / 'k/sym/CELL1.sym', 'v {}\n')
    write(self.src / 'k/sch/CELL1.sch', SCH % 'devices/ipin.sym')
    write(self.src / 'k/sym/CELL2.sym', 'v {}\n')
    write(self.src / 'k/sch/CELL2.sch', SCH % 'devices/ipin.sym')
    sh(self.tmp, 'git', 'init', '-qb', 'main', str(self.src)); commit_all(self.src)
    # DigRepo: this repo's sync/, digpaths.py, paths.yaml, .gitignore
    self.dig.mkdir()
    for f in ('digpaths.py', 'paths.yaml', '.gitignore'):
      shutil.copy2(REAL / f, self.dig / f)
    shutil.copytree(REAL / 'sync', self.dig / 'sync', ignore=shutil.ignore_patterns('tests', '__pycache__', 'extras.yaml', 'selection.lock.yaml',
                                                                                        'updates.yml'))
    write(self.dig / 'sync/manifest.yaml',
          'lib:\n  dest: xschem_libs\n  dirs: [a]\n  cells:\n    k: [CELL1]\n')
    write(self.tmp / 'sources.yaml', f'lib: {self.src}\n')
    sh(self.tmp, 'git', 'init', '-qb', 'main', str(self.dig)); commit_all(self.dig)

  def tearDown(self):
    shutil.rmtree(self.tmp)  # this test's own temporary folder

  def sync(self, *extra):
    return subprocess.run([PY, str(self.dig / 'sync/sync.py'), '--sources', str(self.tmp / 'sources.yaml'), *extra],
                          cwd=self.dig, capture_output=True, text=True)

  def tracked(self):
    return sorted(sh(self.dig, 'git', 'ls-files', 'std28_lib').split())


class SyncTest(Base):

  def test_round_trip(self):
    r = self.sync(); self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
    want = ['std28_lib/a/sch/TOP.sch', 'std28_lib/a/sym/TOP.sym', 'std28_lib/k/sch/CELL1.sch',
            'std28_lib/k/sym/CELL1.sym']
    self.assertEqual(self.tracked(), want)
    for w in want:
      self.assertEqual((self.dig / w).read_bytes(), (self.src / w.split('/', 1)[1]).read_bytes())
    sha = sh(self.src, 'git', 'rev-parse', 'HEAD').strip()
    self.assertIn(sha, sh(self.dig, 'git', 'log', '-1', '--format=%B'))
    r2 = self.sync(); self.assertIn('nothing to commit', r2.stdout)

  def test_missing_dependency_refused(self):
    write(self.dig / 'sync/manifest.yaml', 'lib:\n  dest: xschem_libs\n  dirs: [a]\n'); commit_all(self.dig)
    head = sh(self.dig, 'git', 'rev-parse', 'HEAD')
    r = self.sync(); self.assertEqual(r.returncode, 1)
    self.assertIn('k: [CELL1]', r.stdout)
    self.assertEqual(head, sh(self.dig, 'git', 'rev-parse', 'HEAD'))

  def test_primitive_without_schematic_accepted(self):
    # a symbol with no schematic in the source either (like spice/sym/NMOS.sym) needs nothing more
    write(self.src / 'a/sch/TOP.sch', SCH % 'k/sym/CELL1.sym' + 'C {a/sym/PRIM.sym} 0 0 0 0 {name=m1}\n')
    write(self.src / 'a/sym/PRIM.sym', 'v {}\n'); commit_all(self.src)
    r = self.sync(); self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
    self.assertIn('std28_lib/a/sym/PRIM.sym', self.tracked())

  def test_failing_test_refused(self):
    write(self.dig / 'tests/test_fail.py', 'import unittest\nclass T(unittest.TestCase):\n'
          '  def test_x(self):\n    self.fail("deliberate")\n')
    commit_all(self.dig)
    head = sh(self.dig, 'git', 'rev-parse', 'HEAD')
    r = self.sync(); self.assertEqual(r.returncode, 1, r.stdout)
    self.assertIn('unit tests: FAIL', r.stdout)
    self.assertEqual(head, sh(self.dig, 'git', 'rev-parse', 'HEAD'))
    self.assertEqual(self.tracked(), [])

  def test_dropped_cell_moved_aside(self):
    write(self.dig / 'sync/manifest.yaml',
          'lib:\n  dest: xschem_libs\n  dirs: [a]\n  cells:\n    k: [CELL1, CELL2]\n'); commit_all(self.dig)
    self.assertEqual(self.sync().returncode, 0)
    self.assertIn('std28_lib/k/sch/CELL2.sch', self.tracked())
    write(self.dig / 'sync/manifest.yaml',
          'lib:\n  dest: xschem_libs\n  dirs: [a]\n  cells:\n    k: [CELL1]\n'); commit_all(self.dig)
    r = self.sync(); self.assertEqual(r.returncode, 0, r.stdout)
    self.assertNotIn('std28_lib/k/sch/CELL2.sch', self.tracked())
    aside = list((self.dig / 'work/removed').rglob('CELL2.sch'))
    self.assertEqual(len(aside), 1, r.stdout)

  def test_uncommitted_digrepo_refused(self):
    write(self.dig / 'paths.yaml', (self.dig / 'paths.yaml').read_text() + '# edit\n')
    r = self.sync(); self.assertEqual(r.returncode, 1); self.assertIn('uncommitted', r.stdout)

  def test_only_committed_source_copied(self):
    write(self.src / 'k/sch/CELL1.sch', SCH % 'devices/opin.sym')  # not committed
    self.assertEqual(self.sync().returncode, 0)
    self.assertIn('devices/ipin.sym', (self.dig / 'std28_lib/k/sch/CELL1.sch').read_text())


class RootsTest(Base):
  """Source: testbench tb/TB uses k/A; A uses k/B; k/C and k/U exist but nothing uses them."""

  def setUp(self):
    super().setUp()
    for c in ('A', 'B', 'C', 'U'):
      write(self.src / f'k/sym/{c}.sym', 'v {}\n')
    write(self.src / 'tb/sch/TB.sch', SCH % 'k/sym/A.sym')
    write(self.src / 'k/sch/A.sch', SCH % 'k/sym/B.sym')
    for c in ('B', 'C', 'U'):
      write(self.src / f'k/sch/{c}.sch', SCH % 'devices/ipin.sym')
    commit_all(self.src)
    write(self.dig / 'sync/manifest.yaml', 'lib:\n  dest: xschem_libs\n  roots:\n    tb: [TB]\n')
    commit_all(self.dig)

  def cells(self):
    return sorted({f.rsplit('/', 1)[1].split('.')[0] for f in self.tracked()})

  def check(self):
    return subprocess.run([PY, str(self.dig / 'sync/sync.py'), '--sources', str(self.tmp / 'sources.yaml'),
                           '--check'], cwd=self.dig, capture_output=True, text=True)

  def test_closure_held_then_accepted(self):
    head = sh(self.dig, 'git', 'rev-parse', 'HEAD')
    r = self.sync(); self.assertEqual(r.returncode, 3, r.stdout + r.stderr)
    for c in ('k/A', 'k/B', 'tb/TB'):
      self.assertIn(c, r.stdout)
    self.assertEqual(head, sh(self.dig, 'git', 'rev-parse', 'HEAD'))     # held: nothing changed
    r = self.sync('--accept-new'); self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
    self.assertEqual(self.cells(), ['A', 'B', 'TB'])                     # C and U not copied
    self.assertIn('k: [A, B]', (self.dig / 'sync/selection.lock.yaml').read_text().replace("'", ''))

  def test_new_cell_held(self):
    self.assertEqual(self.sync('--accept-new').returncode, 0)
    write(self.src / 'tb/sch/TB.sch', SCH % 'k/sym/A.sym' + 'C {k/sym/C.sym} 0 0 0 0 {name=x2}\n')
    commit_all(self.src)
    r = self.sync(); self.assertEqual(r.returncode, 3, r.stdout)
    self.assertIn('k/C', r.stdout); self.assertNotIn('k/A ', r.stdout)
    self.assertNotIn('C', self.cells())
    self.assertEqual(self.sync('--accept-new').returncode, 0)
    self.assertIn('C', self.cells())

  def test_check(self):
    self.assertEqual(self.check().returncode, 1)                         # no lock file yet
    self.assertEqual(self.sync('--accept-new').returncode, 0)
    r = self.check(); self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
    write(self.src / 'k/sch/U.sch', SCH % 'devices/opin.sym'); commit_all(self.src)
    self.assertEqual(self.check().returncode, 0)                         # U is not selected
    write(self.src / 'k/sch/B.sch', SCH % 'devices/opin.sym'); commit_all(self.src)
    r = self.check(); self.assertEqual(r.returncode, 1); self.assertIn('k/sch/B.sch', r.stdout)
    self.assertEqual(self.sync().returncode, 0)
    self.assertEqual(self.check().returncode, 0)
    write(self.dig / 'sync/manifest.yaml', 'lib:\n  dest: xschem_libs\n  roots:\n    tb: [TB, ]\n')
    commit_all(self.dig)
    r = self.check(); self.assertEqual(r.returncode, 1); self.assertIn('manifest.yaml', r.stdout)

  def test_unused_cells_moved_aside(self):
    self.assertEqual(self.sync('--accept-new').returncode, 0)
    write(self.src / 'tb/sch/TB.sch', SCH % 'devices/ipin.sym'); commit_all(self.src)
    r = self.sync(); self.assertEqual(r.returncode, 0, r.stdout)
    self.assertEqual(self.cells(), ['TB'])
    self.assertEqual(len(list((self.dig / 'work/removed').rglob('A.sch'))), 1)
    self.assertIn('no longer needed (moved aside): k/A, k/B', sh(self.dig, 'git', 'log', '-1', '--format=%B'))

  def test_extras(self):
    self.assertEqual(self.sync('--accept-new').returncode, 0)
    ex = lambda *a: subprocess.run([PY, str(self.dig / 'sync/sync.py'), '--sources', str(self.tmp / 'sources.yaml'),
                                    *a], cwd=self.dig, capture_output=True, text=True)
    self.assertEqual(ex('--add-extra', 'lib', 'k/sym/NOPE.sym').returncode, 1)
    r = ex('--add-extra', 'lib', 'k/sym/U.sym', '--note', 'test'); self.assertEqual(r.returncode, 0, r.stdout)
    self.assertIn('k/sym/U.sym', (self.dig / 'sync/extras.yaml').read_text())
    commit_all(self.dig)
    r = self.sync(); self.assertEqual(r.returncode, 0, r.stdout)        # the extra is approved by adding it
    self.assertIn('U', self.cells())
    self.assertEqual(ex('--remove-extra', 'lib', 'k/sym/U.sym').returncode, 0)
    commit_all(self.dig)
    self.assertEqual(self.sync().returncode, 0)
    self.assertNotIn('U', self.cells())


class MarksTest(Base):
  """Testbench tb/TST_1 uses k/A; A uses k/B; tb/TST_2 uses k/B and k/D; tb/TST_X places a missing symbol. DigRepo
  already has old copies of k/B, k/D and k/U."""

  def setUp(self):
    super().setUp()
    two = SCH % 'k/sym/B.sym' + 'C {k/sym/D.sym} 0 0 0 0 {name=x2}\n'
    for c, text in {'k/A': SCH % 'k/sym/B.sym', 'k/B': SCH % 'devices/ipin.sym', 'k/D': SCH % 'devices/ipin.sym',
                    'k/U': SCH % 'k/sym/B.sym', 'tb/TST_1': SCH % 'k/sym/A.sym', 'tb/TST_2': two,
                    'tb/TST_X': SCH % 'k/sym/GONE.sym'}.items():
      d, n = c.split('/')
      write(self.src / d / 'sch' / f'{n}.sch', text)
      write(self.src / d / 'sym' / f'{n}.sym', 'v {}\n')
    commit_all(self.src)
    write(self.dig / 'sync/manifest.yaml',
          "lib:\n  dest: xschem_libs\n  marks: true\n  exclude: ['k/sym/BARRED.sym']\n")
    cfg = yaml.safe_load((self.dig / 'sync/deps_ui.yaml').read_text())
    cfg['repos'] = [{'name': 'lib', 'dest': 'std28_lib', 'bench_folder': 'tb', 'bench_prefix': 'TST_',
                     'folders': ['tb', 'k'], 'verilog_models': []}]
    write(self.dig / 'sync/deps_ui.yaml', yaml.safe_dump(cfg))
    for c in 'BDU':
      write(self.dig / f'std28_lib/k/sch/{c}.sch', 'old\n')
    commit_all(self.dig)

  def marks(self, **marks):
    write(self.dig / 'sync/updates.yml', yaml.safe_dump({'lib': marks}))

  def text(self, r):
    return (self.dig / 'std28_lib' / r).read_text()

  def names(self):
    return [f.removeprefix('std28_lib/') for f in self.tracked()]

  def test_no_marks_leaves_the_copy_alone(self):
    before = self.tracked()
    r = self.sync(); self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
    self.assertEqual(self.tracked(), before)
    self.assertEqual(self.text('k/sch/B.sch'), 'old\n')
    self.assertIn('3 without a mark left alone', r.stdout)

  def test_leftover_without_its_symbol_is_only_noted(self):
    write(self.dig / 'std28_lib/k/sch/U.sch', SCH % 'k/sym/B.sym'); commit_all(self.dig)
    r = self.sync(); self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
    self.assertIn('1 schematics without a mark that use symbols', r.stdout)

  def test_include_brings_all_it_uses_and_nothing_else(self):
    self.marks(include=['tb/TST_1'])
    r = self.sync(); self.assertEqual(r.returncode, 3, r.stdout + r.stderr)      # A and TST_1 are new: held
    self.assertIn('k/A', r.stdout); self.assertNotIn('    k/B', r.stdout)
    r = self.sync('--accept-new'); self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
    self.assertEqual(self.names(), ['k/sch/A.sch', 'k/sch/B.sch', 'k/sch/D.sch', 'k/sch/U.sch', 'k/sym/A.sym',
                                    'k/sym/B.sym', 'tb/sch/TST_1.sch', 'tb/sym/TST_1.sym'])
    self.assertEqual(self.text('k/sch/B.sch'), SCH % 'devices/ipin.sym')
    self.assertEqual(self.text('k/sch/U.sch'), 'old\n')
    self.assertEqual(sh(self.dig, 'git', 'status', '--porcelain'), '')           # updates.yml went with it
    self.assertIn('sync/updates.yml', sh(self.dig, 'git', 'show', '--name-only', '--format=', 'HEAD'))

  def test_extra_that_is_a_link(self):
    """A listed link to a file outside the source is copied as that file's contents; one not listed is left out."""
    write(self.tmp / 'outside/R.v', 'module R; endmodule\n')
    for n in ('R.v', 'L.v'):
      (self.src / n).symlink_to(self.tmp / 'outside/R.v')
    commit_all(self.src)
    write(self.dig / 'sync/extras.yaml', yaml.safe_dump({'lib': [{'path': 'R.v'}]}))
    self.marks(include=['tb/TST_2'])
    commit_all(self.dig)
    r = self.sync('--accept-new'); self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
    self.assertFalse((self.dig / 'std28_lib/R.v').is_symlink())
    self.assertEqual(self.text('R.v'), 'module R; endmodule\n')
    self.assertNotIn('L.v', self.names())
    write(self.dig / 'sync/extras.yaml', yaml.safe_dump({'lib': [{'path': 'R.v'}, {'path': 'L.v'}]}))
    (self.tmp / 'outside/R.v').unlink()
    commit_all(self.dig)
    self.assertNotEqual(self.sync().returncode, 0)          # the file it leads to is gone

  def test_exclude_and_partial(self):
    self.marks(include=['tb/TST_1'], exclude=['tb/TST_2'], partial=['k/U'])
    r = self.sync('--accept-new'); self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
    self.assertNotIn('k/sch/D.sch', self.names())
    self.assertIn('k/sch/B.sch', self.names())                                    # TST_1 needs it
    self.assertEqual(self.text('k/sch/U.sch'), 'old\n')
    self.assertEqual(len(list((self.dig / 'work/removed').rglob('D.sch'))), 1)

  def test_exclude_goes_away_when_done(self):
    write(self.dig / 'std28_lib/tb/sch/TST_2.sch', 'old\n'); commit_all(self.dig)
    write(self.dig / 'sync/updates.yml', '# kept\n' + yaml.safe_dump({'lib': {'include': ['tb/TST_1'], 'exclude': ['tb/TST_2']}}))
    r = self.sync('--accept-new'); self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
    self.assertNotIn('tb/sch/TST_2.sch', self.names())
    text = (self.dig / 'sync/updates.yml').read_text()
    self.assertTrue(text.startswith('# kept\n'))
    self.assertEqual(yaml.safe_load(text), {'lib': {'include': ['tb/TST_1'], 'exclude': []}})
    self.assertEqual(sh(self.dig, 'git', 'status', '--porcelain'), '')
    self.marks(include=['tb'], exclude=['tb/TST_2'])                              # its folder would bring it back
    r = self.sync('--accept-new'); self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
    self.assertIn('tb/TST_2', (self.dig / 'sync/updates.yml').read_text())
    self.assertNotIn('tb/sch/TST_2.sch', self.names())

  def test_partial_cell_missing_from_the_copy_is_refused(self):
    self.marks(include=['tb/TST_1'], partial=['k/A'])
    r = self.sync('--accept-new'); self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
    self.assertIn('uses k/sym/A.sym', r.stdout)

  def test_fault_and_barred_refused(self):
    self.marks(include=['tb/TST_X'])
    r = self.sync('--accept-new'); self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
    self.assertIn('k/sym/GONE.sym', r.stdout)
    write(self.src / 'k/sym/BARRED.sym', 'v {}\n')
    write(self.src / 'tb/sch/TST_X.sch', SCH % 'k/sym/BARRED.sym'); commit_all(self.src)
    r = self.sync('--accept-new'); self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
    self.assertIn('excluded by sync/manifest.yaml: k/sym/BARRED.sym', r.stdout)

  def test_only_the_last_commit_counts(self):
    self.marks(include=['tb/TST_1'])
    write(self.src / 'k/sch/A.sch', SCH % 'k/sym/GONE.sym')                        # not committed
    r = self.sync('--accept-new'); self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
    self.assertEqual(self.text('k/sch/A.sch'), SCH % 'k/sym/B.sym')

  def test_check(self):
    self.marks(include=['tb/TST_1'])
    self.assertEqual(self.sync('--accept-new').returncode, 0)
    r = self.sync('--check'); self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
    write(self.src / 'k/sch/U.sch', 'v {}\n'); commit_all(self.src)
    r = self.sync('--check'); self.assertEqual(r.returncode, 0, r.stdout + r.stderr)   # U has no mark
    write(self.src / 'k/sch/B.sch', 'v {}\n'); commit_all(self.src)
    r = self.sync('--check'); self.assertEqual(r.returncode, 1); self.assertIn('1 to change', r.stdout)

  def test_only(self):
    """--only: the other source's copy and its part of the lock file stay as they are, and --check still reports it."""
    other = self.tmp / 'other'
    write(other / 'docs/a.txt', 'one\n')
    sh(self.tmp, 'git', 'init', '-q', '-b', 'main', str(other)); commit_all(other)
    man = self.dig / 'sync/manifest.yaml'
    write(man, man.read_text() + 'other:\n  dest: simlib\n  dirs: [docs]\n')
    listed = yaml.safe_load((self.tmp / "sources.yaml").read_text())
    write((self.tmp / "sources.yaml"), yaml.safe_dump({**listed, 'other': str(other)}))
    commit_all(self.dig)
    r = self.sync(); self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
    lock = lambda: yaml.safe_load((self.dig / 'sync/selection.lock.yaml').read_text())
    before = lock()
    write(other / 'docs/a.txt', 'two\n'); commit_all(other)
    self.marks(include=['tb/TST_1'])
    r = self.sync('--only', 'lib', '--accept-new'); self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
    self.assertIn('tb/sch/TST_1.sch', self.names())
    self.assertEqual(lock()['sources']['other'], before['sources']['other'])
    self.assertEqual(list(lock()['sources']), ['lib', 'other'])
    [copy] = [f for f in sh(self.dig, 'git', 'ls-files').splitlines() if f.endswith('docs/a.txt')]
    self.assertEqual((self.dig / copy).read_text(), 'one\n')
    r = self.sync('--check'); self.assertEqual(r.returncode, 1); self.assertIn('other has 1', r.stdout)
    self.assertNotIn('lib has', r.stdout)
    self.assertEqual(self.sync('--only', 'nothere').returncode, 2)

  def test_move_aside(self):
    (self.dig / 'std28_lib/k/sch/B.sch').unlink()                                 # one is gone already
    r = self.sync('--move-aside', 'lib', 'k'); self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
    self.assertEqual(self.tracked(), [])
    self.assertEqual(len(list((self.dig / 'work/removed').rglob('*.sch'))), 2)
    self.assertEqual(sh(self.dig, 'git', 'status', '--porcelain'), '')
    self.assertTrue(sh(self.dig, 'git', 'log', '-1', '--format=%s').startswith('sync:'))
    self.assertEqual(self.sync('--move-aside', 'lib', 'nothere').returncode, 1)
    self.assertEqual(self.sync().returncode, 0)                                   # and it stays away
    self.assertEqual(self.tracked(), [])

  def test_move_aside_refused_without_marks(self):
    write(self.dig / 'sync/manifest.yaml', 'lib:\n  dest: xschem_libs\n  dirs: [k]\n'); commit_all(self.dig)
    self.assertEqual(self.sync('--move-aside', 'lib', 'k').returncode, 1)


if __name__ == '__main__':
  unittest.main()
