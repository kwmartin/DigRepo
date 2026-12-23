`include "TECH_DIG.inc"

`timescale 1ps/1fs
module DG_DIFF_BFR #( parameter circuit = "async") (DP,DN,OP,ON,VDD,VSS);
  input DP,DN,VDD,VSS;
  output OP,ON;

  assign #(20 * `DLY_MLTPLY) OP = DP;
  assign #(20 * `DLY_MLTPLY) ON = DN;

endmodule
