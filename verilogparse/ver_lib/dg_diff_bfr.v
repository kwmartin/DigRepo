`include "TECH_DIG.inc"

`timescale 1ps/10fs
module dg_diff_bfr (dp,dn,qp,qn,vdd,vss);
input dp,dn,vdd,vss;
output qp,qn;

   assign #(20 * `DLY_MLTPLY) qp = dp;
   assign #(20 * `DLY_MLTPLY) qn = dn;

endmodule
