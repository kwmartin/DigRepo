`include "TECH_DIG.inc"

`timescale 1ps/1fs
module EXOR_DIFF #(
  parameter circuit = "async"
) (AP,AN,BP,BN,OP,ON,VDD,VSS);
  input AP,AN,BP,BN,VDD,VSS;
  output OP,ON;

  assign #(`EXOR_DIFF * `DLY_MLTPLY) OP = AP & ~BP | ~AP & BP;
  assign #(`EXOR_DIFF * `DLY_MLTPLY) ON = ~(AP & ~BP | ~AP & BP);

endmodule
