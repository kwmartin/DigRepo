`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sch/CLA1.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sym/CLA1.sym

module CLA1
#(
  parameter spiceprefix = X,
  parameter circuit = "async"
)
(
  input wire A,
  input wire B,
  input wire CI,
  output wire CO,
  output wire G,
  output wire P,
  output wire S,
  input wire VDD,VSS
);
DG_OR2_2X1 #( .circuit( "async" ) )  OR1 (  A  ,  B  ,  P  ,   { VDD,VSS}    );
DG_AND2_2X1 #( .circuit( "async" ) )  AND1 (  A  ,  B  ,  G  ,   { VDD,VSS}    );
FADDR_3X2 #( .circuit( "async" ) )  FADDR1 (  CI  ,  A  ,  B  ,  S  ,  CO  ,   { VDD,VSS}    );
endmodule