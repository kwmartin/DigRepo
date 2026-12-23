`include "TECH_DIG.inc"

`timescale 1ps/1fs

module HADDRC #( parameter circuit = "async") (CIN,A,ZERO,SUM,COUT,VDD,VSS);
  input   CIN,A,ZERO;
  output  SUM,COUT;
  input   VDD,VSS;

  specify
    (CIN *> SUM) = (`HC11R*`DLY_MLTPLY, `HC11F*`DLY_MLTPLY);
    (CIN *> COUT) = (`HC12R*`DLY_MLTPLY, `HC12F*`DLY_MLTPLY);
    (A *> SUM) = (`HC21R*`DLY_MLTPLY, `HC21F*`DLY_MLTPLY);
    (A *> COUT) = (`HC22R*`DLY_MLTPLY, `HC22F*`DLY_MLTPLY);
    (ZERO *> SUM) = (`HC31R*`DLY_MLTPLY, `HC31F*`DLY_MLTPLY);
  endspecify

  assign SUM = ~(CIN ^ A) & ~ZERO;
  assign COUT = CIN | A;
endmodule
