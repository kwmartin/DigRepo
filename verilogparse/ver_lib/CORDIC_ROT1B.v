`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sch/CORDIC_ROT1B.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sym/CORDIC_ROT1B.sym

module CORDIC_ROT1B
#(
  parameter spiceprefix = X,
  parameter circuit = "async"
)
(
  input wire [22:0] M,
  input wire [22:0] OT,
  input wire SA1,
  input wire SA2,
  input wire SA4,
  input wire SB1,
  input wire SB2,
  input wire S1,
  input wire S4,
  input wire S16,
  input wire NA,
  input wire NB,
  output wire [22:0] S,
  input wire VDD,VSS
);
wire [24:0] SA ;
wire [5:0] QA ;
wire [24:0] CC ;
wire [24:0] CA ;
wire [15:0] BR ;
wire NAB ;
wire NAN ;
wire NBB ;
wire NBN ;
wire [16:0] AU ;
wire [16:0] SB ;
wire [8:0] QB ;
wire [22:6] OB ;
wire [16:0] CB ;
wire S1B ;
wire S4B ;
wire S8B ;
wire [24:0] SC ;
wire [15:0] BU ;
wire [10:0] QC ;
wire S16B ;
wire CO ;
wire SX ;
wire [16:0] AR ;
wire S32B ;
wire [24:0] SD ;
wire [24:0] CD ;
wire [22:12] MB ;
wire G ;
wire O ;
wire P ;
wire Z ;
wire SA1B ;
wire SA2B ;
wire SA4B ;
wire SB1B ;
wire SB2B ;

DG_TILO #( .circuit( "async" ) )  TILO (  Z  ,   { VDD,VSS}    );
DG_TIHI #( .circuit( "async" ) )  TIHI (  O  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFO_16 (  OT[22]  ,  OB[22]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFO_15 (  OT[21]  ,  OB[21]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFO_14 (  OT[20]  ,  OB[20]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFO_13 (  OT[19]  ,  OB[19]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFO_12 (  OT[18]  ,  OB[18]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFO_11 (  OT[17]  ,  OB[17]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFO_10 (  OT[16]  ,  OB[16]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFO_9 (  OT[15]  ,  OB[15]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFO_8 (  OT[14]  ,  OB[14]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFO_7 (  OT[13]  ,  OB[13]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFO_6 (  OT[12]  ,  OB[12]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFO_5 (  OT[11]  ,  OB[11]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFO_4 (  OT[10]  ,  OB[10]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFO_3 (  OT[9]  ,  OB[9]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFO_2 (  OT[8]  ,  OB[8]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFO_1 (  OT[7]  ,  OB[7]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFO_0 (  OT[6]  ,  OB[6]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFM_10 (  M[22]  ,  MB[22]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFM_9 (  M[21]  ,  MB[21]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFM_8 (  M[20]  ,  MB[20]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFM_7 (  M[19]  ,  MB[19]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFM_6 (  M[18]  ,  MB[18]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFM_5 (  M[17]  ,  MB[17]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFM_4 (  M[16]  ,  MB[16]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFM_3 (  M[15]  ,  MB[15]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFM_2 (  M[14]  ,  MB[14]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFM_1 (  M[13]  ,  MB[13]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFM_0 (  M[12]  ,  MB[12]  ,   { VDD,VSS}    );
DG_BUF8_1X1 #( .circuit( "async" ) )  BSA1 (  SA1  ,  SA1B  ,   { VDD,VSS}    );
DG_BUF8_1X1 #( .circuit( "async" ) )  BSA2 (  SA2  ,  SA2B  ,   { VDD,VSS}    );
DG_BUF8_1X1 #( .circuit( "async" ) )  BSA4 (  SA4  ,  SA4B  ,   { VDD,VSS}    );
DG_BUF8_1X1 #( .circuit( "async" ) )  BSB1 (  SB1  ,  SB1B  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BSB1Q (  SB1  ,  S8B  ,   { VDD,VSS}    );
DG_BUF8_1X1 #( .circuit( "async" ) )  BSB2 (  SB2  ,  SB2B  ,   { VDD,VSS}    );
DG_BUF6_1X1 #( .circuit( "async" ) )  BSB2Q (  SB2  ,  S32B  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BS1 (  S1  ,  S1B  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BS4 (  S4  ,  S4B  ,   { VDD,VSS}    );
DG_BUF6_1X1 #( .circuit( "async" ) )  BS16 (  S16  ,  S16B  ,   { VDD,VSS}    );
DG_BUF16_1X1 #( .circuit( "async" ) )  BNA (  NA  ,  NAB  ,   { VDD,VSS}    );
DG_BUF16_1X1 #( .circuit( "async" ) )  BNB (  NB  ,  NBB  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INA (  NAB  ,  NAN  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INB (  NBB  ,  NBN  ,   { VDD,VSS}    );
BSEL3 #( .circuit( "async" ) )  SELA_16 (  SA1B  ,  Z  ,  SA2B  ,  Z  ,  SA4B  ,  OB[22]  ,  AU[16]  ,   { VDD,VSS}    );
BSEL3 #( .circuit( "async" ) )  SELA_15 (  SA1B  ,  Z  ,  SA2B  ,  OB[22]  ,  SA4B  ,  OB[21]  ,  AU[15]  ,   { VDD,VSS}    );
BSEL3 #( .circuit( "async" ) )  SELA_14 (  SA1B  ,  OB[22]  ,  SA2B  ,  OB[21]  ,  SA4B  ,  OB[20]  ,  AU[14]  ,   { VDD,VSS}    );
BSEL3 #( .circuit( "async" ) )  SELA_13 (  SA1B  ,  OB[21]  ,  SA2B  ,  OB[20]  ,  SA4B  ,  OB[19]  ,  AU[13]  ,   { VDD,VSS}    );
BSEL3 #( .circuit( "async" ) )  SELA_12 (  SA1B  ,  OB[20]  ,  SA2B  ,  OB[19]  ,  SA4B  ,  OB[18]  ,  AU[12]  ,   { VDD,VSS}    );
BSEL3 #( .circuit( "async" ) )  SELA_11 (  SA1B  ,  OB[19]  ,  SA2B  ,  OB[18]  ,  SA4B  ,  OB[17]  ,  AU[11]  ,   { VDD,VSS}    );
BSEL3 #( .circuit( "async" ) )  SELA_10 (  SA1B  ,  OB[18]  ,  SA2B  ,  OB[17]  ,  SA4B  ,  OB[16]  ,  AU[10]  ,   { VDD,VSS}    );
BSEL3 #( .circuit( "async" ) )  SELA_9 (  SA1B  ,  OB[17]  ,  SA2B  ,  OB[16]  ,  SA4B  ,  OB[15]  ,  AU[9]  ,   { VDD,VSS}    );
BSEL3 #( .circuit( "async" ) )  SELA_8 (  SA1B  ,  OB[16]  ,  SA2B  ,  OB[15]  ,  SA4B  ,  OB[14]  ,  AU[8]  ,   { VDD,VSS}    );
BSEL3 #( .circuit( "async" ) )  SELA_7 (  SA1B  ,  OB[15]  ,  SA2B  ,  OB[14]  ,  SA4B  ,  OB[13]  ,  AU[7]  ,   { VDD,VSS}    );
BSEL3 #( .circuit( "async" ) )  SELA_6 (  SA1B  ,  OB[14]  ,  SA2B  ,  OB[13]  ,  SA4B  ,  OB[12]  ,  AU[6]  ,   { VDD,VSS}    );
BSEL3 #( .circuit( "async" ) )  SELA_5 (  SA1B  ,  OB[13]  ,  SA2B  ,  OB[12]  ,  SA4B  ,  OB[11]  ,  AU[5]  ,   { VDD,VSS}    );
BSEL3 #( .circuit( "async" ) )  SELA_4 (  SA1B  ,  OB[12]  ,  SA2B  ,  OB[11]  ,  SA4B  ,  OB[10]  ,  AU[4]  ,   { VDD,VSS}    );
BSEL3 #( .circuit( "async" ) )  SELA_3 (  SA1B  ,  OB[11]  ,  SA2B  ,  OB[10]  ,  SA4B  ,  OB[9]  ,  AU[3]  ,   { VDD,VSS}    );
BSEL3 #( .circuit( "async" ) )  SELA_2 (  SA1B  ,  OB[10]  ,  SA2B  ,  OB[9]  ,  SA4B  ,  OB[8]  ,  AU[2]  ,   { VDD,VSS}    );
BSEL3 #( .circuit( "async" ) )  SELA_1 (  SA1B  ,  OB[9]  ,  SA2B  ,  OB[8]  ,  SA4B  ,  OB[7]  ,  AU[1]  ,   { VDD,VSS}    );
BSEL3 #( .circuit( "async" ) )  SELA_0 (  SA1B  ,  OB[8]  ,  SA2B  ,  OB[7]  ,  SA4B  ,  OB[6]  ,  AU[0]  ,   { VDD,VSS}    );
DG_EXOR1_2X1 #( .circuit( "async" ) )  XA_16 (  AU[16]  ,  NAB  ,  AR[16]  ,   { VDD,VSS}    );
DG_EXOR1_2X1 #( .circuit( "async" ) )  XA_15 (  AU[15]  ,  NAB  ,  AR[15]  ,   { VDD,VSS}    );
DG_EXOR1_2X1 #( .circuit( "async" ) )  XA_14 (  AU[14]  ,  NAB  ,  AR[14]  ,   { VDD,VSS}    );
DG_EXOR1_2X1 #( .circuit( "async" ) )  XA_13 (  AU[13]  ,  NAB  ,  AR[13]  ,   { VDD,VSS}    );
DG_EXOR1_2X1 #( .circuit( "async" ) )  XA_12 (  AU[12]  ,  NAB  ,  AR[12]  ,   { VDD,VSS}    );
DG_EXOR1_2X1 #( .circuit( "async" ) )  XA_11 (  AU[11]  ,  NAB  ,  AR[11]  ,   { VDD,VSS}    );
DG_EXOR1_2X1 #( .circuit( "async" ) )  XA_10 (  AU[10]  ,  NAB  ,  AR[10]  ,   { VDD,VSS}    );
DG_EXOR1_2X1 #( .circuit( "async" ) )  XA_9 (  AU[9]  ,  NAB  ,  AR[9]  ,   { VDD,VSS}    );
DG_EXOR1_2X1 #( .circuit( "async" ) )  XA_8 (  AU[8]  ,  NAB  ,  AR[8]  ,   { VDD,VSS}    );
DG_EXOR1_2X1 #( .circuit( "async" ) )  XA_7 (  AU[7]  ,  NAB  ,  AR[7]  ,   { VDD,VSS}    );
DG_EXOR1_2X1 #( .circuit( "async" ) )  XA_6 (  AU[6]  ,  NAB  ,  AR[6]  ,   { VDD,VSS}    );
DG_EXOR1_2X1 #( .circuit( "async" ) )  XA_5 (  AU[5]  ,  NAB  ,  AR[5]  ,   { VDD,VSS}    );
DG_EXOR1_2X1 #( .circuit( "async" ) )  XA_4 (  AU[4]  ,  NAB  ,  AR[4]  ,   { VDD,VSS}    );
DG_EXOR1_2X1 #( .circuit( "async" ) )  XA_3 (  AU[3]  ,  NAB  ,  AR[3]  ,   { VDD,VSS}    );
DG_EXOR1_2X1 #( .circuit( "async" ) )  XA_2 (  AU[2]  ,  NAB  ,  AR[2]  ,   { VDD,VSS}    );
DG_EXOR1_2X1 #( .circuit( "async" ) )  XA_1 (  AU[1]  ,  NAB  ,  AR[1]  ,   { VDD,VSS}    );
DG_EXOR1_2X1 #( .circuit( "async" ) )  XA_0 (  AU[0]  ,  NAB  ,  AR[0]  ,   { VDD,VSS}    );
BSEL2 #( .circuit( "async" ) )  SELB_15 (  SB1B  ,  Z  ,  SB2B  ,  OB[22]  ,  BU[15]  ,   { VDD,VSS}    );
BSEL2 #( .circuit( "async" ) )  SELB_14 (  SB1B  ,  OB[22]  ,  SB2B  ,  OB[21]  ,  BU[14]  ,   { VDD,VSS}    );
BSEL2 #( .circuit( "async" ) )  SELB_13 (  SB1B  ,  OB[21]  ,  SB2B  ,  OB[20]  ,  BU[13]  ,   { VDD,VSS}    );
BSEL2 #( .circuit( "async" ) )  SELB_12 (  SB1B  ,  OB[20]  ,  SB2B  ,  OB[19]  ,  BU[12]  ,   { VDD,VSS}    );
BSEL2 #( .circuit( "async" ) )  SELB_11 (  SB1B  ,  OB[19]  ,  SB2B  ,  OB[18]  ,  BU[11]  ,   { VDD,VSS}    );
BSEL2 #( .circuit( "async" ) )  SELB_10 (  SB1B  ,  OB[18]  ,  SB2B  ,  OB[17]  ,  BU[10]  ,   { VDD,VSS}    );
BSEL2 #( .circuit( "async" ) )  SELB_9 (  SB1B  ,  OB[17]  ,  SB2B  ,  OB[16]  ,  BU[9]  ,   { VDD,VSS}    );
BSEL2 #( .circuit( "async" ) )  SELB_8 (  SB1B  ,  OB[16]  ,  SB2B  ,  OB[15]  ,  BU[8]  ,   { VDD,VSS}    );
BSEL2 #( .circuit( "async" ) )  SELB_7 (  SB1B  ,  OB[15]  ,  SB2B  ,  OB[14]  ,  BU[7]  ,   { VDD,VSS}    );
BSEL2 #( .circuit( "async" ) )  SELB_6 (  SB1B  ,  OB[14]  ,  SB2B  ,  OB[13]  ,  BU[6]  ,   { VDD,VSS}    );
BSEL2 #( .circuit( "async" ) )  SELB_5 (  SB1B  ,  OB[13]  ,  SB2B  ,  OB[12]  ,  BU[5]  ,   { VDD,VSS}    );
BSEL2 #( .circuit( "async" ) )  SELB_4 (  SB1B  ,  OB[12]  ,  SB2B  ,  OB[11]  ,  BU[4]  ,   { VDD,VSS}    );
BSEL2 #( .circuit( "async" ) )  SELB_3 (  SB1B  ,  OB[11]  ,  SB2B  ,  OB[10]  ,  BU[3]  ,   { VDD,VSS}    );
BSEL2 #( .circuit( "async" ) )  SELB_2 (  SB1B  ,  OB[10]  ,  SB2B  ,  OB[9]  ,  BU[2]  ,   { VDD,VSS}    );
BSEL2 #( .circuit( "async" ) )  SELB_1 (  SB1B  ,  OB[9]  ,  SB2B  ,  OB[8]  ,  BU[1]  ,   { VDD,VSS}    );
BSEL2 #( .circuit( "async" ) )  SELB_0 (  SB1B  ,  OB[8]  ,  SB2B  ,  OB[7]  ,  BU[0]  ,   { VDD,VSS}    );
DG_EXOR1_2X1 #( .circuit( "async" ) )  XB_15 (  BU[15]  ,  NBB  ,  BR[15]  ,   { VDD,VSS}    );
DG_EXOR1_2X1 #( .circuit( "async" ) )  XB_14 (  BU[14]  ,  NBB  ,  BR[14]  ,   { VDD,VSS}    );
DG_EXOR1_2X1 #( .circuit( "async" ) )  XB_13 (  BU[13]  ,  NBB  ,  BR[13]  ,   { VDD,VSS}    );
DG_EXOR1_2X1 #( .circuit( "async" ) )  XB_12 (  BU[12]  ,  NBB  ,  BR[12]  ,   { VDD,VSS}    );
DG_EXOR1_2X1 #( .circuit( "async" ) )  XB_11 (  BU[11]  ,  NBB  ,  BR[11]  ,   { VDD,VSS}    );
DG_EXOR1_2X1 #( .circuit( "async" ) )  XB_10 (  BU[10]  ,  NBB  ,  BR[10]  ,   { VDD,VSS}    );
DG_EXOR1_2X1 #( .circuit( "async" ) )  XB_9 (  BU[9]  ,  NBB  ,  BR[9]  ,   { VDD,VSS}    );
DG_EXOR1_2X1 #( .circuit( "async" ) )  XB_8 (  BU[8]  ,  NBB  ,  BR[8]  ,   { VDD,VSS}    );
DG_EXOR1_2X1 #( .circuit( "async" ) )  XB_7 (  BU[7]  ,  NBB  ,  BR[7]  ,   { VDD,VSS}    );
DG_EXOR1_2X1 #( .circuit( "async" ) )  XB_6 (  BU[6]  ,  NBB  ,  BR[6]  ,   { VDD,VSS}    );
DG_EXOR1_2X1 #( .circuit( "async" ) )  XB_5 (  BU[5]  ,  NBB  ,  BR[5]  ,   { VDD,VSS}    );
DG_EXOR1_2X1 #( .circuit( "async" ) )  XB_4 (  BU[4]  ,  NBB  ,  BR[4]  ,   { VDD,VSS}    );
DG_EXOR1_2X1 #( .circuit( "async" ) )  XB_3 (  BU[3]  ,  NBB  ,  BR[3]  ,   { VDD,VSS}    );
DG_EXOR1_2X1 #( .circuit( "async" ) )  XB_2 (  BU[2]  ,  NBB  ,  BR[2]  ,   { VDD,VSS}    );
DG_EXOR1_2X1 #( .circuit( "async" ) )  XB_1 (  BU[1]  ,  NBB  ,  BR[1]  ,   { VDD,VSS}    );
DG_EXOR1_2X1 #( .circuit( "async" ) )  XB_0 (  BU[0]  ,  NBB  ,  BR[0]  ,   { VDD,VSS}    );
DG_NAND2_2X1 #( .circuit( "async" ) )  Q1_5 (  S1B  ,  MB[22]  ,  QA[5]  ,   { VDD,VSS}    );
DG_NAND2_2X1 #( .circuit( "async" ) )  Q1_4 (  S1B  ,  MB[21]  ,  QA[4]  ,   { VDD,VSS}    );
DG_NAND2_2X1 #( .circuit( "async" ) )  Q1_3 (  S1B  ,  MB[20]  ,  QA[3]  ,   { VDD,VSS}    );
DG_NAND2_2X1 #( .circuit( "async" ) )  Q1_2 (  S1B  ,  MB[19]  ,  QA[2]  ,   { VDD,VSS}    );
DG_NAND2_2X1 #( .circuit( "async" ) )  Q1_1 (  S1B  ,  MB[18]  ,  QA[1]  ,   { VDD,VSS}    );
DG_NAND2_2X1 #( .circuit( "async" ) )  Q1_0 (  S1B  ,  MB[17]  ,  QA[0]  ,   { VDD,VSS}    );
BSELN2 #( .circuit( "async" ) )  Q2_8 (  S4B  ,  Z  ,  S8B  ,  MB[22]  ,  QB[8]  ,   { VDD,VSS}    );
BSELN2 #( .circuit( "async" ) )  Q2_7 (  S4B  ,  MB[22]  ,  S8B  ,  MB[21]  ,  QB[7]  ,   { VDD,VSS}    );
BSELN2 #( .circuit( "async" ) )  Q2_6 (  S4B  ,  MB[21]  ,  S8B  ,  MB[20]  ,  QB[6]  ,   { VDD,VSS}    );
BSELN2 #( .circuit( "async" ) )  Q2_5 (  S4B  ,  MB[20]  ,  S8B  ,  MB[19]  ,  QB[5]  ,   { VDD,VSS}    );
BSELN2 #( .circuit( "async" ) )  Q2_4 (  S4B  ,  MB[19]  ,  S8B  ,  MB[18]  ,  QB[4]  ,   { VDD,VSS}    );
BSELN2 #( .circuit( "async" ) )  Q2_3 (  S4B  ,  MB[18]  ,  S8B  ,  MB[17]  ,  QB[3]  ,   { VDD,VSS}    );
BSELN2 #( .circuit( "async" ) )  Q2_2 (  S4B  ,  MB[17]  ,  S8B  ,  MB[16]  ,  QB[2]  ,   { VDD,VSS}    );
BSELN2 #( .circuit( "async" ) )  Q2_1 (  S4B  ,  MB[16]  ,  S8B  ,  MB[15]  ,  QB[1]  ,   { VDD,VSS}    );
BSELN2 #( .circuit( "async" ) )  Q2_0 (  S4B  ,  MB[15]  ,  S8B  ,  MB[14]  ,  QB[0]  ,   { VDD,VSS}    );
BSELN2 #( .circuit( "async" ) )  Q3_10 (  S16B  ,  Z  ,  S32B  ,  MB[22]  ,  QC[10]  ,   { VDD,VSS}    );
BSELN2 #( .circuit( "async" ) )  Q3_9 (  S16B  ,  MB[22]  ,  S32B  ,  MB[21]  ,  QC[9]  ,   { VDD,VSS}    );
BSELN2 #( .circuit( "async" ) )  Q3_8 (  S16B  ,  MB[21]  ,  S32B  ,  MB[20]  ,  QC[8]  ,   { VDD,VSS}    );
BSELN2 #( .circuit( "async" ) )  Q3_7 (  S16B  ,  MB[20]  ,  S32B  ,  MB[19]  ,  QC[7]  ,   { VDD,VSS}    );
BSELN2 #( .circuit( "async" ) )  Q3_6 (  S16B  ,  MB[19]  ,  S32B  ,  MB[18]  ,  QC[6]  ,   { VDD,VSS}    );
BSELN2 #( .circuit( "async" ) )  Q3_5 (  S16B  ,  MB[18]  ,  S32B  ,  MB[17]  ,  QC[5]  ,   { VDD,VSS}    );
BSELN2 #( .circuit( "async" ) )  Q3_4 (  S16B  ,  MB[17]  ,  S32B  ,  MB[16]  ,  QC[4]  ,   { VDD,VSS}    );
BSELN2 #( .circuit( "async" ) )  Q3_3 (  S16B  ,  MB[16]  ,  S32B  ,  MB[15]  ,  QC[3]  ,   { VDD,VSS}    );
BSELN2 #( .circuit( "async" ) )  Q3_2 (  S16B  ,  MB[15]  ,  S32B  ,  MB[14]  ,  QC[2]  ,   { VDD,VSS}    );
BSELN2 #( .circuit( "async" ) )  Q3_1 (  S16B  ,  MB[14]  ,  S32B  ,  MB[13]  ,  QC[1]  ,   { VDD,VSS}    );
BSELN2 #( .circuit( "async" ) )  Q3_0 (  S16B  ,  MB[13]  ,  S32B  ,  MB[12]  ,  QC[0]  ,   { VDD,VSS}    );
CSA24_A3 #( .circuit( "async" ) )  CSA_A (   { Z,M[22],M[21],M[20],M[19],M[18],M[17],M[16],M[15],M[14],M[13],M[12],M[11],M[10],M[9],M[8],M[7],M[6],M[5],M[4],M[3],M[2],M[1],M[0]}    ,   { Z,Z,Z,Z,Z,Z,NAN,AR[16],AR[15],AR[14],AR[13],AR[12],AR[11],AR[10],AR[9],AR[8],AR[7],AR[6],AR[5],AR[4],AR[3],AR[2],AR[1],AR[0]}    ,  CA[24:0]   ,   { Z,Z,Z,Z,Z,Z,Z,NBN,BR[15],BR[14],BR[13],BR[12],BR[11],BR[10],BR[9],BR[8],BR[7],BR[6],BR[5],BR[4],BR[3],BR[2],BR[1],BR[0]}    ,  SA[24:0]   ,   { VDD,VSS}    );
CSA16_A3 #( .circuit( "async" ) )  CSA_B (   { O,O,O,O,Z,O,Z,O,O,O,QA[5],QA[4],QA[3],QA[2],QA[1],QA[0]}    ,   { Z,Z,Z,Z,Z,Z,Z,QB[8],QB[7],QB[6],QB[5],QB[4],QB[3],QB[2],QB[1],QB[0]}    ,   { Z,Z,Z,Z,Z,QC[10],QC[9],QC[8],QC[7],QC[6],QC[5],QC[4],QC[3],QC[2],QC[1],QC[0]}    ,  SB[16:0]   ,  CB[16:0]   ,   { VDD,VSS}    );
CSA24_A3 #( .circuit( "async" ) )  CSA_C (  SA[23:0]   ,   { CA[23],CA[22],CA[21],CA[20],CA[19],CA[18],CA[17],CA[16],CA[15],CA[14],CA[13],CA[12],CA[11],CA[10],CA[9],CA[8],CA[7],CA[6],CA[5],CA[4],CA[3],CA[2],CA[1],NAB}    ,  CC[24:0]   ,   { O,O,O,O,O,O,Z,Z,SB[15],SB[14],SB[13],SB[12],SB[11],SB[10],SB[9],SB[8],SB[7],SB[6],SB[5],SB[4],SB[3],SB[2],SB[1],SB[0]}    ,  SC[24:0]   ,   { VDD,VSS}    );
CSA24_A3 #( .circuit( "async" ) )  CSA_D (  SC[23:0]   ,   { CC[23],CC[22],CC[21],CC[20],CC[19],CC[18],CC[17],CC[16],CC[15],CC[14],CC[13],CC[12],CC[11],CC[10],CC[9],CC[8],CC[7],CC[6],CC[5],CC[4],CC[3],CC[2],CC[1],NBB}    ,  CD[24:0]   ,   { Z,Z,Z,Z,Z,Z,Z,CB[16],CB[15],CB[14],CB[13],CB[12],CB[11],CB[10],CB[9],CB[8],CB[7],CB[6],CB[5],CB[4],CB[3],CB[2],CB[1],O}    ,  SD[24:0]   ,   { VDD,VSS}    );
CLA24 #( .circuit( "async" ) )  CPA (  SD[23:0]   ,   { CD[23],CD[22],CD[21],CD[20],CD[19],CD[18],CD[17],CD[16],CD[15],CD[14],CD[13],CD[12],CD[11],CD[10],CD[9],CD[8],CD[7],CD[6],CD[5],CD[4],CD[3],CD[2],CD[1],O}    ,  O  ,  CO  ,  G  ,  P  ,   { SX,S[22],S[21],S[20],S[19],S[18],S[17],S[16],S[15],S[14],S[13],S[12],S[11],S[10],S[9],S[8],S[7],S[6],S[5],S[4],S[3],S[2],S[1],S[0]}    ,   { VDD,VSS}    );
endmodule