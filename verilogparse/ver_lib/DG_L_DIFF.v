`include "TECH_DIG.inc"

`timescale 1ps/1fs

module DG_L_DIFF #( parameter circuit = "sync") (DP,DN,CP,CN,QP,QN,VDD,VSS);
  input DP,DN,CP,CN;
  output QP,QN;
  input VDD,VSS;

  reg QP, QN;

  specify
    (CP,CN,DP,DN *> QP) = (40 * `DLY_MLTPLY);  // not CHECKED BY SIMULATION
    (CP,CN,DP,DN *> QN) = (40 * `DLY_MLTPLY);
  endspecify

  initial
    begin
      QP = 0;
      QN = 0;
    end

  always @(DP or CP or DN or CN)
    begin
      if (CP & ~CN)
        begin
          QP <= DP;
          QN <= ~DP;
        end
    end

endmodule
