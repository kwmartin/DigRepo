`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sch/LDI_ERR2.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sym/LDI_ERR2.sym

module LDI_ERR2
#(
  parameter spiceprefix = X,
  parameter circuit = "async"
)
(
  input wire [23:0] XIN,
  input wire [27:0] SF1,
  input wire [27:0] CF1,
  input wire [27:0] SF2,
  input wire [27:0] CF2,
  output wire [27:0] XES,
  input wire VDD,VSS
);
wire [27:0] SA ;
wire [27:0] CE ;
wire [27:0] CA ;
wire [27:0] SB ;
wire SA_28 ;
wire [3:0] EX ;
wire [27:0] CB ;
wire CA_28 ;
wire SB_28 ;
wire CB_28 ;
wire GE ;
wire PE ;
wire [27:0] SE ;
wire [27:0] ES ;
wire Z ;
wire SE_28 ;
wire COE ;
wire CE_28 ;

DG_TILO #( .circuit( "async" ) )  TILO_0 (  Z  ,   { VDD,VSS}    );
CSA28_A3 #( .circuit( "async" ) )  ADDA (  SF1[27:0]   ,  CF1[27:0]   ,  SF2[27:0]   ,   { SA_28,SA[27],SA[26],SA[25],SA[24],SA[23],SA[22],SA[21],SA[20],SA[19],SA[18],SA[17],SA[16],SA[15],SA[14],SA[13],SA[12],SA[11],SA[10],SA[9],SA[8],SA[7],SA[6],SA[5],SA[4],SA[3],SA[2],SA[1],SA[0]}    ,   { CA_28,CA[27],CA[26],CA[25],CA[24],CA[23],CA[22],CA[21],CA[20],CA[19],CA[18],CA[17],CA[16],CA[15],CA[14],CA[13],CA[12],CA[11],CA[10],CA[9],CA[8],CA[7],CA[6],CA[5],CA[4],CA[3],CA[2],CA[1],CA[0]}    ,   { VDD,VSS}    );
CSA28_A3 #( .circuit( "async" ) )  ADDB (  SA[27:0]   ,  CA[27:0]   ,  CF2[27:0]   ,   { SB_28,SB[27],SB[26],SB[25],SB[24],SB[23],SB[22],SB[21],SB[20],SB[19],SB[18],SB[17],SB[16],SB[15],SB[14],SB[13],SB[12],SB[11],SB[10],SB[9],SB[8],SB[7],SB[6],SB[5],SB[4],SB[3],SB[2],SB[1],SB[0]}    ,   { CB_28,CB[27],CB[26],CB[25],CB[24],CB[23],CB[22],CB[21],CB[20],CB[19],CB[18],CB[17],CB[16],CB[15],CB[14],CB[13],CB[12],CB[11],CB[10],CB[9],CB[8],CB[7],CB[6],CB[5],CB[4],CB[3],CB[2],CB[1],CB[0]}    ,   { VDD,VSS}    );
CSA28_A3 #( .circuit( "async" ) )  ADDC (  SB[27:0]   ,  CB[27:0]   ,   { XIN[23],XIN[22],XIN[21],XIN[20],XIN[19],XIN[18],XIN[17],XIN[16],XIN[15],XIN[14],XIN[13],XIN[12],XIN[11],XIN[10],XIN[9],XIN[8],XIN[7],XIN[6],XIN[5],XIN[4],XIN[3],XIN[2],XIN[1],XIN[0],Z,Z,Z,Z}    ,   { SE_28,SE[27],SE[26],SE[25],SE[24],SE[23],SE[22],SE[21],SE[20],SE[19],SE[18],SE[17],SE[16],SE[15],SE[14],SE[13],SE[12],SE[11],SE[10],SE[9],SE[8],SE[7],SE[6],SE[5],SE[4],SE[3],SE[2],SE[1],SE[0]}    ,   { CE_28,CE[27],CE[26],CE[25],CE[24],CE[23],CE[22],CE[21],CE[20],CE[19],CE[18],CE[17],CE[16],CE[15],CE[14],CE[13],CE[12],CE[11],CE[10],CE[9],CE[8],CE[7],CE[6],CE[5],CE[4],CE[3],CE[2],CE[1],CE[0]}    ,   { VDD,VSS}    );
CLA32 #( .circuit( "async" ) )  CPAE (   { Z,Z,Z,Z,SE[27],SE[26],SE[25],SE[24],SE[23],SE[22],SE[21],SE[20],SE[19],SE[18],SE[17],SE[16],SE[15],SE[14],SE[13],SE[12],SE[11],SE[10],SE[9],SE[8],SE[7],SE[6],SE[5],SE[4],SE[3],SE[2],SE[1],SE[0]}    ,   { Z,Z,Z,Z,CE[27],CE[26],CE[25],CE[24],CE[23],CE[22],CE[21],CE[20],CE[19],CE[18],CE[17],CE[16],CE[15],CE[14],CE[13],CE[12],CE[11],CE[10],CE[9],CE[8],CE[7],CE[6],CE[5],CE[4],CE[3],CE[2],CE[1],CE[0]}    ,  Z  ,  COE  ,  GE  ,  PE  ,   { EX[3],EX[2],EX[1],EX[0],ES[27],ES[26],ES[25],ES[24],ES[23],ES[22],ES[21],ES[20],ES[19],ES[18],ES[17],ES[16],ES[15],ES[14],ES[13],ES[12],ES[11],ES[10],ES[9],ES[8],ES[7],ES[6],ES[5],ES[4],ES[3],ES[2],ES[1],ES[0]}    ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFE_26 (  ES[26]  ,  XES[26]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFE_25 (  ES[25]  ,  XES[25]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFE_24 (  ES[24]  ,  XES[24]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFE_23 (  ES[23]  ,  XES[23]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFE_22 (  ES[22]  ,  XES[22]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFE_21 (  ES[21]  ,  XES[21]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFE_20 (  ES[20]  ,  XES[20]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFE_19 (  ES[19]  ,  XES[19]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFE_18 (  ES[18]  ,  XES[18]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFE_17 (  ES[17]  ,  XES[17]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFE_16 (  ES[16]  ,  XES[16]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFE_15 (  ES[15]  ,  XES[15]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFE_14 (  ES[14]  ,  XES[14]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFE_13 (  ES[13]  ,  XES[13]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFE_12 (  ES[12]  ,  XES[12]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFE_11 (  ES[11]  ,  XES[11]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFE_10 (  ES[10]  ,  XES[10]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFE_9 (  ES[9]  ,  XES[9]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFE_8 (  ES[8]  ,  XES[8]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFE_7 (  ES[7]  ,  XES[7]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFE_6 (  ES[6]  ,  XES[6]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFE_5 (  ES[5]  ,  XES[5]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFE_4 (  ES[4]  ,  XES[4]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFE_3 (  ES[3]  ,  XES[3]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFE_2 (  ES[2]  ,  XES[2]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFE_1 (  ES[1]  ,  XES[1]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFE_0 (  ES[0]  ,  XES[0]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  BUFS (  ES[27]  ,  XES[27]  ,   { VDD,VSS}    );
endmodule