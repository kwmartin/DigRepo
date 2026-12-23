`include "TECH_DIG.inc"

`timescale 1ps/1fs

module DG_DVD2_2X1 #( parameter circuit = "sync") (CP,CN,QP,VDD,VSS);
  input CP,CN,VDD,VSS;
  output QP;
  reg QP;

  specify
    (negedge CP *> (QP : CP)) = (`DVD2_C2Q*`DLY_MLTPLY);
  endspecify

  initial
    begin
      QP = 0;
    end

  always @(negedge CP or posedge CN)
    begin
      QP <= ~QP;
    end

endmodule
