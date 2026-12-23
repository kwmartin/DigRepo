`include "TECH_DIG.inc"

`timescale 1ps/1fs

module DG_DS_3X2 #( parameter circuit = "sync") (D, S, CLK, QP, QN, VDD, VSS);
  input D,S,CLK;
  output QP,QN;
  input VDD,VSS;

  // Ungated twin of DG_DES_3X2 (SimLib Flip_Flops.md): CLKB, the internal
  // clock, follows CLK on every edge; STATE is the stored value.
  reg STATE;
  reg CLKB;
  integer chngs;

  specify
    (negedge CLK *> (QP +: D)) = (`DS_C2Q*`DLY_MLTPLY);
    (S *> QP) = (`DS_C2Q*`DLY_MLTPLY);
    (S *> QN) = (`DS_C2Q*`DLY_MLTPLY);
  endspecify

  initial
    begin
      STATE = 1;
      chngs = 0;
    end

  always @(CLK or posedge S)
    begin
      if ($time < `INIT_TIME)
        begin
          STATE <= 1;
        end
      else
        begin
        if (S)
          begin
            STATE <= 1;
          end
        else
          begin
          CLKB <= CLK;
          if (!CLK)
            begin
            if (STATE != D)
              begin
                chngs = chngs + 1;
                STATE <= D;
              end
            end
          end
        end
    end

  assign QP = STATE;
  assign QN = ~STATE;

endmodule
