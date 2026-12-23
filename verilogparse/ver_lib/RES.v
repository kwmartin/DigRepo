`include "TECH_DIG.inc"

`timescale 1ps/1fs
module RES #(
  parameter circuit = "async"
) (P, N);
  input P;
  output N;

  assign N = P;

endmodule
