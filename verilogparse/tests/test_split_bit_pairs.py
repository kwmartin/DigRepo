"""write_modules splits a pair of bus bits, { SP[0],SN[0]}, only where the cell has two separate 1-bit ports.

Found on KM_CLK_DVD2 (2026-12-17): both nets went to the one pin SP, and every later pin was one place off.
Two supplies on signal ports, { VSS,VDD} on (AP,AN), are split as well: Swift refuses such a pair (same cell, same day).

    vy tests/test_split_bit_pairs.py        (from verilogParse; plain asserts, no pytest needed)
"""
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / 'lib'))

from lib.utils import write_modules     # noqa: E402

NETLIST = '''
module TOP ( input wire [1:0] S, input wire [1:0] A, output wire QP,QN, output wire Z, input wire VDD,VSS );
MX #( .circuit( "async" ) )  M1 (   { S[1],S[0]}    ,   { A[1],A[0]}    ,   { QP,QN}    ,   { VDD,VSS}    );
BUS #( .circuit( "async" ) )  B1 (   { A[1],A[0]}    ,  Z  ,   { VDD,VSS}    );
OLD  O1 (   { S[1],S[0]}    ,   { A[1],A[0]}    ,  Z  );
NOFIT #( .circuit( "async" ) )  N1 (   { A[1],A[0]}    ,  Z  );
UNKNOWN #( .circuit( "async" ) )  U1 (   { A[1],A[0]}    ,  Z  );
TIED #( .circuit( "async" ) )  T1 (   QP,QN    ,   { VSS,VDD}    ,   { VDD,VSS}    );
WIDE #( .circuit( "async" ) )  W1 (   { VSS,VDD}    ,  Z  ,   { VDD,VSS}    );
SHORT #( .circuit( "async" ) )  H1 (   { VSS,VDD}    ,  Z  );
endmodule

module MX #( parameter circuit = "async" ) ( input wire SP,SN, input wire AP,AN, output wire OP,ON, input wire VDD,VSS );
endmodule

module BUS ( input wire [1:0] A, output wire Y, input wire VDD,VSS );
endmodule

module OLD (SP,SN,D,Y);   // ports declared below the header
  input SP,SN;
  input [1:0] D;
  output Y;
endmodule

module TIED ( input wire SP,SN, input wire AP,AN, input wire VDD,VSS );
endmodule

module WIDE ( input wire [1:0] A, output wire Y, input wire VDD,VSS );
endmodule

module SHORT ( input wire AP,AN, input wire B, output wire Y );
endmodule

module NOFIT ( input wire A, input wire B, input wire C, output wire Y );
endmodule
'''


def test_pairs():
    with tempfile.TemporaryDirectory() as d:
        write_modules(NETLIST, d)
        text = {ln.split()[0]: ' '.join(ln.split())                                          # cell -> its line
                for ln in Path(d, 'TOP.v').read_text().splitlines() if ln[:1].isupper()}
        assert 'S[1], S[0] , A[1], A[0] , QP, QN , { VDD,VSS}' in text['MX'], text['MX']     # split; supply pair whole
        assert '{ A[1],A[0]} , Z , { VDD,VSS}' in text['BUS'], text['BUS']                  # a 2-bit port: whole
        assert 'S[1], S[0] , { A[1],A[0]} , Z' in text['OLD'], text['OLD']                  # both, old port style
        assert '{ A[1],A[0]}' in text['NOFIT'], text['NOFIT']                               # does not fit: untouched
        assert '{ A[1],A[0]}' in text['UNKNOWN'], text['UNKNOWN']                           # unknown cell: untouched

        assert 'QP,QN , VSS, VDD , { VDD,VSS}' in text['TIED'], text['TIED']                 # tied signals: split
        assert '{ VSS,VDD} , Z , { VDD,VSS}' in text['WIDE'], text['WIDE']                  # a tied 2-bit port: whole
        assert '{ VSS,VDD}' in text['SHORT'], text['SHORT']                                 # does not fit: untouched


if __name__ == '__main__':
    test_pairs()
    print('1 test passed')
