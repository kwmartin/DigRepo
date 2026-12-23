`include "TECH_DIG.inc"

`timescale 1ps/1fs

module HADDRB #( parameter circuit = "async") (CIN,A,SUM,COUT,VDD,VSS);
  input   CIN,A;
  output  SUM,COUT;
  input   VDD,VSS;

  specify
    (CIN *> SUM) = (`HB11R*`DLY_MLTPLY, `HB11F*`DLY_MLTPLY);
    (CIN *> COUT) = (`HB12R*`DLY_MLTPLY, `HB12F*`DLY_MLTPLY);
    (A *> SUM) = (`HB21R*`DLY_MLTPLY, `HB21F*`DLY_MLTPLY);
    (A *> COUT) = (`HB22R*`DLY_MLTPLY, `HB22F*`DLY_MLTPLY);
  endspecify

  assign SUM = ~(CIN ^ A);
  assign COUT = CIN | A;
endmodule
