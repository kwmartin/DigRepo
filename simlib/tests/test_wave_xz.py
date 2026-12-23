"""X and Z in the Verilog waveforms (designer, 2026-11-14; plan
~/.claude/plans/vectorized-marinating-snail.md part 6).

    vy -m unittest tests/test_wave_xz.py

- lib/wave_data_model.fmt_4state, is_unknown, is_highz;
- lib/iverilog_log.parse_warnings on iverilog's own text (TST_MX_16X16B);
- verilogParse's vcd_to_dat_files -> load_waveforms -> wave_view.WaveformCanvas, through
  tests/xz_check.py in a subprocess (wave_view imports verilogParse's `lib` package).
"""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

from lib.iverilog_log import parse_warnings, where  # noqa: E402
from lib.wave_data_model import Segment, DigitalWaveRow, fmt_4state, is_highz, is_unknown  # noqa: E402

RED, YELLOW, GREEN = '#ef4444', '#facc15', '#7ee787'

IVERILOG_TEXT = """\
/home/martin/.xschem/simulations/TST_MX_16X16B_tb.v:197: warning: Port 1 (IN) of module DG_BUF16_1X1 expects 1 bit(s), given 4.
/home/martin/.xschem/simulations/TST_MX_16X16B_tb.v:197:        : Pruning 3 high bits of the expression.
/home/martin/.xschem/simulations/TST_MX_16X16B_tb.v:197: warning: Port 2 (OUT) of module DG_BUF16_1X1 expects 1 bit(s), given 4.
/home/martin/.xschem/simulations/TST_MX_16X16B_tb.v:197:        : Padding 3 high bits of the expression.
some other line
"""


class FourStateTest(unittest.TestCase):

    def test_fmt_4state(self):
        self.assertEqual(fmt_4state('1x00'), '0xX')
        self.assertEqual(fmt_4state('zzzz'), '0xZ')
        self.assertEqual(fmt_4state('zzzz0101'), '0xZ5')
        self.assertEqual(fmt_4state('0z01'), '0xX')          # Z mixed with 0/1: no value
        self.assertEqual(fmt_4state('zzzzz'), '0xZZ')        # padded with z (VCD rule)
        self.assertEqual(fmt_4state('1zzzz'), '0x1Z')
        self.assertEqual(fmt_4state('0x1z', 'bin'), '0b0X1Z')
        self.assertEqual(fmt_4state('0z1z', 'dec'), 'Z')
        self.assertEqual(fmt_4state('0x1z', 'sdec'), 'X')

    def test_predicates_and_toggle(self):
        self.assertTrue(is_unknown('x') and is_unknown('01x0'))
        self.assertFalse(is_unknown(1) or is_unknown('zz'))
        self.assertTrue(is_highz('z') and is_highz('zzzz'))
        self.assertFalse(is_highz('0z') or is_highz(0))
        row = DigitalWaveRow('A', [Segment(0, 1, 0), Segment(1, 2, 'x'), Segment(2, 3, 1)])
        row.toggle_start_value()
        self.assertEqual([s.value for s in row.segments], [1, 'x', 0])

    def test_parse_warnings(self):
        got = parse_warnings(IVERILOG_TEXT)
        self.assertEqual(len(got), 2)
        self.assertTrue(got[1].startswith('/home/martin/.xschem/simulations/TST_MX_16X16B_tb.v:197: '
                                          'Port 2 (OUT) of module DG_BUF16_1X1 expects 1 bit(s), given 4.'))
        self.assertTrue(got[1].endswith('(Padding 3 high bits of the expression.)'))
        self.assertEqual(parse_warnings(''), [])

    def test_where(self):
        with tempfile.TemporaryDirectory() as d:
            v = Path(d) / 'tb.v'
            v.write_text('module TOP\nendmodule\nmodule KM_MX_16X16B\nwire [3:0] SA ;\n'
                         'DG_BUF16_1X1 #( .circuit( "async" ) )  X1 (  SA_[3:0] , SA[3:0] , VDD, VSS );\n'
                         'DG_INV  U7 ( A, B );\n')
            self.assertEqual(where(f'{v}:5'), 'in module KM_MX_16X16B, instance X1 (DG_BUF16_1X1)')
            self.assertEqual(where(f'{v}:6'), 'in module KM_MX_16X16B, instance U7 (DG_INV)')
            self.assertEqual(where(f'{v}:99'), '')
            text = f'{v}:5: warning: Port 2 (OUT) of module DG_BUF16_1X1 expects 1 bit(s), given 4.\n'
            self.assertIn('[in module KM_MX_16X16B, instance X1 (DG_BUF16_1X1)]', parse_warnings(text)[0])


@unittest.skipUnless(Path('/home/martin/.xschem/verilogParse/wave_view.py').exists(), 'no verilogParse')
class ConvertAndDrawTest(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        out = subprocess.run([sys.executable, str(HERE / 'xz_check.py'), cls.tmp.name],
                             capture_output=True, text=True, timeout=120)
        if out.returncode != 0:
            raise RuntimeError(out.stderr[-2000:])
        cls.r = json.loads(out.stdout.strip().splitlines()[-1])

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_dat_files(self):
        f, e = self.r['files'], {x['label']: x for x in self.r['entries']}
        self.assertEqual(f['tb_a.dat'].split(), ['0.000000000e+00', '0', '1.000000000e-08', 'x',
                                                 '2.000000000e-08', '1', '3.000000000e-08', 'z'])
        self.assertTrue(e['TB.A']['values'])
        self.assertEqual(f['tb_b.dat'].split()[3::2], ['1x00', 'zzzz', '5'])
        self.assertEqual(f['tb_c.dat'].split(), ['0.000000000e+00', 'zzzz'])   # never driven: kept
        # A 0/1-only scalar keeps the old toggle format and entry.
        self.assertEqual(f['tb_d.dat'], '1.000000000e-08\n2.000000000e-08\n')
        self.assertEqual(e['TB.D'], {'label': 'TB.D', 'file': 'tb_d', 'init': 0})
        # E and E_ both clean to tb_e: the second gets its own file, the first keeps its data.
        self.assertEqual((e['TB.E']['file'], e['TB.E_']['file']), ('tb_e', 'tb_e__2'))
        self.assertEqual(f['tb_e.dat'], '1.000000000e-08\n')
        self.assertEqual(f['tb_e__2.dat'].split(), ['0.000000000e+00', 'x'])

    def test_drawing(self):
        s = self.r['samples']
        self.assertEqual((s['A@15']['high'], s['A@15']['low']), (RED, RED))      # X band
        self.assertEqual(s['A@35']['mid'], YELLOW)                                # Z mid line
        self.assertEqual(s['A@5']['low'], GREEN)                                  # plain 0
        self.assertEqual(s['B@15']['high'], RED)                                  # bus with an X bit
        self.assertEqual(s['B@25']['mid'], YELLOW)                                # bus all Z
        self.assertEqual(s['C@15']['mid'], YELLOW)                                # never driven
        self.assertEqual(s['D@5']['low'], GREEN)

    def test_readout_and_report(self):
        self.assertEqual(self.r['readout'], {'A@15': 'X', 'A@35': 'Z', 'B@15': '0xX',
                                             'B@25': '0xZ', 'C@5': '0xZ', 'B@35': '0x5'})
        self.assertEqual(len(self.r['stuck']), 3)                 # A, C, E_


if __name__ == '__main__':
    unittest.main()
