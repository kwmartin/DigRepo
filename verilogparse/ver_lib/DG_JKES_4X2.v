`include "TECH_DIG.inc"

`timescale 1ps/1fs
module DG_JKES_4X2 #( parameter circuit = "sync") (J,K,S,CP,QP,QN,VDD,VSS);
  input J,K,S,CP,VDD,VSS;
  output QP,QN;

  // Self-clock-gated JK flip-flop with set; ungated twin DG_JKS_4X2.
  // On the falling edge of CP: Q <= Q ? ~K : J; S (high) forces Q = 1.
  // L0_IN is the next value; ENBL compares it with STATE continuously, as
  // the circuit's EXOR does; CLKB = CP & ENBL, the gated internal clock.
  // A set cell starts high (STATE = 1), through the INIT phase too.
  reg STATE;
  reg ENBL;
  reg CLKB;
  integer chngs;
  wire L0_IN;

  specify
    (CP, J, K, S *> QP, QN) = (`JKS_C2Q*`DLY_MLTPLY);
  endspecify

  assign L0_IN = STATE ? ~K : J;

  initial
    begin
      STATE = 1;
      ENBL = 0;
      CLKB = 0;
      chngs = 0;
    end

  always @(L0_IN or STATE)
    ENBL = (L0_IN != STATE);

  always @(CP or ENBL)
    CLKB <= CP & ENBL;

  always @(negedge CP or posedge S)
    begin
      if ($time < `INIT_TIME)
        STATE <= 1;
      else if (S)
        STATE <= 1;
      else if (ENBL)
        begin
          chngs = chngs + 1;
          STATE <= L0_IN;
        end
    end

  assign QP = STATE;
  assign QN = ~STATE;

endmodule
