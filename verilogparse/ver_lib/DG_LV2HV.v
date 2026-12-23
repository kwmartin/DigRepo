`include "TECH_DIG.inc"

`timescale 1ps/1fs
module DG_LV2HV #(
  parameter circuit = "async"
) (IN,OUT,VDDH,VDD,VSS);
  input IN,VDDH,VDD,VSS;
  output OUT;

  assign #(`LV2HV * `DLY_MLTPLY) OUT =  IN;

endmodule
