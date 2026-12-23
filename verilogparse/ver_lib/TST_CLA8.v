`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_tb_lib/sch/TST_CLA8.sch

module TST_CLA8 #(
  parameter circuit = "async"
)
(
  output wire G,
  output wire P,
  output wire [7:0] S,
  output wire CO,
  input wire VDD,VSS,
  input wire CIN,
  input wire [7:0] AN,
  input wire [7:0] BN
);
wire P_L ;
wire CO_L ;
wire [7:0] A ;
wire S0_L ;
wire CI ;
wire S1_L ;
wire S2_L ;
wire S3_L ;
wire [7:0] B ;
wire S4_L ;
wire S5_L ;
wire S6_L ;
wire S7_L ;
wire G_L ;

CLA8 #( .circuit( "async" ) )  CELL (  A[7:0]   ,  B[7:0]   ,  CI  ,  CO  ,  G  ,  P  ,  S[7:0]   ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL7 (  CIN  ,  CI  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL5_7 (  AN[7]  ,  A[7]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL5_6 (  AN[6]  ,  A[6]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL5_5 (  AN[5]  ,  A[5]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL5_4 (  AN[4]  ,  A[4]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL5_3 (  AN[3]  ,  A[3]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL5_2 (  AN[2]  ,  A[2]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL5_1 (  AN[1]  ,  A[1]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL5_0 (  AN[0]  ,  A[0]  ,   { VDD,VSS}    );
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
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL103 (  S[7]  ,  S7_L  ,   { VDD,VSS}    );
CAP #( .circuit( "async" ), .value( "5F" ) )  CLD4 (  S7_L  ,  VSS  );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL104 (  S[6]  ,  S6_L  ,   { VDD,VSS}    );
CAP #( .circuit( "async" ), .value( "5F" ) )  CLD5 (  S6_L  ,  VSS  );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL105 (  S[5]  ,  S5_L  ,   { VDD,VSS}    );
CAP #( .circuit( "async" ), .value( "5F" ) )  CLD6 (  S5_L  ,  VSS  );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL106 (  S[4]  ,  S4_L  ,   { VDD,VSS}    );
CAP #( .circuit( "async" ), .value( "5F" ) )  CLD7 (  S4_L  ,  VSS  );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL107 (  S[3]  ,  S3_L  ,   { VDD,VSS}    );
CAP #( .circuit( "async" ), .value( "5F" ) )  CLD8 (  S3_L  ,  VSS  );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL108 (  S[2]  ,  S2_L  ,   { VDD,VSS}    );
CAP #( .circuit( "async" ), .value( "5F" ) )  CLD9 (  S2_L  ,  VSS  );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL109 (  S[1]  ,  S1_L  ,   { VDD,VSS}    );
CAP #( .circuit( "async" ), .value( "5F" ) )  CLD10 (  S1_L  ,  VSS  );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL110 (  S[0]  ,  S0_L  ,   { VDD,VSS}    );
CAP #( .circuit( "async" ), .value( "5F" ) )  CLD11 (  S0_L  ,  VSS  );
endmodule