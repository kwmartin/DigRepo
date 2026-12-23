`include "TECH_DIG.inc"

`timescale 1ps / 1fs
module TST_DLUSR_7X2
(
  output wire QP,
  output wire QN,
  input wire CLK,
  input wire INIT,
  input wire L,
  input wire LI,
  input wire U,
  input wire I_D,
  input wire VDD,VSS
);
DG_DLUSR_7X2  DLUSR (  U  ,  L  ,  LI  ,  QN  ,  INIT  ,  I_D  ,  CLK  ,  QP  ,  QN  ,   { VDD,VSS}    );
// subcirc //
endmodule
