`include "TECH_DIG.inc"

`timescale 1ps/10fs
module dg_mxn1_3x1 (s,a,b,out,vdd,vss);
input s,a,b,vdd,vss;
output out;

   assign #(`MXN1 * `DLY_MLTPLY) out = s & ~a | ~s & ~b;

endmodule
