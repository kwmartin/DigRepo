`include "TECH_DIG.inc"

`timescale 1ps/1fs

module DG_TDUR_6X2 #( parameter circuit = "sync") (U,L,D,T,R,CLK,QP,QN,VDD,VSS);
  input U,L,D,T,R,CLK,VDD,VSS;
  output QP,QN;

  reg QP,QN;

  specify
    (CLK, U, L, D, T, R *> QP, QN) = (`JKDUR_C2Q*`DLY_MLTPLY);
  endspecify

  initial
    begin
      QP = 0;
      QN = 1;
    end

  always @(negedge CLK or posedge R)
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
            QP <= U ? (L ? D : (T?QN:QP)) : QP;
            QN <= U ? (L ? ~D : (T?QP:QN)) : QN;
          end
    end

endmodule
