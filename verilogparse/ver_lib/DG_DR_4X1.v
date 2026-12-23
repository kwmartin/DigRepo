`include "TECH_DIG.inc"

`timescale 1ps/1fs

module DG_DR_4X1 #( parameter circuit = "sync") (D, R, CP, CN, QP, VDD, VSS);
  input D,R,CP,CN;
  output QP;
  input VDD,VSS;

  reg QP;

  specify
    (negedge CP *> (QP +: D)) = (`DR_C2Q*`DLY_MLTPLY);
    (R *> QP) = (`DR_C2Q*`DLY_MLTPLY);
  endspecify

  initial
    begin
      QP = 0;
    end

  always @(negedge CP or posedge R)
    begin
      if ($time < `INIT_TIME)
        begin
          QP = 0;
        end
      else
        if (R)
          begin
            QP <= 0;
          end
        else
          begin
            QP <= D;
          end
    end

endmodule
