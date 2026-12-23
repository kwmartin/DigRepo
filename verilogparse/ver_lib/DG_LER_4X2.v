`include "TECH_DIG.inc"

`timescale 1ps/1fs

module DG_LER_4X2 #( parameter circuit = "sync") (L, D, R, CLK, QP, QN, VDD, VSS);
  input L,D,R,CLK;
  output QP,QN;
  input VDD,VSS;

  // Self-clock-gated LER flip-flop with initialization to D.
  // ENBL is the EXOR of L0_IN and L1_OUT

  reg STATE;
  reg ENBL;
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
        STATE <= D;
      else if (R)
        STATE <= D;
      else if (ENBL)
        begin
          chngs = chngs + 1;
          STATE <= L0_IN;
        end
    end

  assign QP = STATE;
  assign QN = ~STATE;

endmodule
