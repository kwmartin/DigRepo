`include "TECH_DIG.inc"

`timescale 1ps/1fs
module DG_DIFF_BFRE #( parameter circuit = "async") (ENBL,DP,DN,OP,ON,VDD,VSS);
  input ENBL,DP,DN,VDD,VSS;
  output OP,ON;

  assign #(24 * `DLY_MLTPLY) OP = ENBL == 1 ? DP : 0;
  assign #(24 * `DLY_MLTPLY) ON = ENBL == 1 ? DN : 1;

endmodule
