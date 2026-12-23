`include "TECH_DIG.inc"

`timescale 1ps/10fs
module dg_inv6 (in,out,vdd,vss);
input in,vdd,vss;
output out;

    not #(`INV6 * `DLY_MLTPLY) inv (out,in);

endmodule
