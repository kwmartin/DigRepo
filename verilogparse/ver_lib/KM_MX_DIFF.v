`include "TECH_DIG.inc"

`timescale 1ps/1fs
module KM_MX_DIFF #(
  parameter circuit = "async"
) (SP,SN,AP,AN,BP,BN,OP,ON,VDD,VSS);
input SP,SN,AP,AN,BP,BN,VDD,VSS;
output OP,ON;

   assign #(`MX_DIFF * `DLY_MLTPLY) OP = SP & AP | ~SP & BP;
   assign #(`MX_DIFF * `DLY_MLTPLY) ON = ~(SP & AP | ~SP & BP);

endmodule
