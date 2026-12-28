`include "TECH_DIG.inc"

`timescale 1ps/1fs
// Inverting load / toggle / hold multiplexer of the TLD flip-flops, diglib28 TLDMXN_5X1. From its
// transistors: OUT = ~(L ? D : (T ? QN : QP)); L loads D, else T toggles (QN), else hold (QP).
// The delay is DG_MXN1_3X1's (two-input inverting mux), an estimate: not characterized for this circuit.
module DG_TLDMXN_5X1 #( parameter circuit = "async") (L,D,T,QP,QN,OUT,VDD,VSS);
  input L,D,T,QP,QN,VDD,VSS;
  output OUT;

  assign #(`MXN1 * `DLY_MLTPLY) OUT = ~(L ? D : (T ? QN : QP));

endmodule
