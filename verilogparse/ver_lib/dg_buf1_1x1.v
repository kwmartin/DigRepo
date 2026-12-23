`include "TECH_DIG.inc"

`timescale 1ps/10fs
module dg_buf1_1x1 (in,out,vdd,vss);
input in,vdd,vss;
output out;

    buf #(`BUF1 * `DLY_MLTPLY) buf0 (out,in);

endmodule
