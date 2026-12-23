`include "TECH_DIG.inc"

`timescale 1ps/1fs

module FADDR_3X2 #( parameter circuit = "async") (CIN,A,B,SUM,COUT,VDD,VSS);
  input CIN,A,B;
  output SUM,COUT;
  input VDD,VSS;

  specify
    (CIN *> SUM) = (`FA11R*`DLY_MLTPLY, `FA11F*`DLY_MLTPLY);
    (CIN *> COUT) = (`FA12R*`DLY_MLTPLY, `FA12F*`DLY_MLTPLY);
    (A *> SUM) = (`FA21R*`DLY_MLTPLY, `FA21F*`DLY_MLTPLY);
    (A *> COUT) = (`FA22R*`DLY_MLTPLY, `FA22F*`DLY_MLTPLY);
    (B *> SUM) = (`FA31R*`DLY_MLTPLY, `FA31F*`DLY_MLTPLY);
    (B *> COUT) = (`FA32R*`DLY_MLTPLY, `FA32F*`DLY_MLTPLY);
  endspecify

  assign SUM = CIN ^ A ^ B;
  assign COUT = (A & B) | (A & CIN) | (B & CIN);
endmodule
