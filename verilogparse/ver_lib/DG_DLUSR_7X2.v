`include "TECH_DIG.inc"

`timescale 1ps/1fs

module DG_DLUSR_7X2 #( parameter circuit = "sync") (U,L,LI,D,INIT,I_D,CLK,QP,QN,VDD,VSS);
  input U,L,LI,D,INIT,I_D,CLK,VDD,VSS;
  output QP,QN;
  reg QP,QN;

  specify
    (U,L,LI,D,INIT,I_D,CLK *> QP, QN) = (`DLUSR_C2Q*`DLY_MLTPLY);
  endspecify

  initial
    begin
      QP = I_D;
      QN = ~I_D;
    end

  always @(negedge CLK or posedge INIT)
    begin
      if ($time < `INIT_TIME)
        begin
          QP = I_D;
          QN = ~I_D;
        end
      else
        if (INIT)
          begin
            QP <= I_D;
            QN <= ~I_D;
          end
        else
          begin
            QP <= U ? (L ? LI : D) : QP;
            QN <= U ? (L ? ~LI : ~D) : QN;
          end
    end

endmodule
