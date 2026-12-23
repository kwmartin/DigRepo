`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_tb_lib/sch/TST_FILTER_3F.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_tb_lib/sym/TST_FILTER_3F.sym

module TST_FILTER_3F
#(
  parameter spiceprefix = X,
  parameter circuit = "subcirc"
)
(
  input wire [23:0] X,
  input wire [19:0] COEFF,
  input wire INITK,
  input wire INIT,
  input wire CLK,
  output wire [23:0] DATA_0,
  input wire VDD,VSS
);
wire [23:0] OUT ;
wire Z ;

FILTER_3F #( .circuit( "sync" ) )  DUT (  X[23:0]   ,  COEFF[19:0]   ,  INITK  ,  INIT  ,  CLK  ,  OUT[23:0]   ,   { VDD,VSS}    );
DG_TILO #( .circuit( "async" ) )  TILO_Z (  Z  ,   { VDD,VSS}    );
OUT_BUS24 #( .FILENAME( "TST_FILTER_3F_0.dat" ), .circuit( "sync" ) )  BS24_0 (  OUT[23:0]   ,  DATA_0[23:0]   ,  CLK  ,   { VDD,VSS}    );
endmodule