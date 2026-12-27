`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sch/LDI_RSNTR6.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sym/LDI_RSNTR6.sym

module LDI_RSNTR6
#(
  parameter spiceprefix = X,
  parameter circuit = "subcirc"
)
(
  input wire [23:0] XIN,
  input wire [19:0] KCOEF,
  input wire [23:0] O0_ST,
  input wire [23:0] O1_ST,
  input wire UPD,
  input wire INITK,
  input wire INIT,
  input wire CLK,
  output wire [23:0] XFB,
  output wire [23:0] XE,
  output wire [23:0] XS,
  input wire VDD,VSS
);
wire [27:0] S2 ;
wire [15:0][23:0] KC ;
wire SV_28 ;
wire [27:0] C2 ;
wire [27:0] CE ;
wire C1_28 ;
wire [27:0] P1C ;
wire [27:0] WS ;
wire [27:0] C1 ;
wire [23:0] XSN ;
wire CV_28 ;
wire [27:1] CFB ;
wire [23:0] O0N ;
wire [23:0] O1N_ ;
wire S2_28 ;
wire CLKB ;
wire [3:0] WX ;
wire [27:4] WB ;
wire [23:0] XEN ;
wire [27:0] P2S ;
wire C2_28 ;
wire [23:0] O0_ ;
wire [3:0] EX ;
wire G1 ;
wire G2 ;
wire GE ;
wire GF ;
wire P1 ;
wire P2 ;
wire PE ;
wire PF ;
wire [27:0] FBN ;
wire [27:0] P2C ;
wire [27:0] CV ;
wire [27:0] SE ;
wire [27:0] CF ;
wire [23:0] XFBN ;
wire [27:0] S1 ;
wire [23:0] O1_ ;
wire H ;
wire Z ;
wire [27:0] VS ;
wire [3:0] VX ;
wire [27:0] P1S ;
wire [3:0] FX ;
wire [27:0] SF ;
wire SE_28 ;
wire CO1 ;
wire CO2 ;
wire COE ;
wire COF ;
wire CE_28 ;
wire SF_28 ;
wire [27:0] XES ;
wire [27:0] SV ;
wire CF_28 ;
wire [4:0] INB ;
wire S1_28 ;

DG_BUF20_1X1 #( .circuit( "async" ) )  BUF_0 (  CLK  ,  CLKB  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  BUFIN_4 (  INIT  ,  INB[4]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  BUFIN_3 (  INIT  ,  INB[3]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  BUFIN_2 (  INIT  ,  INB[2]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  BUFIN_1 (  INIT  ,  INB[1]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  BUFIN_0 (  INIT  ,  INB[0]  ,   { VDD,VSS}    );
DG_TILO #( .circuit( "async" ) )  TILO_0 (  Z  ,   { VDD,VSS}    );
DG_TIHI #( .circuit( "async" ) )  TIHI_0 (  H  ,   { VDD,VSS}    );
KM_COEFF_GEN5 #( .circuit( "async" ) )  GEN (  KCOEF[19:0]   ,  UPD  ,  INITK  ,  CLKB  ,   { KC[15][23],KC[15][22],KC[15][21],KC[15][20],KC[15][19],KC[15][18],KC[15][17],KC[15][16],KC[15][15],KC[15][14],KC[15][13],KC[15][12],KC[15][11],KC[15][10],KC[15][9],KC[15][8],KC[15][7],KC[15][6],KC[15][5],KC[15][4],KC[15][3],KC[15][2],KC[15][1],KC[15][0],KC[14][23],KC[14][22],KC[14][21],KC[14][20],KC[14][19],KC[14][18],KC[14][17],KC[14][16],KC[14][15],KC[14][14],KC[14][13],KC[14][12],KC[14][11],KC[14][10],KC[14][9],KC[14][8],KC[14][7],KC[14][6],KC[14][5],KC[14][4],KC[14][3],KC[14][2],KC[14][1],KC[14][0],KC[13][23],KC[13][22],KC[13][21],KC[13][20],KC[13][19],KC[13][18],KC[13][17],KC[13][16],KC[13][15],KC[13][14],KC[13][13],KC[13][12],KC[13][11],KC[13][10],KC[13][9],KC[13][8],KC[13][7],KC[13][6],KC[13][5],KC[13][4],KC[13][3],KC[13][2],KC[13][1],KC[13][0],KC[12][23],KC[12][22],KC[12][21],KC[12][20],KC[12][19],KC[12][18],KC[12][17],KC[12][16],KC[12][15],KC[12][14],KC[12][13],KC[12][12],KC[12][11],KC[12][10],KC[12][9],KC[12][8],KC[12][7],KC[12][6],KC[12][5],KC[12][4],KC[12][3],KC[12][2],KC[12][1],KC[12][0],KC[11][23],KC[11][22],KC[11][21],KC[11][20],KC[11][19],KC[11][18],KC[11][17],KC[11][16],KC[11][15],KC[11][14],KC[11][13],KC[11][12],KC[11][11],KC[11][10],KC[11][9],KC[11][8],KC[11][7],KC[11][6],KC[11][5],KC[11][4],KC[11][3],KC[11][2],KC[11][1],KC[11][0],KC[10][23],KC[10][22],KC[10][21],KC[10][20],KC[10][19],KC[10][18],KC[10][17],KC[10][16],KC[10][15],KC[10][14],KC[10][13],KC[10][12],KC[10][11],KC[10][10],KC[10][9],KC[10][8],KC[10][7],KC[10][6],KC[10][5],KC[10][4],KC[10][3],KC[10][2],KC[10][1],KC[10][0],KC[9][23],KC[9][22],KC[9][21],KC[9][20],KC[9][19],KC[9][18],KC[9][17],KC[9][16],KC[9][15],KC[9][14],KC[9][13],KC[9][12],KC[9][11],KC[9][10],KC[9][9],KC[9][8],KC[9][7],KC[9][6],KC[9][5],KC[9][4],KC[9][3],KC[9][2],KC[9][1],KC[9][0],KC[8][23],KC[8][22],KC[8][21],KC[8][20],KC[8][19],KC[8][18],KC[8][17],KC[8][16],KC[8][15],KC[8][14],KC[8][13],KC[8][12],KC[8][11],KC[8][10],KC[8][9],KC[8][8],KC[8][7],KC[8][6],KC[8][5],KC[8][4],KC[8][3],KC[8][2],KC[8][1],KC[8][0],KC[7][23],KC[7][22],KC[7][21],KC[7][20],KC[7][19],KC[7][18],KC[7][17],KC[7][16],KC[7][15],KC[7][14],KC[7][13],KC[7][12],KC[7][11],KC[7][10],KC[7][9],KC[7][8],KC[7][7],KC[7][6],KC[7][5],KC[7][4],KC[7][3],KC[7][2],KC[7][1],KC[7][0],KC[6][23],KC[6][22],KC[6][21],KC[6][20],KC[6][19],KC[6][18],KC[6][17],KC[6][16],KC[6][15],KC[6][14],KC[6][13],KC[6][12],KC[6][11],KC[6][10],KC[6][9],KC[6][8],KC[6][7],KC[6][6],KC[6][5],KC[6][4],KC[6][3],KC[6][2],KC[6][1],KC[6][0],KC[5][23],KC[5][22],KC[5][21],KC[5][20],KC[5][19],KC[5][18],KC[5][17],KC[5][16],KC[5][15],KC[5][14],KC[5][13],KC[5][12],KC[5][11],KC[5][10],KC[5][9],KC[5][8],KC[5][7],KC[5][6],KC[5][5],KC[5][4],KC[5][3],KC[5][2],KC[5][1],KC[5][0],KC[4][23],KC[4][22],KC[4][21],KC[4][20],KC[4][19],KC[4][18],KC[4][17],KC[4][16],KC[4][15],KC[4][14],KC[4][13],KC[4][12],KC[4][11],KC[4][10],KC[4][9],KC[4][8],KC[4][7],KC[4][6],KC[4][5],KC[4][4],KC[4][3],KC[4][2],KC[4][1],KC[4][0],KC[3][23],KC[3][22],KC[3][21],KC[3][20],KC[3][19],KC[3][18],KC[3][17],KC[3][16],KC[3][15],KC[3][14],KC[3][13],KC[3][12],KC[3][11],KC[3][10],KC[3][9],KC[3][8],KC[3][7],KC[3][6],KC[3][5],KC[3][4],KC[3][3],KC[3][2],KC[3][1],KC[3][0],KC[2][23],KC[2][22],KC[2][21],KC[2][20],KC[2][19],KC[2][18],KC[2][17],KC[2][16],KC[2][15],KC[2][14],KC[2][13],KC[2][12],KC[2][11],KC[2][10],KC[2][9],KC[2][8],KC[2][7],KC[2][6],KC[2][5],KC[2][4],KC[2][3],KC[2][2],KC[2][1],KC[2][0],KC[1][23],KC[1][22],KC[1][21],KC[1][20],KC[1][19],KC[1][18],KC[1][17],KC[1][16],KC[1][15],KC[1][14],KC[1][13],KC[1][12],KC[1][11],KC[1][10],KC[1][9],KC[1][8],KC[1][7],KC[1][6],KC[1][5],KC[1][4],KC[1][3],KC[1][2],KC[1][1],KC[1][0],KC[0][23],KC[0][22],KC[0][21],KC[0][20],KC[0][19],KC[0][18],KC[0][17],KC[0][16],KC[0][15],KC[0][14],KC[0][13],KC[0][12],KC[0][11],KC[0][10],KC[0][9],KC[0][8],KC[0][7],KC[0][6],KC[0][5],KC[0][4],KC[0][3],KC[0][2],KC[0][1],KC[0][0]}    ,   { VDD,VSS}    );
KM_CS_MULT4 #( .circuit( "async" ) )  MLT1 (  O0N[23:0]   ,   { KC[15][23],KC[15][22],KC[15][21],KC[15][20],KC[15][19],KC[15][18],KC[15][17],KC[15][16],KC[15][15],KC[15][14],KC[15][13],KC[15][12],KC[15][11],KC[15][10],KC[15][9],KC[15][8],KC[15][7],KC[15][6],KC[15][5],KC[15][4],KC[15][3],KC[15][2],KC[15][1],KC[15][0],KC[14][23],KC[14][22],KC[14][21],KC[14][20],KC[14][19],KC[14][18],KC[14][17],KC[14][16],KC[14][15],KC[14][14],KC[14][13],KC[14][12],KC[14][11],KC[14][10],KC[14][9],KC[14][8],KC[14][7],KC[14][6],KC[14][5],KC[14][4],KC[14][3],KC[14][2],KC[14][1],KC[14][0],KC[13][23],KC[13][22],KC[13][21],KC[13][20],KC[13][19],KC[13][18],KC[13][17],KC[13][16],KC[13][15],KC[13][14],KC[13][13],KC[13][12],KC[13][11],KC[13][10],KC[13][9],KC[13][8],KC[13][7],KC[13][6],KC[13][5],KC[13][4],KC[13][3],KC[13][2],KC[13][1],KC[13][0],KC[12][23],KC[12][22],KC[12][21],KC[12][20],KC[12][19],KC[12][18],KC[12][17],KC[12][16],KC[12][15],KC[12][14],KC[12][13],KC[12][12],KC[12][11],KC[12][10],KC[12][9],KC[12][8],KC[12][7],KC[12][6],KC[12][5],KC[12][4],KC[12][3],KC[12][2],KC[12][1],KC[12][0],KC[11][23],KC[11][22],KC[11][21],KC[11][20],KC[11][19],KC[11][18],KC[11][17],KC[11][16],KC[11][15],KC[11][14],KC[11][13],KC[11][12],KC[11][11],KC[11][10],KC[11][9],KC[11][8],KC[11][7],KC[11][6],KC[11][5],KC[11][4],KC[11][3],KC[11][2],KC[11][1],KC[11][0],KC[10][23],KC[10][22],KC[10][21],KC[10][20],KC[10][19],KC[10][18],KC[10][17],KC[10][16],KC[10][15],KC[10][14],KC[10][13],KC[10][12],KC[10][11],KC[10][10],KC[10][9],KC[10][8],KC[10][7],KC[10][6],KC[10][5],KC[10][4],KC[10][3],KC[10][2],KC[10][1],KC[10][0],KC[9][23],KC[9][22],KC[9][21],KC[9][20],KC[9][19],KC[9][18],KC[9][17],KC[9][16],KC[9][15],KC[9][14],KC[9][13],KC[9][12],KC[9][11],KC[9][10],KC[9][9],KC[9][8],KC[9][7],KC[9][6],KC[9][5],KC[9][4],KC[9][3],KC[9][2],KC[9][1],KC[9][0],KC[8][23],KC[8][22],KC[8][21],KC[8][20],KC[8][19],KC[8][18],KC[8][17],KC[8][16],KC[8][15],KC[8][14],KC[8][13],KC[8][12],KC[8][11],KC[8][10],KC[8][9],KC[8][8],KC[8][7],KC[8][6],KC[8][5],KC[8][4],KC[8][3],KC[8][2],KC[8][1],KC[8][0],KC[7][23],KC[7][22],KC[7][21],KC[7][20],KC[7][19],KC[7][18],KC[7][17],KC[7][16],KC[7][15],KC[7][14],KC[7][13],KC[7][12],KC[7][11],KC[7][10],KC[7][9],KC[7][8],KC[7][7],KC[7][6],KC[7][5],KC[7][4],KC[7][3],KC[7][2],KC[7][1],KC[7][0],KC[6][23],KC[6][22],KC[6][21],KC[6][20],KC[6][19],KC[6][18],KC[6][17],KC[6][16],KC[6][15],KC[6][14],KC[6][13],KC[6][12],KC[6][11],KC[6][10],KC[6][9],KC[6][8],KC[6][7],KC[6][6],KC[6][5],KC[6][4],KC[6][3],KC[6][2],KC[6][1],KC[6][0],KC[5][23],KC[5][22],KC[5][21],KC[5][20],KC[5][19],KC[5][18],KC[5][17],KC[5][16],KC[5][15],KC[5][14],KC[5][13],KC[5][12],KC[5][11],KC[5][10],KC[5][9],KC[5][8],KC[5][7],KC[5][6],KC[5][5],KC[5][4],KC[5][3],KC[5][2],KC[5][1],KC[5][0],KC[4][23],KC[4][22],KC[4][21],KC[4][20],KC[4][19],KC[4][18],KC[4][17],KC[4][16],KC[4][15],KC[4][14],KC[4][13],KC[4][12],KC[4][11],KC[4][10],KC[4][9],KC[4][8],KC[4][7],KC[4][6],KC[4][5],KC[4][4],KC[4][3],KC[4][2],KC[4][1],KC[4][0],KC[3][23],KC[3][22],KC[3][21],KC[3][20],KC[3][19],KC[3][18],KC[3][17],KC[3][16],KC[3][15],KC[3][14],KC[3][13],KC[3][12],KC[3][11],KC[3][10],KC[3][9],KC[3][8],KC[3][7],KC[3][6],KC[3][5],KC[3][4],KC[3][3],KC[3][2],KC[3][1],KC[3][0],KC[2][23],KC[2][22],KC[2][21],KC[2][20],KC[2][19],KC[2][18],KC[2][17],KC[2][16],KC[2][15],KC[2][14],KC[2][13],KC[2][12],KC[2][11],KC[2][10],KC[2][9],KC[2][8],KC[2][7],KC[2][6],KC[2][5],KC[2][4],KC[2][3],KC[2][2],KC[2][1],KC[2][0],KC[1][23],KC[1][22],KC[1][21],KC[1][20],KC[1][19],KC[1][18],KC[1][17],KC[1][16],KC[1][15],KC[1][14],KC[1][13],KC[1][12],KC[1][11],KC[1][10],KC[1][9],KC[1][8],KC[1][7],KC[1][6],KC[1][5],KC[1][4],KC[1][3],KC[1][2],KC[1][1],KC[1][0],KC[0][23],KC[0][22],KC[0][21],KC[0][20],KC[0][19],KC[0][18],KC[0][17],KC[0][16],KC[0][15],KC[0][14],KC[0][13],KC[0][12],KC[0][11],KC[0][10],KC[0][9],KC[0][8],KC[0][7],KC[0][6],KC[0][5],KC[0][4],KC[0][3],KC[0][2],KC[0][1],KC[0][0]}    ,  P1S[27:0]   ,  P1C[27:0]   ,   { VDD,VSS}    );
CSA28_A3 #( .circuit( "async" ) )  ADD1 (  P1S[27:0]   ,  P1C[27:0]   ,   { O1_[23],O1_[22],O1_[21],O1_[20],O1_[19],O1_[18],O1_[17],O1_[16],O1_[15],O1_[14],O1_[13],O1_[12],O1_[11],O1_[10],O1_[9],O1_[8],O1_[7],O1_[6],O1_[5],O1_[4],O1_[3],O1_[2],O1_[1],O1_[0],H,Z,H,Z}    ,   { S1_28,S1[27],S1[26],S1[25],S1[24],S1[23],S1[22],S1[21],S1[20],S1[19],S1[18],S1[17],S1[16],S1[15],S1[14],S1[13],S1[12],S1[11],S1[10],S1[9],S1[8],S1[7],S1[6],S1[5],S1[4],S1[3],S1[2],S1[1],S1[0]}    ,   { C1_28,C1[27],C1[26],C1[25],C1[24],C1[23],C1[22],C1[21],C1[20],C1[19],C1[18],C1[17],C1[16],C1[15],C1[14],C1[13],C1[12],C1[11],C1[10],C1[9],C1[8],C1[7],C1[6],C1[5],C1[4],C1[3],C1[2],C1[1],C1[0]}    ,   { VDD,VSS}    );
CLA32 #( .circuit( "async" ) )  CPA1 (   { Z,Z,Z,Z,S1[27],S1[26],S1[25],S1[24],S1[23],S1[22],S1[21],S1[20],S1[19],S1[18],S1[17],S1[16],S1[15],S1[14],S1[13],S1[12],S1[11],S1[10],S1[9],S1[8],S1[7],S1[6],S1[5],S1[4],S1[3],S1[2],S1[1],S1[0]}    ,   { Z,Z,Z,Z,C1[27],C1[26],C1[25],C1[24],C1[23],C1[22],C1[21],C1[20],C1[19],C1[18],C1[17],C1[16],C1[15],C1[14],C1[13],C1[12],C1[11],C1[10],C1[9],C1[8],C1[7],C1[6],C1[5],C1[4],C1[3],C1[2],C1[1],C1[0]}    ,  Z  ,  CO1  ,  G1  ,  P1  ,   { WX[3],WX[2],WX[1],WX[0],WS[27],WS[26],WS[25],WS[24],WS[23],WS[22],WS[21],WS[20],WS[19],WS[18],WS[17],WS[16],WS[15],WS[14],WS[13],WS[12],WS[11],WS[10],WS[9],WS[8],WS[7],WS[6],WS[5],WS[4],WS[3],WS[2],WS[1],WS[0]}    ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFW_22 (  WS[26]  ,  WB[26]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFW_21 (  WS[25]  ,  WB[25]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFW_20 (  WS[24]  ,  WB[24]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFW_19 (  WS[23]  ,  WB[23]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFW_18 (  WS[22]  ,  WB[22]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFW_17 (  WS[21]  ,  WB[21]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFW_16 (  WS[20]  ,  WB[20]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFW_15 (  WS[19]  ,  WB[19]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFW_14 (  WS[18]  ,  WB[18]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFW_13 (  WS[17]  ,  WB[17]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFW_12 (  WS[16]  ,  WB[16]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFW_11 (  WS[15]  ,  WB[15]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFW_10 (  WS[14]  ,  WB[14]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFW_9 (  WS[13]  ,  WB[13]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFW_8 (  WS[12]  ,  WB[12]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFW_7 (  WS[11]  ,  WB[11]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFW_6 (  WS[10]  ,  WB[10]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFW_5 (  WS[9]  ,  WB[9]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFW_4 (  WS[8]  ,  WB[8]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFW_3 (  WS[7]  ,  WB[7]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFW_2 (  WS[6]  ,  WB[6]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFW_1 (  WS[5]  ,  WB[5]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFW_0 (  WS[4]  ,  WB[4]  ,   { VDD,VSS}    );
DG_BUF6_1X1 #( .circuit( "async" ) )  BUFS (  WS[27]  ,  WB[27]  ,   { VDD,VSS}    );
KM_REGS24 #( .circuit( "sync" ) )  R2 (  CLKB  ,  INB[1]  ,  WS[27:4]   ,  O1N_[23:0]   ,  O1_[23:0]   ,  O1_ST[23:0]   ,   { VDD,VSS}    );
KM_CS_MULT4 #( .circuit( "async" ) )  MLT2 (  WB[27:4]   ,   { KC[15][23],KC[15][22],KC[15][21],KC[15][20],KC[15][19],KC[15][18],KC[15][17],KC[15][16],KC[15][15],KC[15][14],KC[15][13],KC[15][12],KC[15][11],KC[15][10],KC[15][9],KC[15][8],KC[15][7],KC[15][6],KC[15][5],KC[15][4],KC[15][3],KC[15][2],KC[15][1],KC[15][0],KC[14][23],KC[14][22],KC[14][21],KC[14][20],KC[14][19],KC[14][18],KC[14][17],KC[14][16],KC[14][15],KC[14][14],KC[14][13],KC[14][12],KC[14][11],KC[14][10],KC[14][9],KC[14][8],KC[14][7],KC[14][6],KC[14][5],KC[14][4],KC[14][3],KC[14][2],KC[14][1],KC[14][0],KC[13][23],KC[13][22],KC[13][21],KC[13][20],KC[13][19],KC[13][18],KC[13][17],KC[13][16],KC[13][15],KC[13][14],KC[13][13],KC[13][12],KC[13][11],KC[13][10],KC[13][9],KC[13][8],KC[13][7],KC[13][6],KC[13][5],KC[13][4],KC[13][3],KC[13][2],KC[13][1],KC[13][0],KC[12][23],KC[12][22],KC[12][21],KC[12][20],KC[12][19],KC[12][18],KC[12][17],KC[12][16],KC[12][15],KC[12][14],KC[12][13],KC[12][12],KC[12][11],KC[12][10],KC[12][9],KC[12][8],KC[12][7],KC[12][6],KC[12][5],KC[12][4],KC[12][3],KC[12][2],KC[12][1],KC[12][0],KC[11][23],KC[11][22],KC[11][21],KC[11][20],KC[11][19],KC[11][18],KC[11][17],KC[11][16],KC[11][15],KC[11][14],KC[11][13],KC[11][12],KC[11][11],KC[11][10],KC[11][9],KC[11][8],KC[11][7],KC[11][6],KC[11][5],KC[11][4],KC[11][3],KC[11][2],KC[11][1],KC[11][0],KC[10][23],KC[10][22],KC[10][21],KC[10][20],KC[10][19],KC[10][18],KC[10][17],KC[10][16],KC[10][15],KC[10][14],KC[10][13],KC[10][12],KC[10][11],KC[10][10],KC[10][9],KC[10][8],KC[10][7],KC[10][6],KC[10][5],KC[10][4],KC[10][3],KC[10][2],KC[10][1],KC[10][0],KC[9][23],KC[9][22],KC[9][21],KC[9][20],KC[9][19],KC[9][18],KC[9][17],KC[9][16],KC[9][15],KC[9][14],KC[9][13],KC[9][12],KC[9][11],KC[9][10],KC[9][9],KC[9][8],KC[9][7],KC[9][6],KC[9][5],KC[9][4],KC[9][3],KC[9][2],KC[9][1],KC[9][0],KC[8][23],KC[8][22],KC[8][21],KC[8][20],KC[8][19],KC[8][18],KC[8][17],KC[8][16],KC[8][15],KC[8][14],KC[8][13],KC[8][12],KC[8][11],KC[8][10],KC[8][9],KC[8][8],KC[8][7],KC[8][6],KC[8][5],KC[8][4],KC[8][3],KC[8][2],KC[8][1],KC[8][0],KC[7][23],KC[7][22],KC[7][21],KC[7][20],KC[7][19],KC[7][18],KC[7][17],KC[7][16],KC[7][15],KC[7][14],KC[7][13],KC[7][12],KC[7][11],KC[7][10],KC[7][9],KC[7][8],KC[7][7],KC[7][6],KC[7][5],KC[7][4],KC[7][3],KC[7][2],KC[7][1],KC[7][0],KC[6][23],KC[6][22],KC[6][21],KC[6][20],KC[6][19],KC[6][18],KC[6][17],KC[6][16],KC[6][15],KC[6][14],KC[6][13],KC[6][12],KC[6][11],KC[6][10],KC[6][9],KC[6][8],KC[6][7],KC[6][6],KC[6][5],KC[6][4],KC[6][3],KC[6][2],KC[6][1],KC[6][0],KC[5][23],KC[5][22],KC[5][21],KC[5][20],KC[5][19],KC[5][18],KC[5][17],KC[5][16],KC[5][15],KC[5][14],KC[5][13],KC[5][12],KC[5][11],KC[5][10],KC[5][9],KC[5][8],KC[5][7],KC[5][6],KC[5][5],KC[5][4],KC[5][3],KC[5][2],KC[5][1],KC[5][0],KC[4][23],KC[4][22],KC[4][21],KC[4][20],KC[4][19],KC[4][18],KC[4][17],KC[4][16],KC[4][15],KC[4][14],KC[4][13],KC[4][12],KC[4][11],KC[4][10],KC[4][9],KC[4][8],KC[4][7],KC[4][6],KC[4][5],KC[4][4],KC[4][3],KC[4][2],KC[4][1],KC[4][0],KC[3][23],KC[3][22],KC[3][21],KC[3][20],KC[3][19],KC[3][18],KC[3][17],KC[3][16],KC[3][15],KC[3][14],KC[3][13],KC[3][12],KC[3][11],KC[3][10],KC[3][9],KC[3][8],KC[3][7],KC[3][6],KC[3][5],KC[3][4],KC[3][3],KC[3][2],KC[3][1],KC[3][0],KC[2][23],KC[2][22],KC[2][21],KC[2][20],KC[2][19],KC[2][18],KC[2][17],KC[2][16],KC[2][15],KC[2][14],KC[2][13],KC[2][12],KC[2][11],KC[2][10],KC[2][9],KC[2][8],KC[2][7],KC[2][6],KC[2][5],KC[2][4],KC[2][3],KC[2][2],KC[2][1],KC[2][0],KC[1][23],KC[1][22],KC[1][21],KC[1][20],KC[1][19],KC[1][18],KC[1][17],KC[1][16],KC[1][15],KC[1][14],KC[1][13],KC[1][12],KC[1][11],KC[1][10],KC[1][9],KC[1][8],KC[1][7],KC[1][6],KC[1][5],KC[1][4],KC[1][3],KC[1][2],KC[1][1],KC[1][0],KC[0][23],KC[0][22],KC[0][21],KC[0][20],KC[0][19],KC[0][18],KC[0][17],KC[0][16],KC[0][15],KC[0][14],KC[0][13],KC[0][12],KC[0][11],KC[0][10],KC[0][9],KC[0][8],KC[0][7],KC[0][6],KC[0][5],KC[0][4],KC[0][3],KC[0][2],KC[0][1],KC[0][0]}    ,  P2S[27:0]   ,  P2C[27:0]   ,   { VDD,VSS}    );
CSA28_A3 #( .circuit( "async" ) )  ADDF (  P2S[27:0]   ,  P2C[27:0]   ,   { O0_[22],O0_[21],O0_[20],O0_[19],O0_[18],O0_[17],O0_[16],O0_[15],O0_[14],O0_[13],O0_[12],O0_[11],O0_[10],O0_[9],O0_[8],O0_[7],O0_[6],O0_[5],O0_[4],O0_[3],O0_[2],O0_[1],O0_[0],Z,H,Z,H,Z}    ,   { SF_28,SF[27],SF[26],SF[25],SF[24],SF[23],SF[22],SF[21],SF[20],SF[19],SF[18],SF[17],SF[16],SF[15],SF[14],SF[13],SF[12],SF[11],SF[10],SF[9],SF[8],SF[7],SF[6],SF[5],SF[4],SF[3],SF[2],SF[1],SF[0]}    ,   { CF_28,CF[27],CF[26],CF[25],CF[24],CF[23],CF[22],CF[21],CF[20],CF[19],CF[18],CF[17],CF[16],CF[15],CF[14],CF[13],CF[12],CF[11],CF[10],CF[9],CF[8],CF[7],CF[6],CF[5],CF[4],CF[3],CF[2],CF[1],CF[0]}    ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFCF_26 (  CF[27]  ,  CFB[27]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFCF_25 (  CF[26]  ,  CFB[26]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFCF_24 (  CF[25]  ,  CFB[25]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFCF_23 (  CF[24]  ,  CFB[24]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFCF_22 (  CF[23]  ,  CFB[23]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFCF_21 (  CF[22]  ,  CFB[22]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFCF_20 (  CF[21]  ,  CFB[21]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFCF_19 (  CF[20]  ,  CFB[20]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFCF_18 (  CF[19]  ,  CFB[19]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFCF_17 (  CF[18]  ,  CFB[18]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFCF_16 (  CF[17]  ,  CFB[17]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFCF_15 (  CF[16]  ,  CFB[16]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFCF_14 (  CF[15]  ,  CFB[15]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFCF_13 (  CF[14]  ,  CFB[14]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFCF_12 (  CF[13]  ,  CFB[13]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFCF_11 (  CF[12]  ,  CFB[12]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFCF_10 (  CF[11]  ,  CFB[11]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFCF_9 (  CF[10]  ,  CFB[10]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFCF_8 (  CF[9]  ,  CFB[9]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFCF_7 (  CF[8]  ,  CFB[8]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFCF_6 (  CF[7]  ,  CFB[7]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFCF_5 (  CF[6]  ,  CFB[6]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFCF_4 (  CF[5]  ,  CFB[5]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFCF_3 (  CF[4]  ,  CFB[4]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFCF_2 (  CF[3]  ,  CFB[3]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFCF_1 (  CF[2]  ,  CFB[2]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFCF_0 (  CF[1]  ,  CFB[1]  ,   { VDD,VSS}    );
CLA32 #( .circuit( "async" ) )  CPAF (   { Z,Z,Z,Z,SF[27],SF[26],SF[25],SF[24],SF[23],SF[22],SF[21],SF[20],SF[19],SF[18],SF[17],SF[16],SF[15],SF[14],SF[13],SF[12],SF[11],SF[10],SF[9],SF[8],SF[7],SF[6],SF[5],SF[4],SF[3],SF[2],SF[1],SF[0]}    ,   { Z,Z,Z,Z,CFB[27],CFB[26],CFB[25],CFB[24],CFB[23],CFB[22],CFB[21],CFB[20],CFB[19],CFB[18],CFB[17],CFB[16],CFB[15],CFB[14],CFB[13],CFB[12],CFB[11],CFB[10],CFB[9],CFB[8],CFB[7],CFB[6],CFB[5],CFB[4],CFB[3],CFB[2],CFB[1],CF[0]}    ,  Z  ,  COF  ,  GF  ,  PF  ,   { FX[3],FX[2],FX[1],FX[0],FBN[27],FBN[26],FBN[25],FBN[24],FBN[23],FBN[22],FBN[21],FBN[20],FBN[19],FBN[18],FBN[17],FBN[16],FBN[15],FBN[14],FBN[13],FBN[12],FBN[11],FBN[10],FBN[9],FBN[8],FBN[7],FBN[6],FBN[5],FBN[4],FBN[3],FBN[2],FBN[1],FBN[0]}    ,   { VDD,VSS}    );
CSA28_A3 #( .circuit( "async" ) )  ADDE (  SF[27:0]   ,  CF[27:0]   ,   { XIN[23],XIN[22],XIN[21],XIN[20],XIN[19],XIN[18],XIN[17],XIN[16],XIN[15],XIN[14],XIN[13],XIN[12],XIN[11],XIN[10],XIN[9],XIN[8],XIN[7],XIN[6],XIN[5],XIN[4],XIN[3],XIN[2],XIN[1],XIN[0],Z,Z,Z,Z}    ,   { SE_28,SE[27],SE[26],SE[25],SE[24],SE[23],SE[22],SE[21],SE[20],SE[19],SE[18],SE[17],SE[16],SE[15],SE[14],SE[13],SE[12],SE[11],SE[10],SE[9],SE[8],SE[7],SE[6],SE[5],SE[4],SE[3],SE[2],SE[1],SE[0]}    ,   { CE_28,CE[27],CE[26],CE[25],CE[24],CE[23],CE[22],CE[21],CE[20],CE[19],CE[18],CE[17],CE[16],CE[15],CE[14],CE[13],CE[12],CE[11],CE[10],CE[9],CE[8],CE[7],CE[6],CE[5],CE[4],CE[3],CE[2],CE[1],CE[0]}    ,   { VDD,VSS}    );
CLA32 #( .circuit( "async" ) )  CPAE (   { Z,Z,Z,Z,SE[27],SE[26],SE[25],SE[24],SE[23],SE[22],SE[21],SE[20],SE[19],SE[18],SE[17],SE[16],SE[15],SE[14],SE[13],SE[12],SE[11],SE[10],SE[9],SE[8],SE[7],SE[6],SE[5],SE[4],SE[3],SE[2],SE[1],SE[0]}    ,   { Z,Z,Z,Z,CE[27],CE[26],CE[25],CE[24],CE[23],CE[22],CE[21],CE[20],CE[19],CE[18],CE[17],CE[16],CE[15],CE[14],CE[13],CE[12],CE[11],CE[10],CE[9],CE[8],CE[7],CE[6],CE[5],CE[4],CE[3],CE[2],CE[1],CE[0]}    ,  Z  ,  COE  ,  GE  ,  PE  ,   { EX[3],EX[2],EX[1],EX[0],XES[27],XES[26],XES[25],XES[24],XES[23],XES[22],XES[21],XES[20],XES[19],XES[18],XES[17],XES[16],XES[15],XES[14],XES[13],XES[12],XES[11],XES[10],XES[9],XES[8],XES[7],XES[6],XES[5],XES[4],XES[3],XES[2],XES[1],XES[0]}    ,   { VDD,VSS}    );
CSA28_A3 #( .circuit( "async" ) )  ADD2 (  P2S[27:0]   ,  P2C[27:0]   ,   { O0_[23],O0_[22],O0_[21],O0_[20],O0_[19],O0_[18],O0_[17],O0_[16],O0_[15],O0_[14],O0_[13],O0_[12],O0_[11],O0_[10],O0_[9],O0_[8],O0_[7],O0_[6],O0_[5],O0_[4],O0_[3],O0_[2],O0_[1],O0_[0],H,Z,H,Z}    ,   { S2_28,S2[27],S2[26],S2[25],S2[24],S2[23],S2[22],S2[21],S2[20],S2[19],S2[18],S2[17],S2[16],S2[15],S2[14],S2[13],S2[12],S2[11],S2[10],S2[9],S2[8],S2[7],S2[6],S2[5],S2[4],S2[3],S2[2],S2[1],S2[0]}    ,   { C2_28,C2[27],C2[26],C2[25],C2[24],C2[23],C2[22],C2[21],C2[20],C2[19],C2[18],C2[17],C2[16],C2[15],C2[14],C2[13],C2[12],C2[11],C2[10],C2[9],C2[8],C2[7],C2[6],C2[5],C2[4],C2[3],C2[2],C2[1],C2[0]}    ,   { VDD,VSS}    );
CSA28_A2S1E #( .circuit( "async" ) )  ADDU (  S2[27:0]   ,  C2[27:0]   ,   { XES[27],XES[27],XES[27],XES[27],XES[27],XES[26],XES[25],XES[24],XES[23],XES[22],XES[21],XES[20],XES[19],XES[18],XES[17],XES[16],XES[15],XES[14],XES[13],XES[12],XES[11],XES[10],XES[9],XES[8],XES[7],XES[6],XES[5],XES[4]}    ,  H  ,   { SV_28,SV[27],SV[26],SV[25],SV[24],SV[23],SV[22],SV[21],SV[20],SV[19],SV[18],SV[17],SV[16],SV[15],SV[14],SV[13],SV[12],SV[11],SV[10],SV[9],SV[8],SV[7],SV[6],SV[5],SV[4],SV[3],SV[2],SV[1],SV[0]}    ,   { CV_28,CV[27],CV[26],CV[25],CV[24],CV[23],CV[22],CV[21],CV[20],CV[19],CV[18],CV[17],CV[16],CV[15],CV[14],CV[13],CV[12],CV[11],CV[10],CV[9],CV[8],CV[7],CV[6],CV[5],CV[4],CV[3],CV[2],CV[1],CV[0]}    ,   { VDD,VSS}    );
CLA32 #( .circuit( "async" ) )  CPA2 (   { Z,Z,Z,Z,SV[27],SV[26],SV[25],SV[24],SV[23],SV[22],SV[21],SV[20],SV[19],SV[18],SV[17],SV[16],SV[15],SV[14],SV[13],SV[12],SV[11],SV[10],SV[9],SV[8],SV[7],SV[6],SV[5],SV[4],SV[3],SV[2],SV[1],SV[0]}    ,   { Z,Z,Z,Z,CV[27],CV[26],CV[25],CV[24],CV[23],CV[22],CV[21],CV[20],CV[19],CV[18],CV[17],CV[16],CV[15],CV[14],CV[13],CV[12],CV[11],CV[10],CV[9],CV[8],CV[7],CV[6],CV[5],CV[4],CV[3],CV[2],CV[1],CV[0]}    ,  Z  ,  CO2  ,  G2  ,  P2  ,   { VX[3],VX[2],VX[1],VX[0],VS[27],VS[26],VS[25],VS[24],VS[23],VS[22],VS[21],VS[20],VS[19],VS[18],VS[17],VS[16],VS[15],VS[14],VS[13],VS[12],VS[11],VS[10],VS[9],VS[8],VS[7],VS[6],VS[5],VS[4],VS[3],VS[2],VS[1],VS[0]}    ,   { VDD,VSS}    );
KM_REGS24 #( .circuit( "sync" ) )  R1 (  CLKB  ,  INB[0]  ,  VS[27:4]   ,  O0N[23:0]   ,  O0_[23:0]   ,  O0_ST[23:0]   ,   { VDD,VSS}    );
KM_REGS24 #( .circuit( "sync" ) )  RFB (  CLKB  ,  INB[2]  ,  FBN[27:4]   ,  XFB[23:0]   ,  XFBN[23:0]   ,   { H,H,H,H,H,H,H,H,H,H,H,H,H,H,H,H,H,H,H,H,H,H,H,H}    ,   { VDD,VSS}    );
KM_REGS24 #( .circuit( "sync" ) )  RE (  CLKB  ,  INB[3]  ,  XES[27:4]   ,  XEN[23:0]   ,  XE[23:0]   ,   { Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z}    ,   { VDD,VSS}    );
KM_REGS24 #( .circuit( "sync" ) )  RS (  CLKB  ,  INB[4]  ,  WS[26:3]   ,  XSN[23:0]   ,  XS[23:0]   ,   { Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z}    ,   { VDD,VSS}    );
endmodule