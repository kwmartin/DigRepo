"""paths.yaml + digpaths.py: every name resolves to an absolute path, ${root}/${name} substitution,
loc() shortcuts. Runs inside the sync stage too (needs only paths.yaml + digpaths.py)."""
import sys, tempfile, unittest
from pathlib import Path
import yaml

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT))
import digpaths  # noqa: E402


class PathsTest(unittest.TestCase):

  def test_every_name_resolves_absolute(self):
    t = digpaths.table(ROOT)
    raw = yaml.safe_load((ROOT / 'paths.yaml').read_text())
    self.assertEqual(set(raw) | {'root'}, set(t))
    for k, v in t.items():
      self.assertTrue(v.is_absolute(), f'{k}: not absolute: {v}')

  def test_root_and_known_shortcuts(self):
    t = digpaths.table(ROOT)
    self.assertEqual(digpaths._root(), ROOT)                  # paths.yaml next to digpaths.py
    self.assertEqual(t['root'], ROOT)
    self.assertEqual(t['netlists'], t['work'] / 'simulations')
    self.assertEqual(t['xschem_libs'], ROOT / 'std28_lib')    # the folder name may not change (memory)

  def test_missing_name_raises(self):
    with self.assertRaises(KeyError):
      digpaths.loc('no_such_name', ROOT)

  def test_circular_names_raise(self):
    with tempfile.TemporaryDirectory() as d:
      p = Path(d); (p / 'paths.yaml').write_text('a: ${b}\nb: ${a}\n')
      with self.assertRaises(KeyError):
        digpaths.table(p)

  def test_names_resolve_in_any_order(self):
    with tempfile.TemporaryDirectory() as d:
      p = Path(d)
      (p / 'paths.yaml').write_text('c: ${a}/sub\nb: ${c}/x\na: ${root}/A\n')
      t = digpaths.table(p)
      self.assertEqual(str(t['b']), str(p / 'A' / 'sub' / 'x'))


if __name__ == '__main__':
  unittest.main()