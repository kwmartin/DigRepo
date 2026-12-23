`include "TECH_DIG.inc"

`timescale 1ps/1fs

module DG_D_DIFF #( parameter circuit = "sync") (DP, DN, CP, CN, QP, QN, VDD, VSS);
  input DP,DN,CP,CN;
  output QP,QN;
  input VDD,VSS;

  reg QP;
  reg QN;


  specify
    (CP, CN, DP, DN *> QP, QN) = (`DDIFF_C2Q*`DLY_MLTPLY);
    (negedge CP *> (QP +: DP)) = (`DDIFF_C2Q*`DLY_MLTPLY);
    (posedge CN *> (QN -: DP)) = (`DDIFF_C2Q*`DLY_MLTPLY);
    (negedge CP *> (QP +: DN)) = (`DDIFF_C2Q*`DLY_MLTPLY);
    (posedge CN *> (QN -: DN)) = (`DDIFF_C2Q*`DLY_MLTPLY);
  endspecify

  initial
    begin
      QP = 0;
      QN = 1;
    end

  always @(negedge CP)
    begin
      if ($time < `INIT_TIME)
        begin
          QP = 0;
          QN = 1;
        end
      else
        begin
          QP <= DP;
          QN <= ~DP;
        end
    end

endmodule
