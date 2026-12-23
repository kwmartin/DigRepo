`include "TECH_DIG.inc"

`timescale 1ps/10fs
module dg_s2diff_1x2 (in,qp,qn,vdd,vss);
input in,vdd,vss;
output qp,qn;
wire qp,qn;

   // assign #(0 * `DLY_MLTPLY) p =  in;
   assign #(20 * `DLY_MLTPLY) qp =  in; // not checked by simulation
   assign #(20 * `DLY_MLTPLY) qn = ~in;
   // buf bf1 (qp,in);
   // not inv1 (qn,in);

endmodule
