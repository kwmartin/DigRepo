`include "TECH_DIG.inc"

`timescale 1ps/1fs

module DG_DX_4X2 #( parameter circuit = "sync") (D,INIT,D0,CLK,QP,QN,VDD,VSS);
  input D,INIT,D0,CLK,VDD,VSS;
  output QP,QN;

  // D flip-flop with asynchronous load; ungated twin of DG_DEX_4X2.
  // On the falling edge of CLK: Q <= D; INIT (high) loads D0 (Q <= D0).
  // CLKB, the internal clock, follows CLK on every edge; STATE is the
  // stored value.
  reg STATE;
  reg CLKB;
  integer chngs;

  specify
    (CLK, D, INIT, D0 *> QP, QN) = (`DX_C2Q*`DLY_MLTPLY);
  endspecify

  initial
    begin
      STATE = D0;
      CLKB = 0;
      chngs = 0;
    end

  always @(CLK)
    CLKB <= CLK;

  always @(negedge CLK or posedge INIT)
    begin
      if ($time < `INIT_TIME || INIT)
        STATE <= D0;
      else if (STATE != D)
        begin
          chngs = chngs + 1;
          STATE <= D;
        end
    end

  assign QP = STATE;
  assign QN = ~STATE;

endmodule
