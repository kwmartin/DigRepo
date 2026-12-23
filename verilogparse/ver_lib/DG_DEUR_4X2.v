`include "TECH_DIG.inc"

`timescale 1ps/1fs

module DG_DEUR_4X2 #( parameter circuit = "sync") (U,D,R,CLK,QP,QN,VDD,VSS);
  input U,D,R,CLK,VDD,VSS;
  output QP,QN;

  // Self-clock-gated D flip-flop with update enable U and reset; ungated twin DG_DUR_4X2.
  // On the falling edge of CLK: Q <= U ? D : Q (U = 0 holds); R (high) forces Q = 0.
  // L0_IN is the next value; ENBL compares it with STATE continuously, as
  // the circuit's EXOR does; CLKB = CLK & ENBL, the gated internal clock.
  // With U low the next value is STATE, so ENBL = U & (D != STATE)
  // and the internal clock is fully quiet.
  reg STATE;
  reg ENBL;
  reg CLKB;
  integer chngs;
  wire L0_IN;

  specify
    (CLK, U, D, R *> QP, QN) = (`JKDUR_C2Q*`DLY_MLTPLY);
  endspecify

  assign L0_IN = (U ? D : STATE);

  initial
    begin
      STATE = 0;
      ENBL = 0;
      CLKB = 0;
      chngs = 0;
    end

  always @(L0_IN or STATE)
    ENBL = (L0_IN != STATE);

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
          STATE <= L0_IN;
        end
    end

  assign QP = STATE;
  assign QN = ~STATE;

endmodule
