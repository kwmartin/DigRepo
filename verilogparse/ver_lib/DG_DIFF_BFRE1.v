`include "TECH_DIG.inc"

`timescale 1ps/1fs
// Differential buffer with enable, diglib28 DIFF_BFRE1: the logic of DG_DIFF_BFRE; the circuit has no
// cross-coupled inverters between OP and ON. From its transistors: OP = ENBL & DP, ON = ~ENBL | DN.
// The delay is DG_DIFF_BFRE's, not characterized for this circuit.
module DG_DIFF_BFRE1 #( parameter circuit = "async") (ENBL,DP,DN,OP,ON,VDD,VSS);
  input ENBL,DP,DN,VDD,VSS;
  output OP,ON;

  assign #(24 * `DLY_MLTPLY) OP = ENBL == 1 ? DP : 0;
  assign #(24 * `DLY_MLTPLY) ON = ENBL == 1 ? DN : 1;

endmodule
