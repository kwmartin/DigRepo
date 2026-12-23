"""The second name in `output wire QP,QN` is an output like the first, whatever pins come before it.

Found on KM_CLK_DVD2 (2026-12-17): Q_N was read as `input [0:3]`, copied from the earlier pin PH.

    vy tests/test_output_wire_list.py        (from verilogParse; plain asserts, no pytest needed)
"""
import io
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from pyverilog.vparser.parser import VerilogParser     # noqa: E402

HEADER = '''module M ( %s );
endmodule
'''
CASES = {                                              # pin list: each pin's direction and whether it is a bus
    'input wire [0:3] PH, output wire QP,QN': 'Input PH bus, Output QP, Output QN',
    'output wire QP,QN, input wire A': 'Output QP, Output QN, Input A',          # no input before it: used to crash
    'input wire A, output wire [1:0] S,T': 'Input A, Output S bus, Output T bus',
    'input wire A, output reg QP,QN': 'Input A, Output QP, Output QN',
    'input wire [0:3] PH, output QP,QN': 'Input PH bus, Output QP, Output QN',
    'output wire Y, input wire VDD,VSS': 'Output Y, Input VDD, Input VSS',
}


def test_lists():
    parser = VerilogParser(debug=False)
    for pins, expected in CASES.items():
        ports = parser.parse(HEADER % pins).description.definitions[0].portlist.ports
        got = ', '.join(f'{type(p.first).__name__} {p.first.name}{" bus" if p.first.width else ""}' for p in ports)
        assert got == expected, f'{pins}: {got}'


if __name__ == '__main__':
    test_lists()
    print('1 test passed')
