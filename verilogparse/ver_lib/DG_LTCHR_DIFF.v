`include "TECH_DIG.inc"

`timescale 1ps/1fs
module DG_LTCHR_DIFF #( parameter circuit = "sync") (DP,DN,R,CP,CN,QP,QN,VDD,VSS);
  input DP,DN,R,CP,CN;
  output QP,QN;
  input VDD,VSS;

  reg QP, QN;

  specify
    (CP,CN,DP,DN *> QP) = (40 * `DLY_MLTPLY);
    (CP,CN,DP,DN *> QN) = (40 * `DLY_MLTPLY);
  endspecify

  initial
    begin
      QP = 0;
      QN = 0;
    end

  always @(DP or CP or DN or CN or R)
    begin
      if (R)
        begin
          QP <= 0;
          QN <= ~0;
        end
      else
        begin
          if (CP & ~CN)
            begin
              QP <= DP;
              QN <= ~DP;
            end
        end
    end

endmodule
