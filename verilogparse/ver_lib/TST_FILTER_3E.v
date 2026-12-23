`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_tb_lib/sch/TST_FILTER_3E.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_tb_lib/sym/TST_FILTER_3E.sym

module TST_FILTER_3E
#(
  parameter spiceprefix = X,
  parameter circuit = "subcirc"
)
(
  input wire [23:0] X,
  input wire INIT,
  input wire CLK,
  output wire [23:0] OUT,
  output wire [23:0] DATA_OUT,
  input wire VDD,VSS
);
FILTER_3E #( .circuit( "sync" ) )  DUT (  X[23:0]   ,  INIT  ,  CLK  ,  OUT[23:0]   ,   { VDD,VSS}    );
OUT_BUS24 #( .circuit( "sync" ) )  BS24 (  OUT[23:0]   ,  DATA_OUT[23:0]   ,  CLK  ,   { VDD,VSS}    );
endmodule