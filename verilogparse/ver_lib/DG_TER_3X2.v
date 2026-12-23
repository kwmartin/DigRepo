`include "TECH_DIG.inc"

`timescale 1ps/1fs

module DG_TER_3X2 #( parameter circuit = "sync") (T,R,CP,QP,QN,VDD,VSS);
  input T,R,CP,VDD,VSS;
  output QP,QN;

  // Self-clock-gated toggle flip-flop with reset; ungated twin DG_TR_FF.
  // On the falling edge of CP: Q <= ~Q while T is high; R (high) forces
  // Q = 0. ENBL is the EXOR of the next value T ? ~STATE : STATE and
  // STATE, continuous (TER_3X2: EXOR of the toggle mux output DD and
  // L1); CLKB = CP & ENBL, the gated internal clock.
  reg STATE;
  reg ENBL;
  reg CLKB;
  integer chngs;
  wire L0_IN;

  assign L0_IN = (T ? ~STATE : STATE);

  specify
    (CP, T, R *> QP, QN) = (`TR_C2Q*`DLY_MLTPLY);
  endspecify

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
      if ($time < `INIT_TIME || R)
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
