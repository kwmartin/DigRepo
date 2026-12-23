`include "TECH_DIG.inc"

`timescale 1ps/1fs

module DG_DS_4X2 #( parameter circuit = "sync") (D, S, CP, CN, QP, QN, VDD, VSS);
  input D,S,CP,CN;
  output QP,QN;
  input VDD,VSS;

  reg QP,QN;

  specify
    (negedge CP *> (QP +: D)) = (`DS_C2Q*`DLY_MLTPLY);
    (posedge CN *> (QN -: D)) = (`DS_C2Q*`DLY_MLTPLY);
    (S *> QP) = (`DS_C2Q*`DLY_MLTPLY);
    (S *> QN) = (`DS_C2Q*`DLY_MLTPLY);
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
            QP <= D;
            QN <= ~D;
          end
    end

endmodule
