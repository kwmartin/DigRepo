`include "TECH_DIG.inc"

`timescale 1ps/1fs

module DG_PRGT4 #( parameter circuit = "async") (
  input wire [3:0] A,
  input wire [3:0] B,
  output wire P,
  input wire VDD,VSS
);

  assign #(`PRGT4 * `DLY_MLTPLY) P = (A[0] | B[0]) & (A[1] | B[1]) & (A[2] | B[2]) & (A[3] | B[3]);

endmodule
