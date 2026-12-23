"""Unit tests for lib/sim_kind.py (is a test bench a digital or an analog simulation?).

    vy -m unittest tests/test_sim_kind.py

The synthetic cases build a small library in a temporary folder; the real cases use
std28_lib through ~/.xschem/xschemrc and are skipped when it can't be read.
"""
from __future__ import annotations

import os
import sys
import tempfile
import unittest
from pathlib import Path
from string import Template

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from lib.sim_kind import ANALOG, DIGITAL, sim_kind  # noqa: E402

setTmplt = lambda tmpl, dct : Template(tmpl).substitute(dct)

SYM = 'v {xschem version=3.4.5 file_version=1.2}\nK {type=$type\n$extra}\n'
INST = 'C {$ref} 0 0 0 0 {name=$name}\n'
PRIMITIVE = 'verilog_primitive=true\n'


def find_sch(sym: Path) -> Path | None:
    """The same rule as run_sim_ui.find_sch_for_sym."""
    sch = Path(str(sym).replace('/sym/', '/sch/')).with_suffix('.sch')
    return sch if sch.exists() else None


class Lib:
    """A throw-away xschem library: lib/sym/<cell>.sym and lib/sch/<cell>.sch."""

    def __init__(self, root: Path):
        self.root = root
        for d in ('lib/sym', 'lib/sch', 'devices'):
            (root / d).mkdir(parents=True, exist_ok=True)
        self.sym('devices/lab_pin', 'label')
        self.sym('devices/ipin', 'ipin')
        self.sym('devices/vsource', 'vsource')

    def sym(self, ref: str, type_: str, primitive: bool = False):
        (self.root / f'{ref}.sym').write_text(setTmplt(SYM, {'type': type_, 'extra': PRIMITIVE if primitive else ''}))

    def cell(self, name: str, insts: list[tuple[str, str]], primitive: bool = False):
        self.sym(f'lib/sym/{name}', 'subcircuit', primitive)
        (self.root / f'lib/sch/{name}.sch').write_text(
            ''.join(setTmplt(INST, {'ref': f'{r}.sym', 'name': n}) for r, n in insts))

    def kind(self, name: str):
        return sim_kind(self.root / f'lib/sch/{name}.sch', [str(self.root)], find_sch)


class SyntheticTest(unittest.TestCase):

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.lib = Lib(Path(self.tmp.name))
        self.lib.sym('lib/sym/NMOS', 'nmos')
        self.lib.cell('INV', [('lib/sym/NMOS', 'MN1')], primitive=True)   # a primitive with transistors inside

    def tearDown(self):
        self.tmp.cleanup()

    def test_digital_when_every_leaf_is_primitive(self):
        self.lib.cell('BLK', [('lib/sym/INV', 'I1'), ('devices/lab_pin', 'l1')])
        self.lib.cell('TB', [('lib/sym/BLK', 'XB'), ('devices/vsource', 'V1'), ('devices/ipin', 'p1')])
        self.assertEqual(self.lib.kind('TB')[0], DIGITAL)

    def test_walk_stops_at_a_primitive(self):
        self.lib.cell('TB', [('lib/sym/INV', 'XI')])
        self.assertEqual(self.lib.kind('TB')[0], DIGITAL)

    def test_analog_leaf_inside_a_non_primitive_block(self):
        self.lib.cell('BLK', [('lib/sym/INV', 'I1'), ('lib/sym/NMOS', 'MN9')])
        self.lib.cell('TB', [('lib/sym/BLK', 'XB')])
        kind, why = self.lib.kind('TB')
        self.assertEqual(kind, ANALOG)
        self.assertIn('NMOS in XB/MN9', why)

    def test_top_level_sources_and_loads_are_skipped(self):
        self.lib.sym('lib/sym/CAP', 'primitive')
        self.lib.cell('TB', [('lib/sym/INV', 'XI'), ('lib/sym/CAP', 'CL'), ('devices/vsource', 'V1')])
        self.assertEqual(self.lib.kind('TB')[0], DIGITAL)

    def test_capacitors_alone_keep_a_bench_digital(self):
        self.lib.sym('lib/sym/NMOSCAP_18', 'primitive')                    # a SPICE capacitor device
        self.lib.cell('BLK', [('lib/sym/INV', 'I1'), ('lib/sym/NMOSCAP_18', 'C_1')])
        self.lib.cell('TB', [('lib/sym/BLK', 'XB')])
        kind, why = self.lib.kind('TB')
        self.assertEqual(kind, DIGITAL)
        self.assertIn('1 capacitors', why)

    def test_capacitor_beside_a_transistor_is_still_analog(self):
        self.lib.sym('lib/sym/CAP', 'primitive')
        self.lib.cell('BLK', [('lib/sym/CAP', 'C1'), ('lib/sym/NMOS', 'MN9')])
        self.lib.cell('TB', [('lib/sym/BLK', 'XB')])
        kind, why = self.lib.kind('TB')
        self.assertEqual(kind, ANALOG)
        self.assertIn('NMOS in XB/MN9', why)

    def test_no_cell_under_test_is_analog(self):
        self.lib.cell('TB', [('devices/vsource', 'V1')])
        self.assertEqual(self.lib.kind('TB')[0], ANALOG)


class RealBenchTest(unittest.TestCase):
    """Benches in std28_lib (designer, 2026-11-07)."""

    @classmethod
    def setUpClass(cls):
        os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
        try:
            import run_sim_ui as R
        except Exception as exc:                # no PySide6 or no xschemrc here
            raise unittest.SkipTest(f'run_sim_ui not importable: {exc}')
        cls.R = R
        cls.lib_paths = R.parse_xschem_lib_paths()
        if not cls.lib_paths:
            raise unittest.SkipTest('no XSCHEM_LIBRARY_PATH')

    def kind(self, name):
        R = self.R
        sym = R.find_symbol_file(name, self.lib_paths)
        sch = (R.find_sch_for_sym(sym) if sym else None) or R.find_sch_in_library(name, self.lib_paths)
        if sch is None:
            self.skipTest(f'{name} not in the library')
        return sim_kind(sch, self.lib_paths, R.find_sch_for_sym)

    def test_oscillator_is_analog(self):
        self.assertEqual(self.kind('TST_OSC_GF2')[0], ANALOG)

    def test_adder_is_digital(self):
        self.assertEqual(self.kind('TST_CLA16')[0], DIGITAL)

    def test_flip_flop_bench_is_digital(self):
        self.assertEqual(self.kind('TST_JKDEUS_7X2')[0], DIGITAL)

    def test_bench_with_capacitor_stubs_is_digital(self):
        self.assertEqual(self.kind('TST_VRLG_BLCKS2')[0], DIGITAL)      # 6 NMOSCAP_18 (designer, 2026-11-07)


if __name__ == '__main__':
    unittest.main()
