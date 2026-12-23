`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_tb_lib/sch/TST_CLA2.sch

module TST_CLA2 #(
  parameter circuit = "async"
)
(
  output wire G,
  output wire P,
  output wire [1:0] S,
  output wire CO,
  input wire VDD,VSS,
  input wire CIN,
  input wire [1:0] AN,
  input wire [1:0] BN
);
wire P_L ;
wire CO_L ;
wire [1:0] A ;
wire S0_L ;
wire CI ;
wire S1_L ;
wire [1:0] B ;
wire G_L ;

CLA2 #( .circuit( "async" ) )  CELL (  A[1:0]   ,  B[1:0]   ,  CI  ,  CO  ,  G  ,  P  ,  S[1:0]   ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL7 (  CIN  ,  CI  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL5_1 (  AN[1]  ,  A[1]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL5_0 (  AN[0]  ,  A[0]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL6_1 (  BN[1]  ,  B[1]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL6_0 (  BN[0]  ,  B[0]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL101 (  G  ,  G_L  ,   { VDD,VSS}    );
CAP #( .circuit( "async" ), .value( "5F" ) )  CLD2 (  G_L  ,  VSS  );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL102 (  P  ,  P_L  ,   { VDD,VSS}    );
CAP #( .circuit( "async" ), .value( "5F" ) )  CLD3 (  P_L  ,  VSS  );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL100 (  CO  ,  CO_L  ,   { VDD,VSS}    );
CAP #( .circuit( "async" ), .value( "5F" ) )  CLD1 (  CO_L  ,  VSS  );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL103 (  S[1]  ,  S1_L  ,   { VDD,VSS}    );
CAP #( .circuit( "async" ), .value( "5F" ) )  CLD4 (  S1_L  ,  VSS  );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL104 (  S[0]  ,  S0_L  ,   { VDD,VSS}    );
CAP #( .circuit( "async" ), .value( "5F" ) )  CLD5 (  S0_L  ,  VSS  );
endmodule