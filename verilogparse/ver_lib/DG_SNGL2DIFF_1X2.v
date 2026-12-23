`include "TECH_DIG.inc"

`timescale 1ps/1fs
module DG_SNGL2DIFF_1X2 #( parameter circuit = "async") (IN,OUTP,OUTN,VDD,VSS);
  input IN,VDD,VSS;
  output OUTP,OUTN;
  wire OUTP,OUTN;

  // assign #(0 * `DLY_MLTPLY) P =  IN;
  assign #(`S2DIFF_P_R*`DLY_MLTPLY, `S2DIFF_P_F*`DLY_MLTPLY) OUTP =  IN;
  assign #(`S2DIFF_N_R*`DLY_MLTPLY, `S2DIFF_N_F*`DLY_MLTPLY) OUTN = ~IN;
  // buf BF1 (OUTP,IN);
  // not INV1 (OUTN,IN);

endmodule
