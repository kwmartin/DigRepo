`include "TECH_DIG.inc"

`timescale 1ps/1fs
module KM_NAB_C_DIFF #(
  parameter circuit = "async"
) (AP,AN,BP,BN,CP,CN,OP,ON,VDD,VSS);
input AP,AN,BP,BN,CP,CN,VDD,VSS;
output OP,ON;

   assign #(`NAB_C_DIFF * `DLY_MLTPLY) OP = ~(AP & BP | CP);
   assign #(`NAB_C_DIFF * `DLY_MLTPLY) ON = (AP & BP | CP);

endmodule
