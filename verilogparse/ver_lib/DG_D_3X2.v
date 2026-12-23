`include "TECH_DIG.inc"

`timescale 1ps/1fs

module DG_D_3X2 #( parameter circuit = "sync") (D, CP, CN, QP, QN, VDD, VSS);
  input D,CP,CN;
  output QP,QN;
  input VDD,VSS;

  reg QP,QN;

  specify
    (negedge CP *> (QP +: D)) = (`D_C2Q*`DLY_MLTPLY);
    (posedge CN *> (QN -: D)) = (`D_C2Q*`DLY_MLTPLY);
  endspecify

  initial
    begin
      QP = 0;
      QN = 1;
    end

  always @(negedge CP)
    begin
      if ($time < `INIT_TIME)
        begin
          QP = 0;
          QN = 1;
        end
      else
        begin
          QP <= D;
          QN <= ~D;
        end
    end

endmodule
