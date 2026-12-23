`include "TECH_DIG.inc"

`timescale 1ps/1fs
module DG_SE2DIFF_1X2 #( parameter circuit = "async") (IN,ENBL,OUTP,OUTN,VDD,VSS);
  input IN,ENBL,VDD,VSS;
  output OUTP,OUTN;
  wire OUTP,OUTN;

  // assign #(0 * `DLY_MLTPLY) P =  IN;
  assign #(20 * `DLY_MLTPLY) OUTP = ENBL == 1 ? IN : 0; // not CHECKED BY SIMULATION
  assign #(20 * `DLY_MLTPLY) OUTN = ENBL == 1 ? ~IN : 1;

endmodule
