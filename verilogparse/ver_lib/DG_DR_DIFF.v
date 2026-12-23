`include "TECH_DIG.inc"

`timescale 1ps/1fs

module DG_DR_DIFF #( parameter circuit = "sync") (DP, DN, R, CP, CN, QP, QN, VDD, VSS);
  input DP,DN,R,CP,CN;
  output QP,QN;
  input VDD,VSS;

  reg QP;
  wire QN;
  assign QN = ~QP;

  specify
    (CP, CN, DP, DN, R *> QP, QN) = (`DRDIFF_C2Q*`DLY_MLTPLY);
    (negedge CP *> (QP +: DP)) = (`DRDIFF_C2Q*`DLY_MLTPLY);
    (posedge CN *> (QN -: DP)) = (`DRDIFF_C2Q*`DLY_MLTPLY);
    (negedge CP *> (QP +: DN)) = (`DRDIFF_C2Q*`DLY_MLTPLY);
    (posedge CN *> (QN -: DN)) = (`DRDIFF_C2Q*`DLY_MLTPLY);
    (R *> QP) = (`DRDIFF_C2Q*`DLY_MLTPLY);
    (R *> QN) = (`DRDIFF_C2Q*`DLY_MLTPLY);
  endspecify

  initial
    begin
      QP = 0;
    end

  always @(negedge CP or posedge R)
    begin
      if (R)
        begin
          QP <= 0;
        end
      else if ($time < `INIT_TIME)
        begin
          QP = 0;
        end
      else
        QP <= DP;
    end

endmodule
