`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_tb_lib/sch/TST_LDI_RSNTR4.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_tb_lib/sym/TST_LDI_RSNTR4.sym

module TST_LDI_RSNTR4
#(
  parameter spiceprefix = X,
  parameter circuit = "subcirc"
)
(
  input wire [19:0] KCOEF,
  input wire [19:0] CCOEF,
  input wire [23:0] O0_ST,
  input wire [23:0] O1_ST,
  input wire INITK,
  input wire INIT,
  input wire CLK,
  output wire [23:0] DATA_0,
  output wire [23:0] DATA_1,
  output wire [23:0] DATA_2,
  output wire [23:0] DATA_3,
  input wire VDD,VSS
);
wire [23:0] O0_ ;
wire [23:0] XQ ;
wire [23:0] O1_ ;
wire Z ;
wire [23:0] XR ;

LDI_RSNTR4 #( .circuit( "sync" ) )  DUT (  KCOEF[19:0]   ,  CCOEF[19:0]   ,  O0_ST[23:0]   ,  O1_ST[23:0]   ,  INITK  ,  INIT  ,  CLK  ,  O0_[23:0]   ,  O1_[23:0]   ,  XR[23:0]   ,  XQ[23:0]   ,   { VDD,VSS}    );
DG_TILO #( .circuit( "async" ) )  TILO_Z (  Z  ,   { VDD,VSS}    );
OUT_BUS24 #( .FILENAME( "TST_LDI_RSNTR4_0.dat" ), .circuit( "sync" ) )  BS24_0 (  O0_[23:0]   ,  DATA_0[23:0]   ,  CLK  ,   { VDD,VSS}    );
OUT_BUS24 #( .FILENAME( "TST_LDI_RSNTR4_1.dat" ), .circuit( "sync" ) )  BS24_1 (  O1_[23:0]   ,  DATA_1[23:0]   ,  CLK  ,   { VDD,VSS}    );
OUT_BUS24 #( .FILENAME( "TST_LDI_RSNTR4_2.dat" ), .circuit( "sync" ) )  BS24_2 (  XR[23:0]   ,  DATA_2[23:0]   ,  CLK  ,   { VDD,VSS}    );
OUT_BUS24 #( .FILENAME( "TST_LDI_RSNTR4_3.dat" ), .circuit( "sync" ) )  BS24_3 (  XQ[23:0]   ,  DATA_3[23:0]   ,  CLK  ,   { VDD,VSS}    );
endmodule