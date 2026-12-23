`include "TECH_DIG.inc"

`timescale 1ps/1fs
module DG_BSMX8 (SLCT, A7, A6, A5, A4, A3, A2, A1, A0,
            B7, B6, B5, B4, B3, B2, B1, B0,
            O7, O6, O5, O4, O3, O2, O1, O0,
            VDD, VSS);

  input SLCT, A7, A6, A5, A4, A3, A2, A1, A0,
      B7, B6, B5, B4, B3, B2, B1, B0,
      VDD, VSS;

  output wire O7, O6, O5, O4, O3, O2, O1, O0;
  
  specify
    (SLCT, A7, A6, A5, A4, A3, A2, A1, A0,
        B7, B6, B5, B4, B3, B2, B1, B0 *>
        O7, O6, O5, O4, O3, O2, O1, O0) = (`MX_1_8X1*`DLY_MLTPLY); // NOT ACCURATE
  endspecify

  assign {O7, O6, O5, O4, O3, O2, O1, O0} = SLCT ? {A7, A6, A5, A4, A3, A2, A1, A0} :
                            {B7, B6, B5, B4, B3, B2, B1, B0};

endmodule
