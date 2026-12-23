`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sch/CLA4.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sym/CLA4.sym

module CLA4
#(
  parameter spiceprefix = X,
  parameter circuit = "async"
)
(
  input wire [3:0] A,
  input wire [3:0] B,
  input wire CI,
  output wire CO,
  output wire G,
  output wire P,
  output wire [3:0] S,
  input wire VDD,VSS
);
wire C0 ;
wire C1 ;
wire G0 ;
wire G1 ;
wire GN ;
wire P0 ;
wire P1 ;
wire CON ;

DG_AND2_2X1 #( .circuit( "async" ) )  AND1 (  P0  ,  P1  ,  P  ,   { VDD,VSS}    );
DG_NAB_C2 #( .circuit( "async" ) )  NAB_C3 (  CI  ,  P  ,  G  ,  CON  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV3 (  CON  ,  CO  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV1 (  GN  ,  G  ,   { VDD,VSS}    );
DG_NAB_C2 #( .circuit( "async" ) )  NAB_C1 (  G0  ,  P1  ,  G1  ,  GN  ,   { VDD,VSS}    );
CLA2 #( .circuit( "async" ) )  CLA2_0 (  A[1:0]   ,  B[1:0]   ,  CI  ,  C0  ,  G0  ,  P0  ,  S[1:0]   ,   { VDD,VSS}    );
CLA2 #( .circuit( "async" ) )  CLA2_1 (  A[3:2]   ,  B[3:2]   ,  C0  ,  C1  ,  G1  ,  P1  ,  S[3:2]   ,   { VDD,VSS}    );
endmodule