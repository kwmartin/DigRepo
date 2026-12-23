`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_tb_lib/sch/TST_CMPLX_FLTR5.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_tb_lib/sym/TST_CMPLX_FLTR5.sym

module TST_CMPLX_FLTR5
#(
  parameter spiceprefix = X,
  parameter circuit = "subcirc"
)
(
  input wire [19:0] XR,
  input wire [19:0] XQ,
  input wire [19:0] RCOEF,
  input wire [19:0] QCOEF,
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
  output wire [23:0] DATA_8,
  output wire [23:0] DATA_9,
  output wire [23:0] DATA_10,
  output wire [23:0] DATA_11,
  input wire VDD,VSS
);
wire [19:0] X0Q ;
wire [19:0] X5Q ;
wire [19:0] X4Q ;
wire [19:0] X2Q ;
wire [19:0] X4R ;
wire [19:0] X3Q ;
wire [19:0] X2R ;
wire [19:0] X0R ;
wire [19:0] X1Q ;
wire [19:0] X5R ;
wire Z ;
wire [19:0] X3R ;
wire [19:0] X1R ;

CMPLX_FLTR5 #( .circuit( "sync" ) )  DUT (  XR[19:0]   ,  XQ[19:0]   ,  RCOEF[19:0]   ,  QCOEF[19:0]   ,  INITK  ,  INIT  ,  CLK  ,  X0R[19:0]   ,  X0Q[19:0]   ,  X1R[19:0]   ,  X1Q[19:0]   ,  X2R[19:0]   ,  X2Q[19:0]   ,  X3R[19:0]   ,  X3Q[19:0]   ,  X4R[19:0]   ,  X4Q[19:0]   ,  X5R[19:0]   ,  X5Q[19:0]   ,   { VDD,VSS}    );
DG_TILO #( .circuit( "async" ) )  TILO_Z (  Z  ,   { VDD,VSS}    );
OUT_BUS24 #( .FILENAME( "TST_CMPLX_FLTR5_0.dat" ), .circuit( "sync" ) )  BS24_0 (   { Z,Z,Z,Z,X0R[19],X0R[18],X0R[17],X0R[16],X0R[15],X0R[14],X0R[13],X0R[12],X0R[11],X0R[10],X0R[9],X0R[8],X0R[7],X0R[6],X0R[5],X0R[4],X0R[3],X0R[2],X0R[1],X0R[0]}    ,  DATA_0[23:0]   ,  CLK  ,   { VDD,VSS}    );
OUT_BUS24 #( .FILENAME( "TST_CMPLX_FLTR5_1.dat" ), .circuit( "sync" ) )  BS24_1 (   { Z,Z,Z,Z,X0Q[19],X0Q[18],X0Q[17],X0Q[16],X0Q[15],X0Q[14],X0Q[13],X0Q[12],X0Q[11],X0Q[10],X0Q[9],X0Q[8],X0Q[7],X0Q[6],X0Q[5],X0Q[4],X0Q[3],X0Q[2],X0Q[1],X0Q[0]}    ,  DATA_1[23:0]   ,  CLK  ,   { VDD,VSS}    );
OUT_BUS24 #( .FILENAME( "TST_CMPLX_FLTR5_2.dat" ), .circuit( "sync" ) )  BS24_2 (   { Z,Z,Z,Z,X1R[19],X1R[18],X1R[17],X1R[16],X1R[15],X1R[14],X1R[13],X1R[12],X1R[11],X1R[10],X1R[9],X1R[8],X1R[7],X1R[6],X1R[5],X1R[4],X1R[3],X1R[2],X1R[1],X1R[0]}    ,  DATA_2[23:0]   ,  CLK  ,   { VDD,VSS}    );
OUT_BUS24 #( .FILENAME( "TST_CMPLX_FLTR5_3.dat" ), .circuit( "sync" ) )  BS24_3 (   { Z,Z,Z,Z,X1Q[19],X1Q[18],X1Q[17],X1Q[16],X1Q[15],X1Q[14],X1Q[13],X1Q[12],X1Q[11],X1Q[10],X1Q[9],X1Q[8],X1Q[7],X1Q[6],X1Q[5],X1Q[4],X1Q[3],X1Q[2],X1Q[1],X1Q[0]}    ,  DATA_3[23:0]   ,  CLK  ,   { VDD,VSS}    );
OUT_BUS24 #( .FILENAME( "TST_CMPLX_FLTR5_4.dat" ), .circuit( "sync" ) )  BS24_4 (   { Z,Z,Z,Z,X2R[19],X2R[18],X2R[17],X2R[16],X2R[15],X2R[14],X2R[13],X2R[12],X2R[11],X2R[10],X2R[9],X2R[8],X2R[7],X2R[6],X2R[5],X2R[4],X2R[3],X2R[2],X2R[1],X2R[0]}    ,  DATA_4[23:0]   ,  CLK  ,   { VDD,VSS}    );
OUT_BUS24 #( .FILENAME( "TST_CMPLX_FLTR5_5.dat" ), .circuit( "sync" ) )  BS24_5 (   { Z,Z,Z,Z,X2Q[19],X2Q[18],X2Q[17],X2Q[16],X2Q[15],X2Q[14],X2Q[13],X2Q[12],X2Q[11],X2Q[10],X2Q[9],X2Q[8],X2Q[7],X2Q[6],X2Q[5],X2Q[4],X2Q[3],X2Q[2],X2Q[1],X2Q[0]}    ,  DATA_5[23:0]   ,  CLK  ,   { VDD,VSS}    );
OUT_BUS24 #( .FILENAME( "TST_CMPLX_FLTR5_6.dat" ), .circuit( "sync" ) )  BS24_6 (   { Z,Z,Z,Z,X3R[19],X3R[18],X3R[17],X3R[16],X3R[15],X3R[14],X3R[13],X3R[12],X3R[11],X3R[10],X3R[9],X3R[8],X3R[7],X3R[6],X3R[5],X3R[4],X3R[3],X3R[2],X3R[1],X3R[0]}    ,  DATA_6[23:0]   ,  CLK  ,   { VDD,VSS}    );
OUT_BUS24 #( .FILENAME( "TST_CMPLX_FLTR5_7.dat" ), .circuit( "sync" ) )  BS24_7 (   { Z,Z,Z,Z,X3Q[19],X3Q[18],X3Q[17],X3Q[16],X3Q[15],X3Q[14],X3Q[13],X3Q[12],X3Q[11],X3Q[10],X3Q[9],X3Q[8],X3Q[7],X3Q[6],X3Q[5],X3Q[4],X3Q[3],X3Q[2],X3Q[1],X3Q[0]}    ,  DATA_7[23:0]   ,  CLK  ,   { VDD,VSS}    );
OUT_BUS24 #( .FILENAME( "TST_CMPLX_FLTR5_8.dat" ), .circuit( "sync" ) )  BS24_8 (   { Z,Z,Z,Z,X4R[19],X4R[18],X4R[17],X4R[16],X4R[15],X4R[14],X4R[13],X4R[12],X4R[11],X4R[10],X4R[9],X4R[8],X4R[7],X4R[6],X4R[5],X4R[4],X4R[3],X4R[2],X4R[1],X4R[0]}    ,  DATA_8[23:0]   ,  CLK  ,   { VDD,VSS}    );
OUT_BUS24 #( .FILENAME( "TST_CMPLX_FLTR5_9.dat" ), .circuit( "sync" ) )  BS24_9 (   { Z,Z,Z,Z,X4Q[19],X4Q[18],X4Q[17],X4Q[16],X4Q[15],X4Q[14],X4Q[13],X4Q[12],X4Q[11],X4Q[10],X4Q[9],X4Q[8],X4Q[7],X4Q[6],X4Q[5],X4Q[4],X4Q[3],X4Q[2],X4Q[1],X4Q[0]}    ,  DATA_9[23:0]   ,  CLK  ,   { VDD,VSS}    );
OUT_BUS24 #( .FILENAME( "TST_CMPLX_FLTR5_10.dat" ), .circuit( "sync" ) )  BS24_10 (   { Z,Z,Z,Z,X5R[19],X5R[18],X5R[17],X5R[16],X5R[15],X5R[14],X5R[13],X5R[12],X5R[11],X5R[10],X5R[9],X5R[8],X5R[7],X5R[6],X5R[5],X5R[4],X5R[3],X5R[2],X5R[1],X5R[0]}    ,  DATA_10[23:0]   ,  CLK  ,   { VDD,VSS}    );
OUT_BUS24 #( .FILENAME( "TST_CMPLX_FLTR5_11.dat" ), .circuit( "sync" ) )  BS24_11 (   { Z,Z,Z,Z,X5Q[19],X5Q[18],X5Q[17],X5Q[16],X5Q[15],X5Q[14],X5Q[13],X5Q[12],X5Q[11],X5Q[10],X5Q[9],X5Q[8],X5Q[7],X5Q[6],X5Q[5],X5Q[4],X5Q[3],X5Q[2],X5Q[1],X5Q[0]}    ,  DATA_11[23:0]   ,  CLK  ,   { VDD,VSS}    );
endmodule