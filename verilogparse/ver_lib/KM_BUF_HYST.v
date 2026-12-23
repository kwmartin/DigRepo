`include "TECH_DIG.inc"

`timescale 1ps/1fs
module KM_BUF_HYST (IN,OUT,VDD,VSS);
  input IN,VDD,VSS;
output OUT;

    assign #(`BUF_HYST * `DLY_MLTPLY) OUT = IN;

endmodule
