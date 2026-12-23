"""Unit tests for the initial node voltages (nodeset.yml) in lib/spice_tb.py and the
uic-aware tran regex in lib/tb_parser.py.

    vy -m unittest tests/test_nodeset.py

Plan: ~/.claude/plans/nodeset-initial-node-voltages.md (step 5).
"""
from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from lib.spice_netlist import parse_spice_subckts  # noqa: E402
from lib.sim_common import build_hierarchy  # noqa: E402
from lib import spice_tb as T  # noqa: E402
from lib.tb_parser import _TRAN_RE  # noqa: E402

NETLIST = """\
.subckt TOP A[0] A[1] OUT
*.ipin A[0]
*.ipin A[1]
*.opin OUT
XRING A[0] A[1] OUT RING
.ends
.subckt RING I0 I1 O
*.ipin I0
*.ipin I1
*.opin O
M1 PH[0] I0 0 0 nmos
M2 PH[1] PH[0] 0 0 nmos
M3 O PH[1] I1 0 nmos
.ends
"""


def _top():
    subckts = parse_spice_subckts(NETLIST)
    return build_hierarchy(subckts, 'TOP')


class NodeNamesTest(unittest.TestCase):

    def test_ports_and_hierarchical_nets(self):
        names = T.netlist_node_names(_top())
        self.assertIn('xring.ph[0]', names)
        self.assertIn('xring.ph[1]', names)
        self.assertIn('out', names)
        self.assertNotIn('xring.i0', names)   # a subcircuit port is the parent's net

    def test_bus_range_expansion(self):
        self.assertEqual(T.expand_node_range('x.php[0:3]'),
                         ['x.php[0]', 'x.php[1]', 'x.php[2]', 'x.php[3]'])
        self.assertEqual(T.expand_node_range('x.php[2:0]'),
                         ['x.php[2]', 'x.php[1]', 'x.php[0]'])
        self.assertEqual(T.expand_node_range('x.php[1]'), ['x.php[1]'])


class LinesTest(unittest.TestCase):

    def test_empty_gives_nothing(self):
        self.assertEqual(T.gen_nodeset_lines({'mode': 'nodeset', 'nodes': {}}, _top()), '')
        self.assertEqual(T.nodeset_uic({'mode': 'ic', 'nodes': {}}, 'tran'), '')

    def test_nodeset_lines(self):
        text = T.gen_nodeset_lines(
            {'mode': 'nodeset', 'nodes': {'xring.ph[0:1]': '0', 'out': 'VDD'}}, _top())
        self.assertEqual(text.splitlines(), [
            '* initial node voltages from nodeset.yml (mode: nodeset)',
            ".nodeset v(xring.ph[0])=0 v(xring.ph[1])=0 v(out)='VDD'",
        ])

    def test_continuation_after_four(self):
        nodes = {f'n{i}': '0' for i in range(6)}
        text = T.gen_nodeset_lines({'mode': 'ic', 'nodes': nodes})
        lines = text.splitlines()
        self.assertTrue(lines[1].startswith('.ic v(n0)=0'))
        self.assertEqual(lines[2], '+ v(n4)=0 v(n5)=0')

    def test_unknown_node_left_out(self):
        text = T.gen_nodeset_lines(
            {'mode': 'nodeset', 'nodes': {'xring.nope': '0', 'xring.ph[0]': '0.75'}}, _top())
        self.assertNotIn('nope', text)
        self.assertIn('v(xring.ph[0])=0.75', text)

    def test_ic_mode_adds_uic_to_tran_only(self):
        ns = {'mode': 'ic', 'nodes': {'out': '0'}}
        self.assertEqual(T.nodeset_uic(ns, 'tran'), ' uic')
        self.assertEqual(T.nodeset_uic(ns, 'ac'), '')
        self.assertEqual(T.nodeset_uic({'mode': 'nodeset', 'nodes': {'out': '0'}}, 'tran'), '')


class FileTest(unittest.TestCase):

    def test_missing_file_is_empty_and_not_written(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(T.load_nodeset(Path(d)), {'mode': 'nodeset', 'nodes': {}})
            self.assertFalse((Path(d) / T.NODESET_FILE).exists())

    def test_round_trip(self):
        with tempfile.TemporaryDirectory() as d:
            ns = {'mode': 'ic', 'nodes': {'xosc.php[0:3]': '0', 'xosc.phn[0:3]': 'VOSC'}}
            T.save_nodeset(Path(d), ns)
            self.assertEqual(T.load_nodeset(Path(d)), ns)


class TranRegexTest(unittest.TestCase):

    def test_uic_is_not_tstart(self):
        self.assertEqual(_TRAN_RE.match('tran 0.5p $&__tstop__ uic').groups(),
                         ('0.5p', '$&__tstop__', None, None))
        self.assertEqual(_TRAN_RE.match('tran 1p 10n 0 2p uic').groups(),
                         ('1p', '10n', '0', '2p'))
        self.assertEqual(_TRAN_RE.match('tran 1p 10n 1n').groups(),
                         ('1p', '10n', '1n', None))


if __name__ == '__main__':
    unittest.main()
