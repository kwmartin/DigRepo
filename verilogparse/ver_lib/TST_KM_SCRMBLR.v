`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_tb_lib/sch/TST_KM_SCRMBLR.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_tb_lib/sym/TST_KM_SCRMBLR.sym

module TST_KM_SCRMBLR
#(
  parameter spiceprefix = X,
  parameter circuit = "subcirc"
)
(
  input wire DIN,
  input wire INIT,
  input wire CLK,
  output wire [23:0] DATA_0,
  input wire VDD,VSS
);
wire ON ;
wire OP ;
wire Z ;

KM_SCRMBLR #( .circuit( "subcirc" ) )  DUT (  DIN  ,  INIT  ,  CLK  ,   OP, ON    ,   { VDD,VSS}    );
DG_TILO #( .circuit( "async" ) )  TILO_Z (  Z  ,   { VDD,VSS}    );
OUT_BUS24 #( .FILENAME( "TST_KM_SCRMBLR_0.dat" ), .circuit( "sync" ) )  BS24_0 (   { Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,ON,OP}    ,  DATA_0[23:0]   ,  CLK  ,   { VDD,VSS}    );
endmodule