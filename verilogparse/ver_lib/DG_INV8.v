`include "TECH_DIG.inc"

`timescale 1ps/1fs
module DG_INV8 #( parameter circuit = "async") (IN,OUT,VDD,VSS);
  input IN,VDD,VSS;
  output OUT;

  not #(`INV8 * `DLY_MLTPLY) inv1 (OUT,IN);

endmodule
