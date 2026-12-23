"""write_modules never writes an analog module into ver_lib (designer, 2026-11-19).

A module that instantiates a transistor (lib/analog_devices.yml), or a module of the same netlist
that does, is analog -- SPICE only. KM_TRN_ARRY1_12 (PMOS), KM_OSC_STG_GF2 and KM_4STG_OSC_GF2 had
reached ver_lib through a wrong verilog_netlist=true on their symbols.

    vy tests/test_analog_not_in_ver_lib.py        (from verilogParse; plain asserts, no pytest needed)
"""
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / 'lib'))

from lib.utils import analog_modules, write_modules     # noqa: E402

NETLIST = '''
module TRN ( inout wire D, inout wire G, input wire VDDA,VSSA );
PMOS
#(
.W ( 1u )
)
M1 ( D, G, VDDA, VDDA );
endmodule

module STG ( input wire I, output wire O, input wire VDD,VSS );
TRN #( .circuit( "async" ) )  T1 (  O  ,  I  ,   { VDD,VSS}    );
endmodule

module TOP ( input wire I, output wire O, output wire Z, input wire VDD,VSS );
STG #( .circuit( "async" ) )  S1 (  I  ,  O  ,   { VDD,VSS}    );
DIG #( .circuit( "async" ) )  D1 (  I  ,  Z  ,   { VDD,VSS}    );
endmodule

module DIG ( input wire A, output wire Y, input wire VDD,VSS );
DG_INV1_1X1 #( .circuit( "async" ) )  INV ( A , Y ,   { VDD,VSS}    );
endmodule
'''


def test_analog_modules():
    why = analog_modules(NETLIST)
    assert set(why) == {'TRN', 'STG', 'TOP'}, why
    assert why['TRN'] == 'contains PMOS' and why['STG'] == 'contains TRN'


def test_write_modules_skips_analog():
    with tempfile.TemporaryDirectory() as d:
        written = write_modules(NETLIST, d)
        assert [Path(f).name for f in written] == ['DIG.v']
        assert '{ VDD,VSS}' in Path(d, 'DIG.v').read_text()     # power pair kept whole


if __name__ == '__main__':
    test_analog_modules()
    test_write_modules_skips_analog()
    print('2 tests passed')
