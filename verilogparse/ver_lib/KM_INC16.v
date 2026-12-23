`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sch/KM_INC16.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sym/KM_INC16.sym

module KM_INC16
#(
  parameter spiceprefix = X,
  parameter circuit = "async"
)
(
  input wire [15:0] A,
  input wire INC,
  output wire [15:0] S,
  output wire CO,
  input wire VDD,VSS
);
wire PN0 ;
wire PN1 ;
wire PN2 ;
wire PN3 ;
wire CO0 ;
wire CO1 ;
wire CO2 ;

KM_INC4 #( .circuit( "async" ) )  INC_0 (  A[3:0]   ,  INC  ,  S[3:0]   ,  CO0  ,  PN0  ,   { VDD,VSS}    );
KM_INC4 #( .circuit( "async" ) )  INC_1 (  A[7:4]   ,  CO0  ,  S[7:4]   ,  CO1  ,  PN1  ,   { VDD,VSS}    );
KM_INC4 #( .circuit( "async" ) )  INC_3 (  A[15:12]   ,  CO2  ,  S[15:12]   ,  CO  ,  PN3  ,   { VDD,VSS}    );
KM_INC4 #( .circuit( "async" ) )  INC_2 (  A[11:8]   ,  CO1  ,  S[11:8]   ,  CO2  ,  PN2  ,   { VDD,VSS}    );
endmodule