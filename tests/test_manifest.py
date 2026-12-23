"""sync/manifest.yaml structure: every dest is a paths.yaml name; selections well formed. The
source-repo check runs only in the real repo (DIGREPO_SOURCES env set), never inside the sync stage."""
import os, subprocess, sys, unittest
from pathlib import Path
import yaml

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT))
import digpaths  # noqa: E402

MAN = yaml.safe_load((ROOT / 'sync/manifest.yaml').read_text()) or {}


def sources_map():
  """The dev-only sources file (never copied), from DIGREPO_SOURCES, or None."""
  p = os.environ.get('DIGREPO_SOURCES')
  return yaml.safe_load(Path(p).read_text()) if p and Path(p).is_file() else None


class ManifestTest(unittest.TestCase):

  def test_dest_is_a_paths_name(self):
    names = set(digpaths.table(ROOT))
    for src, spec in MAN.items():
      self.assertIn(spec.get('dest'), names, f'{src}: dest {spec.get("dest")!r} not in paths.yaml')

  def test_selection_well_formed(self):
    for src, spec in MAN.items():
      for key in ('files', 'dirs', 'exclude'):
        v = spec.get(key) or []
        self.assertIsInstance(v, list, f'{src}: {key} must be a list')
        self.assertTrue(all(isinstance(x, str) and x for x in v), f'{src}: {key} has empty/non-string entries')
      cells = spec.get('cells') or {}
      for folder, names in cells.items():
        self.assertIsInstance(names, list, f'{src}: cells.{folder} must be a list')
        self.assertTrue(all(isinstance(n, str) and n for n in names), f'{src}: cells.{folder} bad entry')

  @unittest.skipIf(sources_map() is None, 'set DIGREPO_SOURCES to check against the source repos')
  def test_cell_folders_exist_in_source(self):
    srcs = sources_map()
    for src, spec in MAN.items():
      self.assertIn(src, srcs, f'{src}: not in the sources file')
      tracked = subprocess.run(['git', '-C', srcs[src], 'ls-files'], capture_output=True, text=True,
                               check=True).stdout.splitlines()
      prefixes = [d + '/' for d in (spec.get('dirs') or [])] + [f + '/' for f in (spec.get('cells') or {})]
      for pre in prefixes:
        self.assertTrue(any(t.startswith(pre) for t in tracked), f'{src}: folder {pre} not tracked in the source')


if __name__ == '__main__':
  unittest.main()