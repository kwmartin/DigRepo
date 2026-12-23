"""Unit tests for lib/wiring_caps.py (SPICE wiring capacitance).

    vy -m unittest tests/test_wiring_caps.py
"""
from __future__ import annotations

import os
import re
import sys
import tempfile
import unittest
from pathlib import Path
from string import Template

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from lib import wiring_caps  # noqa: E402

# Flat testbench body TOP holding block BLK and a leaf INV; BLK holds a leaf
# AND2 (a verilog_primitive cell that itself contains X instances) and INV.
NETLIST = Template('''** sch_path: /x/TOP.sch
**.subckt TOP A[1],A[0] B VDD,VSS Y
*.ipin A[1],A[0]
*.ipin B
*.ipin VDD,VSS
*.opin Y
XB1 A[1] B N1 VDD VSS BLK
XI2 N1 Y VDD VSS INV
CLD Y VSS 5F m=1
**.ends

** sym_path: $blk_sym
.subckt BLK A B Z VDD VSS
*.ipin A
*.ipin B
*.ipin VDD,VSS
*.opin Z
XAND A B M VDD VSS AND2
XINV M Z VDD VSS INV
XINV2 A Z2 VDD VSS INV
.ends

** sym_path: $and_sym
.subckt AND2 A B OUT VDD VSS
*.ipin A
*.ipin B
*.ipin VDD,VSS
*.opin OUT
XN A B N0 VDD VSS NAND2
XI N0 OUT VDD VSS INV
.ends

** sym_path: $inv_sym
.subckt INV IN OUT VDD VSS
*.ipin IN
*.ipin VDD,VSS
*.opin OUT
NMN OUT IN VSS VSS nmos
NMP OUT IN VDD VDD pmos
.ends

.subckt NAND2 A B OUT VDD VSS
*.ipin A
*.ipin B
*.ipin VDD,VSS
*.opin OUT
NM1 OUT A X1 VSS nmos
.ends
''')


class WiringCapsTest(unittest.TestCase):

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        d = Path(self.tmp.name)
        syms = {'blk': 'K {type=subcircuit}\n',
                'and': 'K {type=subcircuit\nverilog_primitive = true\n}\n',
                'inv': 'K {type=subcircuit\nverilog_primitive = true\n}\n'}
        paths = {}
        for k, body in syms.items():
            (d / f'{k}.sym').write_text(body)
            paths[f'{k}_sym'] = str(d / f'{k}.sym')
        self.text = NETLIST.substitute(paths)

    def tearDown(self):
        self.tmp.cleanup()

    # No measured pin values (shared={}): every leaf input is the 2 fF placeholder, and a
    # net's capacitor is WIRING_FRACTION x the leaf inputs it reaches through child ports.
    def test_caps_per_subckt(self):
        f = wiring_caps.WIRING_FRACTION
        caps = wiring_caps.wiring_caps_by_subckt(self.text, shared={})
        r = lambda d: {k: round(v, 9) for k, v in d}
        # Top body: A[1] reaches BLK's AND2 A and INV2 IN (2 pins); B the AND2's B;
        # N1 one INV input; Y only CLD (no pin): no capacitor.
        self.assertEqual(r(caps['TOP']), {'A[1]': round(f * 4.0, 9), 'B': round(f * 2.0, 9),
                                          'N1': round(f * 2.0, 9)})
        # Block: only its own nets; M drives 1 INV input, Z2 none.
        self.assertEqual(r(caps['BLK']), {'M': round(f * 2.0, 9)})
        # Leaf cells (primitive, or devices only) get nothing.
        for leaf in ('AND2', 'INV', 'NAND2'):
            self.assertNotIn(leaf, caps)

    def test_measured_pin(self):
        # A measured INV IN (DG_INV, 0.9 fF) replaces the placeholder.
        caps = wiring_caps.wiring_caps_by_subckt(
            self.text, shared={'DG_INV': {'input_capacitances_f': {'IN': 0.9e-15}}})
        self.assertAlmostEqual(dict(caps['BLK'])['M'], wiring_caps.WIRING_FRACTION * 0.9)

    def test_text_and_summary(self):
        f = wiring_caps.WIRING_FRACTION
        out, summary = wiring_caps.add_wiring_caps(self.text, shared={})
        self.assertEqual(summary['n_caps'], 4)
        self.assertAlmostEqual(summary['flat_total_ff'], f * (8.0 + 2.0))
        blk = out.split('.subckt BLK')[1].split('.ends')[0]
        self.assertIn(f'CW_0 M 0 {f * 2.0:g}f', blk)
        top = out.split('**.subckt TOP')[1].split('**.ends')[0]
        self.assertEqual(len(re.findall(r'^CW_', top, re.M)), 3)
        self.assertNotIn('CW_', out.split('.subckt AND2')[1].split('.ends')[0])

    def test_probe_injection_still_works(self):
        os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
        import run_sim_ui as R
        out, _ = wiring_caps.add_wiring_caps(self.text, shared={})
        probed = R._inject_netlist_probes(
            out, {'BLK': [('XINV', 'VDD', 'VDD', 'VCP_XINV_VDD')]})
        self.assertIn('VCP_XINV_VDD', probed)
        self.assertIn(f'CW_0 M 0 {wiring_caps.WIRING_FRACTION * 2.0:g}f', probed)


if __name__ == '__main__':
    unittest.main()
