`include "TECH_DIG.inc"

`timescale 1ps/1fs
module KM_DLY #(
  parameter circuit = "async"
) (IN,OUT,VDD,VSS);
  input IN,VDD,VSS;
output OUT;

  assign #(`BF_DLY_UP * `DLY_MLTPLY) OUT = IN;

endmodule
