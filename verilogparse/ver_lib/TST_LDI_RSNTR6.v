`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_tb_lib/sch/TST_LDI_RSNTR6.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_tb_lib/sym/TST_LDI_RSNTR6.sym

module TST_LDI_RSNTR6
#(
  parameter spiceprefix = X,
  parameter circuit = "subcirc"
)
(
  input wire [23:0] XIN,
  input wire [19:0] KCOEF,
  input wire [23:0] O0_ST,
  input wire [23:0] O1_ST,
  input wire UPD,
  input wire INITK,
  input wire INIT,
  input wire CLK,
  output wire [23:0] DATA_0,
  output wire [23:0] DATA_1,
  output wire [23:0] DATA_2,
  input wire VDD,VSS
);
wire [23:0] XFB ;
wire [23:0] XE ;
wire [23:0] XS ;
wire Z ;

LDI_RSNTR6 #( .circuit( "sync" ) )  DUT (  XIN[23:0]   ,  KCOEF[19:0]   ,  O0_ST[23:0]   ,  O1_ST[23:0]   ,  UPD  ,  INITK  ,  INIT  ,  CLK  ,  XFB[23:0]   ,  XE[23:0]   ,  XS[23:0]   ,   { VDD,VSS}    );
DG_TILO #( .circuit( "async" ) )  TILO_Z (  Z  ,   { VDD,VSS}    );
OUT_BUS24 #( .FILENAME( "TST_LDI_RSNTR6_0.dat" ), .circuit( "sync" ) )  BS24_0 (  XFB[23:0]   ,  DATA_0[23:0]   ,  CLK  ,   { VDD,VSS}    );
OUT_BUS24 #( .FILENAME( "TST_LDI_RSNTR6_1.dat" ), .circuit( "sync" ) )  BS24_1 (  XE[23:0]   ,  DATA_1[23:0]   ,  CLK  ,   { VDD,VSS}    );
OUT_BUS24 #( .FILENAME( "TST_LDI_RSNTR6_2.dat" ), .circuit( "sync" ) )  BS24_2 (  XS[23:0]   ,  DATA_2[23:0]   ,  CLK  ,   { VDD,VSS}    );
endmodule