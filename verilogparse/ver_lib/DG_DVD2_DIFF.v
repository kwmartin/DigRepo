`include "TECH_DIG.inc"

`timescale 1ps/1fs

module DG_DVD2_DIFF #( parameter circuit = "sync") (CP,CN,QP,QN,VDD,VSS);
  input CP,CN,VDD,VSS;
  output QP,QN;
  reg QP,QN;

  specify
    (negedge CP *> (QP : CP)) = (`DVD2_C2Q*`DLY_MLTPLY);
    (posedge CN *> (QN : CN)) = (`DVD2_C2Q*`DLY_MLTPLY);
  endspecify

  initial
    begin
      QP = 0;
      QN = 1;
    end

  always @(negedge CP or posedge CN)
    begin
      QP <= ~QP;
      QN <= QP;
    end

endmodule
