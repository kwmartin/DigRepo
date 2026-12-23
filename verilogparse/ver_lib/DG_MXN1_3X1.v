`include "TECH_DIG.inc"

`timescale 1ps/1fs
module DG_MXN1_3X1 #( parameter circuit = "async") (S,A,B,OUT,VDD,VSS);
  input S,A,B,VDD,VSS;
  output OUT;

  assign #(`MXN1 * `DLY_MLTPLY) OUT = S & ~A | ~S & ~B;

endmodule
