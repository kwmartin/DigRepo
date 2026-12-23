`include "TECH_DIG.inc"

`timescale 1ps/1fs

module DG_JKS_5X2 #( parameter circuit = "sync") (J,K,S,CP,CN,QP,QN,VDD,VSS);
  input J,K,S,CP,CN,VDD,VSS;
  output QP,QN;
  reg QP,QN;

  specify
    (CP, CN, J, K, S *> QP, QN) = (`JKS_C2Q*`DLY_MLTPLY);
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
            QP <= QP?~K:J;
            QN <= QP?K:~J;
          end
    end

endmodule
