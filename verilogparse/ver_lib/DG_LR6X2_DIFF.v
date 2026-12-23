`include "TECH_DIG.inc"

`timescale 1ps/1fs

module DG_LR6X2_DIFF #( parameter circuit = "sync") (DP,DN,RP,RN,CP,CN,QP,QN,VDD,VSS);
  input DP,DN,RP,RN,CP,CN;
  output QP,QN;
  input VDD,VSS;

  reg QP, QN;

  specify
    (CP,CN,DP,DN *> QP) = (15 * `DLY_MLTPLY);  // Not by sim
    (CP,CN,DP,DN *> QN) = (15 * `DLY_MLTPLY);
  endspecify

  initial
    begin
      QP = 0;
      QN = 0;
    end

  always @(DP or CP or DN or CN or RP)
    begin
      if (RP)
        begin
          QP <= 0;
          QN <= ~0;
        end
      else if (CP & ~CN)
        begin
          QP <= DP;
          QN <= ~DP;
        end
    end

endmodule
