`include "TECH_DIG.inc"

`timescale 1ps/10fs
module dg_nor2_2x1 (a,b,out,vdd,vss);
input a,b,vdd,vss;
output out;

   assign #(`NOR2_2 * `DLY_MLTPLY) out = ~(a | b);

endmodule
