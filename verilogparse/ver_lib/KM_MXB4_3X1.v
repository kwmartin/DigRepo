`include "TECH_DIG.inc"

`timescale 1ps/1fs
module KM_MXB4_3X1 #(
  parameter circuit = "async"
) (SN,A,B,OUT,VDD,VSS);
input SN,A,B,VDD,VSS;
output OUT;

   assign #(`MXB4 * `DLY_MLTPLY) OUT = ~SN & A | SN & B;

endmodule
