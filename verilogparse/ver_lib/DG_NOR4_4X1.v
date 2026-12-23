`include "TECH_DIG.inc"

`timescale 1ps/1fs
module DG_NOR4_4X1 #( parameter circuit = "async") (A,B,C,D,OUT,VDD,VSS);
  input A,B,C,D,VDD,VSS;
  output OUT;

  assign #(`NOR4_4 * `DLY_MLTPLY) OUT = ~(A | B | C | D);

endmodule
