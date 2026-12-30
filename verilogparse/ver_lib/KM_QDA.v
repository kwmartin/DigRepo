`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sch/KM_QDA.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sym/KM_QDA.sym

module KM_QDA
#(
  parameter spiceprefix = X,
  parameter circuit = "subcirc"
)
(
  input wire [19:0] CS,
  input wire [19:0] SN,
  input wire [3:0] BTSA,
  input wire INIT,
  input wire [1:4] CLK,
  output wire [23:0] QDA,
  input wire VDD,VSS
);
wire [23:0] VAL1_ ;
wire [23:0] MA ;
wire [23:0] QDA_ ;
wire [23:0] MB ;
wire C2 ;
wire G2 ;
wire P2 ;
wire [23:0] VAL2_ ;
wire [23:0] RL2_ ;

KM_RG24 #( .circuit( "sync" ) )  REG3 (  QDA_[23:0]   ,  INIT  ,  CLK[1]  ,  QDA[23:0]   ,   { VDD,VSS}    );
KM_RG24 #( .circuit( "sync" ) )  REG2 (  MB[23:0]   ,  INIT  ,  CLK[2]  ,  VAL1_[23:0]   ,   { VDD,VSS}    );
KM_RG24 #( .circuit( "sync" ) )  REG1 (  MA[23:0]   ,  INIT  ,  CLK[2]  ,  MB[23:0]   ,   { VDD,VSS}    );
CLA24 #( .circuit( "async" ) )  CLA2 (  VAL1_[23:0]   ,   { VSS,VSS,VSS,VSS,VAL2_[23],VAL2_[22],VAL2_[21],VAL2_[20],VAL2_[19],VAL2_[18],VAL2_[17],VAL2_[16],VAL2_[15],VAL2_[14],VAL2_[13],VAL2_[12],VAL2_[11],VAL2_[10],VAL2_[9],VAL2_[8],VAL2_[7],VAL2_[6],VAL2_[5],VAL2_[4]}    ,  VSS  ,  C2  ,  G2  ,  P2  ,  RL2_[23:0]   ,   { VDD,VSS}    );
KM_MULT2 #( .circuit( "subcirc" ) )  MLT2 (  CS[19:0]   ,  BTSA[3:0]   ,  INIT  ,  CLK[1]  ,  VAL2_[23:0]   ,   { VDD,VSS}    );
KM_TERM1 #( .circuit( "subcirc" ) )  MLT1 (  SN[19:0]   ,  BTSA[3:0]   ,  INIT  ,  CLK[2]  ,  MA[23:0]   ,   { VDD,VSS}    );
DG_OR4_2X1 #( .circuit( "async" ) )  OR_23 (  RL2_[23]  ,  C2  ,  QDA_[23]  ,   { VDD,VSS}    );
DG_OR4_2X1 #( .circuit( "async" ) )  OR_22 (  RL2_[22]  ,  C2  ,  QDA_[22]  ,   { VDD,VSS}    );
DG_OR4_2X1 #( .circuit( "async" ) )  OR_21 (  RL2_[21]  ,  C2  ,  QDA_[21]  ,   { VDD,VSS}    );
DG_OR4_2X1 #( .circuit( "async" ) )  OR_20 (  RL2_[20]  ,  C2  ,  QDA_[20]  ,   { VDD,VSS}    );
DG_OR4_2X1 #( .circuit( "async" ) )  OR_19 (  RL2_[19]  ,  C2  ,  QDA_[19]  ,   { VDD,VSS}    );
DG_OR4_2X1 #( .circuit( "async" ) )  OR_18 (  RL2_[18]  ,  C2  ,  QDA_[18]  ,   { VDD,VSS}    );
DG_OR4_2X1 #( .circuit( "async" ) )  OR_17 (  RL2_[17]  ,  C2  ,  QDA_[17]  ,   { VDD,VSS}    );
DG_OR4_2X1 #( .circuit( "async" ) )  OR_16 (  RL2_[16]  ,  C2  ,  QDA_[16]  ,   { VDD,VSS}    );
DG_OR4_2X1 #( .circuit( "async" ) )  OR_15 (  RL2_[15]  ,  C2  ,  QDA_[15]  ,   { VDD,VSS}    );
DG_OR4_2X1 #( .circuit( "async" ) )  OR_14 (  RL2_[14]  ,  C2  ,  QDA_[14]  ,   { VDD,VSS}    );
DG_OR4_2X1 #( .circuit( "async" ) )  OR_13 (  RL2_[13]  ,  C2  ,  QDA_[13]  ,   { VDD,VSS}    );
DG_OR4_2X1 #( .circuit( "async" ) )  OR_12 (  RL2_[12]  ,  C2  ,  QDA_[12]  ,   { VDD,VSS}    );
DG_OR4_2X1 #( .circuit( "async" ) )  OR_11 (  RL2_[11]  ,  C2  ,  QDA_[11]  ,   { VDD,VSS}    );
DG_OR4_2X1 #( .circuit( "async" ) )  OR_10 (  RL2_[10]  ,  C2  ,  QDA_[10]  ,   { VDD,VSS}    );
DG_OR4_2X1 #( .circuit( "async" ) )  OR_9 (  RL2_[9]  ,  C2  ,  QDA_[9]  ,   { VDD,VSS}    );
DG_OR4_2X1 #( .circuit( "async" ) )  OR_8 (  RL2_[8]  ,  C2  ,  QDA_[8]  ,   { VDD,VSS}    );
DG_OR4_2X1 #( .circuit( "async" ) )  OR_7 (  RL2_[7]  ,  C2  ,  QDA_[7]  ,   { VDD,VSS}    );
DG_OR4_2X1 #( .circuit( "async" ) )  OR_6 (  RL2_[6]  ,  C2  ,  QDA_[6]  ,   { VDD,VSS}    );
DG_OR4_2X1 #( .circuit( "async" ) )  OR_5 (  RL2_[5]  ,  C2  ,  QDA_[5]  ,   { VDD,VSS}    );
DG_OR4_2X1 #( .circuit( "async" ) )  OR_4 (  RL2_[4]  ,  C2  ,  QDA_[4]  ,   { VDD,VSS}    );
DG_OR4_2X1 #( .circuit( "async" ) )  OR_3 (  RL2_[3]  ,  C2  ,  QDA_[3]  ,   { VDD,VSS}    );
DG_OR4_2X1 #( .circuit( "async" ) )  OR_2 (  RL2_[2]  ,  C2  ,  QDA_[2]  ,   { VDD,VSS}    );
DG_OR4_2X1 #( .circuit( "async" ) )  OR_1 (  RL2_[1]  ,  C2  ,  QDA_[1]  ,   { VDD,VSS}    );
DG_OR4_2X1 #( .circuit( "async" ) )  OR_0 (  RL2_[0]  ,  C2  ,  QDA_[0]  ,   { VDD,VSS}    );
endmodule