`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_tb_lib/sch/TST_LDI_ADAPT1.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_tb_lib/sym/TST_LDI_ADAPT1.sym

module TST_LDI_ADAPT1
#(
  parameter spiceprefix = X,
  parameter circuit = "subcirc"
)
(
  input wire [23:0] XIN,
  input wire [2:0] MU,
  input wire [23:0] K_ST,
  input wire INITK,
  input wire INIT,
  input wire CLK,
  output wire [23:0] DATA_0,
  output wire [23:0] DATA_1,
  output wire [23:0] DATA_2,
  output wire [23:0] DATA_3,
  input wire VDD,VSS
);
wire [23:0] XFB ;
wire [23:0] XE ;
wire [19:0] KCOEF ;
wire [23:0] XS ;
wire Z ;

LDI_ADAPT1 #( .circuit( "sync" ) )  DUT (  XIN[23:0]   ,  MU[2:0]   ,  K_ST[23:0]   ,  INITK  ,  INIT  ,  CLK  ,  XFB[23:0]   ,  XE[23:0]   ,  XS[23:0]   ,  KCOEF[19:0]   ,   { VDD,VSS}    );
DG_TILO #( .circuit( "async" ) )  TILO_Z (  Z  ,   { VDD,VSS}    );
OUT_BUS24 #( .FILENAME( "TST_LDI_ADAPT1_0.dat" ), .circuit( "sync" ) )  BS24_0 (  XFB[23:0]   ,  DATA_0[23:0]   ,  CLK  ,   { VDD,VSS}    );
OUT_BUS24 #( .FILENAME( "TST_LDI_ADAPT1_1.dat" ), .circuit( "sync" ) )  BS24_1 (  XE[23:0]   ,  DATA_1[23:0]   ,  CLK  ,   { VDD,VSS}    );
OUT_BUS24 #( .FILENAME( "TST_LDI_ADAPT1_2.dat" ), .circuit( "sync" ) )  BS24_2 (  XS[23:0]   ,  DATA_2[23:0]   ,  CLK  ,   { VDD,VSS}    );
OUT_BUS24 #( .FILENAME( "TST_LDI_ADAPT1_3.dat" ), .circuit( "sync" ) )  BS24_3 (   { Z,Z,Z,Z,KCOEF[19],KCOEF[18],KCOEF[17],KCOEF[16],KCOEF[15],KCOEF[14],KCOEF[13],KCOEF[12],KCOEF[11],KCOEF[10],KCOEF[9],KCOEF[8],KCOEF[7],KCOEF[6],KCOEF[5],KCOEF[4],KCOEF[3],KCOEF[2],KCOEF[1],KCOEF[0]}    ,  DATA_3[23:0]   ,  CLK  ,   { VDD,VSS}    );
endmodule