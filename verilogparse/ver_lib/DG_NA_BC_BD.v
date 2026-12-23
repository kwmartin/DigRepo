`include "TECH_DIG.inc"

`timescale 1ps/1fs

module DG_NA_BC_BD #( parameter circuit = "async") (A,B,C,D,OUT,VDD,VSS);
  input A,B,C,D,VDD,VSS;
  output OUT;

  assign #(`NA_BC_BD * `DLY_MLTPLY) OUT = ~(A | (B & (C | D)));

endmodule
