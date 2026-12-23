`include "TECH_DIG.inc"

`timescale 1ps/1fs

module DG_NABC_ABD #( parameter circuit = "async") (A,B,C,D,OUT,VDD,VSS);
  input A,B,C,D,VDD,VSS;
  output OUT;

  assign #(`NABC_ABD * `DLY_MLTPLY) OUT = ~(A & B & (C | D));

endmodule
