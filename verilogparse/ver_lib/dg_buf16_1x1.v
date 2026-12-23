`include "TECH_DIG.inc"

`timescale 1ps/10fs
module dg_buf16_1x1 (in,out,vdd,vss);
input in,vdd,vss;
output out;

    buf #(`BUF16 * `DLY_MLTPLY) buf0 (out,in);

endmodule
