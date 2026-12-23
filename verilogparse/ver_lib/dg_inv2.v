`include "TECH_DIG.inc"

`timescale 1ps/10fs
module dg_inv2 (in,out,vdd,vss);
input in,vdd,vss;
output out;

    not #(`INV2 * `DLY_MLTPLY) inv (out,in);

endmodule
