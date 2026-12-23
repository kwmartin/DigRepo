`include "TECH_DIG.inc"

`timescale 1ps/1fs

module DG_LTCH_3X1 #( parameter circuit = "sync") (D,CP,CN,QP,VDD,VSS);
  input D,CP,CN;
  output QP;
  input VDD,VSS;

  reg QP;

  specify
    (CP,CN,D *> QP) = (`L1_C2Q*`DLY_MLTPLY);
  endspecify

  initial
    begin
      QP = 0;
    end

  always @(D or CP or CN)
    begin
      if (CP & ~CN)
        begin
          QP <= D;
        end
    end

endmodule
