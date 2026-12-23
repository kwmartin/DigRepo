`include "TECH_DIG.inc"

`timescale 1ps/1fs
module KM_ENBL_BFR #(
  parameter circuit = "async"
) (DP,DN,PDP,PDN,QP,QN,VDD,VSS);

  input DP,DN,PDP,PDN,VDD,VSS;
  output QP,QN;

  assign #(`ENBL_BFR * `DLY_MLTPLY)
      QP = (PDP == 0) ? DP : 1'B0,
      QN = (PDP == 0) ? ~DP : 1'B1;

  assign QN = ~QP;
endmodule
