`include "TECH_DIG.inc"

`timescale 1ps/1fs
module DG_BUF16_1X1 #( parameter circuit = "async") (IN,OUT,VDD,VSS);
  input IN,VDD,VSS;
  output OUT;

  buf #(`BUF16 * `DLY_MLTPLY) bfr1 (OUT,IN);

endmodule
