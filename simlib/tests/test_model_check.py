"""Unit tests for lib/model_check.py (instances whose MODEL doesn't name their own cell).

    vy -m unittest tests/test_model_check.py

The library is built in a temporary folder; the cases are those of TST_MX_16X16B
(designer, 2026-11-14): a symbol swapped under an instance that kept the old MODEL, and a
copied symbol whose template still names the cell it was copied from.
"""
from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path
from string import Template

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from lib.model_check import model_mismatches, report  # noqa: E402
from lib.sim_common import find_sch_for_sym  # noqa: E402

setTmplt = lambda tmpl, dct : Template(tmpl).substitute(dct)

SYM = 'v {xschem version=3.4.5 file_version=1.2}\nK {type=$type\ntemplate="name=X1 MODEL=$model"\n$extra}\n'
INST = 'C {lib/sym/$cell.sym} 0 0 0 0 {name=$name$props}\n'


class ModelCheckTest(unittest.TestCase):

    def setUp(self):
        self.d = tempfile.TemporaryDirectory()
        self.root = Path(self.d.name)
        for sub in ('lib/sym', 'lib/sch'):
            (self.root / sub).mkdir(parents=True)
        self.paths = [str(self.root)]

    def tearDown(self):
        self.d.cleanup()

    def sym(self, cell, model, primitive=False):
        extra = 'verilog_primitive=true\n' if primitive else ''
        (self.root / f'lib/sym/{cell}.sym').write_text(
            setTmplt(SYM, {'type': 'subcircuit', 'model': model, 'extra': extra}))

    def sch(self, cell, insts):
        text = 'v {xschem version=3.4.5 file_version=1.2}\n' + ''.join(
            setTmplt(INST, {'cell': c, 'name': n, 'props': p}) for c, n, p in insts)
        path = self.root / f'lib/sch/{cell}.sch'
        path.write_text(text)
        return path

    def check(self, sch):
        return model_mismatches(sch, self.paths, find_sch_for_sym)

    def test_tst_mx_16x16b_cases(self):
        self.sym('INV', 'DG_INV2', primitive=True)
        self.sym('MXC', 'MX')                       # copied symbol, template not renamed
        self.sym('MX16', 'MX16')
        self.sch('MXC', [('INV', 'I1', ' MODEL=DG_INV4')])     # primitive: a size swap is fine
        self.sch('MX16', [('MXC', 'MX[0]', ''), ('MXC', 'MX[1]', ' MODEL=MXC')])
        tb = self.sch('TB', [('MX16', 'X1', ' MODEL=MX16OLD')])  # symbol swapped, MODEL kept
        found = self.check(tb)
        got = sorted((f['inst'], f['model'], f['where']) for f in found)
        self.assertEqual(got, [('MX[0]', 'MX', 'symbol'), ('X1', 'MX16OLD', 'delete')])
        x1 = next(f for f in found if f['inst'] == 'X1')
        self.assertEqual((Path(x1['sch']).name, x1['line'], x1['cell']), ('TB.sch', 2, 'MX16'))
        lines = report(found)
        self.assertIn('delete MODEL=MX16OLD from the instance', '\n'.join(lines))
        self.assertEqual(len(lines), 4)

    def test_instance_over_wrong_template(self):
        self.sym('MXC', 'MX')                       # template also wrong: delete isn't enough
        self.sch('MXC', [])
        tb = self.sch('TB', [('MXC', 'X1', ' MODEL=MXOLD')])
        found = self.check(tb)
        self.assertEqual([(f['where'], f['sym_model']) for f in found], [('instance', 'MX')])
        self.assertIn('change it to MODEL=MXC', report(found)[1])

    def test_analog_cell_not_checked(self):
        self.sym('OSC', 'OSC_BEH')                  # template names another model, by design
        (self.root / 'lib/sym/nmos.sym').write_text('K {type=nmos\ntemplate="name=M1"\n}\n')
        self.sch('OSC', [('nmos', 'M1', '')])       # a transistor: an analog cell
        tb = self.sch('TB', [('OSC', 'X1', '')])
        self.assertEqual(self.check(tb), [])

    def test_clean_and_leaf_without_schematic(self):
        self.sym('A', 'A')
        self.sym('B', 'B_BEH')                      # no schematic: a behavioural leaf, not checked
        self.sch('A', [('B', 'U1', ' MODEL=B_BEH')])
        tb = self.sch('TB', [('A', 'X1', ' MODEL=A')])
        self.assertEqual(self.check(tb), [])
        self.assertEqual(report([]), [])


if __name__ == '__main__':
    unittest.main()
