"""tools/nightly.py on small made-up repositories: a DigRepo whose sync, setup and test programs are stand-ins, one source
and a folder in place of GitHub. No network."""
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))
import nightly  # noqa: E402

# The stand-in for sync/sync.py: copies the file `a` of the source; exit status 3 while the source has a file `held`.
SYNC = '''import subprocess, sys
from pathlib import Path
import yaml
args = sys.argv[1:]
names = args[args.index('--only') + 1:]
folders = yaml.safe_load(Path(args[args.index('--sources') + 1]).read_text())
new = {n: Path(folders[n], 'a').read_text() for n in names}
if '--check' in args:
  sys.exit(int(any(not Path(n).exists() or Path(n).read_text() != t for n, t in new.items())))
if any(Path(folders[n], 'refuse').exists() for n in names):
  sys.exit(1)
if any(Path(folders[n], 'held').exists() for n in names) and '--accept-new' not in args:
  print('held:\\n    km_lib/NEW_CELL')
  sys.exit(3)
for n, t in new.items():
  Path(n).write_text(t)
subprocess.run(['git', 'add', '-A'], check=True)
subprocess.run(['git', 'commit', '-q', '-m', 'sync: made up'], check=True)
print('committed: made up')
'''
SETUP = f'mkdir -p .venv/bin && ln -s "{sys.executable}" .venv/bin/python\n'
TEST = '''import sys
from pathlib import Path
bad = 'broken' in Path('code').read_text()
print('FAIL 0.1 s made_up\\n0 passed, 1 failed' if bad else '1 passed, 0 failed')
sys.exit(bad)
'''


def git(folder, *args):
  return subprocess.run(['git', '-C', str(folder), *args], check=True, capture_output=True, text=True).stdout.strip()


