`include "TECH_DIG.inc"

`timescale 1ps/1fs
module ENBL_BFRC #(
  parameter circuit = "async"
) (DP,DN,ENP,ENN,QP,QN,VDD,VSS);
  input DP,DN,ENP,ENN,VDD,VSS;
  output QP,QN;

  assign #(`ENBL_BFR * `DLY_MLTPLY)
      QP = (ENP == 1) ? DP : 1'B0,
      QN = (ENP == 1) ? ~DP : 1'B1;

endmodule
