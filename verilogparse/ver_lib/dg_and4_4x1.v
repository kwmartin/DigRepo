`include "TECH_DIG.inc"

`timescale 1ps/10fs
module dg_and4_4x1 (a,b,c,d,out,vdd,vss);
input a,b,c,d,vdd,vss;
output out;

   assign #(`AND4_4 * `DLY_MLTPLY) out = a & b & c & d;

endmodule
