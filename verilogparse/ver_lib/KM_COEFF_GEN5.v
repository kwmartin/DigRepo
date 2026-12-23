`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sch/KM_COEFF_GEN5.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sym/KM_COEFF_GEN5.sym

module KM_COEFF_GEN5
#(
  parameter spiceprefix = X,
  parameter circuit = "subcirc"
)
(
  input wire [19:0] COEF,
  input wire UPD,
  input wire INIT,
  input wire CLK,
  output wire [15:0][23:0] D,
  input wire VDD,VSS
);
wire [3:0] CLKB ;
wire [23:0] S3 ;
wire P11 ;
wire P13 ;
wire P15 ;
wire CO11 ;
wire CO13 ;
wire CO15 ;
wire [23:0] S11 ;
wire [23:0] N1 ;
wire G3 ;
wire G5 ;
wire G7 ;
wire G9 ;
wire P3 ;
wire P5 ;
wire P7 ;
wire P9 ;
wire [23:0] S5 ;
wire [23:0] S15 ;
wire [23:0] S13 ;
wire [23:0] S9 ;
wire [23:0] S7 ;
wire H ;
wire Z ;
wire UPD_CLK ;
wire UPDN ;
wire CO3 ;
wire CO5 ;
wire CO7 ;
wire CO9 ;
wire G11 ;
wire G13 ;
wire G15 ;

DG_TILO #( .circuit( "async" ) )  TILO_Z (  Z  ,   { VDD,VSS}    );
DG_TIHI #( .circuit( "async" ) )  TIHI_H (  H  ,   { VDD,VSS}    );
DG_TILO #( .circuit( "async" ) )  TILO_23 (  D[0][23]  ,   { VDD,VSS}    );
DG_TILO #( .circuit( "async" ) )  TILO_22 (  D[0][22]  ,   { VDD,VSS}    );
DG_TILO #( .circuit( "async" ) )  TILO_21 (  D[0][21]  ,   { VDD,VSS}    );
DG_TILO #( .circuit( "async" ) )  TILO_20 (  D[0][20]  ,   { VDD,VSS}    );
DG_TILO #( .circuit( "async" ) )  TILO_19 (  D[0][19]  ,   { VDD,VSS}    );
DG_TILO #( .circuit( "async" ) )  TILO_18 (  D[0][18]  ,   { VDD,VSS}    );
DG_TILO #( .circuit( "async" ) )  TILO_17 (  D[0][17]  ,   { VDD,VSS}    );
DG_TILO #( .circuit( "async" ) )  TILO_16 (  D[0][16]  ,   { VDD,VSS}    );
DG_TILO #( .circuit( "async" ) )  TILO_15 (  D[0][15]  ,   { VDD,VSS}    );
DG_TILO #( .circuit( "async" ) )  TILO_14 (  D[0][14]  ,   { VDD,VSS}    );
DG_TILO #( .circuit( "async" ) )  TILO_13 (  D[0][13]  ,   { VDD,VSS}    );
DG_TILO #( .circuit( "async" ) )  TILO_12 (  D[0][12]  ,   { VDD,VSS}    );
DG_TILO #( .circuit( "async" ) )  TILO_11 (  D[0][11]  ,   { VDD,VSS}    );
DG_TILO #( .circuit( "async" ) )  TILO_10 (  D[0][10]  ,   { VDD,VSS}    );
DG_TILO #( .circuit( "async" ) )  TILO_9 (  D[0][9]  ,   { VDD,VSS}    );
DG_TILO #( .circuit( "async" ) )  TILO_8 (  D[0][8]  ,   { VDD,VSS}    );
DG_TILO #( .circuit( "async" ) )  TILO_7 (  D[0][7]  ,   { VDD,VSS}    );
DG_TILO #( .circuit( "async" ) )  TILO_6 (  D[0][6]  ,   { VDD,VSS}    );
DG_TILO #( .circuit( "async" ) )  TILO_5 (  D[0][5]  ,   { VDD,VSS}    );
DG_TILO #( .circuit( "async" ) )  TILO_4 (  D[0][4]  ,   { VDD,VSS}    );
DG_TILO #( .circuit( "async" ) )  TILO_3 (  D[0][3]  ,   { VDD,VSS}    );
DG_TILO #( .circuit( "async" ) )  TILO_2 (  D[0][2]  ,   { VDD,VSS}    );
DG_TILO #( .circuit( "async" ) )  TILO_1 (  D[0][1]  ,   { VDD,VSS}    );
DG_TILO #( .circuit( "async" ) )  TILO_0 (  D[0][0]  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INV_23 (  COEF[19]  ,  N1[23]  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INV_22 (  COEF[19]  ,  N1[22]  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INV_21 (  COEF[19]  ,  N1[21]  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INV_20 (  COEF[19]  ,  N1[20]  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INV_19 (  COEF[19]  ,  N1[19]  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INV_18 (  COEF[18]  ,  N1[18]  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INV_17 (  COEF[17]  ,  N1[17]  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INV_16 (  COEF[16]  ,  N1[16]  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INV_15 (  COEF[15]  ,  N1[15]  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INV_14 (  COEF[14]  ,  N1[14]  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INV_13 (  COEF[13]  ,  N1[13]  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INV_12 (  COEF[12]  ,  N1[12]  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INV_11 (  COEF[11]  ,  N1[11]  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INV_10 (  COEF[10]  ,  N1[10]  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INV_9 (  COEF[9]  ,  N1[9]  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INV_8 (  COEF[8]  ,  N1[8]  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INV_7 (  COEF[7]  ,  N1[7]  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INV_6 (  COEF[6]  ,  N1[6]  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INV_5 (  COEF[5]  ,  N1[5]  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INV_4 (  COEF[4]  ,  N1[4]  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INV_3 (  COEF[3]  ,  N1[3]  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INV_2 (  COEF[2]  ,  N1[2]  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INV_1 (  COEF[1]  ,  N1[1]  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INV_0 (  COEF[0]  ,  N1[0]  ,   { VDD,VSS}    );
CLA24 #( .circuit( "async" ) )  A3 (   { COEF[19],COEF[19],COEF[19],COEF[19],COEF[18],COEF[17],COEF[16],COEF[15],COEF[14],COEF[13],COEF[12],COEF[11],COEF[10],COEF[9],COEF[8],COEF[7],COEF[6],COEF[5],COEF[4],COEF[3],COEF[2],COEF[1],COEF[0],Z}    ,   { COEF[19],COEF[19],COEF[19],COEF[19],COEF[19],COEF[18],COEF[17],COEF[16],COEF[15],COEF[14],COEF[13],COEF[12],COEF[11],COEF[10],COEF[9],COEF[8],COEF[7],COEF[6],COEF[5],COEF[4],COEF[3],COEF[2],COEF[1],COEF[0]}    ,  Z  ,  CO3  ,  G3  ,  P3  ,  S3[23:0]   ,   { VDD,VSS}    );
CLA24 #( .circuit( "async" ) )  A5 (   { COEF[19],COEF[19],COEF[19],COEF[18],COEF[17],COEF[16],COEF[15],COEF[14],COEF[13],COEF[12],COEF[11],COEF[10],COEF[9],COEF[8],COEF[7],COEF[6],COEF[5],COEF[4],COEF[3],COEF[2],COEF[1],COEF[0],Z,Z}    ,   { COEF[19],COEF[19],COEF[19],COEF[19],COEF[19],COEF[18],COEF[17],COEF[16],COEF[15],COEF[14],COEF[13],COEF[12],COEF[11],COEF[10],COEF[9],COEF[8],COEF[7],COEF[6],COEF[5],COEF[4],COEF[3],COEF[2],COEF[1],COEF[0]}    ,  Z  ,  CO5  ,  G5  ,  P5  ,  S5[23:0]   ,   { VDD,VSS}    );
CLA24 #( .circuit( "async" ) )  A7 (   { COEF[19],COEF[19],COEF[18],COEF[17],COEF[16],COEF[15],COEF[14],COEF[13],COEF[12],COEF[11],COEF[10],COEF[9],COEF[8],COEF[7],COEF[6],COEF[5],COEF[4],COEF[3],COEF[2],COEF[1],COEF[0],Z,Z,Z}    ,  N1[23:0]   ,  H  ,  CO7  ,  G7  ,  P7  ,  S7[23:0]   ,   { VDD,VSS}    );
CLA24 #( .circuit( "async" ) )  A9 (   { COEF[19],COEF[19],COEF[18],COEF[17],COEF[16],COEF[15],COEF[14],COEF[13],COEF[12],COEF[11],COEF[10],COEF[9],COEF[8],COEF[7],COEF[6],COEF[5],COEF[4],COEF[3],COEF[2],COEF[1],COEF[0],Z,Z,Z}    ,   { COEF[19],COEF[19],COEF[19],COEF[19],COEF[19],COEF[18],COEF[17],COEF[16],COEF[15],COEF[14],COEF[13],COEF[12],COEF[11],COEF[10],COEF[9],COEF[8],COEF[7],COEF[6],COEF[5],COEF[4],COEF[3],COEF[2],COEF[1],COEF[0]}    ,  Z  ,  CO9  ,  G9  ,  P9  ,  S9[23:0]   ,   { VDD,VSS}    );
CLA24 #( .circuit( "async" ) )  A15 (   { COEF[19],COEF[18],COEF[17],COEF[16],COEF[15],COEF[14],COEF[13],COEF[12],COEF[11],COEF[10],COEF[9],COEF[8],COEF[7],COEF[6],COEF[5],COEF[4],COEF[3],COEF[2],COEF[1],COEF[0],Z,Z,Z,Z}    ,  N1[23:0]   ,  H  ,  CO15  ,  G15  ,  P15  ,  S15[23:0]   ,   { VDD,VSS}    );
CLA24 #( .circuit( "async" ) )  A11 (   { COEF[19],COEF[19],COEF[18],COEF[17],COEF[16],COEF[15],COEF[14],COEF[13],COEF[12],COEF[11],COEF[10],COEF[9],COEF[8],COEF[7],COEF[6],COEF[5],COEF[4],COEF[3],COEF[2],COEF[1],COEF[0],Z,Z,Z}    ,  S3[23:0]   ,  Z  ,  CO11  ,  G11  ,  P11  ,  S11[23:0]   ,   { VDD,VSS}    );
CLA24 #( .circuit( "async" ) )  A13 (   { S3[21],S3[20],S3[19],S3[18],S3[17],S3[16],S3[15],S3[14],S3[13],S3[12],S3[11],S3[10],S3[9],S3[8],S3[7],S3[6],S3[5],S3[4],S3[3],S3[2],S3[1],S3[0],Z,Z}    ,   { COEF[19],COEF[19],COEF[19],COEF[19],COEF[19],COEF[18],COEF[17],COEF[16],COEF[15],COEF[14],COEF[13],COEF[12],COEF[11],COEF[10],COEF[9],COEF[8],COEF[7],COEF[6],COEF[5],COEF[4],COEF[3],COEF[2],COEF[1],COEF[0]}    ,  Z  ,  CO13  ,  G13  ,  P13  ,  S13[23:0]   ,   { VDD,VSS}    );
DG_JKER_4X2  X2 (  UPD  ,  UPD_CLK  ,  INIT  ,  CLK  ,  UPD_CLK  ,  UPDN  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  BUFC_3 (  UPD_CLK  ,  CLKB[3]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  BUFC_2 (  UPD_CLK  ,  CLKB[2]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  BUFC_1 (  UPD_CLK  ,  CLKB[1]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  BUFC_0 (  UPD_CLK  ,  CLKB[0]  ,   { VDD,VSS}    );
KM_RGE24 #( .circuit( "sync" ) )  R1 (   { COEF[19],COEF[19],COEF[19],COEF[19],COEF[19],COEF[18],COEF[17],COEF[16],COEF[15],COEF[14],COEF[13],COEF[12],COEF[11],COEF[10],COEF[9],COEF[8],COEF[7],COEF[6],COEF[5],COEF[4],COEF[3],COEF[2],COEF[1],COEF[0]}    ,  INIT  ,  CLKB[0]  ,   { D[1][23],D[1][22],D[1][21],D[1][20],D[1][19],D[1][18],D[1][17],D[1][16],D[1][15],D[1][14],D[1][13],D[1][12],D[1][11],D[1][10],D[1][9],D[1][8],D[1][7],D[1][6],D[1][5],D[1][4],D[1][3],D[1][2],D[1][1],D[1][0]}    ,   { VDD,VSS}    );
KM_RGE24 #( .circuit( "sync" ) )  R2 (   { COEF[19],COEF[19],COEF[19],COEF[19],COEF[18],COEF[17],COEF[16],COEF[15],COEF[14],COEF[13],COEF[12],COEF[11],COEF[10],COEF[9],COEF[8],COEF[7],COEF[6],COEF[5],COEF[4],COEF[3],COEF[2],COEF[1],COEF[0],Z}    ,  INIT  ,  CLKB[0]  ,   { D[2][23],D[2][22],D[2][21],D[2][20],D[2][19],D[2][18],D[2][17],D[2][16],D[2][15],D[2][14],D[2][13],D[2][12],D[2][11],D[2][10],D[2][9],D[2][8],D[2][7],D[2][6],D[2][5],D[2][4],D[2][3],D[2][2],D[2][1],D[2][0]}    ,   { VDD,VSS}    );
KM_RGE24 #( .circuit( "sync" ) )  R3 (  S3[23:0]   ,  INIT  ,  CLKB[0]  ,   { D[3][23],D[3][22],D[3][21],D[3][20],D[3][19],D[3][18],D[3][17],D[3][16],D[3][15],D[3][14],D[3][13],D[3][12],D[3][11],D[3][10],D[3][9],D[3][8],D[3][7],D[3][6],D[3][5],D[3][4],D[3][3],D[3][2],D[3][1],D[3][0]}    ,   { VDD,VSS}    );
KM_RGE24 #( .circuit( "sync" ) )  R4 (   { COEF[19],COEF[19],COEF[19],COEF[18],COEF[17],COEF[16],COEF[15],COEF[14],COEF[13],COEF[12],COEF[11],COEF[10],COEF[9],COEF[8],COEF[7],COEF[6],COEF[5],COEF[4],COEF[3],COEF[2],COEF[1],COEF[0],Z,Z}    ,  INIT  ,  CLKB[0]  ,   { D[4][23],D[4][22],D[4][21],D[4][20],D[4][19],D[4][18],D[4][17],D[4][16],D[4][15],D[4][14],D[4][13],D[4][12],D[4][11],D[4][10],D[4][9],D[4][8],D[4][7],D[4][6],D[4][5],D[4][4],D[4][3],D[4][2],D[4][1],D[4][0]}    ,   { VDD,VSS}    );
KM_RGE24 #( .circuit( "sync" ) )  R5 (  S5[23:0]   ,  INIT  ,  CLKB[1]  ,   { D[5][23],D[5][22],D[5][21],D[5][20],D[5][19],D[5][18],D[5][17],D[5][16],D[5][15],D[5][14],D[5][13],D[5][12],D[5][11],D[5][10],D[5][9],D[5][8],D[5][7],D[5][6],D[5][5],D[5][4],D[5][3],D[5][2],D[5][1],D[5][0]}    ,   { VDD,VSS}    );
KM_RGE24 #( .circuit( "sync" ) )  R6 (   { S3[22],S3[21],S3[20],S3[19],S3[18],S3[17],S3[16],S3[15],S3[14],S3[13],S3[12],S3[11],S3[10],S3[9],S3[8],S3[7],S3[6],S3[5],S3[4],S3[3],S3[2],S3[1],S3[0],Z}    ,  INIT  ,  CLKB[1]  ,   { D[6][23],D[6][22],D[6][21],D[6][20],D[6][19],D[6][18],D[6][17],D[6][16],D[6][15],D[6][14],D[6][13],D[6][12],D[6][11],D[6][10],D[6][9],D[6][8],D[6][7],D[6][6],D[6][5],D[6][4],D[6][3],D[6][2],D[6][1],D[6][0]}    ,   { VDD,VSS}    );
KM_RGE24 #( .circuit( "sync" ) )  R7 (  S7[23:0]   ,  INIT  ,  CLKB[1]  ,   { D[7][23],D[7][22],D[7][21],D[7][20],D[7][19],D[7][18],D[7][17],D[7][16],D[7][15],D[7][14],D[7][13],D[7][12],D[7][11],D[7][10],D[7][9],D[7][8],D[7][7],D[7][6],D[7][5],D[7][4],D[7][3],D[7][2],D[7][1],D[7][0]}    ,   { VDD,VSS}    );
KM_RGE24 #( .circuit( "sync" ) )  R8 (   { COEF[19],COEF[19],COEF[18],COEF[17],COEF[16],COEF[15],COEF[14],COEF[13],COEF[12],COEF[11],COEF[10],COEF[9],COEF[8],COEF[7],COEF[6],COEF[5],COEF[4],COEF[3],COEF[2],COEF[1],COEF[0],Z,Z,Z}    ,  INIT  ,  CLKB[1]  ,   { D[8][23],D[8][22],D[8][21],D[8][20],D[8][19],D[8][18],D[8][17],D[8][16],D[8][15],D[8][14],D[8][13],D[8][12],D[8][11],D[8][10],D[8][9],D[8][8],D[8][7],D[8][6],D[8][5],D[8][4],D[8][3],D[8][2],D[8][1],D[8][0]}    ,   { VDD,VSS}    );
KM_RGE24 #( .circuit( "sync" ) )  R9 (  S9[23:0]   ,  INIT  ,  CLKB[2]  ,   { D[9][23],D[9][22],D[9][21],D[9][20],D[9][19],D[9][18],D[9][17],D[9][16],D[9][15],D[9][14],D[9][13],D[9][12],D[9][11],D[9][10],D[9][9],D[9][8],D[9][7],D[9][6],D[9][5],D[9][4],D[9][3],D[9][2],D[9][1],D[9][0]}    ,   { VDD,VSS}    );
KM_RGE24 #( .circuit( "sync" ) )  R10 (   { S5[22],S5[21],S5[20],S5[19],S5[18],S5[17],S5[16],S5[15],S5[14],S5[13],S5[12],S5[11],S5[10],S5[9],S5[8],S5[7],S5[6],S5[5],S5[4],S5[3],S5[2],S5[1],S5[0],Z}    ,  INIT  ,  CLKB[2]  ,   { D[10][23],D[10][22],D[10][21],D[10][20],D[10][19],D[10][18],D[10][17],D[10][16],D[10][15],D[10][14],D[10][13],D[10][12],D[10][11],D[10][10],D[10][9],D[10][8],D[10][7],D[10][6],D[10][5],D[10][4],D[10][3],D[10][2],D[10][1],D[10][0]}    ,   { VDD,VSS}    );
KM_RGE24 #( .circuit( "sync" ) )  R11 (  S11[23:0]   ,  INIT  ,  CLKB[2]  ,   { D[11][23],D[11][22],D[11][21],D[11][20],D[11][19],D[11][18],D[11][17],D[11][16],D[11][15],D[11][14],D[11][13],D[11][12],D[11][11],D[11][10],D[11][9],D[11][8],D[11][7],D[11][6],D[11][5],D[11][4],D[11][3],D[11][2],D[11][1],D[11][0]}    ,   { VDD,VSS}    );
KM_RGE24 #( .circuit( "sync" ) )  R12 (   { S3[21],S3[20],S3[19],S3[18],S3[17],S3[16],S3[15],S3[14],S3[13],S3[12],S3[11],S3[10],S3[9],S3[8],S3[7],S3[6],S3[5],S3[4],S3[3],S3[2],S3[1],S3[0],Z,Z}    ,  INIT  ,  CLKB[2]  ,   { D[12][23],D[12][22],D[12][21],D[12][20],D[12][19],D[12][18],D[12][17],D[12][16],D[12][15],D[12][14],D[12][13],D[12][12],D[12][11],D[12][10],D[12][9],D[12][8],D[12][7],D[12][6],D[12][5],D[12][4],D[12][3],D[12][2],D[12][1],D[12][0]}    ,   { VDD,VSS}    );
KM_RGE24 #( .circuit( "sync" ) )  R13 (  S13[23:0]   ,  INIT  ,  CLKB[3]  ,   { D[13][23],D[13][22],D[13][21],D[13][20],D[13][19],D[13][18],D[13][17],D[13][16],D[13][15],D[13][14],D[13][13],D[13][12],D[13][11],D[13][10],D[13][9],D[13][8],D[13][7],D[13][6],D[13][5],D[13][4],D[13][3],D[13][2],D[13][1],D[13][0]}    ,   { VDD,VSS}    );
KM_RGE24 #( .circuit( "sync" ) )  R14 (   { S7[22],S7[21],S7[20],S7[19],S7[18],S7[17],S7[16],S7[15],S7[14],S7[13],S7[12],S7[11],S7[10],S7[9],S7[8],S7[7],S7[6],S7[5],S7[4],S7[3],S7[2],S7[1],S7[0],Z}    ,  INIT  ,  CLKB[3]  ,   { D[14][23],D[14][22],D[14][21],D[14][20],D[14][19],D[14][18],D[14][17],D[14][16],D[14][15],D[14][14],D[14][13],D[14][12],D[14][11],D[14][10],D[14][9],D[14][8],D[14][7],D[14][6],D[14][5],D[14][4],D[14][3],D[14][2],D[14][1],D[14][0]}    ,   { VDD,VSS}    );
KM_RGE24 #( .circuit( "sync" ) )  R15 (  S15[23:0]   ,  INIT  ,  CLKB[3]  ,   { D[15][23],D[15][22],D[15][21],D[15][20],D[15][19],D[15][18],D[15][17],D[15][16],D[15][15],D[15][14],D[15][13],D[15][12],D[15][11],D[15][10],D[15][9],D[15][8],D[15][7],D[15][6],D[15][5],D[15][4],D[15][3],D[15][2],D[15][1],D[15][0]}    ,   { VDD,VSS}    );
endmodule