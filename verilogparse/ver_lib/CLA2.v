`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sch/CLA2.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sym/CLA2.sym

module CLA2
#(
  parameter spiceprefix = X,
  parameter circuit = "async"
)
(
  input wire [1:0] A,
  input wire [1:0] B,
  input wire CI,
  output wire CO,
  output wire G,
  output wire P,
  output wire [1:0] S,
  input wire VDD,VSS
);
wire G0 ;
wire G1 ;
wire P0 ;
wire P1 ;
wire CON ;
wire C_0 ;
wire C_1 ;
wire N397 ;

DG_AND2_2X1 #( .circuit( "async" ) )  AND1 (  P0  ,  P1  ,  P  ,   { VDD,VSS}    );
CLA1 #( .circuit( "async" ) )  CLA1_0 (  A[0]  ,  B[0]  ,  CI  ,  C_0  ,  G0  ,  P0  ,  S[0]  ,   { VDD,VSS}    );
CLA1 #( .circuit( "async" ) )  CLA1_1 (  A[1]  ,  B[1]  ,  C_0  ,  C_1  ,  G1  ,  P1  ,  S[1]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV3 (  CON  ,  CO  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV1 (  N397  ,  G  ,   { VDD,VSS}    );
DG_NAB_C2 #( .circuit( "async" ) )  NAB_C1 (  G0  ,  P1  ,  G1  ,  N397  ,   { VDD,VSS}    );
DG_NA_BCD #( .circuit( "async" ) )  GT_1 (  G  ,  CI  ,  P0  ,  P1  ,  CON  ,   { VDD,VSS}    );
endmodule