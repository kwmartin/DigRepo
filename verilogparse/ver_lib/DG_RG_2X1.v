`include "TECH_DIG.inc"

`timescale 1ps/1fs

module DG_RG_2X1 #( parameter circuit = "sync") (D, CLK, QP, VDD, VSS);
  input D,CLK;
  output QP;
  input VDD,VSS;

  reg STATE;

  specify
    (negedge CLK *> (QP +: D)) = (`RG_C2Q*`DLY_MLTPLY);
  endspecify

  initial
    begin
      STATE = 0;
    end

  always @(negedge CLK)
    begin
      if ($time < `INIT_TIME)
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
