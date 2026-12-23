`include "TECH_DIG.inc"

`timescale 1ps/1fs

module DG_EMX_4X1 #( parameter circuit = "async") (
  input wire ENBL,
  input wire [3:0] S,
  input wire [3:0] D,
  output wire OUT,
  input wire VDD,VSS
);
  // S, D are buses to match the symbol, which connects by position;
  // VDD,VSS last. ANSI header: parse_ast.py does not handle a width on
  // a separate `input [3:0] S;` declaration: no .mod file is written then.

  assign #(`EMX_4X1 * `DLY_MLTPLY)
         OUT = (ENBL == 1) ? ((S[0] == 1) ? D[0] : 1'BZ) : 1'B0,
         OUT = (ENBL == 1) ? ((S[1] == 1) ? D[1] : 1'BZ) : 1'B0,
         OUT = (ENBL == 1) ? ((S[2] == 1) ? D[2] : 1'BZ) : 1'B0,
         OUT = (ENBL == 1) ? ((S[3] == 1) ? D[3] : 1'BZ) : 1'B0;
endmodule
