`include "TECH_DIG.inc"

`timescale 1ps/1fs
module VOTER (PLS1,PLS2,NEG1,NEG2,OP,ON,VDD,VSS);
  input PLS1,PLS2,NEG1,NEG2,VDD,VSS;
  output OP,ON;

  assign #(`VOTER * `DLY_MLTPLY) OP = (PLS1 | PLS2) & NEG1 & NEG2;
  assign #(`VOTER * `DLY_MLTPLY) ON = ~((PLS1 | PLS2) & NEG1 & NEG2);

endmodule
