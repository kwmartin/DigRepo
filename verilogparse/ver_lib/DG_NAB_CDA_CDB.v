`include "TECH_DIG.inc"

`timescale 1ps/1fs

module DG_NAB_CDA_CDB #( parameter circuit = "async") (A,B,C,D,OUT,VDD,VSS);
  input A,B,C,D,VDD,VSS;
  output OUT;

  assign #(`NAB_CDA_CDB * `DLY_MLTPLY) OUT = ~((A & B) | ((A | B) & C & D));

endmodule
