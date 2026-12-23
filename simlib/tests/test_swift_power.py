"""Unit tests for lib/swift_tb.py and lib/pwr_events.py (docs/SwiftPowerSim.md).

    vy -m unittest tests/test_swift_power.py
"""
from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from lib import pwr_events, swift_tb  # noqa: E402

# A 2-input cell whose classes are "A alone", "B alone", "both".
SPEC = {
    'cell': 'C2', 'sample_frac': 0.8, 'inputs': {'A': 'v(a)', 'B': 'v(b)'},
    'outputs': {'Y': {'expr': 'A & B', 'load_f': 1e-15}},
    'classes': [{'name': 'E_A', 'when': 'd == 1 and A != A0'},
                {'name': 'E_B', 'when': 'd == 1 and B != B0'},
                {'name': 'E_AB', 'pairs': ['00->11', '11->00', '01->10', '10->01']}],
}
SPECS = {'C2': (SPEC, Path('PowerConfig/TST_C2/power_classes.yml'))}


def _rec(ci, ni, value, t):
    return {'circIndxs': list(ci), 'nodeIndx': ni, 'value': value, 'updTm': t,
            'nbits': 1, 'capac': 0, 'id_code': f'{ci}:{ni}'}


def _map():
    return {'C2': {'instances': [{'circIndxs': [0, 0, 0], 'name': 'X1'}],
                   'nodes': ['A', 'B', 'Y', 'VDD', 'VSS']}}


class PwrEventsTest(unittest.TestCase):

    def _events(self, chngs, t_end=6.0):
        m = _map()
        rep = pwr_events.add_power_events(m, chngs, ['C2'], SPECS, t_end=t_end)
        names = pwr_events._node_names(m['C2']['nodes'])
        evs = [(r['updTm'], names[r['nodeIndx']], r['value']) for r in chngs
               if names[r['nodeIndx']].startswith('E_') and r['updTm'] > 0]
        return rep, m, evs, chngs

    def test_classes_and_toggles(self):
        ci = (0, 0, 0)
        chngs = [_rec(ci, 0, 0, 0.0), _rec(ci, 1, 0, 0.0),
                 _rec(ci, 0, 1, 1.1),                          # A alone   -> sampled at 1.8
                 _rec(ci, 1, 1, 2.1),                          # B alone   -> 2.8
                 _rec(ci, 0, 0, 3.1), _rec(ci, 1, 0, 3.2),     # both      -> 3.8
                 _rec(ci, 0, 1, 4.1)]                          # A again   -> 4.8
        rep, m, evs, _ = self._events(chngs)
        self.assertEqual(rep['C2']['status'], 'ok')
        self.assertEqual(evs, [(1.8, 'E_A', 1), (2.8, 'E_B', 1), (3.8, 'E_AB', 1),
                               (4.8, 'E_A', 0)])
        self.assertEqual(pwr_events._node_names(m['C2']['nodes'])[5:], ['E_A', 'E_B', 'E_AB'])

    def test_t0_snapshot_for_e_nodes(self):
        ci = (0, 0, 0)
        _rep, _m, _evs, chngs = self._events([_rec(ci, 0, 0, 0.0), _rec(ci, 1, 0, 0.0),
                                              _rec(ci, 0, 1, 1.1)])
        snap = [r for r in chngs if r['nodeIndx'] >= 5 and r['updTm'] == 0.0]
        self.assertEqual(sorted(r['nodeIndx'] for r in snap), [5, 6, 7])
        self.assertTrue(all(r['value'] == 0 for r in snap))

    def test_change_exactly_at_sample_counts(self):
        ci = (0, 0, 0)
        _rep, _m, evs, _ = self._events([_rec(ci, 0, 0, 0.0), _rec(ci, 1, 0, 0.0),
                                         _rec(ci, 0, 1, 1.8)])
        self.assertEqual(evs, [(1.8, 'E_A', 1)])

    def test_unknown_input_skips_sample_and_next_compare(self):
        ci = (0, 0, 0)
        # B has no event until 2.5: samples 0.8, 1.8 unknown; 2.8 only seeds.
        _rep, _m, evs, _ = self._events([_rec(ci, 0, 0, 0.0), _rec(ci, 0, 1, 1.1),
                                         _rec(ci, 1, 1, 2.5), _rec(ci, 0, 0, 3.1)])
        self.assertEqual(evs, [(3.8, 'E_A', 1)])

    def test_cell_with_e_nodes_left_alone(self):
        m = _map()
        m['C2']['nodes'].append('E_A')
        chngs = [_rec((0, 0, 0), 0, 1, 1.1)]
        rep = pwr_events.add_power_events(m, chngs, ['C2'], SPECS, t_end=4.0)
        self.assertIn('already has E_ nodes', rep['C2']['status'])
        self.assertEqual(len(chngs), 1)


