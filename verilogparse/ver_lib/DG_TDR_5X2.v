`include "TECH_DIG.inc"

`timescale 1ps/1fs

module DG_TDR_5X2 #( parameter circuit = "sync") (L,D,T,R,CP,QP,QN,VDD,VSS);
  input L,D,T,R,CP,VDD,VSS;
  output QP,QN;
  reg QP,QN;

  specify
    (CP, L, D, T, R *> QP, QN) = (`TDR_C2Q*`DLY_MLTPLY);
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
            QP <= L ? D : (T?QN:QP);
            QN <= L ? ~D : (T?QP:QN);
          end
    end

endmodule
