`include "TECH_DIG.inc"

`timescale 1ps/1fs

module DG_DER1_3X2 #( parameter circuit = "sync") (D, R, CLK, QP, QN, VDD, VSS);
  input D,R,CLK;
  output QP,QN;
  input VDD,VSS;

  reg STATE;
  reg ENBL;
  reg CLKB;
  integer chngs;

  specify
    (negedge CLK *> (QP +: D)) = (`DR_C2Q*`DLY_MLTPLY);
    (R *> QP) = (`DR_C2Q*`DLY_MLTPLY);
    (R *> QN) = (`DR_C2Q*`DLY_MLTPLY);
  endspecify

  initial
    begin
      STATE = 0;
      ENBL = 0;
      chngs = 0;
    end

  always @(CLK or posedge R)
    begin
      if ($time < `INIT_TIME)
        begin
          STATE <= 0;
          ENBL <= 0;
        end
      else
        if (R)
          begin
            STATE <= 0;
          end
        else
          begin
          if (STATE != D)
            begin
              ENBL <= 1;
              CLKB <= CLK;
              if (!CLK)
                chngs = chngs + 1;
            end
          else
            begin
              ENBL <= 0;
            end
          if (!CLK && ENBL)
            begin
              STATE <= D;
            end
          end
    end

  assign QP = STATE;
  assign QN = ~STATE;

endmodule
