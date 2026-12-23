`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_tb_lib/sch/TST_CX_CSA2M2.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_tb_lib/sym/TST_CX_CSA2M2.sym

module TST_CX_CSA2M2
#(
  parameter spiceprefix = X,
  parameter circuit = "subcirc"
)
(
  input wire [19:0] S0R,
  input wire [19:0] S1R,
  input wire [19:0] S2R,
  input wire [19:0] S0Q,
  input wire [19:0] S1Q,
  input wire [19:0] S2Q,
  input wire CLK,
  output wire [23:0] DATA_0,
  output wire [23:0] DATA_1,
  output wire [23:0] DATA_2,
  output wire [23:0] DATA_3,
  output wire [23:0] DATA_4,
  output wire [23:0] DATA_5,
  input wire VDD,VSS
);
wire [19:0] SMR ;
wire [19:0] SQ ;
wire [19:0] CQ ;
wire [19:0] SR ;
wire [19:0] CR ;
wire [19:0] SMQ ;
wire Z ;

CX_CSA2M2 #( .circuit( "async" ) )  DUT (  S0R[19:0]   ,  S1R[19:0]   ,  S2R[19:0]   ,  S0Q[19:0]   ,  S1Q[19:0]   ,  S2Q[19:0]   ,  SMR[19:0]   ,  SMQ[19:0]   ,  SR[19:0]   ,  CR[19:0]   ,  SQ[19:0]   ,  CQ[19:0]   ,   { VDD,VSS}    );
DG_TILO #( .circuit( "async" ) )  TILO_Z (  Z  ,   { VDD,VSS}    );
OUT_BUS24 #( .FILENAME( "TST_CX_CSA2M2_0.dat" ), .circuit( "sync" ) )  BS24_0 (   { Z,Z,Z,Z,SMR[19],SMR[18],SMR[17],SMR[16],SMR[15],SMR[14],SMR[13],SMR[12],SMR[11],SMR[10],SMR[9],SMR[8],SMR[7],SMR[6],SMR[5],SMR[4],SMR[3],SMR[2],SMR[1],SMR[0]}    ,  DATA_0[23:0]   ,  CLK  ,   { VDD,VSS}    );
OUT_BUS24 #( .FILENAME( "TST_CX_CSA2M2_1.dat" ), .circuit( "sync" ) )  BS24_1 (   { Z,Z,Z,Z,SMQ[19],SMQ[18],SMQ[17],SMQ[16],SMQ[15],SMQ[14],SMQ[13],SMQ[12],SMQ[11],SMQ[10],SMQ[9],SMQ[8],SMQ[7],SMQ[6],SMQ[5],SMQ[4],SMQ[3],SMQ[2],SMQ[1],SMQ[0]}    ,  DATA_1[23:0]   ,  CLK  ,   { VDD,VSS}    );
OUT_BUS24 #( .FILENAME( "TST_CX_CSA2M2_2.dat" ), .circuit( "sync" ) )  BS24_2 (   { Z,Z,Z,Z,SR[19],SR[18],SR[17],SR[16],SR[15],SR[14],SR[13],SR[12],SR[11],SR[10],SR[9],SR[8],SR[7],SR[6],SR[5],SR[4],SR[3],SR[2],SR[1],SR[0]}    ,  DATA_2[23:0]   ,  CLK  ,   { VDD,VSS}    );
OUT_BUS24 #( .FILENAME( "TST_CX_CSA2M2_3.dat" ), .circuit( "sync" ) )  BS24_3 (   { Z,Z,Z,Z,CR[19],CR[18],CR[17],CR[16],CR[15],CR[14],CR[13],CR[12],CR[11],CR[10],CR[9],CR[8],CR[7],CR[6],CR[5],CR[4],CR[3],CR[2],CR[1],CR[0]}    ,  DATA_3[23:0]   ,  CLK  ,   { VDD,VSS}    );
OUT_BUS24 #( .FILENAME( "TST_CX_CSA2M2_4.dat" ), .circuit( "sync" ) )  BS24_4 (   { Z,Z,Z,Z,SQ[19],SQ[18],SQ[17],SQ[16],SQ[15],SQ[14],SQ[13],SQ[12],SQ[11],SQ[10],SQ[9],SQ[8],SQ[7],SQ[6],SQ[5],SQ[4],SQ[3],SQ[2],SQ[1],SQ[0]}    ,  DATA_4[23:0]   ,  CLK  ,   { VDD,VSS}    );
OUT_BUS24 #( .FILENAME( "TST_CX_CSA2M2_5.dat" ), .circuit( "sync" ) )  BS24_5 (   { Z,Z,Z,Z,CQ[19],CQ[18],CQ[17],CQ[16],CQ[15],CQ[14],CQ[13],CQ[12],CQ[11],CQ[10],CQ[9],CQ[8],CQ[7],CQ[6],CQ[5],CQ[4],CQ[3],CQ[2],CQ[1],CQ[0]}    ,  DATA_5[23:0]   ,  CLK  ,   { VDD,VSS}    );
endmodule