`include "TECH_DIG.inc"

`timescale 1ps/1fs

module DG_TR_3X2 #( parameter circuit = "sync") (T,R,CP,QP,QN,VDD,VSS);
  input T,R,CP,VDD,VSS;
  output QP,QN;
  reg QP,QN;

  specify
    (CP, T, R *> QP, QN) = (`TR_C2Q*`DLY_MLTPLY);
  endspecify

  initial
    begin
      QP = 0;
      QN = 1;
    end

  always @(negedge CP or posedge R)
    begin
      if ($time < `INIT_TIME)
        begin
          QP = 0;
          QN = 1;
        end
      else
        if (R)
          begin
            QP <= 0;
            QN <= 1;
          end
        else
          begin
            QP <= (T?QN:QP);
            QN <= (T?QP:QN);
          end
    end

endmodule
