`include "TECH_DIG.inc"

`timescale 1ps/1fs
module KM_AND2_DIFF #(
  parameter circuit = "async"
) (AP,AN,BP,BN,OP,ON,VDD,VSS);
input AP,AN,BP,BN,VDD,VSS;
output OP,ON;

   assign #(`AND2_DIFF * `DLY_MLTPLY) OP = AP & BP;
   assign #(`AND2_DIFF * `DLY_MLTPLY) ON = ~(AP & BP);

endmodule
