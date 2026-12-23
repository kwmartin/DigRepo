`include "TECH_DIG.inc"

`timescale 1ps/1fs

module DG_PRPA #( parameter circuit = "async") (
  input wire [3:0] A,
  input wire B0,
  output wire P,
  input wire VDD,VSS
);

  assign #(`PRPA * `DLY_MLTPLY) P = (A[0] | B0) & A[1] & A[2] & A[3];

endmodule
