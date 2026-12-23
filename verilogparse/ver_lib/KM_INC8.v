`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sch/KM_INC8.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sym/KM_INC8.sym

module KM_INC8
#(
  parameter spiceprefix = X,
  parameter circuit = "async"
)
(
  input wire [7:0] A,
  input wire INC,
  output wire [7:0] S,
  output wire CO,
  output wire PN,
  input wire VDD,VSS
);
wire PN0 ;
wire PN1 ;
wire P0 ;
wire P1 ;
wire INV_2 ;
wire CI1 ;
wire CO0 ;

DG_NAND2_2X1 #( .circuit( "async" ) )  NAND0 (  P0  ,  P1  ,  PN  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV0 (  PN0  ,  P0  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV1 (  PN1  ,  P1  ,   { VDD,VSS}    );
KM_INC4 #( .circuit( "async" ) )  INC_0 (  A[3:0]   ,  INC  ,  S[3:0]   ,  CO0  ,  PN0  ,   { VDD,VSS}    );
KM_INC4 #( .circuit( "async" ) )  INC_1 (  A[7:4]   ,  CI1  ,  S[7:4]   ,  CO  ,  PN1  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV2 (  PN0  ,  INV_2  ,   { VDD,VSS}    );
DG_AND2_2X1 #( .circuit( "async" ) )  AND1 (  INC  ,  INV_2  ,  CI1  ,   { VDD,VSS}    );
endmodule