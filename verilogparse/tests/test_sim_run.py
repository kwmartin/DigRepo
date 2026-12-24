"""lib/sim_run.py: the yml file of a run says what decides its results and its time, and compare() finds every difference."""
import copy
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'lib'))
import sim_run as R  # noqa: E402
import yaml  # noqa: E402

SPEC = """module: TST_X
Constants: {PER: 1000}
Clock:
- {clkNm: CLK, per: PER}
FinishTime: 100*PER
TimeSpcs:
- tm: 0
  vls: [[CLK, 0], [INIT, 1], [XR, '0x0']]
- tm: 1.1*PER
  vls: [[INIT, 0]]
- tm: 41.1*PER
  vls: [[XR, '0x40000']]
"""
# The same inputs written in another way: order, number format, a repeated line, the clock's start value.
SAME = """generated: true
module: TST_X
Constants:
  PER: 1000
Clock:
- clkNm: CLK
  per: PER
  initVal: 0
FinishTime: 100*PER
TimeSpcs:
- tm: 0
  vls: [[INIT, 1], [XR, 0], [CLK, 0]]
- tm: 1.1*PER
  vls: [[INIT, 0]]
- tm: 1.1*PER
  vls: [[INIT, 0]]
- tm: 41.1*PER
  vls: [[XR, "20'h40000"]]
"""
DECK = """* a comment
.option rseries=0.1m
.param
+ PER=100p
+ VDD=0.8
.inc cell.spice
VIN IN 0 PULSE(0 'VDD' 1n 1p 1p 1n 2n)
.control
save all
tran 1p 10n
write /tmp/a.raw
.endc
"""


class SimRunTest(unittest.TestCase):

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.d = Path(self.tmp.name)

    def inputs(self, text):
        f = self.d / 'TST_X.yml'
        f.write_text(text)
        return R.inputs(f)

    def record(self, **changed):
        parts = dict(inputs=self.inputs(SPEC), circuit=[{'file': 'TB.v', 'checksum': 'c'}],
                     settings={'power_models': ['A'], 'saved_signals': ['s1'], 'count_power': {'on': False}},
                     tools={'iverilog': 'version 14'})
        run = R.start(self.d, 'TST_X', 'iVerilog', **{**parts, **changed})
        out = self.d / 'TST_X_0.dat'
        out.write_text('1\n2\n')
        R.finish(run, True, [out], models=[{'file': 'm.v', 'checksum': 'm'}, {'file': 'REGS.v', 'checksum': 'r', 'used': False}])
        return yaml.safe_load(run['path'].read_text())

    def test_layout_does_not_matter_but_values_do(self):
        a = self.inputs(SPEC)
        self.assertEqual(a['checksum'], self.inputs(SAME)['checksum'])
        self.assertEqual(a['changes'][-1], [41.1, 'XR', '0x40000'])
        for old, new in (('0x40000', '0x40001'), ('41.1*', '42.1*'), ('PER: 1000', 'PER: 2500'), ('100*PER', '101*PER')):
            self.assertNotEqual(a['checksum'], self.inputs(SPEC.replace(old, new))['checksum'], new)

    def test_equal_runs(self):
        a, b = self.record(), self.record()
        self.assertEqual((a['status'], a['result']['outputs'][0]['file']), ('done', 'TST_X_0.dat'))
        self.assertEqual(R.compare(a, b), ([], [], []))
        self.assertEqual(len(list((self.d / R.FOLDER).glob('*.yml'))), 2)      # one file for each run

    def test_every_difference_is_found(self):
        a = self.record()
        settings = a['settings']
        results, times, _ = R.compare(a, self.record(inputs=self.inputs(SPEC.replace('0x40000', '0x1'))))
        self.assertTrue(results and results[0].startswith('inputs.changes') and not times)
        results, times, _ = R.compare(a, self.record(settings={**settings, 'count_power': {'on': True}}))
        self.assertEqual((results, times), ([], ['settings.count_power.on: False against True']))
        results, times, _ = R.compare(a, self.record(settings={**settings, 'power_models': []}))
        self.assertEqual((len(results), len(times)), (1, 0))
        b = copy.deepcopy(a)
        b['models'][0]['checksum'] = 'other'
        b['models'][1]['checksum'] = 'other'                                 # not used by the circuit
        self.assertEqual(R.compare(a, b)[0], ['models.m.v: m against other'])
        b = copy.deepcopy(a)
        b['computer']['name'], b['result']['outputs'][0]['checksum'] = 'elsewhere', 'x'
        self.assertEqual((R.compare(a, b)[0], len(R.compare(a, b)[1]), R.compare(a, b)[2]), ([], 1, ['TST_X_0.dat']))

    def test_file_is_there_while_the_run_goes_on(self):
        run = R.start(self.d, 'TST_X', 'iVerilog')
        self.assertEqual(yaml.safe_load(run['path'].read_text())['status'], 'running')

    def test_spice(self):
        (self.d / 'cell.spice').write_text('R1 IN 0 1k\n')
        a = R.spice_parts(DECK, self.d, {'nch': 'SECRET CARD'})
        self.assertNotIn('SECRET', yaml.safe_dump(a))
        self.assertEqual(a['inputs']['sources'], ["VIN IN 0 PULSE(0 'VDD' 1n 1p 1p 1n 2n)"])
        self.assertEqual(a['settings']['analysis'], ['tran 1p 10n'])
        self.assertEqual(R.compare(a, R.spice_parts(DECK.replace('/tmp/a', '/tmp/b'), self.d, {'nch': 'SECRET CARD'}))[0], [])
        for old, new in (('PER=100p', 'PER=90p'), ('0.1m', '0.2m'), ('10n', '20n')):
            self.assertTrue(R.compare(a, R.spice_parts(DECK.replace(old, new), self.d, {'nch': 'SECRET CARD'}))[0], new)
        (self.d / 'cell.spice').write_text('** sch_path: /elsewhere\nR1  IN 0 1k\n')         # a comment and spacing
        self.assertEqual(R.compare(a, R.spice_parts(DECK, self.d, {'nch': 'SECRET CARD'}))[0], [])
        (self.d / 'cell.spice').write_text('R1 IN 0 2k\n')
        self.assertTrue(R.compare(a, R.spice_parts(DECK, self.d, {'nch': 'SECRET CARD'}))[0])


if __name__ == '__main__':
    unittest.main()
