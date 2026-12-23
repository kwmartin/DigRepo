`include "TECH_DIG.inc"

`timescale 1ps/1fs
module DG_MX2_3X1 #( parameter circuit = "async") (S,A,B,OUT,VDD,VSS);
  input S,A,B,VDD,VSS;
  output OUT;

  assign #(`MX2_R * `DLY_MLTPLY, `MX2_F * `DLY_MLTPLY) OUT = S & A | ~S & B;

endmodule
