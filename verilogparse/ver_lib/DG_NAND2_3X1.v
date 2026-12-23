`include "TECH_DIG.inc"

`timescale 1ps/1fs
module DG_NAND2_3X1 #( parameter circuit = "async") (A,B,C,OUT,VDD,VSS);
  input A,B,C,VDD,VSS;
  output OUT;

  assign #(`NAND2_3 * `DLY_MLTPLY) OUT = ~(A & B &C);

endmodule
