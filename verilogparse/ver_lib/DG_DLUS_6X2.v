`include "TECH_DIG.inc"

`timescale 1ps/1fs

module DG_DLUS_6X2 #( parameter circuit = "sync") (U,L,LI,D,S,CP,QP,QN,VDD,VSS);
  input U,L,LI,D,S,CP,VDD,VSS;
  output QP,QN;
  reg QP,QN;

  specify
    (CP, U, L, LI, D, S *> QP, QN) = (`DLUS_C2Q*`DLY_MLTPLY);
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
            QP <= U ? (L ? LI : D) : QP;
            QN <= U ? (L ? ~LI : ~D) : QN;
          end
    end

endmodule
