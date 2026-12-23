"""SPICE 2-D port names against the Verilog flow's names (designer, 2026-11-18; TST_COEFF_GEN).

    vy -m unittest tests/test_pin_names_2d.py
"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from lib.verilog_flow import _expand_pinorder_entry, spice_ports_as_verilog  # noqa: E402


def pinorder_names(entries):
    """entries: (name, bus_range) as in pinOrder.yml -> expanded upper-case names."""
    out = set()
    for name, rng in entries:
        out.update(n.upper() for n in _expand_pinorder_entry(name, rng))
    return out


class Spice2D(unittest.TestCase):

    def test_index_first_rows(self):
        # KM_MX_16X24: pins D[15][23:0] ... D[0][23:0]; Verilog D15_[23:0] ... D0_[23:0]
        spice = {f'D[{i}][{j}]' for i in range(16) for j in range(24)} | {'S[0]', 'S[1]', 'VDD'}
        po = pinorder_names([(f'D{i}_', [23, 0]) for i in range(16)]
                            + [('S', [1, 0]), ('VDD', [])])
        self.assertEqual(spice_ports_as_verilog(spice, po), po)

    def test_range_first_packed(self):
        # KM_COEFF_GEN2: one pin C[15:0][23:0]; Verilog [15:0][23:0] C, flattened to C[383:0]
        spice = {f'C[{i}][{j}]' for i in range(16) for j in range(24)} | {'VDD', 'VSS'}
        po = pinorder_names([('C', [383, 0]), ('VDD', []), ('VSS', [])])
        self.assertEqual(spice_ports_as_verilog(spice, po), po)

    def test_packed_bit_order(self):
        # C[i][j] is C[i*24 + j]: C[15][23] -> C[383], C[1][0] -> C[24], C[0][5] -> C[5]
        spice = {f'C[{i}][{j}]' for i in range(16) for j in range(24)}
        got = spice_ports_as_verilog(spice, {'C[0]'})
        self.assertIn('C[383]', got)
        self.assertEqual(len(got), 384)
        self.assertEqual(spice_ports_as_verilog({'C[1][0]', 'C[0][5]', 'C[0][0]', 'C[1][23]'}, {'C[0]'}),
                         {'C[24]', 'C[5]', 'C[0]', 'C[47]'})

    def test_both_in_one_cell(self):
        # KM_COEFF_MUX1: packed D and V ports (range first)
        spice = ({f'D[{i}][{j}]' for i in range(16) for j in range(24)}
                 | {f'V[{i}][{j}]' for i in range(5) for j in range(24)})
        po = pinorder_names([('V', [119, 0]), ('D', [383, 0])])
        self.assertEqual(spice_ports_as_verilog(spice, po), po)

    def test_real_mismatch_still_reported(self):
        # a stale entry (one 24-bit C instead of 16 x 24) must still differ
        spice = {f'C[{i}][{j}]' for i in range(16) for j in range(24)}
        po = pinorder_names([('C', [23, 0])])
        self.assertNotEqual(spice_ports_as_verilog(spice, po), po)

    def test_plain_names_unchanged(self):
        spice = {'A[3]', 'A[2]', 'OUT1_[3]', 'CLK'}
        self.assertEqual(spice_ports_as_verilog(spice, set()), spice)


if __name__ == '__main__':
    unittest.main()
