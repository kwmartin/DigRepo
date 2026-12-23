`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sch/CORDIC_ANGLEB.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sym/CORDIC_ANGLEB.sym

module CORDIC_ANGLEB
#(
  parameter spiceprefix = X,
  parameter circuit = "async"
)
(
  input wire [16:0] ZP,
  input wire REV,
  output wire SA1,
  output wire SA2,
  output wire SA4,
  output wire SB1,
  output wire SB2,
  output wire S1,
  output wire S4,
  output wire S16,
  output wire NAX,
  output wire NBX,
  output wire [13:0] R,
  input wire VDD,VSS
);
wire [24:0] SA ;
wire [24:0] CC ;
wire [24:0] CA ;
wire MSB ;
wire MSU ;
wire NEG ;
wire [24:0] SB ;
wire POS ;
wire [24:0] CB ;
wire [9:0] RF ;
wire T2N ;
wire T3N ;
wire T3U ;
wire T4N ;
wire T6N ;
wire [24:0] SC ;
wire CO ;
wire G5 ;
wire NEGB ;
wire K1 ;
wire K2 ;
wire MS ;
wire P3 ;
wire P5 ;
wire T1 ;
wire T2 ;
wire T3 ;
wire T4 ;
wire T5 ;
wire T6 ;
wire [24:0] SD ;
wire [24:0] CD ;
wire M1A0 ;
wire M1O0 ;
wire M2O0 ;
wire G ;
wire O ;
wire P ;
wire Z ;
wire [15:0] ZB ;
wire [5:0] MU ;
wire G14 ;
wire G15 ;
wire G25 ;
wire GE4 ;
wire GE8 ;
wire H46 ;
wire K13 ;
wire [5:0] M ;

DG_TILO #( .circuit( "async" ) )  TILO (  Z  ,   { VDD,VSS}    );
DG_TIHI #( .circuit( "async" ) )  TIHI (  O  ,   { VDD,VSS}    );
DG_BUF6_1X1 #( .circuit( "async" ) )  BUFZ_15 (  ZP[15]  ,  ZB[15]  ,   { VDD,VSS}    );
DG_BUF6_1X1 #( .circuit( "async" ) )  BUFZ_14 (  ZP[14]  ,  ZB[14]  ,   { VDD,VSS}    );
DG_BUF6_1X1 #( .circuit( "async" ) )  BUFZ_13 (  ZP[13]  ,  ZB[13]  ,   { VDD,VSS}    );
DG_BUF6_1X1 #( .circuit( "async" ) )  BUFZ_12 (  ZP[12]  ,  ZB[12]  ,   { VDD,VSS}    );
DG_BUF6_1X1 #( .circuit( "async" ) )  BUFZ_11 (  ZP[11]  ,  ZB[11]  ,   { VDD,VSS}    );
DG_BUF6_1X1 #( .circuit( "async" ) )  BUFZ_10 (  ZP[10]  ,  ZB[10]  ,   { VDD,VSS}    );
DG_BUF6_1X1 #( .circuit( "async" ) )  BUFZ_9 (  ZP[9]  ,  ZB[9]  ,   { VDD,VSS}    );
DG_BUF6_1X1 #( .circuit( "async" ) )  BUFZ_8 (  ZP[8]  ,  ZB[8]  ,   { VDD,VSS}    );
DG_BUF6_1X1 #( .circuit( "async" ) )  BUFZ_7 (  ZP[7]  ,  ZB[7]  ,   { VDD,VSS}    );
DG_BUF6_1X1 #( .circuit( "async" ) )  BUFZ_6 (  ZP[6]  ,  ZB[6]  ,   { VDD,VSS}    );
DG_BUF6_1X1 #( .circuit( "async" ) )  BUFZ_5 (  ZP[5]  ,  ZB[5]  ,   { VDD,VSS}    );
DG_BUF6_1X1 #( .circuit( "async" ) )  BUFZ_4 (  ZP[4]  ,  ZB[4]  ,   { VDD,VSS}    );
DG_BUF6_1X1 #( .circuit( "async" ) )  BUFZ_3 (  ZP[3]  ,  ZB[3]  ,   { VDD,VSS}    );
DG_BUF6_1X1 #( .circuit( "async" ) )  BUFZ_2 (  ZP[2]  ,  ZB[2]  ,   { VDD,VSS}    );
DG_BUF6_1X1 #( .circuit( "async" ) )  BUFZ_1 (  ZP[1]  ,  ZB[1]  ,   { VDD,VSS}    );
DG_BUF6_1X1 #( .circuit( "async" ) )  BUFZ_0 (  ZP[0]  ,  ZB[0]  ,   { VDD,VSS}    );
DG_BUF8_1X1 #( .circuit( "async" ) )  BUFP (  ZP[16]  ,  POS  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INVN (  ZP[16]  ,  NEG  ,   { VDD,VSS}    );
DG_BUF8_1X1 #( .circuit( "async" ) )  BUFN (  NEG  ,  NEGB  ,   { VDD,VSS}    );
DG_EXOR1_2X1 #( .circuit( "async" ) )  XM_5 (  ZP[15]  ,  NEGB  ,  MU[5]  ,   { VDD,VSS}    );
DG_EXOR1_2X1 #( .circuit( "async" ) )  XM_4 (  ZP[14]  ,  NEGB  ,  MU[4]  ,   { VDD,VSS}    );
DG_EXOR1_2X1 #( .circuit( "async" ) )  XM_3 (  ZP[13]  ,  NEGB  ,  MU[3]  ,   { VDD,VSS}    );
DG_EXOR1_2X1 #( .circuit( "async" ) )  XM_2 (  ZP[12]  ,  NEGB  ,  MU[2]  ,   { VDD,VSS}    );
DG_EXOR1_2X1 #( .circuit( "async" ) )  XM_1 (  ZP[11]  ,  NEGB  ,  MU[1]  ,   { VDD,VSS}    );
DG_EXOR1_2X1 #( .circuit( "async" ) )  XM_0 (  ZP[10]  ,  NEGB  ,  MU[0]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFM_5 (  MU[5]  ,  M[5]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFM_4 (  MU[4]  ,  M[4]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFM_3 (  MU[3]  ,  M[3]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFM_2 (  MU[2]  ,  M[2]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFM_1 (  MU[1]  ,  M[1]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFM_0 (  MU[0]  ,  M[0]  ,   { VDD,VSS}    );
DG_OR2_2X1 #( .circuit( "async" ) )  O01 (  M[1]  ,  M[0]  ,  M1O0  ,   { VDD,VSS}    );
DG_AND2_2X1 #( .circuit( "async" ) )  A201 (  M[2]  ,  M1O0  ,  G5  ,   { VDD,VSS}    );
DG_OR2_3X1 #( .circuit( "async" ) )  O345 (  M[5]  ,  M[4]  ,  M[3]  ,  GE8  ,   { VDD,VSS}    );
DG_OR2_2X1 #( .circuit( "async" ) )  OT1 (  GE8  ,  G5  ,  T1  ,   { VDD,VSS}    );
DG_AND2_2X1 #( .circuit( "async" ) )  A01 (  M[1]  ,  M[0]  ,  M1A0  ,   { VDD,VSS}    );
DG_AND2_3X1 #( .circuit( "async" ) )  A32 (  M[3]  ,  M[2]  ,  M1A0  ,  G15  ,   { VDD,VSS}    );
DG_OR2_3X1 #( .circuit( "async" ) )  OT2 (  M[5]  ,  M[4]  ,  G15  ,  T2  ,   { VDD,VSS}    );
DG_OR2_3X1 #( .circuit( "async" ) )  O012 (  M[2]  ,  M[1]  ,  M[0]  ,  M2O0  ,   { VDD,VSS}    );
DG_AND2_3X1 #( .circuit( "async" ) )  A43 (  M[4]  ,  M[3]  ,  M2O0  ,  G25  ,   { VDD,VSS}    );
DG_OR2_2X1 #( .circuit( "async" ) )  OT3 (  M[5]  ,  G25  ,  T3U  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BT3 (  T3U  ,  T3  ,   { VDD,VSS}    );
DG_OR2_3X1 #( .circuit( "async" ) )  O432 (  M[4]  ,  M[3]  ,  M[2]  ,  GE4  ,   { VDD,VSS}    );
DG_AND2_2X1 #( .circuit( "async" ) )  AT4 (  M[5]  ,  GE4  ,  T4  ,   { VDD,VSS}    );
DG_AND2_3X1 #( .circuit( "async" ) )  A321 (  M[3]  ,  M[2]  ,  M[1]  ,  G14  ,   { VDD,VSS}    );
DG_OR2_2X1 #( .circuit( "async" ) )  O414 (  M[4]  ,  G14  ,  H46  ,   { VDD,VSS}    );
DG_AND2_2X1 #( .circuit( "async" ) )  AT5 (  M[5]  ,  H46  ,  T5  ,   { VDD,VSS}    );
DG_AND2_3X1 #( .circuit( "async" ) )  AT6 (  M[5]  ,  M[4]  ,  M[3]  ,  T6  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INT2 (  T2  ,  T2N  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INT3 (  T3  ,  T3N  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INT4 (  T4  ,  T4N  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INT6 (  T6  ,  T6N  ,   { VDD,VSS}    );
DG_AND2_2X1 #( .circuit( "async" ) )  D1 (  T1  ,  T2N  ,  SA1  ,   { VDD,VSS}    );
DG_AND2_2X1 #( .circuit( "async" ) )  D2 (  T2  ,  T3N  ,  SA2  ,   { VDD,VSS}    );
DG_AND2_2X1 #( .circuit( "async" ) )  D3 (  T3  ,  T4N  ,  P3  ,   { VDD,VSS}    );
DG_AND2_2X1 #( .circuit( "async" ) )  D5 (  T5  ,  T6N  ,  P5  ,   { VDD,VSS}    );
DG_BUF2_1X1 #( .circuit( "async" ) )  BSA4 (  T3  ,  SA4  ,   { VDD,VSS}    );
DG_BUF2_1X1 #( .circuit( "async" ) )  BSB2 (  T6  ,  SB2  ,   { VDD,VSS}    );
DG_OR2_2X1 #( .circuit( "async" ) )  OSB1 (  P3  ,  P5  ,  SB1  ,   { VDD,VSS}    );
DG_OR2_3X1 #( .circuit( "async" ) )  OS1 (  SA1  ,  P3  ,  P5  ,  S1  ,   { VDD,VSS}    );
DG_OR2_2X1 #( .circuit( "async" ) )  OS4 (  SA2  ,  T6  ,  S4  ,   { VDD,VSS}    );
DG_AND2_2X1 #( .circuit( "async" ) )  AS16 (  T4  ,  T6N  ,  S16  ,   { VDD,VSS}    );
DG_EXOR1_2X1 #( .circuit( "async" ) )  XNA (  POS  ,  REV  ,  NAX  ,   { VDD,VSS}    );
DG_EXOR1_2X1 #( .circuit( "async" ) )  XNB (  NAX  ,  T4N  ,  NBX  ,   { VDD,VSS}    );
DG_AND2_2X1 #( .circuit( "async" ) )  AMS (  T3  ,  POS  ,  MSU  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BMS (  MSU  ,  MSB  ,   { VDD,VSS}    );
DG_BUF16_1X1 #( .circuit( "async" ) )  BMSA (  MSU  ,  MS  ,   { VDD,VSS}    );
DG_EXOR1_2X1 #( .circuit( "async" ) )  XK1 (  P5  ,  MSB  ,  K1  ,   { VDD,VSS}    );
DG_EXOR1_2X1 #( .circuit( "async" ) )  XK2 (  T6  ,  MSB  ,  K2  ,   { VDD,VSS}    );
DG_EXOR1_2X1 #( .circuit( "async" ) )  XK13 (  S1  ,  MSB  ,  K13  ,   { VDD,VSS}    );
CSA24_A3 #( .circuit( "async" ) )  CSA_A (   { ZB[14],ZB[13],ZB[12],ZB[11],ZB[10],ZB[9],ZB[8],ZB[7],ZB[6],ZB[5],ZB[4],ZB[3],ZB[2],ZB[1],ZB[0],Z,Z,Z,Z,Z,Z,Z,Z,Z}    ,   { ZB[15],ZB[14],ZB[13],ZB[12],ZB[11],ZB[10],ZB[9],ZB[8],ZB[7],ZB[6],ZB[5],ZB[4],ZB[3],ZB[2],ZB[1],ZB[0],Z,Z,Z,Z,Z,Z,Z,Z}    ,  CA[24:0]   ,   { Z,Z,POS,ZB[15],ZB[14],ZB[13],ZB[12],ZB[11],ZB[10],ZB[9],ZB[8],ZB[7],ZB[6],ZB[5],ZB[4],ZB[3],ZB[2],ZB[1],ZB[0],Z,Z,Z,Z,Z}    ,  SA[24:0]   ,   { VDD,VSS}    );
CSA24_A3 #( .circuit( "async" ) )  CSA_B (  SA[23:0]   ,  CA[23:0]   ,  CB[24:0]   ,   { Z,Z,Z,Z,Z,POS,ZB[15],ZB[14],ZB[13],ZB[12],ZB[11],ZB[10],ZB[9],ZB[8],ZB[7],ZB[6],ZB[5],ZB[4],ZB[3],ZB[2],ZB[1],ZB[0],Z,Z}    ,  SB[24:0]   ,   { VDD,VSS}    );
CSA24_A3 #( .circuit( "async" ) )  CSA_C (  SB[23:0]   ,  CB[23:0]   ,  CC[24:0]   ,   { O,O,Z,O,O,POS,NEGB,NEGB,NEGB,NEGB,ZB[15],ZB[14],ZB[13],ZB[12],ZB[11],ZB[10],ZB[9],ZB[8],ZB[7],ZB[6],ZB[5],ZB[4],ZB[3],ZB[2]}    ,  SC[24:0]   ,   { VDD,VSS}    );
CSA24_A3 #( .circuit( "async" ) )  CSA_D (  SC[23:0]   ,  CC[23:0]   ,  CD[24:0]   ,   { K13,MS,MS,MS,MS,MS,MS,MS,MS,MS,MS,K2,K1,T3,O,Z,Z,Z,Z,Z,Z,Z,Z,Z}    ,  SD[24:0]   ,   { VDD,VSS}    );
CLA24 #( .circuit( "async" ) )  CPA (  SD[23:0]   ,  CD[23:0]   ,  Z  ,  CO  ,  G  ,  P  ,   { R[13],R[12],R[11],R[10],R[9],R[8],R[7],R[6],R[5],R[4],R[3],R[2],R[1],R[0],RF[9],RF[8],RF[7],RF[6],RF[5],RF[4],RF[3],RF[2],RF[1],RF[0]}    ,   { VDD,VSS}    );
endmodule