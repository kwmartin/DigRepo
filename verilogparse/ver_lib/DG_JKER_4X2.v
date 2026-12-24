`include "TECH_DIG.inc"

`timescale 1ps/1fs

module DG_JKER_4X2 #( parameter circuit = "sync") (J,K,R,CP,QP,QN,VDD,VSS);
  input J,K,R,CP,VDD,VSS;
  output QP,QN;

  // Self-clock-gated JK flip-flop with reset; ungated twin DG_JKR_4X2.
  // On the falling edge of CP: Q <= Q ? ~K : J; R (high) forces Q = 0.
  // L0_IN is the next value; ENBL compares it with STATE continuously, as
  // the circuit's EXOR does; CLKB = CP & ENBL, the gated internal clock.
  reg STATE;
  reg ENBL;
  reg CLKB;
  integer chngs;
  wire L0_IN;

  specify
    (CP, J, K, R *> QP, QN) = (`JKR_C2Q*`DLY_MLTPLY);
  endspecify

  assign L0_IN = STATE ? ~K : J;

  initial
    begin
      STATE = 0;
      ENBL = 0;
      CLKB = 0;
      chngs = 0;
    end

  always @(L0_IN or STATE)
    ENBL = (L0_IN != STATE);

  always @(CP or ENBL)
    CLKB <= CP & ENBL;

  always @(negedge CP or posedge R)
    begin
      if ($time < `INIT_TIME)
        STATE <= 0;
      else if (R)
        STATE <= 0;
      else if (ENBL)
        begin
          chngs = chngs + 1;
          STATE <= L0_IN;
        end
    end

  assign QP = STATE;
  assign QN = ~STATE;

endmodule
