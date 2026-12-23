`include "TECH_DIG.inc"

`timescale 1ps/1fs

module DG_LR_4X2 #( parameter circuit = "sync") (L, D, R, CLK, QP, QN, VDD, VSS);
  input L,D,R,CLK;
  output QP,QN;
  input VDD,VSS;

  // Self-clock-gated LR flip-flop with initialization to D.

  reg STATE;
  reg CLKB;
  integer chngs;
  wire L0_IN;

  specify
    (CLK, L, D, R *> QP, QN) = (`DLR_C2Q*`DLY_MLTPLY);
  endspecify

  assign L0_IN = (L ? D : STATE);

  initial
    begin
      STATE = D;
      CLKB = 0;
      chngs = 0;
    end

  always @(CLK or posedge R)
    begin
      if ($time < `INIT_TIME)
        STATE <= D;
      if (R)
        begin
          STATE <= D;
        end
      else
        begin
        CLKB <= CLK;
        if (!CLK)
          begin
          if (STATE != L0_IN)
            begin
              chngs = chngs + 1;
              STATE <= L0_IN;
            end
          end
        end
    end

  assign QP = STATE;
  assign QN = ~STATE;

endmodule
