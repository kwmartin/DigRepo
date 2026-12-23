`include "TECH_DIG.inc"

`timescale 1ps/1fs
module DG_HV2LV #(
  parameter circuit = "async"
) (IN,OUT,VDDH,VDD,VSS);
  input IN,VDDH,VDD,VSS;
  output OUT;

  assign #(`HV2LV * `DLY_MLTPLY) OUT =  IN;

endmodule
