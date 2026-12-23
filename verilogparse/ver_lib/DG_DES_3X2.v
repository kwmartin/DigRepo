`include "TECH_DIG.inc"

module DG_DES_3X2 #( parameter circuit = "sync") (D, S, CLK, QP, QN, VDD, VSS);
  input D,S,CLK;
  output QP,QN;
  input VDD,VSS;

  // Self-clock-gated D flip-flop with set; ungated twin DG_DS_3X2.
  // ENBL is the EXOR of D and STATE, continuous as in the circuit, so data
  // that arrives while CLK is high is taken at that falling edge, like
  // DG_DS_3X2. CLKB is the gated internal clock, CLK & ENBL: two edges per
  // state change.
  reg STATE;
  reg ENBL;
  reg CLKB;
  integer chngs;

  specify
    (negedge CLK *> (QP +: D)) = (`DS_C2Q*`DLY_MLTPLY);
    (S *> QP) = (`DS_C2Q*`DLY_MLTPLY);
    (S *> QN) = (`DS_C2Q*`DLY_MLTPLY);
  endspecify

  initial
    begin
      STATE = 1;
      ENBL = 0;
      CLKB = 0;
      chngs = 0;
    end

  always @(D or STATE)
    ENBL = (D != STATE);

  always @(CLK or ENBL)
    CLKB <= CLK & ENBL;

  always @(negedge CLK or posedge S)
    begin
      if ($time < `INIT_TIME)
        STATE <= 1;
      else if (S)
        STATE <= 1;
      else if (ENBL)
        begin
          chngs = chngs + 1;
          STATE <= D;
        end
    end

  assign QP = STATE;
  assign QN = ~STATE;

endmodule
