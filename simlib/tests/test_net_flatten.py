"""lib/net_flatten.py on a toy hierarchy: TOP has a 2-bit wire SL driven by two BUF leaves; SL[1:0] goes by a
slice to MID's port S[1:0]; MID drives three INV leaves with S[0], S[1] and a concat-assigned wire W = {S[1], S[0]}
bit 0. So SL[0] reaches 2 INV inputs, SL[1] 1, and each bit is owned by TOP."""
import sys
import unittest
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parents[1] / 'lib'), '/home/martin/.xschem/verilogParse/lib']
import net_flatten as nf  # noqa: E402


def port(name, d, hi=None):
    p = {'kind': 'Wire', 'name': name, 'direct': f'{d}:', 'signed': 'False'}
    if hi is not None:
        p['width'] = [{'kind': 'int', 'value': hi}, {'kind': 'int', 'value': 0}]
    return p


def wire(name, hi):
    return [{'kind': 'Wire', 'name': name, 'signed': 'False', 'length': [],
             'width': {'kind': 'width', 'width': [{'kind': 'int', 'value': hi}, {'kind': 'int', 'value': 0}]}}]


def inst(name, module, conns):
    return {'kind': 'async', 'name': name, 'module': module,
            'ports': [{'port': None, 'node': c} for c in conns + [{'kind': 'ident', 'name': 'VDD'},
                                                                    {'kind': 'ident', 'name': 'VSS'}]]}


bit = lambda n, i: {'kind': 'bit', 'name': n, 'sgmnts': [i]}
LIB = {
    'INV': {'io_ports': [port('IN', 'Input'), port('OUT', 'Output'), port('VDD', 'Input'), port('VSS', 'Input')],
            'behav_blcks': [{'kind': 'assign', 'lvalue': {'kind': 'ident', 'name': 'OUT'},
                             'rvalue': {'kind': 'ident', 'name': 'IN'}}]},
    'MID': {'io_ports': [port('S', 'Input', 1), port('VDD', 'Input'), port('VSS', 'Input')],
            'decls': [wire('W', 1)],
            'behav_blcks': [inst('I0', 'INV', [bit('S', 0), {'kind': 'ident', 'name': 'Y0'}]),
                            inst('I1', 'INV', [bit('S', 1), {'kind': 'ident', 'name': 'Y1'}]),
                            inst('I2', 'INV', [bit('W', 0), {'kind': 'ident', 'name': 'Y2'}]),
                            {'kind': 'assign', 'lvalue': {'kind': 'ident', 'name': '__W'},
                             'rvalue': {'concats': [bit('S', 1), bit('S', 0)]}},
                            {'kind': 'assign', 'lvalue': {'kind': 'ident', 'name': 'W'},
                             'rvalue': {'kind': 'ident', 'name': '__W'}}]},
    'TOP': {'io_ports': [port('A', 'Input'), port('VDD', 'Input'), port('VSS', 'Input')],
            'decls': [wire('SL', 1), wire('__W', 1)],
            'behav_blcks': [inst('B0', 'INV', [{'kind': 'ident', 'name': 'A'}, bit('SL', 0)]),
                            inst('B1', 'INV', [{'kind': 'ident', 'name': 'A'}, bit('SL', 1)]),
                            inst('M', 'MID', [{'kind': 'slice', 'name': 'SL',
                                               'sgmnts': [{'kind': 'int', 'value': 1}, {'kind': 'int', 'value': 0}]}])]},
}
LIB['MID']['decls'] += [wire('__W', 1)] + [wire(f'Y{i}', 0) for i in range(3)]


def read(path):
    return LIB.get(Path(path).stem)


class TestNetFlatten(unittest.TestCase):
    def test_toy(self):
        fl = nf.flatten('TOP', '/nonexistent', read)
        own = fl.owners()
        top = (0, 0)
        for k, n_inv in ((0, 2), (1, 1)):
            r = fl.find((top, 'SL', k))
            self.assertEqual(own[r], (top, 'SL', k))                  # owned by TOP, not MID's port
            self.assertEqual(len(fl.sinks[r]), n_inv)
            self.assertEqual(len(fl.drivers[r]), 1)                   # B0 or B1's OUT
        self.assertEqual(dict(fl.unresolved), {})
        # a leaf's own assign (OUT = IN) must not join its input and output
        self.assertNotEqual(fl.find((top, 'A', 0)), fl.find((top, 'SL', 0)))


if __name__ == '__main__':
    unittest.main()
