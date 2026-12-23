`include "TECH_DIG.inc"

`timescale 1ps/1fs

module DG_TR_FF #( parameter circuit = "sync") (T,R,CP,QP,QN,VDD,VSS);
  input T,R,CP,VDD,VSS;
  output QP,QN;

  // Toggle flip-flop with reset; ungated twin of DG_TER_3X2. On the
  // falling edge of CP: Q <= ~Q while T is high; R (high) forces Q = 0.
  // CLKB, the internal clock, follows CP on every edge; STATE is the
  // stored value.
  reg STATE;
  reg CLKB;
  integer chngs;

  specify
    (CP, T, R *> QP, QN) = (`TR_C2Q*`DLY_MLTPLY);
  endspecify

  initial
    begin
      STATE = 0;
      CLKB = 0;
      chngs = 0;
    end

  always @(CP)
    CLKB <= CP;

  always @(negedge CP or posedge R)
    begin
      if ($time < `INIT_TIME || R)
        STATE <= 0;
      else if (STATE != (T ? ~STATE : STATE))
        begin
          chngs = chngs + 1;
          STATE <= (T ? ~STATE : STATE);
        end
    end

  assign QP = STATE;
  assign QN = ~STATE;

endmodule
