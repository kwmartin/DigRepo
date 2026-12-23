`include "TECH_DIG.inc"

`timescale 1ps/1fs

module DG_TS_3X2 #( parameter circuit = "sync") (T,S,CP,QP,QN,VDD,VSS);
  input T,S,CP,VDD,VSS;
  output QP,QN;
  reg QP,QN;

  specify
    (CP, T, S *> QP, QN) = (`TS_C2Q*`DLY_MLTPLY);
  endspecify

  initial
    begin
      QP = 1;
      QN = 0;
    end

  always @(negedge CP or posedge S)
    begin
      if ($time < `INIT_TIME)
        begin
          QP = 1;
          QN = 0;
        end
      else
        if (S)
          begin
            QP <= 1;
            QN <= 0;
          end
        else
          begin
            QP <= (T?QN:QP);
            QN <= (T?QP:QN);
          end
    end

endmodule
