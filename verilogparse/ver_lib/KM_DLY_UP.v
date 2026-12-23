`include "TECH_DIG.inc"

`timescale 1ps/1fs
module KM_DLY_UP #(
  parameter circuit = "async"
) (IN,OUT,VDD,VSS);
  input IN,VDD,VSS;
  output OUT;

  specify
    (IN *> OUT) = (`BF_DLY_UP * `DLY_MLTPLY, `BF_DLY_DN * `DLY_MLTPLY);
  endspecify

  assign OUT =  IN;

endmodule