class NightlyTest(unittest.TestCase):

  def setUp(self):
    tmp = tempfile.TemporaryDirectory()
    self.addCleanup(tmp.cleanup)
    top = Path(tmp.name)
    self.root, self.github = top / 'DigRepo', top / 'github.git'
    self.lib, self.code = top / 'lib', top / 'code'
    for repo in (self.root, self.lib, self.code):
      repo.mkdir()
      git(repo, 'init', '-q', '-b', 'main')
      git(repo, 'config', 'user.name', 'test')
      git(repo, 'config', 'user.email', 'test@localhost')
    self.commit(self.lib, a='lib 1')
    self.commit(self.code, a='code 1')
    self.commit(self.root, **{'sync/sync.py': SYNC, 'setup.sh': SETUP, 'tools/test_clone.py': TEST, '.gitignore': 'work/\n.venv/\n',
                              'sync/manifest.yaml': 'lib: {marks: true}\ncode: {}\n', 'lib': 'lib 1', 'code': 'code 1'})
    first = git(self.root, 'commit-tree', 'main^{tree}', '-m', 'first snapshot')
    git(self.root, 'update-ref', 'refs/snapshots/github', first)
    git(top, 'init', '-q', '--bare', '-b', 'main', str(self.github))
    git(self.root, 'push', '-q', str(self.github), 'refs/snapshots/github:refs/heads/main')
    self.sources = top / 'sources.yaml'
    self.sources.write_text(yaml.safe_dump({'lib': str(self.lib), 'code': str(self.code)}))
    self.cfg = {**nightly.CFG, 'remote': str(self.github), 'path_add': []}
    self.first, self.main = first, git(self.root, 'rev-parse', 'main')

  def commit(self, repo, **files):
    for name, text in files.items():
      (repo / name).parent.mkdir(parents=True, exist_ok=True)
      (repo / name).write_text(text)
    git(repo, 'add', '-A')
    git(repo, 'commit', '-q', '-m', 'made up')

  def night(self, publish=True, quick=False, **more):
    """Run it; its exit status. self.said: result.txt; self.told: how often the designer was called."""
    n = nightly.Night(self.root, self.sources, self.cfg, publish, quick, **more)
    n.stamp = f'2026-01-01_{len(list(self.root.glob("work/nightly/logs/*"))):06d}'
    n.run_folder, n.logs = n.folder / 'runs' / n.stamp, n.folder / 'logs' / n.stamp
    self.told = []
    n.notify = self.told.append
    with open(os.devnull, 'w') as null:
      real, sys.stdout = sys.stdout, null
      try:
        status = n.run()
      finally:
        sys.stdout = real
    self.said = (n.folder / 'result.txt').read_text()
    return status

  def on_github(self, name):
    return git(self.github, 'show', f'main:{name}')

  def assertUnchanged(self):
    self.assertEqual(git(self.github, 'rev-parse', 'main'), self.first)
    self.assertEqual(git(self.root, 'rev-parse', 'refs/snapshots/github'), self.first)
    self.assertEqual(git(self.root, 'rev-parse', 'main'), self.main)

  def test_a_change_reaches_github_and_digrepo(self):
    self.commit(self.code, a='code 2')
    self.assertEqual(self.night(), 0)
    self.assertEqual(self.on_github('code'), 'code 2')
    self.assertEqual((self.root / 'code').read_text(), 'code 2')
    self.assertEqual(git(self.root, 'rev-parse', 'refs/snapshots/github'), git(self.github, 'rev-parse', 'main'))
    self.assertEqual(git(self.github, 'rev-list', '--count', 'main'), '2')        # snapshots only, not DigRepo's history
    self.assertEqual(git(self.root, 'status', '--short'), '')
    self.assertEqual(self.told, [])

  def test_nothing_new(self):
    self.assertEqual(self.night(), 0)
    self.assertIn('nothing new', self.said)
    self.assertUnchanged()

  def test_a_commit_in_digrepo_alone_is_published(self):
    self.commit(self.root, **{'README.md': 'new'})
    self.assertEqual(self.night(), 0)
    self.assertEqual(self.on_github('README.md'), 'new')

  def test_try_publishes_nothing(self):
    self.commit(self.code, a='code 2')
    self.assertEqual(self.night(publish=False), 0)
    self.assertUnchanged()

  def test_a_failed_test_stops_it(self):
    self.commit(self.code, a='broken')
    self.assertEqual(self.night(), 1)
    self.assertIn('FAIL 0.1 s made_up', self.said)
    self.assertEqual(len(self.told), 1)
    self.assertUnchanged()

  def test_a_refused_sync_stops_it(self):
    self.commit(self.code, a='code 2', refuse='')
    self.assertEqual(self.night(), 1)
    self.assertUnchanged()

  def test_new_cells_wait_and_the_rest_goes_on(self):
    self.commit(self.lib, a='lib 2', held='')
    self.commit(self.code, a='code 2')
    self.assertEqual(self.night(), 0)
    self.assertEqual((self.on_github('lib'), self.on_github('code')), ('lib 1', 'code 2'))
    self.assertIn('WAITING FOR YOU', self.said)
    self.assertEqual(len(self.told), 1)

  def test_a_source_on_another_branch_is_left_out(self):
    git(self.lib, 'switch', '-q', '-c', 'iter/x')
    self.commit(self.lib, a='lib 2')
    self.commit(self.code, a='code 2')
    self.assertEqual(self.night(), 0)
    self.assertEqual((self.on_github('lib'), self.on_github('code')), ('lib 1', 'code 2'))
    self.assertIn('iter/x', self.said)

  def test_secrets_are_never_published(self):
    for name, text in {'keys/hello.py': 'x', 'cell.v': 'NAND2D1BW' + 'P7T30'}.items():
      with self.subTest(name):
        self.commit(self.root, **{name: text})
        self.main = git(self.root, 'rev-parse', 'main')
        self.assertEqual(self.night(), 1)
        self.assertIn(name, self.said)
        self.assertUnchanged()
        git(self.root, 'rm', '-q', name)
        git(self.root, 'commit', '-q', '-m', 'removed')

  def test_github_out_of_reach_then_back(self):
    self.commit(self.code, a='code 2')
    away = self.github.with_name('away.git')
    self.github.rename(away)
    self.assertEqual(self.night(), 1)
    away.rename(self.github)
    self.assertUnchanged()
    self.assertEqual(self.night(), 0)
    self.assertEqual(self.on_github('code'), 'code 2')

  def test_never_with_force(self):
    other = git(self.root, 'commit-tree', 'main^{tree}', '-m', 'made elsewhere')
    git(self.root, 'push', '-q', '-f', str(self.github), f'{other}:refs/heads/main')
    self.commit(self.code, a='code 2')
    self.assertEqual(self.night(), 1)
    self.assertEqual(git(self.github, 'rev-parse', 'main'), other)

  def test_open_work_in_digrepo_is_kept(self):
    self.commit(self.code, a='code 2')
    (self.root / 'code').write_text('being edited')
    self.assertEqual(self.night(), 0)
    self.assertEqual(self.on_github('code'), 'code 2')
    self.assertEqual((self.root / 'code').read_text(), 'being edited')
    self.assertIn('was not updated', self.said)
    git(self.root, 'restore', 'code')
    self.assertEqual(self.night(), 0)                       # nothing new for GitHub, but DigRepo catches up
    self.assertEqual((self.root / 'code').read_text(), 'code 2')

  def test_quick_publishes_without_sync_and_tests_and_the_night_tests_it(self):
    self.commit(self.code, a='code 2')                      # a source change: not for --quick
    self.commit(self.root, **{'README.md': 'new', 'code': 'broken'})
    (self.root / 'README.md').write_text('being edited')
    self.assertEqual(self.night(quick=True), 0)
    self.assertEqual((self.on_github('README.md'), self.on_github('code')), ('new', 'broken'))
    self.assertIn('not tested', self.said)
    self.assertRegex(self.said, 'NOT INCLUDED.*README.md')
    self.assertEqual(git(self.github, 'rev-list', '--count', 'main'), '2')
    git(self.root, 'restore', 'README.md')
    self.commit(self.code, a='broken')                      # the sync now changes nothing: only the mark makes the night test it
    self.assertEqual(self.night(), 1)
    self.assertIn('FAIL 0.1 s made_up', self.said)

  def test_a_night_that_passes_clears_the_mark(self):
    self.commit(self.root, **{'README.md': 'new'})
    self.assertEqual(self.night(quick=True), 0)
    self.assertEqual(self.night(), 0)
    self.assertIn('1 passed', self.said)
    self.assertEqual(self.night(), 0)
    self.assertIn('nothing new', self.said)

  def test_quick_stops_for_secrets_and_try(self):
    self.commit(self.root, **{'README.md': 'new'})
    self.main = git(self.root, 'rev-parse', 'main')
    self.assertEqual(self.night(publish=False, quick=True), 0)
    self.assertUnchanged()
    self.commit(self.root, **{'keys/hello.py': 'x'})
    self.main = git(self.root, 'rev-parse', 'main')
    self.assertEqual(self.night(quick=True), 1)
    self.assertUnchanged()

  def test_quick_update_copies_and_publishes_without_tests(self):
    self.commit(self.code, a='broken')                      # a test would fail: it is not run
    self.assertEqual(self.night(quick=True, update=True), 0)
    self.assertEqual(self.on_github('code'), 'broken')
    self.assertEqual((self.root / 'code').read_text(), 'broken')
    self.assertEqual(self.night(quick=True, update=True), 0)
    self.assertIn('nothing new', self.said)
    self.assertEqual(self.night(), 1)                       # the night tests it, although nothing is new
    self.assertIn('FAIL 0.1 s made_up', self.said)
    night = (self.root / 'work/nightly/night.txt').read_text()
    self.assertEqual(self.night(quick=True, update=True), 0)
    self.assertEqual((self.root / 'work/nightly/night.txt').read_text(), night)      # the daytime does not hide the night's result

  def test_quick_update_names_new_cells_and_takes_them_when_accepted(self):
    self.commit(self.lib, a='lib 2', held='')
    self.commit(self.code, a='code 2')
    self.assertEqual(self.night(quick=True, update=True), 3)
    self.assertIn('km_lib/NEW_CELL', self.said)
    self.assertEqual((self.on_github('lib'), self.on_github('code')), ('lib 1', 'code 2'))
    self.assertEqual(self.night(quick=True, update=True, accept_new=True), 0)
    self.assertEqual(self.on_github('lib'), 'lib 2')

  def test_quick_update_stops_for_secrets(self):
    self.commit(self.code, a='NAND2D1BW' + 'P7T30')
    self.assertEqual(self.night(quick=True, update=True), 1)
    self.assertUnchanged()

  def test_old_runs_are_deleted(self):
    other = self.root / 'work' / 'nightly' / 'runs' / 'mine'
    other.mkdir(parents=True)
    for _ in range(4):
      self.night()
    self.assertEqual(sorted(p.name for p in other.parent.iterdir()), ['2026-01-01_000002', '2026-01-01_000003', 'mine'])


if __name__ == '__main__':
  unittest.main()
