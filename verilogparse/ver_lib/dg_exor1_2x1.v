`include "TECH_DIG.inc"

`timescale 1ps/10fs
module dg_exor1_2x1 (a,b,out,vdd,vss);
input a,b,vdd,vss;
output out;

   assign #(`EXOR1 * `DLY_MLTPLY) out = a & ~b | ~a & b;

endmodule
