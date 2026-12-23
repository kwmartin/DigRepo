`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_tb_lib/sch/TST_PRGT4.sch

module TST_PRGT4 #(
  parameter circuit = "async"
)
(
  output wire P,
  input wire VDD,VSS,
  input wire [3:0] AN,
  input wire [3:0] BN
);
wire P_L ;
wire [3:0] A ;
wire [3:0] B ;

DG_PRGT4 #( .circuit( "async" ) )  CELL (  A[3:0]   ,  B[3:0]   ,  P  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL5_3 (  AN[3]  ,  A[3]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL5_2 (  AN[2]  ,  A[2]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL5_1 (  AN[1]  ,  A[1]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL5_0 (  AN[0]  ,  A[0]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL6_3 (  BN[3]  ,  B[3]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL6_2 (  BN[2]  ,  B[2]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL6_1 (  BN[1]  ,  B[1]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL6_0 (  BN[0]  ,  B[0]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL100 (  P  ,  P_L  ,   { VDD,VSS}    );
CAP #( .circuit( "async" ), .value( "5F" ) )  CLD1 (  P_L  ,  VSS  );
endmodule