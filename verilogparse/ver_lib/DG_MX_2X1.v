`include "TECH_DIG.inc"

`timescale 1ps/1fs

module DG_MX_2X1 #( parameter circuit = "async") (
  input wire [1:0] S,
  input wire [1:0] D,
  output wire OUT,
  input wire VDD,VSS
);
  // S, D are buses to match the symbol, which connects by position;
  // VDD,VSS last. ANSI header: parse_ast.py does not handle a width on
  // a separate `input [1:0] S;` declaration: no .mod file is written then.

  assign #(`MX_2X1 * `DLY_MLTPLY)
         OUT = (S[0] == 1) ? D[0] : 1'BZ,
         OUT = (S[1] == 1) ? D[1] : 1'BZ;
endmodule
