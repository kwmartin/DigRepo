"""tools/test_clone.py must notice a wrong, missing or old result; no simulation is run here."""
import sys, tempfile, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))
import test_clone as T  # noqa: E402

EXP = {'cell': 'X', 'vectors': 2, 'lines': [1, 2], 'words': [['00000a', '0000ff'], ['000000', '123456']]}


class CompareTest(unittest.TestCase):

  def compare(self, files, exp=EXP, since=0.0):
    with tempfile.TemporaryDirectory() as d:
      for name, text in files.items():
        (Path(d) / name).write_text(text)
      return T.compare('TST_X', exp, Path(d), since)

  def test_right(self):
    self.assertEqual(self.compare({'TST_X_0.dat': 'xxxxxx\n00000A\nff\n', 'TST_X_1.dat': 'x\n000000\n123456\n'}),
                     (True, '4 of 4 recorded values right'))

  def test_wrong_value(self):
    good, text = self.compare({'TST_X_0.dat': 'x\n00000b\nff\n', 'TST_X_1.dat': 'x\n000000\n123456\n'})
    self.assertFalse(good)
    self.assertIn('3 of 4', text)
    self.assertIn('TST_X_0.dat line 1 has 00000b, expected 00000a', text)

  def test_short_missing_and_old_files(self):
    self.assertFalse(self.compare({'TST_X_0.dat': 'x\n00000a\n', 'TST_X_1.dat': 'x\n000000\n123456\n'})[0])
    self.assertFalse(self.compare({'TST_X_0.dat': 'x\n00000a\nff\n'})[0])
    self.assertFalse(self.compare({'TST_X_0.dat': 'x\n00000a\nff\n', 'TST_X_1.dat': 'x\n000000\n123456\n'}, since=9e12)[0])

  def test_whole_bench_form(self):
    exp = {'bench': 'TST_X', 'periods': 2, 'recorders': {'R': {'file': 'R.dat', 'bits': 8, 'lines': ['a', 'ff']}}}
    self.assertTrue(self.compare({'R.dat': 'x\n0a\nff\n'}, exp)[0])
    self.assertFalse(self.compare({'R.dat': 'x\n0a\nfe\n'}, exp)[0])

  def test_no_expected_values_is_not_a_pass(self):
    self.assertFalse(self.compare({}, {'lines': [], 'words': []})[0])

  def test_a_crashing_test_fails(self):
    r = T.Report()
    r.line = lambda result, *a: r.count.__setitem__(result, r.count[result] + 1)
    r.do('x', lambda: 1 / 0)
    self.assertEqual(r.count['FAIL'], 1)

  def test_prepared(self):
    before = T.WORK, T.BENCHES
    with tempfile.TemporaryDirectory() as d:
      T.WORK, T.BENCHES = Path(d) / 'work', Path(d) / 'benches'
      try:
        inputs = T.inputs_file('TST_X')
        inputs.parent.mkdir(parents=True)
        inputs.write_text('Clock:\n- {clkNm: CK}\n')
        shown = T.WORK / 'testbenches' / 'TST_X' / 'verilog_display_nodes.yml'
        used = T.WORK / 'testbenches' / 'TST_X' / 'VerilogSpecs' / 'TST_X.yml'
        with self.assertRaises(ZeroDivisionError), T.prepared('TST_X'):
          self.assertEqual(shown.read_text(), '- TB_TST_X.TST_X.CK\n')
          self.assertEqual(used.read_text(), inputs.read_text())
          1 / 0
        self.assertFalse(shown.exists() or used.exists())     # removed, also after an error
        shown.write_text('- mine\n')
        used.write_text('my inputs')
        with T.prepared('TST_X'):
          self.assertEqual(used.read_text(), inputs.read_text())
        self.assertEqual((shown.read_text(), used.read_text()), ('- mine\n', 'my inputs'))   # the user's are put back
      finally:
        T.WORK, T.BENCHES = before

  def test_quicker_inputs(self):
    for folder in T.QUICKER.iterdir():
      self.assertEqual(T.inputs_file(folder.name).parent, folder)
      self.assertTrue(T.inputs_file(folder.name).is_file() and T.expected_file(folder.name).is_file())
      T.all_inputs = True
      try:
        self.assertEqual(T.inputs_file(folder.name).parent, T.BENCHES / folder.name / 'VerilogSpecs')
      finally:
        T.all_inputs = False

  def test_names_in_settings_exist(self):
    names = {t['name'] for t in T.program_tests()} | set(T.bench_tests())
    for n in [*T.CFG['needs'], *T.CFG['needs'].values(), *T.CFG['quick'], *T.CFG['skip']]:
      if (ROOT / 'std28_lib' / 'km_tb_lib').is_dir():
        self.assertIn(n, names)


if __name__ == '__main__':
  unittest.main()
