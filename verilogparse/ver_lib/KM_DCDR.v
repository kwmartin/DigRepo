`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sch/KM_DCDR.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sym/KM_DCDR.sym

module KM_DCDR
#(
  parameter spiceprefix = X,
  parameter circuit = "async"
)
(
  input wire [1:0] D,
  output wire [2:0] S,
  input wire VDD,VSS
);
DG_OR2_2X1 #( .circuit( "async" ) )  OR_0 (  D[1]  ,  D[0]  ,  S[0]  ,   { VDD,VSS}    );
DG_BUF2_1X1 #( .circuit( "async" ) )  BUF_1 (  D[1]  ,  S[1]  ,   { VDD,VSS}    );
DG_AND2_2X1 #( .circuit( "async" ) )  AND_2 (  D[1]  ,  D[0]  ,  S[2]  ,   { VDD,VSS}    );
endmodule