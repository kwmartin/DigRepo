`include "TECH_DIG.inc"

`timescale 1ps/1fs

module DG_TILO #( parameter circuit = "async") (OUT,VDD,VSS);
  input VDD,VSS;
  output OUT;

  assign OUT = 0;

endmodule
