`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sch/KM_RLA.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sym/KM_RLA.sym

module KM_RLA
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
  output wire [23:0] RLA,
  input wire VDD,VSS
);
wire [23:0] VAL1_ ;
wire [23:0] MA ;
wire [23:0] MB ;
wire C2 ;
wire G2 ;
wire P2 ;
wire [23:0] VAL2_ ;
wire [23:0] RL2_ ;
wire [19:0] TRM2_ ;

KM_RG24 #( .circuit( "sync" ) )  REG3 (  RL2_[23:0]   ,  INIT  ,  CLK[1]  ,  RLA[23:0]   ,   { VDD,VSS}    );
KM_RG24 #( .circuit( "sync" ) )  REG2 (  MB[23:0]   ,  INIT  ,  CLK[2]  ,  VAL1_[23:0]   ,   { VDD,VSS}    );
KM_RG24 #( .circuit( "sync" ) )  REG1 (  MA[23:0]   ,  INIT  ,  CLK[2]  ,  MB[23:0]   ,   { VDD,VSS}    );
CLA24 #( .circuit( "async" ) )  CLA2 (  VAL1_[23:0]   ,   { VDD,VDD,VDD,VDD,TRM2_[19],TRM2_[18],TRM2_[17],TRM2_[16],TRM2_[15],TRM2_[14],TRM2_[13],TRM2_[12],TRM2_[11],TRM2_[10],TRM2_[9],TRM2_[8],TRM2_[7],TRM2_[6],TRM2_[5],TRM2_[4],TRM2_[3],TRM2_[2],TRM2_[1],TRM2_[0]}    ,  VDD  ,  C2  ,  G2  ,  P2  ,  RL2_[23:0]   ,   { VDD,VSS}    );
KM_MULT2 #( .circuit( "subcirc" ) )  MLT2 (  SN[19:0]   ,  BTSA[3:0]   ,  INIT  ,  CLK[1]  ,  VAL2_[23:0]   ,   { VDD,VSS}    );
KM_TERM1 #( .circuit( "subcirc" ) )  MLT1 (  CS[19:0]   ,  BTSA[3:0]   ,  INIT  ,  CLK[2]  ,  MA[23:0]   ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_19 (  VAL2_[23]  ,  TRM2_[19]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_18 (  VAL2_[22]  ,  TRM2_[18]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_17 (  VAL2_[21]  ,  TRM2_[17]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_16 (  VAL2_[20]  ,  TRM2_[16]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_15 (  VAL2_[19]  ,  TRM2_[15]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_14 (  VAL2_[18]  ,  TRM2_[14]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_13 (  VAL2_[17]  ,  TRM2_[13]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_12 (  VAL2_[16]  ,  TRM2_[12]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_11 (  VAL2_[15]  ,  TRM2_[11]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_10 (  VAL2_[14]  ,  TRM2_[10]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_9 (  VAL2_[13]  ,  TRM2_[9]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_8 (  VAL2_[12]  ,  TRM2_[8]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_7 (  VAL2_[11]  ,  TRM2_[7]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_6 (  VAL2_[10]  ,  TRM2_[6]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_5 (  VAL2_[9]  ,  TRM2_[5]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_4 (  VAL2_[8]  ,  TRM2_[4]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_3 (  VAL2_[7]  ,  TRM2_[3]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_2 (  VAL2_[6]  ,  TRM2_[2]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_1 (  VAL2_[5]  ,  TRM2_[1]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_0 (  VAL2_[4]  ,  TRM2_[0]  ,   { VDD,VSS}    );
endmodule