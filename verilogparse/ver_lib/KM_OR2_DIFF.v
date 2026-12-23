`include "TECH_DIG.inc"

`timescale 1ps/1fs
module KM_OR2_DIFF #(
  parameter circuit = "async"
) (AP,AN,BP,BN,OP,ON,VDD,VSS);
input AP,AN,BP,BN,VDD,VSS;
output OP,ON;

   assign #(`OR2_DIFF * `DLY_MLTPLY) OP = AP | BP;
   assign #(`OR2_DIFF * `DLY_MLTPLY) ON = ~(AP | BP);

endmodule
