`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sch/KM_QD_GNRT6B.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sym/KM_QD_GNRT6B.sym

module KM_QD_GNRT6B
#(
  parameter spiceprefix = X,
  parameter circuit = "subcirc"
)
(
  input wire [17:0] REG0R,
  input wire [17:0] REG0Q,
  input wire INIT,
  input wire [1:4] CLK,
  output wire [20:0] OR,
  output wire [20:0] OQ,
  input wire VDD,VSS
);
wire [23:0] RL ;
wire CLKBB ;
wire CLKB ;
wire [15:0] CMPL0R ;
wire PN0 ;
wire [23:0] QD ;
wire [19:0] YY ;
wire [15:0] CMPL0Q ;
wire [19:0] CS ;
wire [7:0] ADDQ ;
wire [7:0] ADDRD ;
wire CO0 ;
wire MSBQ ;
wire MSBR ;
wire [17:16] QBTS ;
wire [3:0] BTSA ;
wire [19:0] CS_ ;
wire [19:0] SN ;
wire ALL0 ;
wire [3:0] BTSB ;
wire [7:0] ADR ;

KM_CMPL16  XCMPL0R (  REG0R[16]  ,  REG0R[15:0]   ,  CMPL0R[15:0]   ,   { VDD,VSS}    );
DG_BUF80_1X1 #( .circuit( "async" ) )  BUF_0 (  CLK[1]  ,  CLKB  ,   { VDD,VSS}    );
DG_BUF80_1X1 #( .circuit( "async" ) )  BUF_1 (  CLK[1]  ,  CLKB  ,   { VDD,VSS}    );
DG_BUF80_1X1 #( .circuit( "async" ) )  BUF_2 (  CLK[1]  ,  CLKB  ,   { VDD,VSS}    );
DG_BUF80_1X1 #( .circuit( "async" ) )  BUF_3 (  CLK[1]  ,  CLKB  ,   { VDD,VSS}    );
KM_CMPL16  XCMPL0Q (  REG0Q[16]  ,  REG0Q[15:0]   ,  CMPL0Q[15:0]   ,   { VDD,VSS}    );
DG_BUF16_1X1 #( .circuit( "async" ) )  BUF_4 (  CLKB  ,  CLKBB  ,   { VDD,VSS}    );
KM_MSB_DLY #( .circuit( "subcirc" ) )  MSBDLY (  REG0R[17]  ,  REG0Q[17]  ,  INIT  ,  CLKB  ,  MSBR  ,  MSBQ  ,   { VDD,VSS}    );
KM_SIN_GEN #( .circuit( "subcirc" ) )  KM_SIN_GEN_5 (  CS[19:0]   ,  SN[19:0]   ,  BTSA[3:0]   ,  BTSB[3:0]   ,  INIT  ,  CLK[1:4]   ,  RL[23:0]   ,  QD[23:0]   ,   { VDD,VSS}    );
KM_DLYRG8 #( .circuit( "sync" ) )  DLY_BTSB (  REG0R[7:0]   ,  INIT  ,  CLKB  ,   { BTSA[3],BTSA[2],BTSA[1],BTSA[0],BTSB[3],BTSB[2],BTSB[1],BTSB[0]}    ,   { VDD,VSS}    );
QD_ROM20 #( .circuit( "async" ) )  RMQD (  REG0R[15:8]   ,  ADDQ[7:0]   ,  INIT  ,  CLKB  ,  SN[19:0]   ,  CS_[19:0]   ,   { VDD,VSS}    );
KM_INC8 #( .circuit( "async" ) )  INC2Q (  ADR[7:0]   ,  VDD  ,  ADDQ[7:0]   ,  CO0  ,  PN0  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_7 (  REG0R[15]  ,  ADR[7]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_6 (  REG0R[14]  ,  ADR[6]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_5 (  REG0R[13]  ,  ADR[5]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_4 (  REG0R[12]  ,  ADR[4]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_3 (  REG0R[11]  ,  ADR[3]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_2 (  REG0R[10]  ,  ADR[2]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_1 (  REG0R[9]  ,  ADR[1]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_0 (  REG0R[8]  ,  ADR[0]  ,   { VDD,VSS}    );
DG_NOR2_2X1 #( .circuit( "async" ) )  NOR_19 (  CS_[19]  ,  ALL0  ,  YY[19]  ,   { VDD,VSS}    );
DG_NOR2_2X1 #( .circuit( "async" ) )  NOR_18 (  CS_[18]  ,  ALL0  ,  YY[18]  ,   { VDD,VSS}    );
DG_NOR2_2X1 #( .circuit( "async" ) )  NOR_17 (  CS_[17]  ,  ALL0  ,  YY[17]  ,   { VDD,VSS}    );
DG_NOR2_2X1 #( .circuit( "async" ) )  NOR_16 (  CS_[16]  ,  ALL0  ,  YY[16]  ,   { VDD,VSS}    );
DG_NOR2_2X1 #( .circuit( "async" ) )  NOR_15 (  CS_[15]  ,  ALL0  ,  YY[15]  ,   { VDD,VSS}    );
DG_NOR2_2X1 #( .circuit( "async" ) )  NOR_14 (  CS_[14]  ,  ALL0  ,  YY[14]  ,   { VDD,VSS}    );
DG_NOR2_2X1 #( .circuit( "async" ) )  NOR_13 (  CS_[13]  ,  ALL0  ,  YY[13]  ,   { VDD,VSS}    );
DG_NOR2_2X1 #( .circuit( "async" ) )  NOR_12 (  CS_[12]  ,  ALL0  ,  YY[12]  ,   { VDD,VSS}    );
DG_NOR2_2X1 #( .circuit( "async" ) )  NOR_11 (  CS_[11]  ,  ALL0  ,  YY[11]  ,   { VDD,VSS}    );
DG_NOR2_2X1 #( .circuit( "async" ) )  NOR_10 (  CS_[10]  ,  ALL0  ,  YY[10]  ,   { VDD,VSS}    );
DG_NOR2_2X1 #( .circuit( "async" ) )  NOR_9 (  CS_[9]  ,  ALL0  ,  YY[9]  ,   { VDD,VSS}    );
DG_NOR2_2X1 #( .circuit( "async" ) )  NOR_8 (  CS_[8]  ,  ALL0  ,  YY[8]  ,   { VDD,VSS}    );
DG_NOR2_2X1 #( .circuit( "async" ) )  NOR_7 (  CS_[7]  ,  ALL0  ,  YY[7]  ,   { VDD,VSS}    );
DG_NOR2_2X1 #( .circuit( "async" ) )  NOR_6 (  CS_[6]  ,  ALL0  ,  YY[6]  ,   { VDD,VSS}    );
DG_NOR2_2X1 #( .circuit( "async" ) )  NOR_5 (  CS_[5]  ,  ALL0  ,  YY[5]  ,   { VDD,VSS}    );
DG_NOR2_2X1 #( .circuit( "async" ) )  NOR_4 (  CS_[4]  ,  ALL0  ,  YY[4]  ,   { VDD,VSS}    );
DG_NOR2_2X1 #( .circuit( "async" ) )  NOR_3 (  CS_[3]  ,  ALL0  ,  YY[3]  ,   { VDD,VSS}    );
DG_NOR2_2X1 #( .circuit( "async" ) )  NOR_2 (  CS_[2]  ,  ALL0  ,  YY[2]  ,   { VDD,VSS}    );
DG_NOR2_2X1 #( .circuit( "async" ) )  NOR_1 (  CS_[1]  ,  ALL0  ,  YY[1]  ,   { VDD,VSS}    );
DG_NOR2_2X1 #( .circuit( "async" ) )  NOR_0 (  CS_[0]  ,  ALL0  ,  YY[0]  ,   { VDD,VSS}    );
KM_AND8X1 #( .circuit( "async" ) )  ANDX8 (  ADDRD[7:0]   ,  ALL0  ,   { VDD,VSS}    );
KM_DLYRG8 #( .circuit( "sync" ) )  DLY_ADDR (  REG0R[15:8]   ,  INIT  ,  CLKB  ,  ADDRD[7:0]   ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INV_2_19 (  YY[19]  ,  CS[19]  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INV_2_18 (  YY[18]  ,  CS[18]  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INV_2_17 (  YY[17]  ,  CS[17]  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INV_2_16 (  YY[16]  ,  CS[16]  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INV_2_15 (  YY[15]  ,  CS[15]  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INV_2_14 (  YY[14]  ,  CS[14]  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INV_2_13 (  YY[13]  ,  CS[13]  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INV_2_12 (  YY[12]  ,  CS[12]  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INV_2_11 (  YY[11]  ,  CS[11]  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INV_2_10 (  YY[10]  ,  CS[10]  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INV_2_9 (  YY[9]  ,  CS[9]  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INV_2_8 (  YY[8]  ,  CS[8]  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INV_2_7 (  YY[7]  ,  CS[7]  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INV_2_6 (  YY[6]  ,  CS[6]  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INV_2_5 (  YY[5]  ,  CS[5]  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INV_2_4 (  YY[4]  ,  CS[4]  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INV_2_3 (  YY[3]  ,  CS[3]  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INV_2_2 (  YY[2]  ,  CS[2]  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INV_2_1 (  YY[1]  ,  CS[1]  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INV_2_0 (  YY[0]  ,  CS[0]  ,   { VDD,VSS}    );
KM_QDBTS_DLY #( .circuit( "subcirc" ) )  DLYQBTS (  REG0R[17:16]   ,  INIT  ,  CLKB  ,  QBTS[17:16]   ,   { VDD,VSS}    );
KM_TRNSFRM_QD #( .circuit( "subcirc" ) )  TRN (  RL[23:4]   ,  QD[23:4]   ,  QBTS[17:16]   ,  INIT  ,  CLKB  ,  OR[20:0]   ,  OQ[20:0]   ,   { VDD,VSS}    );
endmodule