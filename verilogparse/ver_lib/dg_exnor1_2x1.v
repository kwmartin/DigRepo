`include "TECH_DIG.inc"

`timescale 1ps/10fs
module dg_exnor1_2x1 (a,b,out,vdd,vss);
input a,b,vdd,vss;
output out;

   assign #(`EXNOR1 * `DLY_MLTPLY) out = a & b | ~a & ~b;

endmodule
