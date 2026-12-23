`include "TECH_DIG.inc"

`timescale 1ps/1fs
module DG_TL_FF #( parameter circuit = "sync") (L,D,TN,R,CP,QP,QN,VDD,VSS);
  input L,D,TN,R,CP,VDD,VSS;
  output QP,QN;
  reg QP,QN;

  specify
    (CP, L, D, TN, R *> QP, QN) = (`TDB_C2Q*`DLY_MLTPLY);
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
            QP <= L ? D : (~TN?QN:QP);
            QN <= L ? ~D : (~TN?QP:QN);
          end
    end

endmodule
