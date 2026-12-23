`include "TECH_DIG.inc"

`timescale 1ps/1fs

module DG_DER_3X2 #( parameter circuit = "sync") (D, R, CLK, QP, QN, VDD, VSS);
  input D,R,CLK;
  output QP,QN;
  input VDD,VSS;

  // Self-clock-gated D flip-flop with reset; ungated twin DG_DR_3X2.
  // ENBL is the EXOR of D and STATE, continuous as in the circuit, so data
  // that arrives while CLK is high is taken at that falling edge, like
  // DG_DR_3X2. CLKB is the gated internal clock, CLK & ENBL: two edges per
  // state change.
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
      CLKB = 0;
      chngs = 0;
    end

  always @(D or STATE)
    ENBL = (D != STATE);

  always @(CLK or ENBL)
    CLKB <= CLK & ENBL;

  always @(negedge CLK or posedge R)
    begin
      if ($time < `INIT_TIME)
        STATE <= 0;
      else if (R)
        STATE <= 0;
      else if (ENBL)
        begin
          chngs = chngs + 1;
          STATE <= D;
        end
    end

  assign QP = STATE;
  assign QN = ~STATE;

endmodule