# CircuitLib for swift_tb: TOP(io A, Y) instantiates C2 as X1 (A->A, A->B, Y->Y).
_PORT = lambda nm: {'kind': 'Wire', 'name': nm, 'direct': 'Input:'}
_CL = {
    'TOP': {'module': 'TOP', 'io_ports': [_PORT('A'), _PORT('Y')], 'decls': [],
            'behav_blcks': [{'kind': 'async', 'name': 'X1', 'module': 'C2',
                             'ports': [{'node': {'kind': 'ident', 'name': 'A'}},
                                       {'node': {'kind': 'ident', 'name': 'A'}},
                                       {'node': {'kind': 'ident', 'name': 'Y'}}]}]},
    'C2': {'module': 'C2', 'io_ports': [_PORT('A'), _PORT('B'), _PORT('Y')], 'decls': []},
}


def _read_cl(path):
    return _CL.get(Path(path).stem)


def _build_map(module, tb):
    nodes = lambda m: [p['name'] for p in _CL[m]['io_ports']] + ['VDD', 'VSS']
    return ({tb: {'instances': [{'circIndxs': [0], 'name': tb}], 'nodes': ['A', 'Y']},
             'TOP': {'instances': [{'circIndxs': [0, 0], 'name': 'TOP'}], 'nodes': nodes('TOP')},
             'C2': {'instances': [{'circIndxs': [0, 0, 0], 'name': 'X1'}], 'nodes': nodes('C2')}},
            {})


class SwiftTbTest(unittest.TestCase):

    def _adapt(self, swift_chngs):
        with tempfile.TemporaryDirectory() as d:
            swift_map = {'TOP': {'instances': [{'circIndxs': [0], 'name': 'Top'}],
                                 'nodes': [{'name': n, 'nbits': 1} for n in ['A', 'Y', 'VDD', 'VSS']]},
                         'C2': {'instances': [{'circIndxs': [0, 0], 'name': 'X1'}],
                                'nodes': [{'name': n, 'nbits': 1} for n in ['A', 'B', 'Y', 'VDD', 'VSS']]}}
            mp, cp = swift_tb.swift_paths('TOP', d)
            mp.write_text(json.dumps(swift_map))
            cp.write_text(json.dumps(swift_chngs))
            return swift_tb.adapt_swift('TOP', d, 100.0, _build_map, d, _read_cl)

    def test_layout_time_and_net_ids(self):
        sw = [{'circIndxs': [0], 'nodeIndx': 0, 'value': 1, 'updTm': 150, 'nbits': 1, 'capac': 2},
              {'circIndxs': [0, 0], 'nodeIndx': 0, 'value': 1, 'updTm': 150, 'nbits': 1, 'capac': 2},
              {'circIndxs': [0, 0], 'nodeIndx': 1, 'value': 1, 'updTm': 150, 'nbits': 1, 'capac': 2}]
        _m, chngs = self._adapt(sw)
        real = [r for r in chngs if r['updTm'] > 0]
        self.assertEqual({(tuple(r['circIndxs']), r['nodeIndx']) for r in real},
                         {((0,), 0), ((0, 0), 0), ((0, 0, 0), 0), ((0, 0, 0), 1)})
        self.assertTrue(all(r['updTm'] == 1.5 and r['capac'] == 0 for r in real))
        # TB A, TOP A, and both C2 inputs tied to A are one net.
        self.assertEqual(len({r['id_code'] for r in real}), 1)

    def test_snapshot_only_before_first_change(self):
        sw = [{'circIndxs': [0], 'nodeIndx': 2, 'value': 1, 'updTm': 0, 'nbits': 1, 'capac': 2},
              {'circIndxs': [0], 'nodeIndx': 0, 'value': 1, 'updTm': 150, 'nbits': 1, 'capac': 2}]
        _m, chngs = self._adapt(sw)
        at0 = [(tuple(r['circIndxs']), r['nodeIndx'], r['value']) for r in chngs if r['updTm'] == 0]
        self.assertIn(((0, 0), 2, 1), at0)                 # Swift's own t=0 VDD event
        self.assertNotIn(((0, 0), 2, 0), at0)              # ... so no snapshot for it
        self.assertIn(((0, 0), 0, 0), at0)                 # A: snapshot before its change
        self.assertIn(((0, 0, 0), 2, 0), at0)              # never-changing node: snapshot

    def test_hierarchy_mismatch_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            mp, cp = swift_tb.swift_paths('TOP', d)
            mp.write_text(json.dumps({'TOP': {'instances': [{'circIndxs': [0], 'name': 'Top'}],
                                              'nodes': ['Y', 'A', 'VDD', 'VSS']}}))
            cp.write_text('[]')
            with self.assertRaises(ValueError):
                swift_tb.adapt_swift('TOP', d, 100.0, _build_map, d, _read_cl)


if __name__ == '__main__':
    unittest.main()
