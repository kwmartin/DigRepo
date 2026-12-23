`include "TECH_DIG.inc"

`timescale 1ps/1fs

module DG_JKDS_6X2 #( parameter circuit = "sync") (L,D,J,K,S,CP,QP,QN,VDD,VSS);
  input L,D,J,K,S,CP,VDD,VSS;
  output QP,QN;
  reg QP,QN;

  specify
    (CP, L, D, J, K, S *> QP, QN) = (`JKDS_C2Q*`DLY_MLTPLY);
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
          QP = 0;
          QN = 1;
        end
      else
        if (S)
          begin
            QP <= 1;
            QN <= 0;
          end
        else
          begin
            QP <= L ? D : (QP?~K:J);
            QN <= L ? ~D : (QP?K:~J);
          end
    end

endmodule
