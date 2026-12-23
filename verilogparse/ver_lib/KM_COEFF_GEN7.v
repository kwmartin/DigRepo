`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sch/KM_COEFF_GEN7.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sym/KM_COEFF_GEN7.sym

module KM_COEFF_GEN7
#(
  parameter spiceprefix = X,
  parameter circuit = "subcirc"
)
(
  input wire [19:0] COEFF,
  input wire [7:0] FRAC,
  input wire INIT,
  input wire CLK,
  output wire UPD,
  output wire [15:0][23:0] C,
  input wire VDD,VSS
);
wire [3:0] QP ;
wire CLKB ;
wire [23:0] RSUM ;
wire [7:0] ACCN ;
wire [7:0] ACC ;
wire CN ;
wire CO ;
wire CP ;
wire G8 ;
wire P8 ;
wire Z0 ;
wire [15:0] PH ;
wire [20:0] CF ;
wire [7:0] ASUM ;
wire G ;
wire H ;
wire P ;
wire CFB ;
wire UPDB ;
wire CO8 ;
wire [3:0] QN ;
wire [23:0] SUM ;

DG_TILO #( .circuit( "async" ) )  TILO_23 (  C[0][23]  ,   { VDD,VSS}    );
DG_TILO #( .circuit( "async" ) )  TILO_22 (  C[0][22]  ,   { VDD,VSS}    );
DG_TILO #( .circuit( "async" ) )  TILO_21 (  C[0][21]  ,   { VDD,VSS}    );
DG_TILO #( .circuit( "async" ) )  TILO_20 (  C[0][20]  ,   { VDD,VSS}    );
DG_TILO #( .circuit( "async" ) )  TILO_19 (  C[0][19]  ,   { VDD,VSS}    );
DG_TILO #( .circuit( "async" ) )  TILO_18 (  C[0][18]  ,   { VDD,VSS}    );
DG_TILO #( .circuit( "async" ) )  TILO_17 (  C[0][17]  ,   { VDD,VSS}    );
DG_TILO #( .circuit( "async" ) )  TILO_16 (  C[0][16]  ,   { VDD,VSS}    );
DG_TILO #( .circuit( "async" ) )  TILO_15 (  C[0][15]  ,   { VDD,VSS}    );
DG_TILO #( .circuit( "async" ) )  TILO_14 (  C[0][14]  ,   { VDD,VSS}    );
DG_TILO #( .circuit( "async" ) )  TILO_13 (  C[0][13]  ,   { VDD,VSS}    );
DG_TILO #( .circuit( "async" ) )  TILO_12 (  C[0][12]  ,   { VDD,VSS}    );
DG_TILO #( .circuit( "async" ) )  TILO_11 (  C[0][11]  ,   { VDD,VSS}    );
DG_TILO #( .circuit( "async" ) )  TILO_10 (  C[0][10]  ,   { VDD,VSS}    );
DG_TILO #( .circuit( "async" ) )  TILO_9 (  C[0][9]  ,   { VDD,VSS}    );
DG_TILO #( .circuit( "async" ) )  TILO_8 (  C[0][8]  ,   { VDD,VSS}    );
DG_TILO #( .circuit( "async" ) )  TILO_7 (  C[0][7]  ,   { VDD,VSS}    );
DG_TILO #( .circuit( "async" ) )  TILO_6 (  C[0][6]  ,   { VDD,VSS}    );
DG_TILO #( .circuit( "async" ) )  TILO_5 (  C[0][5]  ,   { VDD,VSS}    );
DG_TILO #( .circuit( "async" ) )  TILO_4 (  C[0][4]  ,   { VDD,VSS}    );
DG_TILO #( .circuit( "async" ) )  TILO_3 (  C[0][3]  ,   { VDD,VSS}    );
DG_TILO #( .circuit( "async" ) )  TILO_2 (  C[0][2]  ,   { VDD,VSS}    );
DG_TILO #( .circuit( "async" ) )  TILO_1 (  C[0][1]  ,   { VDD,VSS}    );
DG_TILO #( .circuit( "async" ) )  TILO_0 (  C[0][0]  ,   { VDD,VSS}    );
DG_TILO #( .circuit( "async" ) )  TILO_Z (  Z0  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUF_S (  CF[19]  ,  CFB  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  BUFFR__4 (  CLK  ,  CLKB  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  BUFFR__3 (  CLK  ,  CLKB  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  BUFFR__2 (  CLK  ,  CLKB  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  BUFFR__1 (  CLK  ,  CLKB  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  BUFFR__0 (  CLK  ,  CLKB  ,   { VDD,VSS}    );
KM_DVDR4 #( .circuit( "sync" ) )  X4 (  INIT  ,  CLKB  ,  QP[3:0]   ,  QN[3:0]   ,  UPD  ,   { VDD,VSS}    );
KM_RG21 #( .circuit( "subcirc" ) )  X1 (   { CO8,COEFF[19],COEFF[18],COEFF[17],COEFF[16],COEFF[15],COEFF[14],COEFF[13],COEFF[12],COEFF[11],COEFF[10],COEFF[9],COEFF[8],COEFF[7],COEFF[6],COEFF[5],COEFF[4],COEFF[3],COEFF[2],COEFF[1],COEFF[0]}    ,  INIT  ,  UPD  ,  CF[20:0]   ,   { VDD,VSS}    );
CLA8 #( .circuit( "async" ) )  CLA_ACC (  ACC[7:0]   ,  FRAC[7:0]   ,  Z0  ,  CO8  ,  G8  ,  P8  ,  ASUM[7:0]   ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  BUF_U (  UPD  ,  UPDB  ,   { VDD,VSS}    );
DG_DR_3X2 #( .circuit( "sync" ) )  ACC__7 (  ASUM[7]  ,  INIT  ,  UPDB  ,  ACC[7]  ,  ACCN[7]  ,   { VDD,VSS}    );
DG_DR_3X2 #( .circuit( "sync" ) )  ACC__6 (  ASUM[6]  ,  INIT  ,  UPDB  ,  ACC[6]  ,  ACCN[6]  ,   { VDD,VSS}    );
DG_DR_3X2 #( .circuit( "sync" ) )  ACC__5 (  ASUM[5]  ,  INIT  ,  UPDB  ,  ACC[5]  ,  ACCN[5]  ,   { VDD,VSS}    );
DG_DR_3X2 #( .circuit( "sync" ) )  ACC__4 (  ASUM[4]  ,  INIT  ,  UPDB  ,  ACC[4]  ,  ACCN[4]  ,   { VDD,VSS}    );
DG_DR_3X2 #( .circuit( "sync" ) )  ACC__3 (  ASUM[3]  ,  INIT  ,  UPDB  ,  ACC[3]  ,  ACCN[3]  ,   { VDD,VSS}    );
DG_DR_3X2 #( .circuit( "sync" ) )  ACC__2 (  ASUM[2]  ,  INIT  ,  UPDB  ,  ACC[2]  ,  ACCN[2]  ,   { VDD,VSS}    );
DG_DR_3X2 #( .circuit( "sync" ) )  ACC__1 (  ASUM[1]  ,  INIT  ,  UPDB  ,  ACC[1]  ,  ACCN[1]  ,   { VDD,VSS}    );
DG_DR_3X2 #( .circuit( "sync" ) )  ACC__0 (  ASUM[0]  ,  INIT  ,  UPDB  ,  ACC[0]  ,  ACCN[0]  ,   { VDD,VSS}    );
CLA24 #( .circuit( "async" ) )  CLA1 (   { CFB,CFB,CFB,CFB,CF[19],CF[18],CF[17],CF[16],CF[15],CF[14],CF[13],CF[12],CF[11],CF[10],CF[9],CF[8],CF[7],CF[6],CF[5],CF[4],CF[3],CF[2],CF[1],CF[0]}    ,  RSUM[23:0]   ,  CF[20]  ,  CO  ,  G  ,  P  ,  SUM[23:0]   ,   { VDD,VSS}    );
KM_RG24 #( .circuit( "sync" ) )  RG1 (  SUM[23:0]   ,  INIT  ,  PH[1]  ,   { C[1][23],C[1][22],C[1][21],C[1][20],C[1][19],C[1][18],C[1][17],C[1][16],C[1][15],C[1][14],C[1][13],C[1][12],C[1][11],C[1][10],C[1][9],C[1][8],C[1][7],C[1][6],C[1][5],C[1][4],C[1][3],C[1][2],C[1][1],C[1][0]}    ,   { VDD,VSS}    );
KM_RG24 #( .circuit( "sync" ) )  RG0 (  SUM[23:0]   ,  UPD  ,  CLKB  ,  RSUM[23:0]   ,   { VDD,VSS}    );
KM_RG24 #( .circuit( "sync" ) )  RG2 (  SUM[23:0]   ,  INIT  ,  PH[2]  ,   { C[2][23],C[2][22],C[2][21],C[2][20],C[2][19],C[2][18],C[2][17],C[2][16],C[2][15],C[2][14],C[2][13],C[2][12],C[2][11],C[2][10],C[2][9],C[2][8],C[2][7],C[2][6],C[2][5],C[2][4],C[2][3],C[2][2],C[2][1],C[2][0]}    ,   { VDD,VSS}    );
KM_RG24 #( .circuit( "sync" ) )  RG3 (  SUM[23:0]   ,  INIT  ,  PH[3]  ,   { C[3][23],C[3][22],C[3][21],C[3][20],C[3][19],C[3][18],C[3][17],C[3][16],C[3][15],C[3][14],C[3][13],C[3][12],C[3][11],C[3][10],C[3][9],C[3][8],C[3][7],C[3][6],C[3][5],C[3][4],C[3][3],C[3][2],C[3][1],C[3][0]}    ,   { VDD,VSS}    );
KM_RG24 #( .circuit( "sync" ) )  RG5 (  SUM[23:0]   ,  INIT  ,  PH[5]  ,   { C[5][23],C[5][22],C[5][21],C[5][20],C[5][19],C[5][18],C[5][17],C[5][16],C[5][15],C[5][14],C[5][13],C[5][12],C[5][11],C[5][10],C[5][9],C[5][8],C[5][7],C[5][6],C[5][5],C[5][4],C[5][3],C[5][2],C[5][1],C[5][0]}    ,   { VDD,VSS}    );
KM_RG24 #( .circuit( "sync" ) )  RG6 (  SUM[23:0]   ,  INIT  ,  PH[6]  ,   { C[6][23],C[6][22],C[6][21],C[6][20],C[6][19],C[6][18],C[6][17],C[6][16],C[6][15],C[6][14],C[6][13],C[6][12],C[6][11],C[6][10],C[6][9],C[6][8],C[6][7],C[6][6],C[6][5],C[6][4],C[6][3],C[6][2],C[6][1],C[6][0]}    ,   { VDD,VSS}    );
KM_RG24 #( .circuit( "sync" ) )  RG7 (  SUM[23:0]   ,  INIT  ,  PH[7]  ,   { C[7][23],C[7][22],C[7][21],C[7][20],C[7][19],C[7][18],C[7][17],C[7][16],C[7][15],C[7][14],C[7][13],C[7][12],C[7][11],C[7][10],C[7][9],C[7][8],C[7][7],C[7][6],C[7][5],C[7][4],C[7][3],C[7][2],C[7][1],C[7][0]}    ,   { VDD,VSS}    );
KM_RG24 #( .circuit( "sync" ) )  RG4 (  SUM[23:0]   ,  INIT  ,  PH[4]  ,   { C[4][23],C[4][22],C[4][21],C[4][20],C[4][19],C[4][18],C[4][17],C[4][16],C[4][15],C[4][14],C[4][13],C[4][12],C[4][11],C[4][10],C[4][9],C[4][8],C[4][7],C[4][6],C[4][5],C[4][4],C[4][3],C[4][2],C[4][1],C[4][0]}    ,   { VDD,VSS}    );
KM_RG24 #( .circuit( "sync" ) )  RG9 (  SUM[23:0]   ,  INIT  ,  PH[9]  ,   { C[9][23],C[9][22],C[9][21],C[9][20],C[9][19],C[9][18],C[9][17],C[9][16],C[9][15],C[9][14],C[9][13],C[9][12],C[9][11],C[9][10],C[9][9],C[9][8],C[9][7],C[9][6],C[9][5],C[9][4],C[9][3],C[9][2],C[9][1],C[9][0]}    ,   { VDD,VSS}    );
KM_RG24 #( .circuit( "sync" ) )  RG10 (  SUM[23:0]   ,  INIT  ,  PH[10]  ,   { C[10][23],C[10][22],C[10][21],C[10][20],C[10][19],C[10][18],C[10][17],C[10][16],C[10][15],C[10][14],C[10][13],C[10][12],C[10][11],C[10][10],C[10][9],C[10][8],C[10][7],C[10][6],C[10][5],C[10][4],C[10][3],C[10][2],C[10][1],C[10][0]}    ,   { VDD,VSS}    );
KM_RG24 #( .circuit( "sync" ) )  RG11 (  SUM[23:0]   ,  INIT  ,  PH[11]  ,   { C[11][23],C[11][22],C[11][21],C[11][20],C[11][19],C[11][18],C[11][17],C[11][16],C[11][15],C[11][14],C[11][13],C[11][12],C[11][11],C[11][10],C[11][9],C[11][8],C[11][7],C[11][6],C[11][5],C[11][4],C[11][3],C[11][2],C[11][1],C[11][0]}    ,   { VDD,VSS}    );
KM_RG24 #( .circuit( "sync" ) )  RG8 (  SUM[23:0]   ,  INIT  ,  PH[8]  ,   { C[8][23],C[8][22],C[8][21],C[8][20],C[8][19],C[8][18],C[8][17],C[8][16],C[8][15],C[8][14],C[8][13],C[8][12],C[8][11],C[8][10],C[8][9],C[8][8],C[8][7],C[8][6],C[8][5],C[8][4],C[8][3],C[8][2],C[8][1],C[8][0]}    ,   { VDD,VSS}    );
KM_RG24 #( .circuit( "sync" ) )  RG13 (  SUM[23:0]   ,  INIT  ,  PH[13]  ,   { C[13][23],C[13][22],C[13][21],C[13][20],C[13][19],C[13][18],C[13][17],C[13][16],C[13][15],C[13][14],C[13][13],C[13][12],C[13][11],C[13][10],C[13][9],C[13][8],C[13][7],C[13][6],C[13][5],C[13][4],C[13][3],C[13][2],C[13][1],C[13][0]}    ,   { VDD,VSS}    );
KM_RG24 #( .circuit( "sync" ) )  RG14 (  SUM[23:0]   ,  INIT  ,  PH[14]  ,   { C[14][23],C[14][22],C[14][21],C[14][20],C[14][19],C[14][18],C[14][17],C[14][16],C[14][15],C[14][14],C[14][13],C[14][12],C[14][11],C[14][10],C[14][9],C[14][8],C[14][7],C[14][6],C[14][5],C[14][4],C[14][3],C[14][2],C[14][1],C[14][0]}    ,   { VDD,VSS}    );
KM_RG24 #( .circuit( "sync" ) )  RG15 (  SUM[23:0]   ,  INIT  ,  PH[15]  ,   { C[15][23],C[15][22],C[15][21],C[15][20],C[15][19],C[15][18],C[15][17],C[15][16],C[15][15],C[15][14],C[15][13],C[15][12],C[15][11],C[15][10],C[15][9],C[15][8],C[15][7],C[15][6],C[15][5],C[15][4],C[15][3],C[15][2],C[15][1],C[15][0]}    ,   { VDD,VSS}    );
KM_RG24 #( .circuit( "sync" ) )  RG12 (  SUM[23:0]   ,  INIT  ,  PH[12]  ,   { C[12][23],C[12][22],C[12][21],C[12][20],C[12][19],C[12][18],C[12][17],C[12][16],C[12][15],C[12][14],C[12][13],C[12][12],C[12][11],C[12][10],C[12][9],C[12][8],C[12][7],C[12][6],C[12][5],C[12][4],C[12][3],C[12][2],C[12][1],C[12][0]}    ,   { VDD,VSS}    );
DG_SE2DIFF_1X2 #( .circuit( "async" ) )  S2DIFF (  CLK  ,  H  ,  CP  ,  CN  ,   { VDD,VSS}    );
DG_DER_4X2 #( .circuit( "sync" ) )  D_0 (  PH[7]  ,  INIT  ,  CN  ,  CP  ,  PH[8]  ,  PH[0]  ,   { VDD,VSS}    );
DG_DER_4X2 #( .circuit( "sync" ) )  D_1 (  PH[8]  ,  INIT  ,  CN  ,  CP  ,  PH[9]  ,  PH[1]  ,   { VDD,VSS}    );
DG_DER_4X2 #( .circuit( "sync" ) )  D_2 (  PH[9]  ,  INIT  ,  CN  ,  CP  ,  PH[10]  ,  PH[2]  ,   { VDD,VSS}    );
DG_DER_4X2 #( .circuit( "sync" ) )  D_3 (  PH[10]  ,  INIT  ,  CN  ,  CP  ,  PH[11]  ,  PH[3]  ,   { VDD,VSS}    );
DG_DER_4X2 #( .circuit( "sync" ) )  D_4 (  PH[11]  ,  INIT  ,  CN  ,  CP  ,  PH[12]  ,  PH[4]  ,   { VDD,VSS}    );
DG_DER_4X2 #( .circuit( "sync" ) )  D_5 (  PH[12]  ,  INIT  ,  CN  ,  CP  ,  PH[13]  ,  PH[5]  ,   { VDD,VSS}    );
DG_DER_4X2 #( .circuit( "sync" ) )  D_6 (  PH[13]  ,  INIT  ,  CN  ,  CP  ,  PH[14]  ,  PH[6]  ,   { VDD,VSS}    );
DG_DER_4X2 #( .circuit( "sync" ) )  D_7 (  PH[14]  ,  INIT  ,  CN  ,  CP  ,  PH[15]  ,  PH[7]  ,   { VDD,VSS}    );
DG_TIHI #( .circuit( "async" ) )  TIHI_H (  H  ,   { VDD,VSS}    );
endmodule