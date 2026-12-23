`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sch/CX_CSA2M2.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sym/CX_CSA2M2.sym

module CX_CSA2M2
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
  output wire [19:0] SR,
  output wire [19:0] CR,
  output wire [19:0] SQ,
  output wire [19:0] CQ,
  input wire VDD,VSS
);
wire SQ_20 ;
wire GQ ;
wire GR ;
wire PQ ;
wire PR ;
wire CQ_20 ;
wire SR_20 ;
wire CR_20 ;
wire Z ;
wire COQ ;
wire COR ;

CSA20_A2S1 #( .circuit( "async" ) )  CSR (  S0R[19:0]   ,  S1R[19:0]   ,   { CR_20,CR[19],CR[18],CR[17],CR[16],CR[15],CR[14],CR[13],CR[12],CR[11],CR[10],CR[9],CR[8],CR[7],CR[6],CR[5],CR[4],CR[3],CR[2],CR[1],CR[0]}    ,  S2R[19:0]   ,   { SR_20,SR[19],SR[18],SR[17],SR[16],SR[15],SR[14],SR[13],SR[12],SR[11],SR[10],SR[9],SR[8],SR[7],SR[6],SR[5],SR[4],SR[3],SR[2],SR[1],SR[0]}    ,   { VDD,VSS}    );
CLA20 #( .circuit( "async" ) )  ADDR (  SR[19:0]   ,  CR[19:0]   ,  Z  ,  COR  ,  GR  ,  PR  ,  SMR[19:0]   ,   { VDD,VSS}    );
CSA20_A2S1 #( .circuit( "async" ) )  CSQ (  S0Q[19:0]   ,  S1Q[19:0]   ,   { CQ_20,CQ[19],CQ[18],CQ[17],CQ[16],CQ[15],CQ[14],CQ[13],CQ[12],CQ[11],CQ[10],CQ[9],CQ[8],CQ[7],CQ[6],CQ[5],CQ[4],CQ[3],CQ[2],CQ[1],CQ[0]}    ,  S2Q[19:0]   ,   { SQ_20,SQ[19],SQ[18],SQ[17],SQ[16],SQ[15],SQ[14],SQ[13],SQ[12],SQ[11],SQ[10],SQ[9],SQ[8],SQ[7],SQ[6],SQ[5],SQ[4],SQ[3],SQ[2],SQ[1],SQ[0]}    ,   { VDD,VSS}    );
CLA20 #( .circuit( "async" ) )  ADDQ (  SQ[19:0]   ,  CQ[19:0]   ,  Z  ,  COQ  ,  GQ  ,  PQ  ,  SMQ[19:0]   ,   { VDD,VSS}    );
DG_TILO #( .circuit( "async" ) )  TILO_Z (  Z  ,   { VDD,VSS}    );
endmodule