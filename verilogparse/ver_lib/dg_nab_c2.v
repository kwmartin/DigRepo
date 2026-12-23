`include "TECH_DIG.inc"

`timescale 1ps/10fs
module dg_nab_c2 (a,b,c,out,vdd,vss);
input a,b,c,vdd,vss;
output out;

   assign #(`NAB_C2 * `DLY_MLTPLY) out = ~(a & b | c);

endmodule
