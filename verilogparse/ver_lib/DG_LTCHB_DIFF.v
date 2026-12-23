`include "TECH_DIG.inc"

`timescale 1ps/1fs
module DG_LTCHB_DIFF #(
  parameter circuit = "sync"
) (DP,DN,RP,RN,CP,CN,QOP,QON,VDD,VSS);
  input DP,DN,RP,RN,CP,CN;
  output QOP,QON;
  input VDD,VSS;
  
  reg QP, QN;

  assign QOP = QP;
  assign QON = QN;

  specify 
    (CP,CN,DP,DN *> QOP) = (40 * `DLY_MLTPLY);
    (CP,CN,DP,DN *> QON) = (40 * `DLY_MLTPLY);
  endspecify

  initial begin
    QP = 0;
    QN = 0;
  end

  always @(DP or CP or DN or CN or RP) begin
      if (RP) begin
      QP <= 0;
      QN <= 1;
      end
    else if (CP & ~CN) begin
      QP <= DP;
      QN <= ~DP;
    end
  end

endmodule
