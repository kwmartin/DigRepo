"""Unit tests for lib/power_utils.py driver lookup through block ports.

    vy -m unittest tests/test_power_utils.py
"""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from lib import power_utils  # noqa: E402


def _mod(name, inputs, outputs, insts=(), wires=()):
    decls = [[{'kind': 'Input', 'name': p} for p in inputs + ['VDD', 'VSS']],
             [{'kind': 'Output', 'name': p} for p in outputs],
             [{'kind': 'Wire', 'name': w, 'width': [0, 0]} for w in wires]]
    return {'module': name,
            'io_ports': [{'name': p} for p in inputs + outputs + ['VDD', 'VSS']],
            'decls': decls,
            'behav_blcks': [{'kind': 'async', 'module': m, 'name': n,
                             'ports': [{'port': None, 'node': {'kind': 'ident', 'name': x}}
                                       for x in nets]}
                            for m, n, nets in insts]}


# TOP -> BLK (block) -> INV (leaf); BLK's output Y is the INV's OUT through a
# port, and BLK also holds a leaf NAND driving an internal net.
LIB = {
    'INV': _mod('INV', ['IN'], ['OUT']),
    'NAND': _mod('NAND', ['A', 'B'], ['OUT']),
    'BLK': _mod('BLK', ['A', 'B'], ['Y'],
                [('NAND', 'N1', ['A', 'B', 'N', 'VDD', 'VSS']),
                 ('INV', 'I1', ['N', 'Y', 'VDD', 'VSS'])], wires=['N']),
    'TOP': _mod('TOP', ['A', 'B'], ['Z'],
                [('BLK', 'B1', ['A', 'B', 'W', 'VDD', 'VSS']),
                 ('INV', 'I2', ['W', 'Z', 'VDD', 'VSS'])], wires=['W']),
}


def _read(path):
    return LIB.get(Path(path).stem)


class LeafDriverTest(unittest.TestCase):

    def test_leaf_is_its_own_driver(self):
        self.assertEqual(power_utils.leaf_output_drivers('INV', 'OUT', '/lib', _read),
                         [('INV', 'OUT')])

    def test_block_output_resolves_to_leaf(self):
        self.assertEqual(power_utils.leaf_output_drivers('BLK', 'Y', '/lib', _read),
                         [('INV', 'OUT')])

    def test_driver_table_follows_ports(self):
        drivers = power_utils.build_driver_table('TOP', '/lib', _read)
        top_nodes = power_utils.build_node_index_map(LIB['TOP'])
        # W in TOP is driven by BLK's port Y, i.e. the INV inside BLK.
        self.assertEqual(drivers[(0, 0)][top_nodes['W']], [('INV', 'OUT')])
        self.assertEqual(drivers[(0, 0)][top_nodes['Z']], [('INV', 'OUT')])
        blk_nodes = power_utils.build_node_index_map(LIB['BLK'])
        self.assertEqual(drivers[(0, 0, 0)][blk_nodes['N']], [('NAND', 'OUT')])


if __name__ == '__main__':
    unittest.main()
