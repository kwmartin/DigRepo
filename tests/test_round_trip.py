"""Round trip (plan section D check (a)): the manifest selection recomputed from each source equals
what DigRepo tracks under that dest. Needs the real repo (.git) and DIGREPO_SOURCES; skipped
inside the sync stage (no .git there) and whenever the sources file is not given. EXPECTED TO FAIL
between a source moving and the next sync — run it right after sync/sync.py, not before."""
import os, subprocess, sys, unittest
from pathlib import Path
import yaml

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / 'sync'))
import digpaths  # noqa: E402
import sync as syncmod  # noqa: E402  (sync/sync.py; importing loads sync/sync.yaml, present in the stage)

MAN = yaml.safe_load((ROOT / 'sync/manifest.yaml').read_text()) or {}


@unittest.skipUnless((ROOT / '.git').exists(), 'needs the real repo (the sync stage has no .git)')
class RoundTripTest(unittest.TestCase):

  def test_tracked_equals_selection(self):
    p = os.environ.get('DIGREPO_SOURCES')
    if not (p and Path(p).is_file()):
      self.skipTest('set DIGREPO_SOURCES to run the round trip')
    srcs = yaml.safe_load(Path(p).read_text())
    P = digpaths.table(ROOT)
    for src, spec in MAN.items():
      self.assertIn(src, srcs, f'{src}: not in the sources file')
      if spec.get('marks'):            # follows sync/updates.yml: nothing may be left to do
        todo = syncmod.marks_plan(src, srcs[src], spec, P[spec['dest']].relative_to(ROOT))
        self.assertEqual((todo['add'], todo['change'], todo['remove'], todo['problems']), ([], [], [], []), src)
        continue
      rels, missing = syncmod.select(Path(srcs[src]), spec)
      self.assertEqual(missing, [], f'{src}: manifest files not tracked in the source: {missing}')
      dest_rel = str(P[spec['dest']].relative_to(ROOT))
      # ls-files with a pathspec prints paths relative to the REPO root (dest_rel/...); select()
      # returns paths relative to the SOURCE repo — strip the dest prefix before comparing.
      tracked = {l.removeprefix(dest_rel + '/')
                 for l in subprocess.run(['git', '-C', str(ROOT), 'ls-files', dest_rel],
                                         capture_output=True, text=True, check=True).stdout.splitlines() if l}
      want = set(rels)
      self.assertEqual(tracked ^ want, set(),
                       f'{src}: DigRepo tracks {len(tracked)}, the selection is {len(want)} '
                       f'(sources moved since the last sync? run sync/sync.py)')


if __name__ == '__main__':
  unittest.main()