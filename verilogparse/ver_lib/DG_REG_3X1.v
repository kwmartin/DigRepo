`include "TECH_DIG.inc"

`timescale 1ps/1fs

module DG_REG_3X1 #( parameter circuit = "sync") (D, R, CLK, QP, VDD, VSS);
  input D,R,CLK;
  output QP;
  reg QP;
  input VDD,VSS;

  // Self-clock-gated D flip-flop with reset, single output; ungated twin
  // DG_RG_3X1. ENBL is the EXOR of D and STATE, continuous as in the
  // circuit, so data that arrives while CLK is high is taken at that
  // falling edge, like DG_RG_3X1. CLKB is the gated internal clock,
  // CLK & ENBL: two edges per state change.
  reg STATE;
  reg ENBL;
  reg CLKB;
  integer chngs;

  specify
    (negedge CLK *> (QP +: D)) = (`RG_C2Q*`DLY_MLTPLY);
    (R *> QP) = (`RG_C2Q*`DLY_MLTPLY);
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

  // Procedural QP driver: a continuous assign makes iVerilog alias the
  // reg STATE onto the output net once a downstream dummy-load inverter
  // consumes QP, and the change records then lose STATE (the calibration's
  // internal-node unknown). Single-output cells need this; cells with QN
  // keep `assign QP = STATE` like the DG_DER_3X2 template.
  always @(*) QP = STATE;

endmodule
