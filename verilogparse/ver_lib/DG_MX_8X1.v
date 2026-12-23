`include "TECH_DIG.inc"

`timescale 1ps/1fs

module DG_MX_8X1 #( parameter circuit = "async") (
  input wire [7:0] S,
  input wire [7:0] D,
  output wire OUT,
  input wire VDD,VSS
);

  assign #(`MX_8X1 * `DLY_MLTPLY)
         OUT = (S[0] == 1) ? D[0] : 1'BZ,
         OUT = (S[1] == 1) ? D[1] : 1'BZ,
         OUT = (S[2] == 1) ? D[2] : 1'BZ,
         OUT = (S[3] == 1) ? D[3] : 1'BZ,
         OUT = (S[4] == 1) ? D[4] : 1'BZ,
         OUT = (S[5] == 1) ? D[5] : 1'BZ,
         OUT = (S[6] == 1) ? D[6] : 1'BZ,
         OUT = (S[7] == 1) ? D[7] : 1'BZ;
endmodule
