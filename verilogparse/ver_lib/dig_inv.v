
`timescale 1ps/1fs
module DG_INV (IN,OUT,VDD,VSS);
  input IN,VDD,VSS;
  output OUT;

  not #(13.4 * 1.0) inv1 (OUT,IN);

endmodule
