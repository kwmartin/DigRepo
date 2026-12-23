`include "TECH_DIG.inc"

module DG_INV16_1X1 #( parameter circuit = "async") (IN,OUT,VDD,VSS);
  input IN,VDD,VSS;
  output OUT;

  not #(`INV16 * `DLY_MLTPLY) inv1 (OUT,IN);

endmodule
