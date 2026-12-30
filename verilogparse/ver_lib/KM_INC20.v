`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sch/KM_INC20.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sym/KM_INC20.sym

module KM_INC20
#(
  parameter spiceprefix = X,
  parameter circuit = "async"
)
(
  input wire [19:0] A,
  input wire INC,
  output wire [19:0] S,
  output wire CO,
  input wire VDD,VSS
);
wire PN0 ;
wire PN1 ;
wire PN2 ;
wire CI1 ;
wire CI2 ;
wire CO0 ;
wire CO1 ;
wire N360 ;
wire N386 ;

DG_NOR1_2X1 #( .circuit( "async" ) )  NOR0 (  PN0  ,  PN1  ,  N360  ,   { VDD,VSS}    );
DG_AND2_2X1 #( .circuit( "async" ) )  AND1 (  INC  ,  N360  ,  CI2  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV0 (  PN0  ,  N386  ,   { VDD,VSS}    );
DG_AND2_2X1 #( .circuit( "async" ) )  AND0 (  INC  ,  N386  ,  CI1  ,   { VDD,VSS}    );
KM_INC4 #( .circuit( "async" ) )  INC_0 (  A[3:0]   ,  INC  ,  S[3:0]   ,  CO0  ,  PN0  ,   { VDD,VSS}    );
KM_INC8 #( .circuit( "async" ) )  INC_1 (  A[11:4]   ,  CI1  ,  S[11:4]   ,  CO1  ,  PN1  ,   { VDD,VSS}    );
KM_INC8 #( .circuit( "async" ) )  INC_2 (  A[19:12]   ,  CI2  ,  S[19:12]   ,  CO  ,  PN2  ,   { VDD,VSS}    );
endmodule