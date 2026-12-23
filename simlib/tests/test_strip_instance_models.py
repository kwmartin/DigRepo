"""Unit tests for strip_instance_models.scan (redundant instance MODEL values).

    vy -m unittest tests/test_strip_instance_models.py
"""
from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from strip_instance_models import scan  # noqa: E402

SYM = 'v {xschem version=3.4.5 file_version=1.2}\nK {type=subcircuit\ntemplate="name=X1 MODEL=%s"\n%s}\n'


class StripTest(unittest.TestCase):

    def setUp(self):
        self.d = tempfile.TemporaryDirectory()
        self.root = Path(self.d.name)
        for sub in ('lib/sym', 'lib/sch'):
            (self.root / sub).mkdir(parents=True)
        self.paths = [str(self.root)]

    def tearDown(self):
        self.d.cleanup()

    def sym(self, cell, model, primitive=False, sch=False):
        (self.root / f'lib/sym/{cell}.sym').write_text(
            SYM % (model, 'verilog_primitive=true\n' if primitive else ''))
        if sch:
            (self.root / f'lib/sch/{cell}.sch').write_text('v {xschem version=3.4.5}\n')

    def run_scan(self, text):
        return scan(text, self.root / 'lib/sch/TB.sch', self.paths)

    def test_redundant_deleted_rest_unchanged(self):
        self.sym('A', 'A', sch=True)
        text = ('v {xschem version=3.4.5}\n'
                'C {lib/sym/A.sym} 0 0 0 0 {name=X1 MODEL=A spiceprefix=X}\n'
                'C {lib/sym/A.sym} 10 0 0 0 {MODEL=A name=X2}\n'
                'C {lib/sym/A.sym} 20 0 0 0 {name=X3\nMODEL=A\nfoo=1}\n'
                'N 0 0 10 0 {lab=MODEL=A}\n')
        new, res = self.run_scan(text)
        self.assertEqual(res['deleted'], 3)
        self.assertEqual(new, ('v {xschem version=3.4.5}\n'
                               'C {lib/sym/A.sym} 0 0 0 0 {name=X1 spiceprefix=X}\n'
                               'C {lib/sym/A.sym} 10 0 0 0 {name=X2}\n'
                               'C {lib/sym/A.sym} 20 0 0 0 {name=X3\nfoo=1}\n'
                               'N 0 0 10 0 {lab=MODEL=A}\n'))

    def test_different_model_kept(self):
        self.sym('A', 'A', sch=True)                    # cell with a schematic: an error
        self.sym('INV', 'DG_INV1', primitive=True)      # leaf: another size, intended
        text = ('C {lib/sym/A.sym} 0 0 0 0 {name=X1 MODEL=AOLD}\n'
                'C {lib/sym/INV.sym} 0 0 0 0 {name=I1 MODEL=DG_INV2}\n'
                'C {lib/sym/GONE.sym} 0 0 0 0 {name=G1 MODEL=GONE}\n')
        new, res = self.run_scan(text)
        self.assertEqual(new, text)
        self.assertEqual((res['deleted'], res['variant'], res['nosym']), (0, 1, 1))
        self.assertEqual([(w['inst'], w['model'], w['line']) for w in res['wrong']],
                         [('X1', 'AOLD', 1)])

    def test_analog_cell_not_wrong(self):
        self.sym('OSC', 'OSC_BEH', sch=True)            # its schematic holds a transistor
        (self.root / 'lib/sym/nmos.sym').write_text('K {type=nmos\ntemplate="name=M1"\n}\n')
        (self.root / 'lib/sch/OSC.sch').write_text('C {lib/sym/nmos.sym} 0 0 0 0 {name=M1}\n')
        text = 'C {lib/sym/OSC.sym} 0 0 0 0 {name=X1 MODEL=OSC}\n'
        new, res = self.run_scan(text)
        self.assertEqual((new, res['wrong'], res['variant']), (text, [], 1))

    def test_unbalanced_title_does_not_hide_later_instances(self):
        self.sym('A', 'A', sch=True)
        text = ('C {devices/title.sym} 0 0 0 0 {{name=l1 author="K"}\n'
                'C {lib/sym/A.sym} 0 0 0 0 {name=X1 MODEL=AOLD}\n'
                'C {lib/sym/A.sym} 0 0 0 0 {name=X2 MODEL=A}\n')
        new, res = self.run_scan(text)
        self.assertEqual((res['malformed'], res['deleted'], len(res['wrong'])), (1, 1, 1))
        self.assertEqual(new, text.replace('{name=X2 MODEL=A}', '{name=X2}'))

    def test_template_without_model_keeps_instance_model(self):
        (self.root / 'lib/sym/B.sym').write_text('K {type=subcircuit\ntemplate="name=X1"\n}\n')
        text = 'C {lib/sym/B.sym} 0 0 0 0 {name=X1 MODEL=B}\n'
        self.assertEqual(self.run_scan(text)[0], text)


if __name__ == '__main__':
    unittest.main()
