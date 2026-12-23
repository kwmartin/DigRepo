`include "TECH_DIG.inc"

`timescale 1ps/1fs
module DG_INV1_1X1 #( parameter circuit = "async") (IN,OUT,VDD,VSS);
  input IN,VDD,VSS;
  output OUT;

  not #(`INV1 * `DLY_MLTPLY) inv1 (OUT,IN);

endmodule
