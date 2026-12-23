`include "TECH_DIG.inc"

`timescale 1ps/1fs

module DG_DFFR_4X2 #( parameter circuit = "sync") (D, R, CP, CN, QP, QN, VDD, VSS);
  input D,R,CP,CN;
  output QP,QN;
  input VDD,VSS;

  reg QP,QN;

  specify
    (negedge CP *> (QP +: D)) = (`DFFR_C2Q*`DLY_MLTPLY);
    (posedge CN *> (QN -: D)) = (`DFFR_C2Q*`DLY_MLTPLY);
    (R *> QP) = (`DFFR_C2Q*`DLY_MLTPLY);
    (R *> QN) = (`DFFR_C2Q*`DLY_MLTPLY);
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
            QP <= D;
            QN <= ~D;
          end
    end

endmodule
