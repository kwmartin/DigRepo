`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_tb_lib/sch/TST_PRPA.sch

module TST_PRPA #(
  parameter circuit = "async"
)
(
  output wire P,
  input wire VDD,VSS,
  input wire [3:0] AN,
  input wire B0N
);
wire P_L ;
wire [3:0] A ;
wire B0 ;

DG_PRPA #( .circuit( "async" ) )  CELL (  A[3:0]   ,  B0  ,  P  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL5_3 (  AN[3]  ,  A[3]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL5_2 (  AN[2]  ,  A[2]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL5_1 (  AN[1]  ,  A[1]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL5_0 (  AN[0]  ,  A[0]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL6 (  B0N  ,  B0  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL100 (  P  ,  P_L  ,   { VDD,VSS}    );
CAP #( .circuit( "async" ), .value( "5F" ) )  CLD1 (  P_L  ,  VSS  );
endmodule