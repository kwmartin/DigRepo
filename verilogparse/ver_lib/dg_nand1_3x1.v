`include "TECH_DIG.inc"

`timescale 1ps/10fs
module dg_nand1_3x1 (a,b,c,out,vdd,vss);
input a,b,c,vdd,vss;
output out;

   assign #(`NAND1_3 * `DLY_MLTPLY) out = ~(a & b &c);

endmodule
