`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sch/CLA32.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sym/CLA32.sym

module CLA32
#(
  parameter spiceprefix = X,
  parameter circuit = "async"
)
(
  input wire [31:0] A,
  input wire [31:0] B,
  input wire CI,
  output wire CO,
  output wire G,
  output wire P,
  output wire [31:0] S,
  input wire VDD,VSS
);
wire C0 ;
wire C1 ;
wire G0 ;
wire G1 ;
wire P0 ;
wire P1 ;
wire N380 ;
wire N397 ;
wire N503 ;

DG_AND2_2X1 #( .circuit( "async" ) )  AND1 (  P0  ,  P1  ,  P  ,   { VDD,VSS}    );
DG_NAB_C2 #( .circuit( "async" ) )  NAB_C3 (  CI  ,  N503  ,  G  ,  N380  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV3 (  N380  ,  CO  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV1 (  N397  ,  G  ,   { VDD,VSS}    );
DG_NAB_C2 #( .circuit( "async" ) )  NAB_C1 (  G0  ,  P1  ,  G1  ,  N397  ,   { VDD,VSS}    );
CLA16 #( .circuit( "async" ) )  CALA16_0 (  A[15:0]   ,  B[15:0]   ,  CI  ,  C0  ,  G0  ,  P0  ,  S[15:0]   ,   { VDD,VSS}    );
CLA16 #( .circuit( "async" ) )  CLA16_1 (  A[31:16]   ,  B[31:16]   ,  C0  ,  C1  ,  G1  ,  P1  ,  S[31:16]   ,   { VDD,VSS}    );
DG_AND2_2X1 #( .circuit( "async" ) )  AND2 (  P0  ,  P1  ,  N503  ,   { VDD,VSS}    );
endmodule