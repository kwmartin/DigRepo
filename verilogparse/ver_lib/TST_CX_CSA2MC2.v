`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_tb_lib/sch/TST_CX_CSA2MC2.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_tb_lib/sym/TST_CX_CSA2MC2.sym

module TST_CX_CSA2MC2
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
wire [19:0] S4R ;
wire [19:0] S4Q ;
wire [19:0] SMR ;
wire [19:0] C4Q ;
wire [19:0] SMQ ;
wire Z ;
wire [19:0] C4R ;

CX_CSA2MC2 #( .circuit( "async" ) )  DUT (  S0R[19:0]   ,  S1R[19:0]   ,  S2R[19:0]   ,  S0Q[19:0]   ,  S1Q[19:0]   ,  S2Q[19:0]   ,  SMR[19:0]   ,  SMQ[19:0]   ,  S4R[19:0]   ,  C4R[19:0]   ,  S4Q[19:0]   ,  C4Q[19:0]   ,   { VDD,VSS}    );
DG_TILO #( .circuit( "async" ) )  TILO_Z (  Z  ,   { VDD,VSS}    );
OUT_BUS24 #( .FILENAME( "TST_CX_CSA2MC2_0.dat" ), .circuit( "sync" ) )  BS24_0 (   { Z,Z,Z,Z,SMR[19],SMR[18],SMR[17],SMR[16],SMR[15],SMR[14],SMR[13],SMR[12],SMR[11],SMR[10],SMR[9],SMR[8],SMR[7],SMR[6],SMR[5],SMR[4],SMR[3],SMR[2],SMR[1],SMR[0]}    ,  DATA_0[23:0]   ,  CLK  ,   { VDD,VSS}    );
OUT_BUS24 #( .FILENAME( "TST_CX_CSA2MC2_1.dat" ), .circuit( "sync" ) )  BS24_1 (   { Z,Z,Z,Z,SMQ[19],SMQ[18],SMQ[17],SMQ[16],SMQ[15],SMQ[14],SMQ[13],SMQ[12],SMQ[11],SMQ[10],SMQ[9],SMQ[8],SMQ[7],SMQ[6],SMQ[5],SMQ[4],SMQ[3],SMQ[2],SMQ[1],SMQ[0]}    ,  DATA_1[23:0]   ,  CLK  ,   { VDD,VSS}    );
OUT_BUS24 #( .FILENAME( "TST_CX_CSA2MC2_2.dat" ), .circuit( "sync" ) )  BS24_2 (   { Z,Z,Z,Z,S4R[19],S4R[18],S4R[17],S4R[16],S4R[15],S4R[14],S4R[13],S4R[12],S4R[11],S4R[10],S4R[9],S4R[8],S4R[7],S4R[6],S4R[5],S4R[4],S4R[3],S4R[2],S4R[1],S4R[0]}    ,  DATA_2[23:0]   ,  CLK  ,   { VDD,VSS}    );
OUT_BUS24 #( .FILENAME( "TST_CX_CSA2MC2_3.dat" ), .circuit( "sync" ) )  BS24_3 (   { Z,Z,Z,Z,C4R[19],C4R[18],C4R[17],C4R[16],C4R[15],C4R[14],C4R[13],C4R[12],C4R[11],C4R[10],C4R[9],C4R[8],C4R[7],C4R[6],C4R[5],C4R[4],C4R[3],C4R[2],C4R[1],C4R[0]}    ,  DATA_3[23:0]   ,  CLK  ,   { VDD,VSS}    );
OUT_BUS24 #( .FILENAME( "TST_CX_CSA2MC2_4.dat" ), .circuit( "sync" ) )  BS24_4 (   { Z,Z,Z,Z,S4Q[19],S4Q[18],S4Q[17],S4Q[16],S4Q[15],S4Q[14],S4Q[13],S4Q[12],S4Q[11],S4Q[10],S4Q[9],S4Q[8],S4Q[7],S4Q[6],S4Q[5],S4Q[4],S4Q[3],S4Q[2],S4Q[1],S4Q[0]}    ,  DATA_4[23:0]   ,  CLK  ,   { VDD,VSS}    );
OUT_BUS24 #( .FILENAME( "TST_CX_CSA2MC2_5.dat" ), .circuit( "sync" ) )  BS24_5 (   { Z,Z,Z,Z,C4Q[19],C4Q[18],C4Q[17],C4Q[16],C4Q[15],C4Q[14],C4Q[13],C4Q[12],C4Q[11],C4Q[10],C4Q[9],C4Q[8],C4Q[7],C4Q[6],C4Q[5],C4Q[4],C4Q[3],C4Q[2],C4Q[1],C4Q[0]}    ,  DATA_5[23:0]   ,  CLK  ,   { VDD,VSS}    );
endmodule