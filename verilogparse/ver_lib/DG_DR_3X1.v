`include "TECH_DIG.inc"

`timescale 1ps/1fs

module DG_DR_3X1 #( parameter circuit = "sync") (D, R, CLK, QP, VDD, VSS);
  input D,R,CLK;
  output QP;
  input VDD,VSS;

  reg STATE;

  specify
    (negedge CLK *> (QP +: D)) = (`DR_C2Q*`DLY_MLTPLY);
    (R *> QP) = (`DR_C2Q*`DLY_MLTPLY);
  endspecify

  initial
    begin
      STATE = 0;
    end

  always @(negedge CLK or posedge R)
    begin
      if ($time < `INIT_TIME)
        begin
          STATE <= 0;
        end
      else
        if (R)
          begin
            STATE <= 0;
          end
        else
          begin
            STATE <= D;
          end
    end

  assign QP = STATE;

endmodule
