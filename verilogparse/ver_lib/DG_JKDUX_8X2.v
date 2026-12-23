`include "TECH_DIG.inc"

`timescale 1ps/1fs

module DG_JKDUX_8X2 #( parameter circuit = "sync") (U,L,D,J,K,Q0,INIT,CLK,QP,QN,VDD,VSS);
  input U,L,D,J,K,Q0,INIT,CLK,VDD,VSS;
  output QP,QN;

  reg QP,QN;

  specify
    (U,L,D,J,K,Q0,INIT,CLK *> QP, QN) = (`JKDUX_C2Q*`DLY_MLTPLY);
  endspecify

  initial
    begin
      QP = 0;
      QN = 1;
    end

  always @(negedge CLK or posedge INIT)
    begin
      if ($time < `INIT_TIME)
        begin
          QP = Q0;
          QN = ~Q0;
        end
      else if (INIT)
        begin
          QP <= Q0;
          QN <= ~Q0;
        end
      else
        begin
          QP <= U ? (L ? D : (QP?~K:J)) : QP;
          QN <= U ? (L ? ~D : (QP?K:~J)) : QN;
        end
    end

endmodule
