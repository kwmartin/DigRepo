"""Unit tests for lib/save_list.py (explicit save list instead of `save all`).

    vy -m unittest tests/test_save_list.py

The check against ngspice itself is tests/check_save_list.py (needs a real bench).
Plan: ~/.claude/plans/vectorized-marinating-snail.md (part 4).
"""
from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from lib.save_list import replace_save_all, save_tokens  # noqa: E402

NETLIST = """\
** sch_path: x.sch
**.subckt TOP A B
*.ipin A
*.opin B
XU[0] A B MID[0] CELL
XU[1] A B MID[1] CELL
**.ends

.subckt CELL I O M
VPRB I N1 0
M1 O N1 M M 0 nmos W=1
E1 O2 0 N1 0 2
.ends
"""

TB = """\
* tb
.include ~/IC_Design/Testbenches/NgSpice/SimLib/TechCal/std28/std28_models.inc
.inc top.spice
VVDD A 0 'VDD'
VIN B 0 PULSE('VDD' 0 'RESET_TM' 'TF' 'TR' 9 10 1)
.control
save all
save i(vprobe)
tran 1p 10p
write out.raw
.endc
"""


class SaveListTest(unittest.TestCase):

    def setUp(self):
        self.d = tempfile.TemporaryDirectory()
        self.dir = Path(self.d.name)
        (self.dir / 'top.spice').write_text(NETLIST)

    def tearDown(self):
        self.d.cleanup()

    def test_nodes_and_branch_currents(self):
        tok = save_tokens(TB, self.dir)
        for want in ('v(a)', 'v(b)', 'v(mid[0])', 'v(mid[1])',
                     'v(xu[0].n1)', 'v(xu[1].o2)',
                     'i(vvdd)', 'i(vin)', 'i(v.xu[0].vprb)', 'i(e.xu[1].e1)'):
            self.assertIn(want, tok)
        self.assertFalse([t for t in tok if "'" in t or 'pulse' in t])   # no source-value fragments
        self.assertNotIn('v(0)', tok)

    def test_replace_keeps_other_saves(self):
        new, msg = replace_save_all(TB, self.dir)
        self.assertNotIn('save all', new)
        self.assertIn('save i(vprobe)', new)
        self.assertIn('explicit list', msg)

    def test_unbuildable_keeps_save_all(self):
        new, msg = replace_save_all('.control\nsave all\ntran 1p 2p\n.endc\n', self.dir)
        self.assertIn('save all', new)
        self.assertIn('keeping save all', msg)

    def test_no_save_all_unchanged(self):
        text = TB.replace('save all\n', '')
        self.assertEqual(replace_save_all(text, self.dir), (text, ''))


if __name__ == '__main__':
    unittest.main()
