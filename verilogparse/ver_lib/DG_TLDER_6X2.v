`include "TECH_DIG.inc"

`timescale 1ps/1fs

module DG_TLDER_6X2 #( parameter circuit = "sync") (L,D,T,R,CP,CN,QP,QN,VDD,VSS);
  input L,D,T,R,CP,CN,VDD,VSS;
  output QP,QN;

  // Self-clock-gated loadable toggle flip-flop with reset, differential clock CP/CN (CN is CP's
  // complement); DG_TLDER_5X2 with that clock, and DG_TDER_6X2 with D named LI.
  // On the falling edge of CP: Q <= L ? D : (T ? ~STATE : STATE); R (high) forces Q = 0.
  // L0_IN is the next value; ENBL compares it with STATE continuously, as
  // the circuit's EXOR does; CLKB = CP & ENBL, the gated internal clock.
  // The delay is DG_TDER_6X2's (TDR_C2Q), not characterized for this circuit.
  reg STATE;
  reg ENBL;
  reg CLKB;
  integer chngs;
  wire L0_IN;

  specify
     (CP, CN, L, D, T, R *> QP, QN) = (`TDR_C2Q*`DLY_MLTPLY);
  endspecify

  assign L0_IN = (L ? D : (T ? ~STATE : STATE));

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
