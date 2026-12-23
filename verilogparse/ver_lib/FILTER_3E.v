`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sch/FILTER_3E.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sym/FILTER_3E.sym

module FILTER_3E
#(
  parameter spiceprefix = X,
  parameter circuit = "subcirc"
)
(
  input wire [23:0] X,
  input wire INIT,
  input wire CLK,
  output wire [23:0] OUT,
  input wire VDD,VSS
);
wire [23:0] S2 ;
wire [23:0] S4 ;
wire [24:0] SUM4 ;
wire [24:0] CRY1 ;
wire [23:0] R3 ;
wire [23:0] S3 ;
wire [23:0] R1 ;
wire [23:0] QN3 ;
wire [24:0] SUM2 ;
wire [24:0] CRY4 ;
wire [24:0] CRY2 ;
wire R1B ;
wire R3B ;
wire R4B ;
wire [23:0] QN4 ;
wire [24:0] CRY3 ;
wire G1 ;
wire G2 ;
wire G3 ;
wire G4 ;
wire P1 ;
wire P2 ;
wire P3 ;
wire P4 ;
wire XB ;
wire [23:0] R2 ;
wire [23:0] QN1 ;
wire [23:0] S1 ;
wire [23:0] Z ;
wire [24:0] SUM1 ;
wire [24:0] SUM3 ;
wire CO1 ;
wire CO2 ;
wire CO3 ;
wire CO4 ;
wire [23:0] QN2 ;

CSA24_A2S1 #( .circuit( "async" ) )  CSA1 (  R1[23:0]   ,   { XB,XB,X[23],X[22],X[21],X[20],X[19],X[18],X[17],X[16],X[15],X[14],X[13],X[12],X[11],X[10],X[9],X[8],X[7],X[6],X[5],X[4],X[3],X[2]}    ,  CRY1[24:0]   ,   { R3B,R3B,R3[23],R3[22],R3[21],R3[20],R3[19],R3[18],R3[17],R3[16],R3[15],R3[14],R3[13],R3[12],R3[11],R3[10],R3[9],R3[8],R3[7],R3[6],R3[5],R3[4],R3[3],R3[2]}    ,  SUM1[24:0]   ,   { VDD,VSS}    );
CLA24 #( .circuit( "async" ) )  CPA1 (  SUM1[23:0]   ,  CRY1[23:0]   ,  Z[0]  ,  CO1  ,  G1  ,  P1  ,  S1[23:0]   ,   { VDD,VSS}    );
KM_REXS24 #( .circuit( "sync" ) )  REG1 (  CLK  ,  INIT  ,  S1[23:0]   ,  QN1[23:0]   ,  R1[23:0]   ,  Z[23:0]   ,   { VDD,VSS}    );
CSA24_A2S1 #( .circuit( "async" ) )  CSA2 (  R2[23:0]   ,   { R1B,R1B,R1[23],R1[22],R1[21],R1[20],R1[19],R1[18],R1[17],R1[16],R1[15],R1[14],R1[13],R1[12],R1[11],R1[10],R1[9],R1[8],R1[7],R1[6],R1[5],R1[4],R1[3],R1[2]}    ,  CRY2[24:0]   ,   { R3B,R3B,R3[23],R3[22],R3[21],R3[20],R3[19],R3[18],R3[17],R3[16],R3[15],R3[14],R3[13],R3[12],R3[11],R3[10],R3[9],R3[8],R3[7],R3[6],R3[5],R3[4],R3[3],R3[2]}    ,  SUM2[24:0]   ,   { VDD,VSS}    );
CLA24 #( .circuit( "async" ) )  CPA2 (  SUM2[23:0]   ,  CRY2[23:0]   ,  Z[0]  ,  CO2  ,  G2  ,  P2  ,  S2[23:0]   ,   { VDD,VSS}    );
KM_REXS24 #( .circuit( "sync" ) )  REG2 (  CLK  ,  INIT  ,  S2[23:0]   ,  QN2[23:0]   ,  R2[23:0]   ,  Z[23:0]   ,   { VDD,VSS}    );
CSA24_A3 #( .circuit( "async" ) )  CSA3 (  SUM2[23:0]   ,  CRY2[23:0]   ,  CRY3[24:0]   ,   { XB,XB,X[23],X[22],X[21],X[20],X[19],X[18],X[17],X[16],X[15],X[14],X[13],X[12],X[11],X[10],X[9],X[8],X[7],X[6],X[5],X[4],X[3],X[2]}    ,  SUM3[24:0]   ,   { VDD,VSS}    );
CLA24 #( .circuit( "async" ) )  CPA3 (  SUM3[23:0]   ,  CRY3[23:0]   ,  Z[0]  ,  CO3  ,  G3  ,  P3  ,  S3[23:0]   ,   { VDD,VSS}    );
KM_REXS24 #( .circuit( "sync" ) )  REG3 (  CLK  ,  INIT  ,  S3[23:0]   ,  QN3[23:0]   ,  R3[23:0]   ,  Z[23:0]   ,   { VDD,VSS}    );
CSA24_A2S1 #( .circuit( "async" ) )  CSA4 (  OUT[23:0]   ,   { R3B,R3B,R3[23],R3[22],R3[21],R3[20],R3[19],R3[18],R3[17],R3[16],R3[15],R3[14],R3[13],R3[12],R3[11],R3[10],R3[9],R3[8],R3[7],R3[6],R3[5],R3[4],R3[3],R3[2]}    ,  CRY4[24:0]   ,   { R4B,R4B,OUT[23],OUT[22],OUT[21],OUT[20],OUT[19],OUT[18],OUT[17],OUT[16],OUT[15],OUT[14],OUT[13],OUT[12],OUT[11],OUT[10],OUT[9],OUT[8],OUT[7],OUT[6],OUT[5],OUT[4],OUT[3],OUT[2]}    ,  SUM4[24:0]   ,   { VDD,VSS}    );
CLA24 #( .circuit( "async" ) )  CPA4 (  SUM4[23:0]   ,  CRY4[23:0]   ,  Z[0]  ,  CO4  ,  G4  ,  P4  ,  S4[23:0]   ,   { VDD,VSS}    );
KM_REXS24 #( .circuit( "sync" ) )  REG4 (  CLK  ,  INIT  ,  S4[23:0]   ,  QN4[23:0]   ,  OUT[23:0]   ,  Z[23:0]   ,   { VDD,VSS}    );
DG_BUF16_1X1 #( .circuit( "async" ) )  BUF_X (  X[23]  ,  XB  ,   { VDD,VSS}    );
DG_BUF16_1X1 #( .circuit( "async" ) )  BUF_R3 (  R3[23]  ,  R3B  ,   { VDD,VSS}    );
DG_BUF16_1X1 #( .circuit( "async" ) )  BUF_R1 (  R1[23]  ,  R1B  ,   { VDD,VSS}    );
DG_BUF16_1X1 #( .circuit( "async" ) )  BUF_R4 (  OUT[23]  ,  R4B  ,   { VDD,VSS}    );
DG_TILO #( .circuit( "async" ) )  TILO_23 (  Z[23]  ,   { VDD,VSS}    );
DG_TILO #( .circuit( "async" ) )  TILO_22 (  Z[22]  ,   { VDD,VSS}    );
DG_TILO #( .circuit( "async" ) )  TILO_21 (  Z[21]  ,   { VDD,VSS}    );
DG_TILO #( .circuit( "async" ) )  TILO_20 (  Z[20]  ,   { VDD,VSS}    );
DG_TILO #( .circuit( "async" ) )  TILO_19 (  Z[19]  ,   { VDD,VSS}    );
DG_TILO #( .circuit( "async" ) )  TILO_18 (  Z[18]  ,   { VDD,VSS}    );
DG_TILO #( .circuit( "async" ) )  TILO_17 (  Z[17]  ,   { VDD,VSS}    );
DG_TILO #( .circuit( "async" ) )  TILO_16 (  Z[16]  ,   { VDD,VSS}    );
DG_TILO #( .circuit( "async" ) )  TILO_15 (  Z[15]  ,   { VDD,VSS}    );
DG_TILO #( .circuit( "async" ) )  TILO_14 (  Z[14]  ,   { VDD,VSS}    );
DG_TILO #( .circuit( "async" ) )  TILO_13 (  Z[13]  ,   { VDD,VSS}    );
DG_TILO #( .circuit( "async" ) )  TILO_12 (  Z[12]  ,   { VDD,VSS}    );
DG_TILO #( .circuit( "async" ) )  TILO_11 (  Z[11]  ,   { VDD,VSS}    );
DG_TILO #( .circuit( "async" ) )  TILO_10 (  Z[10]  ,   { VDD,VSS}    );
DG_TILO #( .circuit( "async" ) )  TILO_9 (  Z[9]  ,   { VDD,VSS}    );
DG_TILO #( .circuit( "async" ) )  TILO_8 (  Z[8]  ,   { VDD,VSS}    );
DG_TILO #( .circuit( "async" ) )  TILO_7 (  Z[7]  ,   { VDD,VSS}    );
DG_TILO #( .circuit( "async" ) )  TILO_6 (  Z[6]  ,   { VDD,VSS}    );
DG_TILO #( .circuit( "async" ) )  TILO_5 (  Z[5]  ,   { VDD,VSS}    );
DG_TILO #( .circuit( "async" ) )  TILO_4 (  Z[4]  ,   { VDD,VSS}    );
DG_TILO #( .circuit( "async" ) )  TILO_3 (  Z[3]  ,   { VDD,VSS}    );
DG_TILO #( .circuit( "async" ) )  TILO_2 (  Z[2]  ,   { VDD,VSS}    );
DG_TILO #( .circuit( "async" ) )  TILO_1 (  Z[1]  ,   { VDD,VSS}    );
DG_TILO #( .circuit( "async" ) )  TILO_0 (  Z[0]  ,   { VDD,VSS}    );
endmodule