`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_tb_lib/sch/TST_CLA16.sch

module TST_CLA16 #(
  parameter circuit = "async"
)
(
  output wire G,
  output wire P,
  output wire [15:0] S,
  output wire CO,
  input wire VDD,VSS,
  input wire CIN,
  input wire [15:0] AN,
  input wire [15:0] BN
);
wire [15:0] A ;
wire P_L ;
wire CO_L ;
wire S0_L ;
wire CI ;
wire S1_L ;
wire S10_L ;
wire S2_L ;
wire S11_L ;
wire S3_L ;
wire [15:0] B ;
wire S12_L ;
wire S4_L ;
wire S13_L ;
wire S5_L ;
wire S14_L ;
wire S6_L ;
wire S15_L ;
wire S7_L ;
wire S8_L ;
wire S9_L ;
wire G_L ;

CLA16 #( .circuit( "async" ) )  CELL (  A[15:0]   ,  B[15:0]   ,  CI  ,  CO  ,  G  ,  P  ,  S[15:0]   ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL7 (  CIN  ,  CI  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL5_15 (  AN[15]  ,  A[15]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL5_14 (  AN[14]  ,  A[14]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL5_13 (  AN[13]  ,  A[13]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL5_12 (  AN[12]  ,  A[12]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL5_11 (  AN[11]  ,  A[11]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL5_10 (  AN[10]  ,  A[10]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL5_9 (  AN[9]  ,  A[9]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL5_8 (  AN[8]  ,  A[8]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL5_7 (  AN[7]  ,  A[7]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL5_6 (  AN[6]  ,  A[6]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL5_5 (  AN[5]  ,  A[5]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL5_4 (  AN[4]  ,  A[4]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL5_3 (  AN[3]  ,  A[3]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL5_2 (  AN[2]  ,  A[2]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL5_1 (  AN[1]  ,  A[1]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL5_0 (  AN[0]  ,  A[0]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL6_15 (  BN[15]  ,  B[15]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL6_14 (  BN[14]  ,  B[14]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL6_13 (  BN[13]  ,  B[13]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL6_12 (  BN[12]  ,  B[12]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL6_11 (  BN[11]  ,  B[11]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL6_10 (  BN[10]  ,  B[10]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL6_9 (  BN[9]  ,  B[9]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL6_8 (  BN[8]  ,  B[8]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL6_7 (  BN[7]  ,  B[7]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL6_6 (  BN[6]  ,  B[6]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL6_5 (  BN[5]  ,  B[5]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL6_4 (  BN[4]  ,  B[4]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL6_3 (  BN[3]  ,  B[3]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL6_2 (  BN[2]  ,  B[2]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL6_1 (  BN[1]  ,  B[1]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL6_0 (  BN[0]  ,  B[0]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL101 (  G  ,  G_L  ,   { VDD,VSS}    );
CAP #( .circuit( "async" ), .value( "5F" ) )  CLD2 (  G_L  ,  VSS  );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL102 (  P  ,  P_L  ,   { VDD,VSS}    );
CAP #( .circuit( "async" ), .value( "5F" ) )  CLD3 (  P_L  ,  VSS  );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL100 (  CO  ,  CO_L  ,   { VDD,VSS}    );
CAP #( .circuit( "async" ), .value( "5F" ) )  CLD1 (  CO_L  ,  VSS  );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL103 (  S[15]  ,  S15_L  ,   { VDD,VSS}    );
CAP #( .circuit( "async" ), .value( "5F" ) )  CLD4 (  S15_L  ,  VSS  );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL104 (  S[14]  ,  S14_L  ,   { VDD,VSS}    );
CAP #( .circuit( "async" ), .value( "5F" ) )  CLD5 (  S14_L  ,  VSS  );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL105 (  S[13]  ,  S13_L  ,   { VDD,VSS}    );
CAP #( .circuit( "async" ), .value( "5F" ) )  CLD6 (  S13_L  ,  VSS  );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL106 (  S[12]  ,  S12_L  ,   { VDD,VSS}    );
CAP #( .circuit( "async" ), .value( "5F" ) )  CLD7 (  S12_L  ,  VSS  );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL107 (  S[11]  ,  S11_L  ,   { VDD,VSS}    );
CAP #( .circuit( "async" ), .value( "5F" ) )  CLD8 (  S11_L  ,  VSS  );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL108 (  S[10]  ,  S10_L  ,   { VDD,VSS}    );
CAP #( .circuit( "async" ), .value( "5F" ) )  CLD9 (  S10_L  ,  VSS  );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL109 (  S[9]  ,  S9_L  ,   { VDD,VSS}    );
CAP #( .circuit( "async" ), .value( "5F" ) )  CLD10 (  S9_L  ,  VSS  );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL110 (  S[8]  ,  S8_L  ,   { VDD,VSS}    );
CAP #( .circuit( "async" ), .value( "5F" ) )  CLD11 (  S8_L  ,  VSS  );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL111 (  S[7]  ,  S7_L  ,   { VDD,VSS}    );
CAP #( .circuit( "async" ), .value( "5F" ) )  CLD12 (  S7_L  ,  VSS  );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL112 (  S[6]  ,  S6_L  ,   { VDD,VSS}    );
CAP #( .circuit( "async" ), .value( "5F" ) )  CLD13 (  S6_L  ,  VSS  );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL113 (  S[5]  ,  S5_L  ,   { VDD,VSS}    );
CAP #( .circuit( "async" ), .value( "5F" ) )  CLD14 (  S5_L  ,  VSS  );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL114 (  S[4]  ,  S4_L  ,   { VDD,VSS}    );
CAP #( .circuit( "async" ), .value( "5F" ) )  CLD15 (  S4_L  ,  VSS  );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL115 (  S[3]  ,  S3_L  ,   { VDD,VSS}    );
CAP #( .circuit( "async" ), .value( "5F" ) )  CLD16 (  S3_L  ,  VSS  );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL116 (  S[2]  ,  S2_L  ,   { VDD,VSS}    );
CAP #( .circuit( "async" ), .value( "5F" ) )  CLD17 (  S2_L  ,  VSS  );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL117 (  S[1]  ,  S1_L  ,   { VDD,VSS}    );
CAP #( .circuit( "async" ), .value( "5F" ) )  CLD18 (  S1_L  ,  VSS  );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL118 (  S[0]  ,  S0_L  ,   { VDD,VSS}    );
CAP #( .circuit( "async" ), .value( "5F" ) )  CLD19 (  S0_L  ,  VSS  );
endmodule