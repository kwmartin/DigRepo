`include "TECH_DIG.inc"

`timescale 1ps/1fs
module DG_EXNOR1_2X1 #( parameter circuit = "async") (A,B,OUT,VDD,VSS);
  input A,B,VDD,VSS;
  output OUT;

  assign #(`EXNOR1 * `DLY_MLTPLY) OUT = A & B | ~A & ~B;

endmodule
