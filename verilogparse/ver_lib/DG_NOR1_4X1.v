`include "TECH_DIG.inc"

`timescale 1ps/1fs
module DG_NOR1_4X1 #( parameter circuit = "async") (A,B,C,D,OUT,VDD,VSS);
  input A,B,C,D,VDD,VSS;
  output OUT;

  assign #(`NOR1_4 * `DLY_MLTPLY) OUT = ~(A | B | C | D);

endmodule
