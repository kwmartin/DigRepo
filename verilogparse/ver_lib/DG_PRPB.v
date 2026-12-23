`include "TECH_DIG.inc"

`timescale 1ps/1fs

module DG_PRPB #( parameter circuit = "async") (
  input wire [3:0] A,
  output wire P,
  input wire VDD,VSS
);

  assign #(`PRPB * `DLY_MLTPLY) P = A[0] & A[1] & A[2] & A[3];

endmodule
