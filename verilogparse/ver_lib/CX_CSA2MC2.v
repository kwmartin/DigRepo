`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sch/CX_CSA2MC2.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sym/CX_CSA2MC2.sym

module CX_CSA2MC2
#(
  parameter spiceprefix = X,
  parameter circuit = "async"
)
(
  input wire [19:0] S0R,
  input wire [19:0] S1R,
  input wire [19:0] S2R,
  input wire [19:0] S0Q,
  input wire [19:0] S1Q,
  input wire [19:0] S2Q,
  output wire [19:0] SMR,
  output wire [19:0] SMQ,
  output wire [19:0] S4R,
  output wire [19:0] C4R,
  output wire [19:0] S4Q,
  output wire [19:0] C4Q,
  input wire VDD,VSS
);
wire S4Q_20 ;
wire S0Q19 ;
wire S4R_20 ;
wire GQ ;
wire GR ;
wire PQ ;
wire PR ;
wire S0R19 ;
wire S2Q19 ;
wire Z ;
wire S2R19 ;
wire COQ ;
wire COR ;
wire C4Q_20 ;
wire C4R_20 ;

DG_BUF4_1X1 #( .circuit( "async" ) )  BUF_S0R19 (  S0R[19]  ,  S0R19  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUF_S2R19 (  S2R[19]  ,  S2R19  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUF_S0Q19 (  S0Q[19]  ,  S0Q19  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUF_S2Q19 (  S2Q[19]  ,  S2Q19  ,   { VDD,VSS}    );
CSA20_A2S1 #( .circuit( "async" ) )  CSR (   { S0R19,S0R19,S0R[19],S0R[18],S0R[17],S0R[16],S0R[15],S0R[14],S0R[13],S0R[12],S0R[11],S0R[10],S0R[9],S0R[8],S0R[7],S0R[6],S0R[5],S0R[4],S0R[3],S0R[2]}    ,  S1R[19:0]   ,   { C4R_20,C4R[19],C4R[18],C4R[17],C4R[16],C4R[15],C4R[14],C4R[13],C4R[12],C4R[11],C4R[10],C4R[9],C4R[8],C4R[7],C4R[6],C4R[5],C4R[4],C4R[3],C4R[2],C4R[1],C4R[0]}    ,   { S2R19,S2R19,S2R[19],S2R[18],S2R[17],S2R[16],S2R[15],S2R[14],S2R[13],S2R[12],S2R[11],S2R[10],S2R[9],S2R[8],S2R[7],S2R[6],S2R[5],S2R[4],S2R[3],S2R[2]}    ,   { S4R_20,S4R[19],S4R[18],S4R[17],S4R[16],S4R[15],S4R[14],S4R[13],S4R[12],S4R[11],S4R[10],S4R[9],S4R[8],S4R[7],S4R[6],S4R[5],S4R[4],S4R[3],S4R[2],S4R[1],S4R[0]}    ,   { VDD,VSS}    );
CSA20_A2S1 #( .circuit( "async" ) )  CSQ (   { S0Q19,S0Q19,S0Q[19],S0Q[18],S0Q[17],S0Q[16],S0Q[15],S0Q[14],S0Q[13],S0Q[12],S0Q[11],S0Q[10],S0Q[9],S0Q[8],S0Q[7],S0Q[6],S0Q[5],S0Q[4],S0Q[3],S0Q[2]}    ,  S1Q[19:0]   ,   { C4Q_20,C4Q[19],C4Q[18],C4Q[17],C4Q[16],C4Q[15],C4Q[14],C4Q[13],C4Q[12],C4Q[11],C4Q[10],C4Q[9],C4Q[8],C4Q[7],C4Q[6],C4Q[5],C4Q[4],C4Q[3],C4Q[2],C4Q[1],C4Q[0]}    ,   { S2Q19,S2Q19,S2Q[19],S2Q[18],S2Q[17],S2Q[16],S2Q[15],S2Q[14],S2Q[13],S2Q[12],S2Q[11],S2Q[10],S2Q[9],S2Q[8],S2Q[7],S2Q[6],S2Q[5],S2Q[4],S2Q[3],S2Q[2]}    ,   { S4Q_20,S4Q[19],S4Q[18],S4Q[17],S4Q[16],S4Q[15],S4Q[14],S4Q[13],S4Q[12],S4Q[11],S4Q[10],S4Q[9],S4Q[8],S4Q[7],S4Q[6],S4Q[5],S4Q[4],S4Q[3],S4Q[2],S4Q[1],S4Q[0]}    ,   { VDD,VSS}    );
CLA20 #( .circuit( "async" ) )  ADDR (  S4R[19:0]   ,  C4R[19:0]   ,  Z  ,  COR  ,  GR  ,  PR  ,  SMR[19:0]   ,   { VDD,VSS}    );
CLA20 #( .circuit( "async" ) )  ADDQ (  S4Q[19:0]   ,  C4Q[19:0]   ,  Z  ,  COQ  ,  GQ  ,  PQ  ,  SMQ[19:0]   ,   { VDD,VSS}    );
DG_TILO #( .circuit( "async" ) )  TILO_Z (  Z  ,   { VDD,VSS}    );
endmodule