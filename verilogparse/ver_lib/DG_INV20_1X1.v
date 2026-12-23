`include "TECH_DIG.inc"

`timescale 1ps/1fs
module DG_INV20_1X1 #( parameter circuit = "async") (IN,OUT,VDD,VSS);
  input IN,VDD,VSS;
  output OUT;

  not #(`INV20 * `DLY_MLTPLY) inv1 (OUT,IN);

endmodule
