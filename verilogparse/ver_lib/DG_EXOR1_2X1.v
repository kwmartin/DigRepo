`include "TECH_DIG.inc"

`timescale 1ps/1fs
module DG_EXOR1_2X1 #( parameter circuit = "async") (A,B,OUT,VDD,VSS);
  input A,B,VDD,VSS;
  output OUT;

  assign #(`EXOR1_R * `DLY_MLTPLY, `EXOR1_F * `DLY_MLTPLY) OUT = A & ~B | ~A & B;

endmodule
