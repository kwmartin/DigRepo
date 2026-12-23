`include "TECH_DIG.inc"

`timescale 1ps/1fs

module DG_JKR_5X2 #( parameter circuit = "sync") (J,K,R,CP,CN,QP,QN,VDD,VSS);
  input J,K,R,CP,CN,VDD,VSS;
  output QP,QN;

  reg QP,QN;

  specify
    (CP, CN, J, K, R *> QP, QN) = (`JKR_C2Q*`DLY_MLTPLY);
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
            QP <= QP?~K:J;
            QN <= QP?K:~J;
          end
    end

endmodule
