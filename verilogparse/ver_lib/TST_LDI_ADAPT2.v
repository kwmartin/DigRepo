`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_tb_lib/sch/TST_LDI_ADAPT2.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_tb_lib/sym/TST_LDI_ADAPT2.sym

module TST_LDI_ADAPT2
#(
  parameter spiceprefix = X,
  parameter circuit = "subcirc"
)
(
  input wire [23:0] XIN,
  input wire [2:0] MU1,
  input wire [2:0] MU2,
  input wire [23:0] K_ST1,
  input wire [23:0] K_ST2,
  input wire [1:0] RULE,
  input wire INITK,
  input wire INIT,
  input wire CLK,
  output wire [23:0] DATA_0,
  output wire [23:0] DATA_1,
  output wire [23:0] DATA_2,
  output wire [23:0] DATA_3,
  output wire [23:0] DATA_4,
  output wire [23:0] DATA_5,
  output wire [23:0] DATA_6,
  output wire [23:0] DATA_7,
  input wire VDD,VSS
);
wire [23:0] XE ;
wire [23:0] XS2 ;
wire [23:0] XS1 ;
wire [23:0] XFB1 ;
wire [19:0] K1 ;
wire GO ;
wire Z ;
wire [23:0] XFB2 ;
wire [19:0] K2 ;

LDI_ADAPT2 #( .circuit( "sync" ) )  DUT (  XIN[23:0]   ,  MU1[2:0]   ,  MU2[2:0]   ,  K_ST1[23:0]   ,  K_ST2[23:0]   ,  RULE[1:0]   ,  INITK  ,  INIT  ,  CLK  ,  XFB1[23:0]   ,  XFB2[23:0]   ,  XE[23:0]   ,  XS1[23:0]   ,  XS2[23:0]   ,  K1[19:0]   ,  K2[19:0]   ,  GO  ,   { VDD,VSS}    );
DG_TILO #( .circuit( "async" ) )  TILO_Z (  Z  ,   { VDD,VSS}    );
OUT_BUS24 #( .FILENAME( "TST_LDI_ADAPT2_0.dat" ), .circuit( "sync" ) )  BS24_0 (  XFB1[23:0]   ,  DATA_0[23:0]   ,  CLK  ,   { VDD,VSS}    );
OUT_BUS24 #( .FILENAME( "TST_LDI_ADAPT2_1.dat" ), .circuit( "sync" ) )  BS24_1 (  XFB2[23:0]   ,  DATA_1[23:0]   ,  CLK  ,   { VDD,VSS}    );
OUT_BUS24 #( .FILENAME( "TST_LDI_ADAPT2_2.dat" ), .circuit( "sync" ) )  BS24_2 (  XE[23:0]   ,  DATA_2[23:0]   ,  CLK  ,   { VDD,VSS}    );
OUT_BUS24 #( .FILENAME( "TST_LDI_ADAPT2_3.dat" ), .circuit( "sync" ) )  BS24_3 (  XS1[23:0]   ,  DATA_3[23:0]   ,  CLK  ,   { VDD,VSS}    );
OUT_BUS24 #( .FILENAME( "TST_LDI_ADAPT2_4.dat" ), .circuit( "sync" ) )  BS24_4 (  XS2[23:0]   ,  DATA_4[23:0]   ,  CLK  ,   { VDD,VSS}    );
OUT_BUS24 #( .FILENAME( "TST_LDI_ADAPT2_5.dat" ), .circuit( "sync" ) )  BS24_5 (   { Z,Z,Z,Z,K1[19],K1[18],K1[17],K1[16],K1[15],K1[14],K1[13],K1[12],K1[11],K1[10],K1[9],K1[8],K1[7],K1[6],K1[5],K1[4],K1[3],K1[2],K1[1],K1[0]}    ,  DATA_5[23:0]   ,  CLK  ,   { VDD,VSS}    );
OUT_BUS24 #( .FILENAME( "TST_LDI_ADAPT2_6.dat" ), .circuit( "sync" ) )  BS24_6 (   { Z,Z,Z,Z,K2[19],K2[18],K2[17],K2[16],K2[15],K2[14],K2[13],K2[12],K2[11],K2[10],K2[9],K2[8],K2[7],K2[6],K2[5],K2[4],K2[3],K2[2],K2[1],K2[0]}    ,  DATA_6[23:0]   ,  CLK  ,   { VDD,VSS}    );
OUT_BUS24 #( .FILENAME( "TST_LDI_ADAPT2_7.dat" ), .circuit( "sync" ) )  BS24_7 (   { Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,GO}    ,  DATA_7[23:0]   ,  CLK  ,   { VDD,VSS}    );
endmodule