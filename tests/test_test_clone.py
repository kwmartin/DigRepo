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

  def arch(self, values, names='DATA_0', inputs=None, exp=EXP):
    """compare_waves on a small waveform file: net names[k] has values[k][n] from the start of period n (1000 ps)."""
    names = names.split()
    lines = ['$timescale 1fs $end', '$scope module TB_TST_X $end', '$scope module TST_X $end']
    lines += [f'$var wire 24 {chr(65 + k)} {n} [23:0] $end' for k, n in enumerate(names)]
    lines += ['$scope module DUT $end', '$var wire 24 z DATA_0 [23:0] $end', '$upscope $end', '$upscope $end', '$upscope $end']
    for n in range(len(values[0])):
      lines += [f'#{n * 1000000}'] + [f'b{v[n]:b} {chr(65 + k)}' for k, v in enumerate(values)] + ['b1 z']
    with tempfile.TemporaryDirectory() as d:
      (Path(d) / 'a.vcd').write_text('\n'.join(lines))
      return T.compare_waves('TST_X', exp, T.waves(Path(d) / 'a.vcd', 'TST_X'), inputs or {}, 1000.0)

  def test_arch_right_and_wrong(self):
    self.assertEqual(self.arch([[9, 10, 255], [9, 0, 0x123456]], 'DATA_0 DATA_1'), (True, '4 of 4 recorded values right'))
    good, text = self.arch([[9, 11, 255], [9, 0, 0x123456]], 'DATA_0 DATA_1')
    self.assertFalse(good)
    self.assertIn('DATA_0 line 1 has b, expected 00000a', text)
    self.assertFalse(self.arch([[9, 9, 10, 255], [9, 9, 0, 0x123456]], 'DATA_0 DATA_1')[0])      # one period late

  def test_arch_timed(self):
    inputs = {'DATA_0': 'A0', 'DATA_1': 'A1'}                        # their values of the period before
    self.assertTrue(self.arch([[10, 255, 7], [0, 0x123456, 7]], 'A0 A1', inputs)[0])
    self.assertFalse(self.arch([[7, 10, 255], [7, 0, 0x123456]], 'A0 A1', inputs)[0])
    self.assertEqual(self.arch([[10, 255, 7]], 'A0', inputs), (True, '2 of 2 recorded values right (not in the waveform file: DATA_1)'))
    self.assertFalse(self.arch([[1, 2, 3]], 'B')[0])                 # nothing compared is not a pass

  def test_recorder_inputs(self):
    netlist = {'instances': [{'pins': {'BS': 'C__0[23:0]', 'DAT_BS': 'DATA_0[23:0]'}}, {'pins': {'A': 'X'}},
                             {'pins': {'BS': '{Z, UPD}', 'DAT_BS': 'DATA_1[23:0]'}}]}
    self.assertEqual(T.recorder_inputs(netlist), {'DATA_0': 'C__0'})

  def test_other_language(self):
    said = 'x\nswift_struct: using Python: ArchSim could not be built\n'
    self.assertIn('could not be built', T.other_language('swift', said))
    self.assertEqual(T.other_language('swift', 'periods simulated in Swift ArchTime\nswift_struct: building ArchSim\n'), '')
    self.assertEqual(T.other_language('rust', said), '')             # only its check against Struct ran in Python

  def test_reports(self):
    with tempfile.TemporaryDirectory() as d:
      write = lambda registers: [(Path(d) / f).write_text(registers if f == 'registers.yaml' else 'mean_power_uW: 5\n')
                                 for f in T.CFG['arch_sim']['reports']]
      T.first_reports.clear()
      try:
        write('A: 1\nB: 1\n')
        self.assertEqual(T.compare_reports('TST_X', 'swift', Path(d)), (True, '5 uW'))
        write('B: 1\nA: 1\n')
        self.assertEqual(T.compare_reports('TST_X', 'rust', Path(d)), (True, '5 uW, reports equal to those of swift'))
        write('A: 1\nB: 2\n')
        good, text = T.compare_reports('TST_X', 'julia', Path(d))
        self.assertFalse(good)
        self.assertIn('registers.yaml', text)
      finally:
        T.first_reports.clear()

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
    for n in [*T.CFG['needs'], *T.CFG['needs'].values(), *T.CFG['quick'], *T.CFG['skip'], *T.CFG['arch_sim']['benches']]:
      if (ROOT / 'std28_lib' / 'km_tb_lib').is_dir():
        self.assertIn(n, names)


if __name__ == '__main__':
  unittest.main()
