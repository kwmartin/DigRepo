`include "TECH_DIG.inc"

`timescale 1ps/10fs
module dg_mx_4x1 (s3,s2,s1,s0,d3,d2,d1,d0,out,vdd,vss);
input s3,s2,s1,s0,d3,d2,d1,d0,vdd,vss;
output out;

assign #(`MX_4X1 * `DLY_MLTPLY)
    out = (s0 == 1) ? d0 : 1'bz,
    out = (s1 == 1) ? d1 : 1'bz,
    out = (s2 == 1) ? d2 : 1'bz,
    out = (s3 == 1) ? d3 : 1'bz;
endmodule
