`include "TECH_DIG.inc"

`timescale 1ps/1fs

module HADDR_2X2 #( parameter circuit = "async") (CIN,A,SUM,COUT,VDD,VSS);
  input CIN,A;
  output SUM,COUT;
  input VDD,VSS;

  specify
    (CIN *> SUM) = (`HA11R*`DLY_MLTPLY, `HA11F*`DLY_MLTPLY);
    (CIN *> COUT) = (`HA12R*`DLY_MLTPLY, `HA12F*`DLY_MLTPLY);
    (A *> SUM) = (`HA21R*`DLY_MLTPLY, `HA21F*`DLY_MLTPLY);
    (A *> COUT) = (`HA22R*`DLY_MLTPLY, `HA22F*`DLY_MLTPLY);
  endspecify

  assign SUM = CIN ^ A;
  assign COUT = CIN & A;
endmodule
