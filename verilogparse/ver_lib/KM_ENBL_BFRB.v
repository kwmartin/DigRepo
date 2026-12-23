`include "TECH_DIG.inc"

`timescale 1ps/1fs
module KM_ENBL_BFRB (DP,DN,PD,QP,QN,VDD,VSS);
  input DP,DN,PD,VDD,VSS;
  output QP,QN;

  assign #(`ENBL_BFR * `DLY_MLTPLY)
      QP = (PD == 0) ? DP : 1'B0,
      QN = (PD == 0) ? ~DP : 1'B1;

  assign QN = ~QP;
endmodule
